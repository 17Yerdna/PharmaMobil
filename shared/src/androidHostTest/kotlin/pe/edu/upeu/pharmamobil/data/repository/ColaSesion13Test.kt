package pe.edu.upeu.pharmamobil.data.repository

import app.cash.sqldelight.driver.jdbc.sqlite.JdbcSqliteDriver
import pe.edu.upeu.pharmamobil.data.local.ProductoLocal
import pe.edu.upeu.pharmamobil.db.PharmaDb
import pe.edu.upeu.pharmamobil.domain.model.Producto
import kotlin.test.*

class ColaSesion13Test {
    @Test
    fun otraCuentaNoPuedeAdoptarColaPendiente() {
        JdbcSqliteDriver(JdbcSqliteDriver.IN_MEMORY).use { driver ->
            PharmaDb.Schema.create(driver)
            val local = ProductoLocal(PharmaDb(driver))
            local.vincularUsuario("cuentaA")
            val pendiente = local.guardarLocalPendiente(Producto(0,"Privado",2.0,1,true))
            assertFailsWith<IllegalStateException> { local.vincularUsuario("cuentaB") }
            assertEquals(pendiente, local.pendientes().single())
            local.vincularUsuario("cuentaA")
        }
    }
    @Test
    fun falloPersisteYDescargaNoBorraLaFila() {
        JdbcSqliteDriver(JdbcSqliteDriver.IN_MEMORY).use { driver ->
            PharmaDb.Schema.create(driver)
            val local = ProductoLocal(PharmaDb(driver))
            val p = local.guardarLocalPendiente(Producto(0, "Prueba", 2.0, 1, true))
            local.registrarFallo(p.id, "Validación", true, false, null)
            local.guardarRemotos(emptyList())
            val envio = local.obtenerEnvio(p.id)!!
            assertEquals(1, envio.intentos)
            assertEquals("Validación", envio.ultimoError)
            assertTrue(envio.fallida)
            assertEquals(p, local.pendientes().single())
            local.prepararReintento(p.id)
            assertFalse(local.obtenerEnvio(p.id)!!.fallida)
        }
    }
}
