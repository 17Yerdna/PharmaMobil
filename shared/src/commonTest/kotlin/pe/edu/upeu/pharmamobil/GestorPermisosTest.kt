package pe.edu.upeu.pharmamobil

import pe.edu.upeu.pharmamobil.domain.permiso.EstadoPermiso
import pe.edu.upeu.pharmamobil.domain.permiso.clasificarPermiso
import kotlin.test.*

class GestorPermisosTest {
    @Test fun primeraSolicitudSePuedePedir() {
        assertEquals(EstadoPermiso.Denegado, clasificarPermiso(false, false, false))
    }
    @Test fun negativaRecuperableExplicaYDefinitivaVaAAjustes() {
        assertEquals(EstadoPermiso.Denegado, clasificarPermiso(false, true, true))
        assertEquals(EstadoPermiso.DenegadoParaSiempre, clasificarPermiso(false, true, false))
        assertEquals(EstadoPermiso.Concedido, clasificarPermiso(true, true, false))
    }
}
