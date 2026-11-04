package pe.edu.upeu.pharmamobil.data.permiso

import kotlin.coroutines.resume
import kotlinx.coroutines.suspendCancellableCoroutine
import platform.Foundation.NSURL
import platform.UIKit.UIApplication
import platform.UIKit.UIApplicationOpenSettingsURLString
import platform.UserNotifications.*
import pe.edu.upeu.pharmamobil.domain.permiso.*

/** Implementación nativa; pendiente de compilar y verificar en macOS/Xcode. */
class GestorPermisosIos : GestorPermisos {
    private val centro = UNUserNotificationCenter.currentNotificationCenter()
    override suspend fun estado(permiso: Permiso): EstadoPermiso = suspendCancellableCoroutine { c ->
        centro.getNotificationSettingsWithCompletionHandler { settings ->
            val estado = when (settings?.authorizationStatus) {
                UNAuthorizationStatusAuthorized, UNAuthorizationStatusProvisional,
                UNAuthorizationStatusEphemeral -> EstadoPermiso.Concedido
                UNAuthorizationStatusDenied -> EstadoPermiso.DenegadoParaSiempre
                else -> EstadoPermiso.Denegado
            }
            if (c.isActive) c.resume(estado)
        }
    }
    override suspend fun solicitar(permiso: Permiso): EstadoPermiso {
        suspendCancellableCoroutine { c ->
            centro.requestAuthorizationWithOptions(UNAuthorizationOptionAlert or UNAuthorizationOptionSound) { _, _ ->
                if (c.isActive) c.resume(Unit)
            }
        }
        return estado(permiso)
    }
    override fun abrirAjustes() {
        NSURL.URLWithString(UIApplicationOpenSettingsURLString)?.let { UIApplication.sharedApplication.openURL(it) }
    }
    override fun mostrarNotificacionDePrueba() {
        val contenido = UNMutableNotificationContent().apply {
            setTitle("PharmaMobil")
            setBody("Las notificaciones están disponibles.")
        }
        centro.addNotificationRequest(UNNotificationRequest.requestWithIdentifier("prueba_s13", contenido, null), null)
    }
}
