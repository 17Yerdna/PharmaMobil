package pe.edu.upeu.pharmamobil

import pe.edu.upeu.pharmamobil.domain.model.PoliticaReintento
import kotlin.test.Test
import kotlin.test.assertEquals

class PoliticaReintentoTest {
    @Test
    fun esperaCreceConLimiteSinDesbordar() {
        assertEquals(listOf(1000L, 2000L, 4000L, 8000L, 16000L),
            (0..4).map(PoliticaReintento::esperaMillis))
        assertEquals(16000L, PoliticaReintento.esperaMillis(Int.MAX_VALUE))
        assertEquals(1000L, PoliticaReintento.esperaMillis(-1))
    }
}
