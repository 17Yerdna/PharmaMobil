package pe.edu.upeu.pharmamobil.domain.port

interface Telemetria {
    fun registrarEvento(nombre: String, datos: Map<String, String> = emptyMap())
    fun registrarError(e: Throwable, contexto: Map<String, String> = emptyMap())
}
