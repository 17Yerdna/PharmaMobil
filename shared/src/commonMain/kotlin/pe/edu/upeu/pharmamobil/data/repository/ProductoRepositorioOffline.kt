package pe.edu.upeu.pharmamobil.data.repository

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import pe.edu.upeu.pharmamobil.data.local.ProductoLocal
import pe.edu.upeu.pharmamobil.data.mapper.toDomain
import pe.edu.upeu.pharmamobil.data.mapper.toRequest
import pe.edu.upeu.pharmamobil.data.remote.ProductoApi
import pe.edu.upeu.pharmamobil.data.remote.ejecutarLlamada
import pe.edu.upeu.pharmamobil.domain.error.ErrorApi
import pe.edu.upeu.pharmamobil.domain.error.ErrorApiException
import pe.edu.upeu.pharmamobil.domain.model.Producto
import pe.edu.upeu.pharmamobil.domain.model.EstadoEnvio
import pe.edu.upeu.pharmamobil.domain.model.PoliticaReintento
import pe.edu.upeu.pharmamobil.domain.port.Telemetria
import pe.edu.upeu.pharmamobil.domain.repository.ProductoRepository
import pe.edu.upeu.pharmamobil.platform.ProveedorHora

/**
 * Repositorio de Productos con arquitectura Offline-First.
 * Prioriza la lectura continua desde la base de datos local SQLite (Single Source of Truth)
 * y sincroniza de forma bidireccional y atómica con el backend REST mediante un [Mutex].
 */
