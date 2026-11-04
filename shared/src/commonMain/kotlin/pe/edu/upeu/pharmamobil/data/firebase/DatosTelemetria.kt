package pe.edu.upeu.pharmamobil.data.firebase

object DatosTelemetria {
    private val permitidos = mapOf(
        "pantalla" to setOf("productos", "permisos"),
        "operacion" to setOf("sincronizar", "registrar", "prueba"),
        "tipo_error" to setOf("red", "timeout", "servidor", "validacion", "conflicto", "sesion", "prueba")
    )
    fun filtrar(datos: Map<String, String>): Map<String, String> =
        datos.filter { (clave, valor) -> valor in permitidos[clave].orEmpty() }
}
