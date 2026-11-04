package pe.edu.upeu.pharmamobil.domain.model

object PoliticaReintento {
    const val MAX_INTENTOS = 5
    fun esperaMillis(intentos: Int): Long = 1000L shl intentos.coerceIn(0, 4)
}
