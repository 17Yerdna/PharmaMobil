# Matriz de Pruebas y Registro de Defectos — Sesión 14

**Producto:** PharmaMobil (`pe.edu.upeu.pharmamobil`)  
**Versión:** `versionCode = 1` · `versionName = "1.0.0"`  
**Artefactos probados:** `Equipo1_ProyectoFinal_Android.apk` (3,932,613 bytes, R8 activo) y `Equipo1_ProyectoFinal_Android.aab` (7,943,955 bytes)  
**Huella SHA-256 certificado (`equipo1`):** `cd6897ca5e2695b5819e1397807cdf28353d79d298299c2a27f83cd4810d2602`  
**Fecha:** 11 de noviembre de 2026

---

## 1. Matriz de Dispositivos (Estado Real Verificado)

| N.º | Dispositivo / Plataforma | Sistema Operativo | Fuente / Build | Resultado | Evidencia |
| --- | --- | --- | --- | --- | --- |
| 1 | Emulador `Medium_Phone` (AVD exclusivo, verificación R8 release) | Android 14 (API 34) | `Equipo1_ProyectoFinal_Android.apk` (`release`, sin `DEBUGGABLE`, R8 activo) | **Aprobado (8/8 pasos)** | `docs/sesion14/capturas/s14_01..08_*.png`, `logcat` sin errores fatales |
| 2 | Teléfono físico Android 1 (equipo propio) | Por completar presencialmente | `Equipo1_ProyectoFinal_Android.apk` recompilado con `-PapiBaseUrl=http://<IP_LAN>:8080/api/v1/` | **Pendiente presencial** (sin USB físico conectado en estación) | Casilla abierta para pruebas LAN antes del 16/11/2026 |
| 3 | Teléfono físico Android 2 (compañero, marca/SO distinto) | Por completar presencialmente | `Equipo1_ProyectoFinal_Android.apk` recompilado con IP LAN | **Pendiente presencial** (sin segundo USB físico conectado) | Casilla abierta para matriz de 2 dispositivos Android + 3ro autónoma |
| 4 | Dispositivo / Simulador iOS (Xcode Archive / `.ipa`) | iOS / macOS Xcode | `iosApp/Configuration/Config.xcconfig` (`MARKETING_VERSION=1.0.0`, `TEAM_ID=` vacío) | **Limitación declarada** (estación Windows sin macOS/Xcode) | Auditoría estática de `iosApp/` y `shared/iosMain` |

---

## 2. Recorrido Completo de 8 Pasos en Build `release` Minificado (`Medium_Phone`, API 34)

| Paso | Escenario comprobado | Resultado observado en `release` | Captura |
| --- | --- | --- | --- |
| 1 | Instalación limpia desde `.apk` firmado sin debug conectado | Instalado tras retirar versión debug; ícono y nombre `PharmaMobil` definitivos, `flags` sin `DEBUGGABLE` | `s14_01_release_instalacion.png` |
| 2 | Login incorrecto vs correcto | Con red caída muestra *"Sin conexión al servidor"*; con servidor activo diferencia *"Usuario o contraseña incorrectos."* (`401`) y permite ingresar con `admin` | `s14_02_login_release.png` |
| 3 | CRUD completo y validación | Deserialización Ktor (`PaginaResponseDto<ProductoResponseDto>`) y alta `POST` exitosas bajo R8 (`Vitamina C 1g Release`); mensajes de validación visibles en campos | `s14_03_crud_validacion_release.png` |
| 4 | Operación sin privilegio / RBAC | Ingreso con `@vendedor` (`Lucia Fernandez Quispe · JWT`): controles de escritura ocultos y botón `Test 403` oculto por `esDepuracion == false` | `s14_04_rol_403_release.png` |
| 5 | Sin red (Wi-Fi/datos desactivados): lectura y alta local | Lee catálogo SQLite y guarda `"Enalapril 10mg Offline"` marcado como `"1 por enviar · 0 fallidas"` | `s14_05_offline_release.png` |
| 6 | Recuperación de conexión y sincronización | Tras confirmar revisión manual, sube registro al backend (`#009`), limpia cola a `"0 por enviar · 0 fallidas"` y actualiza la UI sin duplicados | `s14_06_sync_release.png` |
| 7 | Permiso `POST_NOTIFICATIONS` (3 estados) + Firebase | Denegado recuperable -> denegado definitivo (2da negativa) mostrando `Abrir Ajustes` -> regreso tras habilitar (`concedido`) y prueba Firebase solicitada | `s14_07_permisos_release.png`, `s14_07b_firebase_y_aviso.png` |
| 8 | Cierre de sesión y reapertura en frío | Logout + `am force-stop` + relanzamiento vuelve directamente a `LoginScreen`, confirmando borrado de token en `EncryptedSharedPreferences` | `s14_08_logout_release.png` |

