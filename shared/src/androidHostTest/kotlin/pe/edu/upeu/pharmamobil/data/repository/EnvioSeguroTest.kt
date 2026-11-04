package pe.edu.upeu.pharmamobil.data.repository

import app.cash.sqldelight.driver.jdbc.sqlite.JdbcSqliteDriver
import io.ktor.client.engine.mock.*
import io.ktor.http.*
import io.ktor.client.plugins.HttpRequestTimeoutException
import kotlinx.coroutines.test.runTest
import pe.edu.upeu.pharmamobil.data.local.*
import pe.edu.upeu.pharmamobil.data.remote.*
import pe.edu.upeu.pharmamobil.db.PharmaDb
import pe.edu.upeu.pharmamobil.domain.model.Producto
import pe.edu.upeu.pharmamobil.domain.session.SessionCoordinator
import pe.edu.upeu.pharmamobil.platform.*
import kotlin.test.*

class EnvioSeguroTest {
    private var ahora = 10000L
    @Test fun validacionConservaFilaFallidaYMensaje() = runTest {
        JdbcSqliteDriver(JdbcSqliteDriver.IN_MEMORY).use { driver ->
            PharmaDb.Schema.create(driver)
            val local = ProductoLocal(PharmaDb(driver))
            val motor = MockEngine { respond("""{"validationErrors":{"nombre":"Revisar nombre"}}""",
                HttpStatusCode.BadRequest, headersOf(HttpHeaders.ContentType, "application/json")) }
            val cliente = crearHttpClient(motor, almacen, SessionCoordinator(), PlatformConfig("http://localhost/", true))
            val repo = ProductoRepositorioOffline(local, ProductoApi(cliente), reloj)
            assertFails { repo.registrar(Producto(0,"Prueba",2.0,1,true)) }
            val p = local.pendientes().single()
            assertTrue(local.obtenerEnvio(p.id)!!.fallida)
            assertEquals(1, local.obtenerEnvio(p.id)!!.intentos)
            cliente.close()
        }
    }
    private val reloj = object : ProveedorHora {
        override fun ahoraMillis() = ahora
        override fun obtenerHoraActualFormateada() = "10:00"
    }
    private val almacen = object : AlmacenSeguro {
        override fun guardarToken(token: String) {}
        override fun leerToken() = "prueba"
        override fun borrarToken() {}
        override fun guardarIdentidad(usuario: String, nombreCompleto: String, permisos: Set<String>) {}
        override fun leerIdentidad() = Triple("admin", "Prueba", emptySet<String>())
        override fun borrarIdentidad() {}
    }

    @Test fun cincoFallosAgotanLaColaYRespetanEsperaCreciente() = runTest {
        JdbcSqliteDriver(JdbcSqliteDriver.IN_MEMORY).use { driver ->
            PharmaDb.Schema.create(driver)
            val local = ProductoLocal(PharmaDb(driver))
            var posts = 0
            val motor = MockEngine { request ->
                if (request.method == HttpMethod.Post) posts++
                respond("{}", HttpStatusCode.ServiceUnavailable,
                    headersOf(HttpHeaders.ContentType, "application/json"))
            }
            val cliente = crearHttpClient(motor, almacen, SessionCoordinator(), PlatformConfig("http://localhost/", true))
            val repo = ProductoRepositorioOffline(local, ProductoApi(cliente), reloj)
            val p = repo.registrar(Producto(0,"Prueba",2.0,1,true))
            for (espera in listOf(1000L,2000L,4000L,8000L)) {
                assertEquals(ahora + espera, local.obtenerEnvio(p.id)!!.proximoIntentoMillis)
                assertTrue(repo.reintentarEnvio(p.id, true).isFailure)
                val antes = posts
                ahora += espera
                assertTrue(repo.reintentarEnvio(p.id, true).isFailure)
                assertEquals(antes + 1, posts)
            }
            assertEquals(5, posts)
            assertEquals(5, local.obtenerEnvio(p.id)!!.intentos)
            assertTrue(local.obtenerEnvio(p.id)!!.fallida)
            repo.sincronizar()
            assertEquals(5, posts)
            assertEquals(p, local.pendientes().single())
            cliente.close()
        }
    }

    @Test fun timeoutNoReenviaPostSinConfirmacion() = runTest {
        JdbcSqliteDriver(JdbcSqliteDriver.IN_MEMORY).use { driver ->
            PharmaDb.Schema.create(driver)
            val local = ProductoLocal(PharmaDb(driver))
            var posts = 0
            val motor = MockEngine { request ->
                if (request.method == HttpMethod.Post) {
                    posts++
                    throw HttpRequestTimeoutException(request)
                }
                respond("""{"contenido":[],"pagina":0,"totalPaginas":0,"totalElementos":0}""",
                    HttpStatusCode.OK, headersOf(HttpHeaders.ContentType, "application/json"))
            }
            val cliente = crearHttpClient(motor, almacen, SessionCoordinator(), PlatformConfig("http://localhost/", true))
            val repo = ProductoRepositorioOffline(local, ProductoApi(cliente), reloj)
            val p = repo.registrar(Producto(0,"Prueba",2.0,1,true))
            assertTrue(local.obtenerEnvio(p.id)!!.requiereConfirmacion)
            repo.sincronizar()
            assertEquals(1, posts)
            assertTrue(repo.reintentarEnvio(p.id, false).isFailure)
            assertEquals(1, posts)
            cliente.close()
        }
    }
}
