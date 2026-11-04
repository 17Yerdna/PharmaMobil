package pe.edu.upeu.pharmamobil.di

import android.content.pm.ApplicationInfo
import org.koin.android.ext.koin.androidContext
import io.ktor.client.engine.HttpClientEngine
import io.ktor.client.engine.okhttp.OkHttp
import pe.edu.upeu.pharmamobil.data.local.AlmacenSeguro
import pe.edu.upeu.pharmamobil.data.local.AlmacenSeguroAndroid
import pe.edu.upeu.pharmamobil.data.local.CreadorDeDriver
import pe.edu.upeu.pharmamobil.data.local.CreadorDeDriverAndroid
import pe.edu.upeu.pharmamobil.domain.platform.Compartidor
import pe.edu.upeu.pharmamobil.platform.CompartidorAndroid
import pe.edu.upeu.pharmamobil.platform.PlatformConfig
import pe.edu.upeu.pharmamobil.platform.ProveedorHora
import pe.edu.upeu.pharmamobil.platform.ProveedorHoraAndroid
import org.koin.core.module.Module
import org.koin.dsl.module

/**
 * Implementación del módulo de dependencias nativas para Android.
 */
actual val platformModule: Module = module {
    single { pe.edu.upeu.pharmamobil.data.permiso.GestorPermisosAndroid(androidContext()) }
    single<pe.edu.upeu.pharmamobil.domain.permiso.GestorPermisos> {
        get<pe.edu.upeu.pharmamobil.data.permiso.GestorPermisosAndroid>()
    }
    single<HttpClientEngine> { OkHttp.create() }
    single<Compartidor> { CompartidorAndroid(androidContext()) }
    single<AlmacenSeguro> { AlmacenSeguroAndroid(androidContext()) }
    single<CreadorDeDriver> { CreadorDeDriverAndroid(androidContext()) }
    single<ProveedorHora> { ProveedorHoraAndroid() }
    single<PlatformConfig> {
        val contexto = androidContext()
        val esDebug = (contexto.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE) != 0
        PlatformConfig(
            urlBase = "http://10.0.2.2:8080/api/v1/",
            esDepuracion = esDebug
        )
    }
}