class ProductoRepositorioOffline(
    private val local: ProductoLocal,
    private val api: ProductoApi,
    private val proveedorHora: ProveedorHora,
    private val categoriaPorDefecto: Long = 1L,
    private val telemetria: Telemetria? = null
) : ProductoRepository {

    private val mutexSincronizacion = Mutex()
    private var ultimaHoraSincronizada: String? = null

    /**
     * Expone un flujo reactivo que emite en tiempo real cualquier cambio en el inventario local.
     */
    override fun observar(): Flow<List<Producto>> = local.observarTodos()
    override fun observarEnvios(): Flow<List<EstadoEnvio>> = local.observarEnvios()

    /**
     * Retorna la hora formateada de la última sincronización remota exitosa.
     */
    override fun obtenerUltimaHoraSincronizada(): String? = ultimaHoraSincronizada

    /**
     * Retorna el instante en milisegundos de la última sincronización correcta persistida en SQLite.
     */
    override fun obtenerUltimoSyncTimestamp(): Long? = local.obtenerUltimoSyncTimestamp()

    /**
     * Ejecuta el ciclo de sincronización bidireccional con el servidor protegido por [Mutex]:
     * 1. Sube los pendientes autorizados; excluye fallidas, esperas y envíos inciertos.
     * 2. Reemplaza atómicamente cada ID negativo por la respuesta positiva del servidor.
     * 3. Descarga el catálogo completo del servidor y refresca la caché local sin borrar pendientes.
     * 4. Propaga cualquier error de red o timeout tipado como [ErrorApiException] sin silenciarlo.
     */
    override suspend fun sincronizar(): Result<Unit> = mutexSincronizacion.withLock {
        try {
            var primerError: Throwable? = null
            // 1. Subir pendientes
            val pendientes = local.pendientes()
            for (pendiente in pendientes) {
                val envio = local.obtenerEnvio(pendiente.id) ?: continue
                if (envio.fallida || envio.requiereConfirmacion ||
                    (envio.proximoIntentoMillis ?: 0L) > proveedorHora.ahoraMillis()) continue
                enviarPendiente(pendiente).onFailure { if (primerError == null) primerError = it }
            }

            // 2. Descargar catálogo remoto más reciente
            val resultadoListar = ejecutarLlamada {
                api.listar(pagina = 0, tamanio = 100).contenido.map { it.toDomain() }
            }
            val remotos = resultadoListar.getOrThrow()
            local.guardarRemotos(remotos)

            primerError?.let { throw it }
            check(local.pendientes().isEmpty()) { "Hay cambios locales que requieren revisión antes de reenviarse." }

            // 3. SOLO TRAS ÉXITO TOTAL DE 1 Y 2: Registrar timestamp persistente en SQLite
            val ahora = proveedorHora.ahoraMillis()
            local.guardarTimestampSincronizacion(ahora)
            ultimaHoraSincronizada = proveedorHora.obtenerHoraActualFormateada()
            telemetria?.registrarEvento("sincronizacion_completada", mapOf("pantalla" to "productos"))
            Result.success(Unit)
        } catch (c: CancellationException) {
            throw c
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun reintentarEnvio(id: Long, confirmarPosibleDuplicado: Boolean): Result<Unit> =
        mutexSincronizacion.withLock {
            val envio = local.obtenerEnvio(id)
                ?: return@withLock Result.failure(IllegalArgumentException("El cambio ya no está pendiente"))
            if (envio.requiereConfirmacion && !confirmarPosibleDuplicado)
                return@withLock Result.failure(IllegalStateException("Revise el servidor: reenviar podría duplicar el registro."))
            if (!envio.fallida && (envio.proximoIntentoMillis ?: 0L) > proveedorHora.ahoraMillis())
                return@withLock Result.failure(IllegalStateException("Espere antes del siguiente intento."))
            val producto = local.pendientes().first { it.id == id }
            local.prepararReintento(id)
            enviarPendiente(producto).map { Unit }
        }

    private suspend fun enviarPendiente(producto: Producto): Result<Producto> {
        // Persistir antes de transmitir: incluso una cancelación o cierre deja el resultado como incierto.
        local.marcarEnviando(producto.id)
        val resultado = ejecutarLlamada { api.crear(producto.toRequest(categoriaPorDefecto)).toDomain() }
        resultado.onSuccess { local.reemplazarIdTemporalPorRemoto(producto.id, it) }
            .onFailure { fallo ->
                val error = (fallo as? ErrorApiException)?.error
                val transitorio = error is ErrorApi.SinConexion || error is ErrorApi.TiempoAgotado || error is ErrorApi.Servidor
                val mensaje = when (error) {
                    is ErrorApi.Validacion -> "Validación: " + error.porCampo.entries.joinToString { "${it.key}: ${it.value}" }
                    ErrorApi.NoEncontrado -> "Recurso inexistente (404)."
                    is ErrorApi.Conflicto -> "Conflicto (409). Revise los datos remotos."
                    ErrorApi.SinPermiso -> "Sin privilegio suficiente (403)."
                    ErrorApi.NoAutorizado -> "Sesión vencida (401). Inicie sesión de nuevo."
                    ErrorApi.SinConexion -> "Fallo de conexión. Revise el servidor antes de reenviar."
                    ErrorApi.TiempoAgotado -> "Tiempo agotado. El servidor pudo guardar el registro."
                    else -> "Servicio no disponible. Revise el servidor antes de reenviar."
                }
                val intentos = local.obtenerEnvio(producto.id)?.intentos ?: 0
                local.registrarFallo(producto.id, mensaje, !transitorio, transitorio,
                    if (transitorio) proveedorHora.ahoraMillis() + PoliticaReintento.esperaMillis(intentos) else null)
                telemetria?.registrarError(fallo, mapOf("pantalla" to "productos", "operacion" to "registrar",
                    "tipo_error" to if (transitorio) "red" else "validacion"))
            }
        return resultado
    }

    /**
     * Retorna la lista de productos almacenados localmente en SQLite.
     */
    override suspend fun listar(): List<Producto> = local.listarActual()

    /**
     * Retorna un producto por ID desde el almacenamiento local.
     */
    override suspend fun obtener(id: Long): Producto {
        return local.listarActual().firstOrNull { it.id == id }
            ?: throw NoSuchElementException("Producto con ID $id no encontrado")
    }

    /**
     * Registra un nuevo producto siguiendo la estrategia Offline-First:
     * 1. Guarda de inmediato en SQLite con ID negativo temporal y pendiente = 1.
     * 2. Intenta la sincronización inmediata con el backend REST.
     * 3. Si no hay conexión o expira el tiempo, devuelve el producto guardado localmente (éxito offline).
     * 4. Si el servidor rechaza los datos, conserva la fila fallida y propaga el error tipado.
     */
    override suspend fun registrar(producto: Producto): Producto = mutexSincronizacion.withLock {
        val guardadoLocal = local.guardarLocalPendiente(producto)

        val resultadoRemoto = enviarPendiente(guardadoLocal)

        if (resultadoRemoto.isSuccess) {
            resultadoRemoto.getOrThrow()
        } else {
            val excepcion = resultadoRemoto.exceptionOrNull()
            val errorApi = (excepcion as? ErrorApiException)?.error
            when (errorApi) {
                is ErrorApi.SinConexion, is ErrorApi.TiempoAgotado, is ErrorApi.Servidor -> {
                    // Éxito local: queda pendiente de sincronización
                    guardadoLocal
                }
                else -> {
                    // Conservar la fila fallida para su revisión; nunca perder la edición local.
                    throw (excepcion ?: Exception("Error al registrar producto"))
                }
            }
        }
    }

    /**
     * Actualiza un producto existente en el backend.
     * Bloquea la edición si el producto aún tiene un identificador temporal negativo.
     */
    override suspend fun actualizar(producto: Producto): Producto {
        if (producto.id < 0L) {
            throw IllegalStateException("No se puede editar un producto pendiente de sincronización")
        }

        val resultado = ejecutarLlamada {
            api.actualizar(producto.id, producto.toRequest(categoriaPorDefecto))
        }
        val actualizado = resultado.getOrThrow().toDomain()
        local.actualizar(actualizado, pendiente = false)
        return actualizado
    }

    /**
     * Elimina un producto por ID del backend y de SQLite.
     * Bloquea la eliminación si el producto tiene un ID temporal negativo.
     */
    override suspend fun eliminar(id: Long) {
        if (id < 0L) {
            throw IllegalStateException("No se puede eliminar un producto pendiente de sincronización")
        }

        val resultado = ejecutarLlamada {
            api.eliminar(id)
        }
        resultado.getOrThrow()
        local.eliminarPorId(id)
    }
}
