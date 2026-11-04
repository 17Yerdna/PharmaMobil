package pe.edu.upeu.pharmamobil

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview
import androidx.activity.result.contract.ActivityResultContracts
import kotlinx.coroutines.CompletableDeferred
import org.koin.android.ext.android.inject
import pe.edu.upeu.pharmamobil.data.permiso.GestorPermisosAndroid
import java.lang.ref.WeakReference

class MainActivity : ComponentActivity() {
    private val permisos: GestorPermisosAndroid by inject()
    private var respuestaPermiso: CompletableDeferred<Boolean>? = null
    private val lanzador = registerForActivityResult(ActivityResultContracts.RequestPermission()) {
        respuestaPermiso?.complete(it)
        respuestaPermiso = null
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        enableEdgeToEdge()
        super.onCreate(savedInstanceState)
        permisos.actividad = WeakReference(this)
        permisos.pedir = { nombre ->
            check(respuestaPermiso == null) { "Hay una solicitud de permiso en curso" }
            val respuesta = CompletableDeferred<Boolean>()
            respuestaPermiso = respuesta
            lanzador.launch(nombre)
            respuesta.await()
        }

        setContent {
            App()
        }
    }

    override fun onDestroy() {
        if (permisos.actividad?.get() === this) {
            permisos.actividad = null
            permisos.pedir = null
        }
        respuestaPermiso?.cancel()
        super.onDestroy()
    }
}

@Preview
@Composable
fun AppAndroidPreview() {
    App()
}
