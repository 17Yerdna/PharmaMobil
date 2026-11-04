package pe.edu.upeu.pharmamobil.presentation.permiso

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import kotlinx.coroutines.launch
import org.koin.compose.koinInject
import pe.edu.upeu.pharmamobil.domain.permiso.*
import pe.edu.upeu.pharmamobil.domain.port.Telemetria

@Composable
fun PermisoNotificacionesCard() {
    val gestor = koinInject<GestorPermisos>()
    val telemetria = koinInject<Telemetria>()
    val scope = rememberCoroutineScope()
    var estado by remember { mutableStateOf<EstadoPermiso?>(null) }
    var enCurso by remember { mutableStateOf(false) }
    var explicar by remember { mutableStateOf(false) }
    var mensaje by remember { mutableStateOf<String?>(null) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        scope.launch { estado = gestor.estado(Permiso.NOTIFICACIONES) }
    }
    LaunchedEffect(gestor) { estado = gestor.estado(Permiso.NOTIFICACIONES) }
    OutlinedCard(Modifier.fillMaxWidth().padding(top = 8.dp)) {
        Column(Modifier.padding(10.dp)) {
            Text("Notificaciones: " + when (estado) {
                EstadoPermiso.Concedido -> "concedido"
                EstadoPermiso.Denegado -> "denegado; se puede solicitar"
                EstadoPermiso.DenegadoParaSiempre -> "denegado definitivamente"
                null -> "comprobando"
            }, style = MaterialTheme.typography.bodySmall)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                TextButton(enabled = estado != null && !enCurso, onClick = {
                    when (estado) {
                        EstadoPermiso.Concedido -> {
                            gestor.mostrarNotificacionDePrueba()
                            mensaje = "Notificación de prueba solicitada. Revise la bandeja."
                        }
                        EstadoPermiso.DenegadoParaSiempre -> gestor.abrirAjustes()
                        else -> explicar = true
                    }
                }) { Text(when (estado) {
                    EstadoPermiso.Concedido -> "Probar aviso"
                    EstadoPermiso.DenegadoParaSiempre -> "Abrir Ajustes"
                    else -> "Permitir avisos"
                }) }
                TextButton(onClick = {
                    telemetria.registrarEvento("prueba_integracion", mapOf("pantalla" to "permisos"))
                    telemetria.registrarError(IllegalStateException("Prueba"), mapOf("tipo_error" to "prueba"))
                    mensaje = "Prueba de telemetría solicitada. La recepción se verifica en Firebase."
                }) { Text("Probar Firebase") }
            }
            mensaje?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        }
    }
    if (explicar) AlertDialog(onDismissRequest = { explicar = false },
        title = { Text("Avisos de sincronización") },
        text = { Text("PharmaMobil usa notificaciones para avisarle del estado de sus cambios. Puede continuar usando la app si las deniega.") },
        confirmButton = { TextButton(onClick = {
            explicar = false
            scope.launch {
                enCurso = true
                try { estado = gestor.solicitar(Permiso.NOTIFICACIONES) }
                finally { enCurso = false }
            }
        }) { Text("Continuar") } },
        dismissButton = { TextButton(onClick = { explicar = false }) { Text("Ahora no") } })
}
