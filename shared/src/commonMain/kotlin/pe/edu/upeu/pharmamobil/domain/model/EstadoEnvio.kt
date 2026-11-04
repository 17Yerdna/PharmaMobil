package pe.edu.upeu.pharmamobil.domain.model

data class EstadoEnvio(
    val id: Long,
    val intentos: Int,
    val ultimoError: String?,
    val fallida: Boolean,
    val requiereConfirmacion: Boolean,
    val proximoIntentoMillis: Long?
)
