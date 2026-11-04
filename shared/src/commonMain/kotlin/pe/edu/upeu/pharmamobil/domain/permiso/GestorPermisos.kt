package pe.edu.upeu.pharmamobil.domain.permiso

enum class Permiso { NOTIFICACIONES }

sealed interface EstadoPermiso {
    data object Concedido : EstadoPermiso
    data object Denegado : EstadoPermiso
    data object DenegadoParaSiempre : EstadoPermiso
}

interface GestorPermisos {
    suspend fun estado(permiso: Permiso): EstadoPermiso
    suspend fun solicitar(permiso: Permiso): EstadoPermiso
    fun abrirAjustes()
    fun mostrarNotificacionDePrueba()
}

fun clasificarPermiso(concedido: Boolean, solicitado: Boolean, explicar: Boolean): EstadoPermiso = when {
    concedido -> EstadoPermiso.Concedido
    !solicitado || explicar -> EstadoPermiso.Denegado
    else -> EstadoPermiso.DenegadoParaSiempre
}
