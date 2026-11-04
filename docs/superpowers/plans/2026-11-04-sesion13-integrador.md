# Sesión 13 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Completar sesión 13 en PharmaMobil y producir los dos PDF con evidencias reales.

**Architecture:** Extender la persistencia y sincronización existentes, manteniendo SQLite como fuente de la UI y REST como backend. Añadir los puertos de permisos y telemetría exigidos por las guías, con implementaciones externas registradas en Koin. Evitar un segundo sistema de sincronización o una reestructuración general.

**Tech Stack:** Kotlin Multiplatform, Compose, SQLDelight 2.1.0, Ktor 3.1.3, Koin, Android Activity Result, Firebase Kotlin SDK GitLive (2.7.0 indicada por la guía; confirmar compatibilidad antes de integrar), ReportLab.

**Spec:** `docs/superpowers/specs/2026-11-04-sesion13.md`.

## Global Constraints

- Solo usar AVD `Medium_Phone`. No modificar otros AVD.
- Cinco intentos máximo; espera creciente de 1, 2, 4, 8 y 16 segundos.
- Subir antes de bajar. Conservar filas fallidas y ofrecer revisión o recuperación explícita.
- No repetir automáticamente POST cuyo resultado sea incierto.
- SDK limitado a datos; nunca registrar token, credenciales ni datos personales.
- Evidencias auténticas; Android obligatorio, iOS con estado real fechado.
- PDF autónomo carta, portada e índice, 8–14 páginas y menos de 20 MB.
- Conservar cambios previos y datos. No publicar ni fusionar automáticamente.

## Review Focus

1. Respuesta POST perdida: una fila incierta no se reenvía sin confirmación y no desaparece (Tarea 3).
2. Cancelación durante espera o diálogo: propagar cancelación, liberar recursos y evitar solicitudes paralelas (Tareas 3 y 5).
3. Migración con pendientes previos: conservar contenido, IDs y timestamp (Tarea 2).
4. Cambio de usuario con cola local: impedir mostrar o enviar datos de otra sesión; definir bloqueo seguro antes de permitir cambio (Tareas 1 y 3).
5. Telemetría sin inicializar o fallando: la operación de negocio sigue disponible y ningún dato sensible sale (Tarea 6).

## Convenciones de rutas y comprobación

Rutas Kotlin debajo de `shared/src/<sourceSet>/kotlin/pe/edu/upeu/pharmamobil/`, abreviadas como `common:`, `android:` e `ios:`. SQL debajo de `shared/src/commonMain/sqldelight/pe/edu/upeu/pharmamobil/db/`.

Ejecutar Gradle con JBR de Android Studio como JAVA_HOME y `.gradle-user-home` del proyecto como GRADLE_USER_HOME. Comandos en PowerShell: `./gradlew.bat --no-daemon --console=plain :shared:testAndroidHostTest` y `./gradlew.bat --no-daemon --console=plain :androidApp:assembleDebug`. Los commonTest se ejecutan mediante el host Android; no afirmar haber ejecutado iOS.

### Tarea 1: Base verificada y diagnóstico del flujo

**Files:** crear `docs/sesion13/INTEGRACION.md`; usar pruebas y configuración existentes.

**Interfaces:** consume la app y el backend actuales; produce matriz requisito → escenario → hueco → gravedad → decisión → fecha → evidencia.

- [ ] Revisar estado Git, crear rama `codex/feature/integrador-13` desde la actual y registrar commit base. Mantener el proyecto abierto del usuario intacto.
- [ ] Ejecutar suite host y assembleDebug antes de cambios. Expected: exit 0, o fallos previos registrados por nombre antes de corregirlos.
- [ ] Identificar backend, conectividad, cuentas de prueba, seguridad de logout y aislamiento de caché/cola entre usuarios. No escribir credenciales en informes.
- [ ] Recorrer los ocho escenarios prácticos en Medium Phone, sin limpiar datos existentes sin autorización. Registrar evidencia y priorizar tres huecos comprobados.
- [ ] Verificar que cada diagnóstico procede de ejecución o inspección identificada. Commit: `docs(s13): registrar diagnostico del integrador`.

