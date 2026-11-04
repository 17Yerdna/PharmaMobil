package pe.edu.upeu.pharmamobil.presentation.producto

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import pe.edu.upeu.pharmamobil.domain.model.EstadoEnvio

@Composable
fun EstadoSincronizacionCard(estado: ProductoUiState, reintentar: (Long, Boolean) -> Unit) {
    var revisar by remember { mutableStateOf(false) }
    var confirmar by remember { mutableStateOf<EstadoEnvio?>(null) }
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Text("${estado.totalPendientes} por enviar · ${estado.totalFallidas} fallidas",
            style = MaterialTheme.typography.bodySmall, modifier = Modifier.weight(1f))
        if (estado.envios.isNotEmpty()) TextButton(onClick = { revisar = true }) { Text("Revisar cambios") }
    }
    if (revisar) AlertDialog(onDismissRequest = { revisar = false }, title = { Text("Cambios locales") },
        text = {
            LazyColumn(Modifier.heightIn(max = 360.dp)) {
                items(estado.envios, key = { it.id }) { envio ->
                    Column(Modifier.padding(vertical = 8.dp)) {
                        Text("Registro local ${envio.id} · ${envio.intentos}/5 intentos")
                        Text(envio.ultimoError ?: "Pendiente de envío", style = MaterialTheme.typography.bodySmall)
                        TextButton(enabled = !estado.estaSincronizando, onClick = { confirmar = envio }) {
                            Text(if (envio.fallida) "Revisar y reintentar" else "Reintentar envío")
                        }
                    }
                }
            }
        }, confirmButton = { TextButton(onClick = { revisar = false }) { Text("Cerrar") } })
    confirmar?.let { envio ->
        AlertDialog(onDismissRequest = { confirmar = null }, title = { Text("Confirmar reenvío") },
            text = { Text(if (envio.requiereConfirmacion)
                "El servidor pudo haber guardado este registro aunque su respuesta no llegara. Revise el catálogo remoto antes de reenviar: podría duplicarse."
                else "Revise el motivo del fallo. Si el servidor rechazó los datos, repetirlos sin corregirlos volverá a fallar.") },
            confirmButton = { TextButton(onClick = {
                confirmar = null
                reintentar(envio.id, true)
            }) { Text("He revisado; reenviar") } },
            dismissButton = { TextButton(onClick = { confirmar = null }) { Text("Cancelar") } })
    }
}