---

## 3. Registro de Defectos y Resoluciones

| ID | Dispositivo / SO | Pasos para reproducir | Resultado esperado | Resultado obtenido | Severidad | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| **D-01** | Android físico LAN (auditoría Paso 1 / S14) | Instalar APK compilado con `10.0.2.2` en teléfono físico conectado al Wi-Fi LAN donde corre PharmaSoft | La app conecta al backend en la IP de red local | `10.0.2.2` solo resuelve dentro del emulador; fallaría en hardware real | **Alta** | **Corregido** (meta-data `pharmamobil.api_url` configurable vía `local.properties` / `-PapiBaseUrl`, commit `b259445`) |
| **D-02** | Android `release` (auditoría Paso 3–5) | Compilar `:androidApp:bundleRelease` con configuración previa (`isMinifyEnabled = false`, `versionName = "1.0"`) | Compilación minificada R8 sin rotura de DTOs ni `ViewModel`, versión `1.0.0` | R8 estaba desactivado y faltaban reglas ProGuard para DTOs Ktor/`ViewModel` | **Alta** | **Corregido** (`isMinifyEnabled = true`, reglas en `androidApp/proguard-rules.pro` y `versionName = "1.0.0"`, commits `71d9ce5`, `b287e67`) |
| **D-03** | Android `Medium_Phone` API 34 | Ejecutar `adb install Equipo1_ProyectoFinal_Android.apk` sobre una instalación previa `debug` | Instalación limpia del APK firmado con certificado propio | Android rechaza con `INSTALL_FAILED_UPDATE_INCOMPATIBLE` por distinta firma entre `debug.keystore` y `equipo1.jks` | **Media** | **Corregido / Documentado** (requiere desinstalar versión `debug` previa; documentado en Guía de Instalación) |
| **D-04** | Backend + SQLite (heredado S13) | Editar el mismo producto remotamente y localmente antes de sincronizar | Resolución automática por fecha o versión remota | El DTO de PharmaSoft no expone `updatedAt` ni número de versión | **Media** | **Limitación declarada** (alcance congelado S14; se conserva local con revisión manual) |
| **D-05** | iOS / Xcode | Compilar tarea `:shared:iosSimulatorArm64Test` o `Product · Archive` desde estación Windows | Generar archivo Xcode / `.ipa` firmado | Gradle desactiva targets iOS en Windows por ausencia de macOS y Xcode (`TEAM_ID` sin equipo Apple activo) | **Media** | **Limitación declarada** (pendiente ejecución en equipo macOS antes de entrega iOS si aplica) |

---

## 4. Auditoría Estática de iOS (`iosApp/`)

- Archivo `iosApp/Configuration/Config.xcconfig`: `PRODUCT_NAME=PharmaMobil`, `PRODUCT_BUNDLE_IDENTIFIER=pe.edu.upeu.pharmamobil.PharmaMobil$(TEAM_ID)`, `CURRENT_PROJECT_VERSION=1`, `MARKETING_VERSION=1.0.0` (alineado con Android `versionName`). `TEAM_ID` vacío a la espera de cuenta Apple en macOS.
- Proyecto Xcode (`iosApp/iosApp.xcodeproj/project.pbxproj`): `DEVELOPMENT_TEAM = "${TEAM_ID}"`, generación automática de `Info.plist` configurada.
- Código compartido iOS (`shared/src/iosMain/`): driver SQLDelight nativo (`CreadorDeDriverIos`), HTTP Darwin (`PlatformModuleIos`), `GestorPermisosIos` (`UNUserNotificationCenter`). No compilado ni ejecutado en esta máquina Windows.