### Tarea 2: Cola local persistente y migración

**Files:** modificar `Producto.sq`, `common:data/local/ProductoLocal.kt`; crear `2.sqm`, `common:domain/model/EstadoEnvio.kt`; pruebas en `shared/src/androidHostTest/kotlin/pe/edu/upeu/pharmamobil/data/repository/ProductoRepositorioOfflineTest.kt` y nuevo `ProductoMigracionTest.kt` en el mismo directorio.

**Interfaces:** producir `EstadoEnvio(id: Long, intentos: Int, ultimoError: String?, fallida: Boolean, requiereConfirmacion: Boolean, proximoIntentoMillis: Long?)`; `ProductoLocal.observarEnvios(): Flow<List<EstadoEnvio>>`, `obtenerEnvio(id: Long): EstadoEnvio?`, `registrarFallo(id: Long, mensaje: String, permanente: Boolean, requiereConfirmacion: Boolean, proximoIntentoMillis: Long?)`, `prepararReintento(id: Long)`.

- [ ] Escribir pruebas RED: migrar esquema previo con ID negativo y timestamp; verificar contenido idéntico, intentos 0 y error null; verificar incremento persistente, exclusión de fallidas y conservación de pendientes al refrescar remotos.
- [ ] Ejecutar suite host. Expected: pruebas nuevas fallan por interfaz/esquema aún ausente; conservar salida RED.
- [ ] Añadir columnas `intentos`, `ultimoError`, `fallida`, `requiereConfirmacion`, `proximoIntentoMillis` y migración aditiva 2.sqm. Actualizar escrituras SQL sin reinicializar metadatos accidentalmente.
- [ ] Implementar consultas reactivas y operaciones transaccionales; probar con driver SQLite real host, no listas falsas.
- [ ] Ejecutar suite host. Expected: exit 0. Commit: `feat(s13): persistir estados y reintentos de envio`.

### Tarea 3: Sincronización acotada y protección contra duplicados

**Files:** modificar `common:data/repository/ProductoRepositorioOffline.kt`, `common:domain/repository/ProductoRepository.kt`, `common:domain/usecase/SincronizarProductosUseCase.kt`; crear `common:domain/model/PoliticaReintento.kt`; ampliar `ProductoRepositorioOfflineCommonTest.kt` y pruebas host existentes.

**Interfaces:** conservar `sincronizar(): Result<Unit>`; exponer `observarEnvios(): Flow<List<EstadoEnvio>>` y `suspend fun reintentarEnvio(id: Long, confirmarPosibleDuplicado: Boolean): Result<Unit>` desde repositorio y caso de uso. `PoliticaReintento.esperaMillis(intentos: Int): Long` produce 1000, 2000, 4000, 8000, 16000 con límite 16000.

- [ ] Escribir RED con MockEngine y tiempo virtual: 503 transitorio, 400/404/409/403/401 permanente, máximo cinco, exclusión antes del instante programado, subida antes de GET, preservación local y cancelación propagada.
- [ ] Escribir RED de POST con resultado incierto: timeout → conservado y bloqueado; sincronizar otra vez → cero POST adicionales; reintento solo tras confirmación explícita. Añadir caso de cola de otra identidad → envío bloqueado.
- [ ] Ejecutar suite host y comprobar fallos esperados.
- [ ] Implementar clasificación en datos y programación persistente; usar Mutex existente. Respetar la advertencia de idempotencia de la guía por encima del ejemplo de reenvío indiscriminado. Confirmar soporte real del backend antes de habilitar cualquier reintento automático de POST; si no existe, recuperación manual advertida.
- [ ] Conservar filas rechazadas para revisión. Reusar timestamp local; no afirmar sincronización completa si quedan errores sin resolver. No capturar CancellationException como fallo ordinario.
- [ ] Revisar DTO/versiones reales para conflictos. Si no hay updatedAt, documentar limitación; no resolver por una fecha inventada.
- [ ] Ejecutar suite host. Expected: exit 0. Commit: `feat(s13): refinar sincronizacion sin duplicar altas`.

