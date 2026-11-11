package pe.edu.upeu.pharmamobil.platform

const val URL_BASE_EMULADOR = "http://10.0.2.2:8080/api/v1/"

/**
 * Normaliza la URL base inyectada por configuración para asegurar barra final
 * y respaldo seguro al host del emulador cuando el valor está vacío o ausente.
 */
fun normalizarUrlBase(urlCruda: String?, defecto: String = URL_BASE_EMULADOR): String {
    val limpia = urlCruda?.trim()?.takeIf { it.isNotEmpty() } ?: return defecto
    return if (limpia.endsWith("/")) limpia else "$limpia/"
}
