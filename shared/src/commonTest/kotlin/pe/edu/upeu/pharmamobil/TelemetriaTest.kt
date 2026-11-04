package pe.edu.upeu.pharmamobil

import pe.edu.upeu.pharmamobil.data.firebase.DatosTelemetria
import kotlin.test.*

class TelemetriaTest {
    @Test
    fun soloAceptaContextoTecnicoEnumerado() {
        assertEquals(mapOf("pantalla" to "productos", "operacion" to "sincronizar"),
            DatosTelemetria.filtrar(mapOf("pantalla" to "productos", "operacion" to "sincronizar",
                "token" to "secreto", "nombre" to "Persona", "tipo_error" to "Bearer secreto")))
    }
}
