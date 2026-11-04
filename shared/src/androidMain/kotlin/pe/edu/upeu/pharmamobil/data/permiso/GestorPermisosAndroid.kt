package pe.edu.upeu.pharmamobil.data.permiso

import android.Manifest
import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.provider.Settings
import java.lang.ref.WeakReference
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import pe.edu.upeu.pharmamobil.domain.permiso.*

class GestorPermisosAndroid(private val contexto: Context) : GestorPermisos {
    private val preferencias = contexto.getSharedPreferences("permisos_s13", Context.MODE_PRIVATE)
    private val mutex = Mutex()
    var actividad: WeakReference<Activity>? = null
    var pedir: (suspend (String) -> Boolean)? = null

    override suspend fun estado(permiso: Permiso): EstadoPermiso {
        if (Build.VERSION.SDK_INT < 33) return EstadoPermiso.Concedido
        val nombre = Manifest.permission.POST_NOTIFICATIONS
        val concedido = contexto.checkSelfPermission(nombre) == PackageManager.PERMISSION_GRANTED
        return clasificarPermiso(concedido, preferencias.getBoolean("solicitado", false),
            actividad?.get()?.shouldShowRequestPermissionRationale(nombre) ?: true)
    }

    override suspend fun solicitar(permiso: Permiso): EstadoPermiso = mutex.withLock {
        if (estado(permiso) != EstadoPermiso.Denegado) return@withLock estado(permiso)
        val lanzador = pedir ?: return@withLock EstadoPermiso.Denegado
        preferencias.edit().putBoolean("solicitado", true).apply()
        lanzador(Manifest.permission.POST_NOTIFICATIONS)
        estado(permiso)
    }

    override fun abrirAjustes() {
        contexto.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
            Uri.parse("package:${contexto.packageName}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }

    override fun mostrarNotificacionDePrueba() {
        if (Build.VERSION.SDK_INT >= 33 && contexto.checkSelfPermission(
                Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return
        val manager = contexto.getSystemService(NotificationManager::class.java)
        val builder = if (Build.VERSION.SDK_INT >= 26) {
            manager.createNotificationChannel(NotificationChannel("sincronizacion", "Sincronización",
                NotificationManager.IMPORTANCE_DEFAULT))
            Notification.Builder(contexto, "sincronizacion")
        } else Notification.Builder(contexto)
        manager.notify(13, builder.setSmallIcon(android.R.drawable.stat_notify_sync)
            .setContentTitle("PharmaMobil").setContentText("Las notificaciones están disponibles.")
            .setAutoCancel(true).build())
    }
}