### Tarea 4: Estado de sincronización visible

**Files:** modificar `common:presentation/producto/ProductoUiState.kt`, `ProductoViewModel.kt`, `ProductoScreen.kt`; ampliar `shared/src/commonTest/kotlin/pe/edu/upeu/pharmamobil/ProductoOfflineViewModelTest.kt`.

**Interfaces:** consume flujo EstadoEnvio de Tarea 3; produce campos `totalFallidas: Int`, `envios: List<EstadoEnvio>` y acciones `revisarEnvio(id: Long)`, `reintentarEnvio(id: Long, confirmarPosibleDuplicado: Boolean)` en ViewModel.

- [ ] Escribir RED: cambio local actualiza pendientes y fallidas sin llamada HTTP; estado finaliza tras fallo; cancelación no deja spinner; antigüedad y detalle de error permanecen legibles.
- [ ] Ejecutar suite host. Expected: RED en comportamientos nuevos.
- [ ] Extender UI existente con contadores, distintivos y detalle accionable por fila. Confirmar expresamente riesgo antes de repetir una creación incierta. Actualizar antigüedad al volver a primer plano; mantener lectura local observable.
- [ ] Ejecutar suite host y assembleDebug. Expected: exit 0; comprobar en Medium Phone texto, scroll y acciones. Commit: `feat(s13): mostrar pendientes fallidas y recuperacion`.

### Tarea 5: Permiso real de notificaciones

**Files:** crear `common:domain/permiso/GestorPermisos.kt`, `android:data/permiso/GestorPermisosAndroid.kt`, `androidApp/src/main/kotlin/pe/edu/upeu/pharmamobil/PuentePermisos.kt`, `common:presentation/permiso/PermisoNotificacionesCard.kt`, `ios:data/permiso/GestorPermisosIos.kt`; modificar MainActivity, AndroidManifest, ambos PlatformModule y pantalla ProductoScreen; crear pruebas `GestorPermisosTest.kt` en commonTest.

**Interfaces:** `enum class Permiso { NOTIFICACIONES }`; `sealed interface EstadoPermiso` con los tres estados de la guía; `GestorPermisos.estado(permiso): EstadoPermiso` y `solicitar(permiso): EstadoPermiso` suspend; `abrirAjustes(): Unit`. No añadir cámara/ubicación sin función que las necesite.

- [ ] Escribir RED: primera consulta denegada recuperable; primera negativa recuperable; negativa definitiva abre camino a Ajustes; concedido conserva función; cancelación o segundo pedido concurrente no pierde el resultado pendiente.
- [ ] Ejecutar suite host. Expected: RED por comportamiento pendiente.
- [ ] Implementar Activity Result, memoria de solicitud y comprobación del sistema; registrar puente con ciclo de vida seguro. API <33 devuelve permiso disponible; API ≥33 solicita POST_NOTIFICATIONS.
- [ ] Explicar uso antes de solicitar y actualizar estado al regresar de Ajustes. Añadir notificación local de comprobación para demostrar función concedida. Implementar contrato iOS con UserNotifications; documentar su falta de verificación en Windows.
- [ ] Ejecutar suite host, assembleDebug y capturar concedido/denegado/definitivo en Medium Phone. No revocar permisos de otras apps. Commit: `feat(s13): gestionar permiso de notificaciones`.

### Tarea 6: Firebase detrás de Telemetria

**Files:** crear `common:domain/port/Telemetria.kt`, `common:data/firebase/TelemetriaFirebase.kt`, pruebas `TelemetriaTest.kt` en commonTest; modificar catálogos Gradle, build.gradle raíz/androidApp/shared, Koin y puntos de sincronización. Configuración aportada: `androidApp/google-services.json`.

**Interfaces:** `Telemetria.registrarEvento(nombre: String, datos: Map<String,String> = emptyMap()): Unit`; `registrarError(e: Throwable, contexto: Map<String,String> = emptyMap()): Unit`. Consumidores solo conocen el puerto. Registrar evento `sincronizacion_completada`; error controlado con contexto permitido `pantalla`, `operacion`, `tipo_error`.

