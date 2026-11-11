package pe.edu.upeu.pharmamobil.platform

import kotlin.test.Test
import kotlin.test.assertEquals

class UrlBaseHelperTest {
    @Test
    fun nuloOBlancoUsaValorPorDefectoConBarraFinal() {
        assertEquals("http://10.0.2.2:8080/api/v1/", normalizarUrlBase(null))
        assertEquals("http://10.0.2.2:8080/api/v1/", normalizarUrlBase("   "))
    }

    @Test
    fun agregaBarraFinalCuandoFaltaEnUrlLan() {
        assertEquals(
            "http://192.168.1.40:8080/api/v1/",
            normalizarUrlBase("  http://192.168.1.40:8080/api/v1 ")
        )
    }

    @Test
    fun conservaUrlValidaConBarraFinal() {
        assertEquals(
            "http://172.17.25.39:8080/api/v1/",
            normalizarUrlBase("http://172.17.25.39:8080/api/v1/")
        )
    }
}
