package pe.edu.upeu.pharmamobil.data.firebase

import dev.gitlive.firebase.Firebase
import dev.gitlive.firebase.analytics.analytics
import dev.gitlive.firebase.crashlytics.crashlytics
import pe.edu.upeu.pharmamobil.domain.port.Telemetria

/** Solo se transmite contexto técnico enumerado; nunca el mensaje original de una excepción. */
class TelemetriaFirebase : Telemetria {
    override fun registrarEvento(nombre: String, datos: Map<String, String>) {
        if (nombre !in setOf("sincronizacion_completada", "prueba_integracion")) return
        runCatching { Firebase.analytics.logEvent(nombre, DatosTelemetria.filtrar(datos)) }
    }

    override fun registrarError(e: Throwable, contexto: Map<String, String>) {
        runCatching {
            Firebase.crashlytics.recordException(
                IllegalStateException("Error técnico de PharmaMobil"), DatosTelemetria.filtrar(contexto)
            )
        }
    }
}