- [ ] Verificar archivo y package coincidente sin imprimir claves; consultar documentación primaria actual para APIs GitLive/Analytics/Crashlytics y compatibilidad Gradle/KMP. Elegir módulos que cumplan eventos y errores; Messaging queda fuera salvo necesidad explícita.
- [ ] Escribir RED: claves o valores sensibles excluidos, error de proveedor no rompe negocio, inicialización ausente no provoca crash. Usar doble solo para contrato de proveedor, no como evidencia de integración real.
- [ ] Ejecutar suite host. Expected: RED del contrato nuevo.
- [ ] Integrar SDK exclusivamente en datos, inicialización Android y Koin. No convertir un proveedor vacío en cumplimiento. Aislar configuración de pruebas host para que no requieran consola ni credenciales.
- [ ] Ejecutar suite host y assembleDebug; emitir evento real y error controlado sin crash destructivo. Verificar recepción en consola con ayuda del usuario si falta acceso. Commit: `feat(s13): integrar telemetria Firebase`.

### Tarea 7: Recorrido final y dos entregables

**Files:** actualizar `docs/sesion13/INTEGRACION.md`; crear `docs/sesion13/generar_entregables.py`, `docs/sesion13/capturas/`, los dos PDF definidos en Spec y sus fuentes de contenido. Reutilizar ReportLab y estilo institucional de `docs/sesion11/generar_informe.py`, corrigiendo formato a carta.

**Interfaces:** consume app verificada, capturas nuevas, resultados de pruebas, URL repo, rama y SHA real; produce dos PDF autocontenidos, sin secretos ni afirmaciones no demostradas.

- [ ] Ejecutar suite host y assembleDebug finales, revisar diff y confirmar requisitos uno a uno. Expected: exit 0 y ausencia de regresiones sin explicar.
- [ ] Documentar diez pasos: primera apertura, login, primera sync, alta online, alta offline, reconexión, validación HTTP con error de campo, 403, token vencido y logout. Cada paso con captura y estado, sin exponer el token. Preparar datos de prueba identificables y no alterar registros ajenos.
- [ ] Capturar tres estados de notificaciones y recuperación por Ajustes; registrar prueba funcional y evento Firebase real. Documentar iOS honestamente con restricción de entorno y próximo paso verificable.
- [ ] Completar ficha de huecos: gravedad, decisión, fecha y motivo de descarte; distinguir resuelto, pendiente y no verificado.
- [ ] Generar informe práctico con diagnóstico, implementación, pruebas, evidencias y lista de cotejo. Generar autónomo de 8–14 páginas con los cuatro productos A–D, portada e índice. Recuperar código/grupo de fuentes existentes o solicitarlos antes de cerrar.
- [ ] Renderizar ambos PDF y revisar todas las páginas: capturas legibles y recortadas, texto sin cortes, enlaces válidos, tamaño carta y autónomo menor de 20 MB.
- [ ] Commit: `docs(s13): entregar practica y evidencias autonomas`. Enlazar en PDF el commit de código evaluado para evitar dependencia circular con el commit del propio PDF. Informar SHA final documental por separado.

## Dependencias que no impiden preparar el resto

- A fecha del plan no existe `androidApp/google-services.json`; Tarea 6 no puede cerrarse hasta recibirlo.
- Consola Firebase, backend y roles de prueba se verifican durante ejecución; cualquier falta de acceso se reporta sin fabricar evidencias.
- No se ha implementado sesión 13 ni ejecutado su suite en esta etapa: este archivo es el plan.

## Autorrevisión del plan

- Guía práctica: siete pasos cubiertos por Tareas 1–7; migración se añade como 2.sqm porque 1.sqm ya existe.
- Teoría: refinamiento offline, conflictos, telemetría y diferencias de plataformas cubiertos.
- Autónoma: productos A–D y formato cubiertos por Tarea 7.
- Interfaces: EstadoEnvio producido en Tarea 2 y consumido en 3–4; GestorPermisos y Telemetria independientes y registrados en DI.
- Cinco riesgos de Review Focus tienen comprobaciones asignadas. No se exige reescribir módulos ajenos al recorrido.
