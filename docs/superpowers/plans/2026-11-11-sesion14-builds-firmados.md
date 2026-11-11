# Sesión 14 (Builds Firmados, R8 y Validación) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Cerrar la ficha de integración de Sesión 13, congelar el alcance, configurar firma Android sin secretos en Git, activar y validar minificación R8 en builds `.aab` y `.apk`, habilitar URL LAN configurable para dispositivos físicos y generar los dos informes académicos PDF de Sesión 14 con el formato formal UPeU (Times New Roman).

**Architecture:** Se mantiene intacta la arquitectura KMP + Clean Architecture + Offline-First congelada al cierre de la Sesión 13. Los únicos ajustes de código permitidos son la configuración de firma y versionado en Gradle (`androidApp`), reglas mínimas R8/ProGuard y la lectura de `pharmamobil.api_url` desde `AndroidManifest.xml` (meta-data alimentada por `local.properties` o `-PapiBaseUrl`) para probar dispositivos reales en red LAN sin alterar el módulo común ni romper pruebas host. La generación de PDFs reutiliza exactamente la estética tipográfica y paleta institucional de `docs/sesion11/generar_informe.py`.

**Tech Stack:** Kotlin Multiplatform (Kotlin 2.4.10), Android Gradle Plugin 9.3.3, Ktor 3.1.3, `kotlinx.serialization`, Koin 4.0.2, SQLDelight 2.1.0, `androidx.security:security-crypto`, Firebase Analytics/Crashlytics (GitLive 2.7.0), Android `keytool` / `apksigner` (SDK Build-Tools 36.0.0), Python ReportLab + `pypdf`.

**Spec:** `docs/superpowers/specs/2026-11-11-sesion14-builds-firmados-design.md`

---

## Global Constraints

- Alcance congelado: prohibido añadir features nuevas, rediseños de pantalla o migraciones SQLite.
- Prohibido versionar `.jks`, `.keystore`, `keystore.properties`, `.apk`, `.aab` o escribir contraseñas en `README.md`, código, commits o PDFs.
- Mantener `applicationId = "pe.edu.upeu.pharmamobil"` para conservar compatibilidad con `androidApp/google-services.json`.
- Usar exclusivamente el emulador AVD `Medium_Phone` (API 34); no modificar otros AVDs.
- Entregables PDF con formato formal UPeU de `docs/sesion11/generar_informe.py` (Times New Roman 12/16/15.5/11 pt, logo `docs/sesion11/logo_upeu.png`, paleta `#17365A` / `#31577B` / `#C39635`, tamaño Carta, `< 20 MB`).
- Honestidad técnica: no fabricar resultados de hardware físico o compilaciones Xcode iOS no ejecutadas; documentar limitaciones de entorno con fecha y evidencia.
- En PowerShell usar `$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"` y `py` para Python.

---

## Review Focus

1. **Clon sin `keystore.properties` falla al abrir o compilar debug:** si `signingConfigs.create("release")` evalúa `file(null)`, Gradle falla antes de compilar. Cubierto en Tarea 3 probando `:androidApp:assembleDebug` sin `keystore.properties`.
2. **URL LAN mal formada o vacía en `-PapiBaseUrl` / `local.properties`:** una URL sin barra final `/` o en blanco rompe rutas relativas de Ktor en dispositivos reales. Cubierto en Tarea 2 con test unitario sobre `resolverUrlBase()`.
3. **R8 (`isMinifyEnabled = true`) rompe serialización, Koin o `EncryptedSharedPreferences` en runtime:** compila bien pero falla o muestra lista vacía al abrir la app release. Cubierto en Tareas 4 y 5 recorriendo los 8 pasos en `androidApp-release.apk` con logcat vigilado.
4. **Conflicto de firmas al instalar `release` o entrega no verificada:** `adb install` falla sobre `debug` previo (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`) si no se desinstala primero, o se entrega build sin verificar firma. Cubierto en Tareas 4 y 5 (`apksigner verify --print-certs --verbose` + instalación limpia).
5. **Fuga accidental de secretos o archivos scratch al repositorio:** contraseñas, `.jks`, `keystore.properties` o capturas temporales en `git status`. Cubierto en Tareas 1, 3 y 6 mediante `.gitignore` previo y `git grep` final.

---

### Task 1: Cierre de Ficha S13, Congelación del Alcance, `.gitignore` y Rama `feature/builds-14`

**Files:**
- Modify: `docs/sesion13/INTEGRACION.md`
- Modify: `.gitignore`
- Remove (scratch/duplicate): `docs/sesion13/capturas/current.png`, `docs/sesion13/capturas/current_test.png`, `docs/sesion14/sesion14_guia_practica_builds_firmados_ljrojsptgf (1).pdf`

**Interfaces:**
- Consumes: estado real de commits `df6577a..2a6f880` en `codex/feature/integrador-13`.
- Produces: ficha cerrada en `docs/sesion13/INTEGRACION.md`, `.gitignore` blindado contra secretos y binarios de firma/build, rama limpia `feature/builds-14`.

- [ ] **Step 1: Limpiar archivos temporales y duplicados sin perder evidencias reales**

Eliminar únicamente los screenshots temporales `docs/sesion13/capturas/current.png`, `docs/sesion13/capturas/current_test.png` y la copia idéntica `docs/sesion14/sesion14_guia_practica_builds_firmados_ljrojsptgf (1).pdf`. Normalizar carpeta `docs/Sesion14` a minúscula `docs/sesion14` en el índice si Windows la creó en mayúscula.

- [ ] **Step 2: Blindar `.gitignore` ANTES de crear cualquier keystore o build binario**

Añadir al final de `.gitignore`:
```gitignore
keystore.properties
*.jks
*.keystore
*.apk
*.aab
*.apks
entregas_s14/
```
Verificar que `docs/sesion13/respaldo/` sigue ignorado.

- [ ] **Step 3: Cerrar `docs/sesion13/INTEGRACION.md` clasificando cada hueco y congelando el alcance**

Actualizar la tabla de `docs/sesion13/INTEGRACION.md` agregando columna `Estado de cierre (S14)`:
- Hueco 1 (POST incierto / duplicación): `Cerrado` (commit `0421f45` y `2a6f880`, confirmado en suite host y UI).
- Hueco 2 (Rechazos con intentos/error por fila): `Cerrado` (commit `57b813d`, `93f64d9`).
- Hueco 3 (Permiso notificaciones + Ajustes): `Cerrado` (commit `93f64d9`, verificado en Android API 34).
- Hueco 4 (Cambio de usuario con caché/cola): `Cerrado` (commit `57b813d`, bloqueo verificado por tests).
- Hueco 5 (Conflictos remotos: DTO sin `updatedAt`/versión): `Limitación declarada` (alcance congelado; backend PharmaSoft sin control de versión en DTO, se preserva registro local con revisión explícita).
- Hueco 6 (Sustentación iOS sin macOS/Xcode): `Limitación declarada` (estación Windows sin Xcode; código común y `iosApp` revisados sin compilar binario Apple aquí).
Añadir sección `## Alcance congelado (Sesión 14)` declarando expresamente la fecha (`11/11/2026`) y prohibición de nuevas funcionalidades, migraciones o cambios arquitectónicos.

- [ ] **Step 4: Verificar `git status` limpio de secretos y crear rama `feature/builds-14`**

Committear en `codex/feature/integrador-13` el cierre de S13 (`INTEGRACION.md`, `PROGRESO.md`, scripts y capturas válidas S13, `.gitignore`, docs S14 PDF) y luego crear la rama `feature/builds-14` partiendo de `codex/feature/integrador-13` (registrando que `develop` no existe en el repositorio):
```powershell
git add .gitignore docs/sesion13/INTEGRACION.md docs/sesion13/PROGRESO.md docs/sesion13/android_qa.ps1 docs/sesion13/capturar.ps1 docs/sesion13/generar_entregables.py docs/sesion13/capturas/ docs/superpowers/ docs/sesion14/
git status
git commit -m "docs(s14): cerrar ficha integracion S13, blindar gitignore y congelar alcance"
git checkout -b feature/builds-14
```
Expected: árbol limpio sin `respaldo/` ni temporales; rama actual `feature/builds-14`.

---

### Task 2: URL de Backend Configurable para Dispositivos Reales (TDD + Manifest Meta-Data)

**Files:**
- Create: `shared/src/commonTest/kotlin/pe/edu/upeu/pharmamobil/platform/UrlBaseHelperTest.kt`
- Create: `shared/src/commonMain/kotlin/pe/edu/upeu/pharmamobil/platform/UrlBaseResolver.kt`
- Modify: `shared/src/androidMain/kotlin/pe/edu/upeu/pharmamobil/di/PlatformModule.android.kt`
- Modify: `androidApp/src/main/AndroidManifest.xml`
- Modify: `androidApp/build.gradle.kts`

**Interfaces:**
- Produces: `fun normalizarUrlBase(urlCruda: String?, defecto: String = URL_BASE_POR_DEFECTO): String` en `pe.edu.upeu.pharmamobil.platform`.
- Consumes: `manifestPlaceholders["apiBaseUrl"]` inyectado en `androidApp/build.gradle.kts` desde `-PapiBaseUrl`, propiedad `api.baseUrl` en `local.properties` o default `"http://10.0.2.2:8080/api/v1/"`.

- [ ] **Step 1: Escribir prueba RED para `normalizarUrlBase`**

Crear `shared/src/commonTest/kotlin/pe/edu/upeu/pharmamobil/platform/UrlBaseHelperTest.kt`:
```kotlin
package pe.edu.upeu.pharmamobil.platform

import kotlin.test.Test
import kotlin.test.assertEquals

class UrlBaseHelperTest {
    @Test
    fun nuloOBlancoUsaValorPorDefectoConBarraFinal() {
        assertEquals("http://10.0.2.2:8080/api/v1/", normalizarUrlBase(null))
        assertEquals("http://10.0.2.2:8080/api/v1/", normalizarUrlBase("   "))
    }

    @Test
    fun agregaBarraFinalCuandoFaltaEnUrlLan() {
        assertEquals(
            "http://192.168.1.40:8080/api/v1/",
            normalizarUrlBase("  http://192.168.1.40:8080/api/v1 ")
        )
    }

    @Test
    fun conservaUrlValidaConBarraFinal() {
        assertEquals(
            "http://172.17.25.39:8080/api/v1/",
            normalizarUrlBase("http://172.17.25.39:8080/api/v1/")
        )
    }
}
```

- [ ] **Step 2: Ejecutar suite host y confirmar fallo RED**

Run:
```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
./gradlew.bat --no-daemon --console=plain :shared:testAndroidHostTest
```
Expected: FAIL de compilación por referencia sin resolver `normalizarUrlBase`.

- [ ] **Step 3: Implementar `normalizarUrlBase`, `<meta-data>` en Manifest y lectura en Gradle + Koin**

1. Crear `shared/src/commonMain/kotlin/pe/edu/upeu/pharmamobil/platform/UrlBaseResolver.kt`:
```kotlin
package pe.edu.upeu.pharmamobil.platform

const val URL_BASE_EMULADOR = "http://10.0.2.2:8080/api/v1/"

fun normalizarUrlBase(urlCruda: String?, defecto: String = URL_BASE_EMULADOR): String {
    val limpia = urlCruda?.trim()?.takeIf { it.isNotEmpty() } ?: return defecto
    return if (limpia.endsWith("/")) limpia else "$limpia/"
}
```
2. En `androidApp/build.gradle.kts`, cargar `local.properties` opcional y definir en `defaultConfig`:
```kotlin
val propsLocales = Properties().apply {
    val archivo = rootProject.file("local.properties")
    if (archivo.exists()) archivo.inputStream().use(::load)
}
val apiBaseUrl = providers.gradleProperty("apiBaseUrl").orNull
    ?: propsLocales.getProperty("api.baseUrl")
    ?: "http://10.0.2.2:8080/api/v1/"
manifestPlaceholders["apiBaseUrl"] = apiBaseUrl
```
3. En `androidApp/src/main/AndroidManifest.xml` dentro de `<application>`:
```xml
        <meta-data
            android:name="pharmamobil.api_url"
            android:value="${apiBaseUrl}" />
```
4. En `shared/src/androidMain/kotlin/pe/edu/upeu/pharmamobil/di/PlatformModule.android.kt`, leer el metadato `pharmamobil.api_url` con `PackageManager.GET_META_DATA` (usando `ApplicationInfoFlags` en API >= 33) y pasarlo a `normalizarUrlBase(...)`.

- [ ] **Step 4: Ejecutar pruebas host y confirmar GREEN**

Run:
```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
./gradlew.bat --no-daemon --console=plain :shared:testAndroidHostTest
```
Expected: BUILD SUCCESSFUL, incluyendo los 3 tests de `UrlBaseHelperTest`.

- [ ] **Step 5: Commit**

```powershell
git add shared/src/commonMain/kotlin/pe/edu/upeu/pharmamobil/platform/UrlBaseResolver.kt shared/src/commonTest/kotlin/pe/edu/upeu/pharmamobil/platform/UrlBaseHelperTest.kt shared/src/androidMain/kotlin/pe/edu/upeu/pharmamobil/di/PlatformModule.android.kt androidApp/src/main/AndroidManifest.xml androidApp/build.gradle.kts
git commit -m "feat(s14): hacer configurable urlBase para dispositivos reales"
```

---

### Task 3: Keystore Fuera del Repo, `keystore.properties`, Versionado `1.0.0` y Firma Segura

**Files:**
- Modify: `androidApp/build.gradle.kts`
- Modify (alineación de versión): `iosApp/Configuration/Config.xcconfig` (`MARKETING_VERSION=1.0.0`)
- External (fuera de Git): `C:\Users\andre\claves\pharmamobil_equipo1.jks`, `C:\Users\andre\claves\respaldo\pharmamobil_equipo1.jks`, `keystore.properties` (en raíz del repo, ignorado por Git)

**Interfaces:**
- Consumes: `keystore.properties` opcional en raíz del repo.
- Produces: `signingConfigs` condicional `"release"` en `androidApp/build.gradle.kts`, `versionCode = 1`, `versionName = "1.0.0"`.

- [ ] **Step 1: Generar keystore RSA-2048 fuera del repositorio y copia de respaldo**

Ejecutar en PowerShell sin imprimir las contraseñas en salida ni guardarlas dentro del repositorio:
- Directorios `C:\Users\andre\claves` y `C:\Users\andre\claves\respaldo`.
- Generar contraseña aleatoria segura en memoria (o leer desde archivo local protegido fuera de Git) y ejecutar:
  `"C:\Program Files\Android\Android Studio\jbr\bin\keytool.exe" -genkeypair -v -keystore C:\Users\andre\claves\pharmamobil_equipo1.jks -storetype JKS -keyalg RSA -keysize 2048 -validity 10000 -alias equipo1 -dname "CN=Andrey Fidel Mestanza Bazan, OU=Grupo 1, O=UPeU EP Ingenieria de Sistemas, L=Lima, S=Lima, C=PE" ...`
- Copiar `.jks` a `C:\Users\andre\claves\respaldo\pharmamobil_equipo1.jks`.
- Extraer únicamente la huella pública del certificado con `keytool -list -v` (titular, SHA-1, SHA-256, fecha de validez) para los informes.

- [ ] **Step 2: Crear `keystore.properties` en raíz y verificar exclusión en Git**

Escribir `keystore.properties` con `storeFile`, `storePassword`, `keyAlias=equipo1`, `keyPassword`.
Run: `git check-ignore -v keystore.properties`
Expected: `.gitignore:...:keystore.properties  keystore.properties` (ignorado activamente).

- [ ] **Step 3: Configurar `signingConfigs` tolerante a clonado limpio y versión `1.0.0` en Gradle**

En `androidApp/build.gradle.kts`:
- Actualizar `versionCode = 1` y `versionName = "1.0.0"` (mantener `applicationId = "pe.edu.upeu.pharmamobil"`).
- Leer `rootProject.file("keystore.properties")` solo si existe; verificar que las cuatro claves (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`) existen antes de llamar `signingConfigs.create("release")` y asignar `signingConfig = signingConfigs.findByName("release")` en `buildTypes.release`.
- Activar `isMinifyEnabled = true` en `buildTypes.release`.
- Alinear `MARKETING_VERSION=1.0.0` en `iosApp/Configuration/Config.xcconfig`.

- [ ] **Step 4: Verificar Review Focus #1 — Compilación `assembleDebug` CON y SIN `keystore.properties`**

Run:
1. Con `keystore.properties` presente: `./gradlew.bat --no-daemon --console=plain :androidApp:assembleDebug` -> Expected: BUILD SUCCESSFUL.
2. Mover temporalmente `keystore.properties` a `keystore.properties.tmp`, ejecutar `./gradlew.bat --no-daemon --console=plain :androidApp:assembleDebug`, comprobar BUILD SUCCESSFUL (demuestra que quien clone el repo sin credenciales compila sin error), y restaurar `keystore.properties`.

- [ ] **Step 5: Commit**

```powershell
git add androidApp/build.gradle.kts iosApp/Configuration/Config.xcconfig
git status --short
git commit -m "build(s14): configurar firma release segura y versionado 1.0.0"
```
Verificar que `keystore.properties` NO aparece en `git status` ni en el diff del commit.

---

### Task 4: Reglas ProGuard/R8, Compilación `.aab` / `.apk` y Verificación de Firma (`apksigner`)

**Files:**
- Modify: `androidApp/proguard-rules.pro`
- External gitignored outputs: `entregas_s14/Equipo1_ProyectoFinal_Android.aab`, `entregas_s14/Equipo1_ProyectoFinal_Android.apk`
- Capture: `docs/sesion14/capturas/s14_verificacion_firma.png` (captura recortada/legible de consola con `apksigner verify --print-certs` mostrando titular y SHA-256 sin secretos)

**Interfaces:**
- Consumes: configuración `release` de Tarea 3.
- Produces: artefactos `.aab` y `.apk` firmados con minificación R8 y huella criptográfica verificada.

- [ ] **Step 1: Configurar reglas R8/ProGuard mínimas y precisas en `androidApp/proguard-rules.pro`**

Preservar exactamente lo necesario para Kotlin Serialization, Ktor DTOs, Koin/ViewModels y stacktraces Crashlytics:
- `-keepattributes Signature,InnerClasses,EnclosingMethod,*Annotation*,SourceFile,LineNumberTable`
- `-keepclassmembers class pe.edu.upeu.pharmamobil.data.remote.dto.** { *; }`
- `-keep @kotlinx.serialization.Serializable class pe.edu.upeu.pharmamobil.data.remote.dto.** { *; }`
- `-keepclassmembers class * { @kotlinx.serialization.Serializable <fields>; }`
- `-keep,includedescriptorclasses class pe.edu.upeu.pharmamobil.data.remote.dto.**$$serializer { *; }`
- `-keep class kotlinx.serialization.KSerializer`
- `-keep class * extends androidx.lifecycle.ViewModel { <init>(...); }`

- [ ] **Step 2: Compilar `.aab` y `.apk` de entrega (`release`)**

Run:
```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
./gradlew.bat --no-daemon --console=plain :androidApp:bundleRelease :androidApp:assembleRelease
```
Expected: BUILD SUCCESSFUL; existencia de:
- `androidApp/build/outputs/bundle/release/androidApp-release.aab`
- `androidApp/build/outputs/apk/release/androidApp-release.apk`

- [ ] **Step 3: Verificar firma con `apksigner`, inspeccionar `.aab` y exportar con nomenclatura oficial**

Run:
```powershell
$apksigner = "C:\Users\andre\AppData\Local\Android\Sdk\build-tools\36.0.0\apksigner.bat"
& $apksigner verify --print-certs --verbose androidApp/build/outputs/apk/release/androidApp-release.apk
& "C:\Program Files\Android\Android Studio\jbr\bin\jarsigner.exe" -verify -verbose -certs androidApp/build/outputs/bundle/release/androidApp-release.aab
```
Expected: `Verifies`, `Verified using v2 scheme (APK Signature Scheme v2): true`, titular `CN=Andrey Fidel Mestanza Bazan...`, SHA-256 coincidente con `keytool`. Guardar copia verificada en `entregas_s14/Equipo1_ProyectoFinal_Android.aab` y `entregas_s14/Equipo1_ProyectoFinal_Android.apk` (carpeta ignorada por Git). Generar captura nítida de la salida verificada en `docs/sesion14/capturas/s14_verificacion_firma.png` (sin mostrar rutas privadas de contraseñas ni credenciales).

- [ ] **Step 4: Commit de reglas ProGuard**

```powershell
git add androidApp/proguard-rules.pro
git commit -m "build(s14): agregar reglas R8/ProGuard para DTOs, Ktor y ViewModels"
```

---

### Task 5: Recorrido Completo del APK `release` Minificado en Emulador + Auditoría iOS / Matriz de Dispositivos

**Files:**
- Create: `docs/sesion14/MATRIZ_PRUEBAS.md`
- Create: `docs/sesion14/capturas/s14_*.png` (capturas reales del build `release` instalado limpio)
- Modify (solo si el recorrido real R8 descubre alguna clase faltante): `androidApp/proguard-rules.pro`

**Interfaces:**
- Consumes: `entregas_s14/Equipo1_ProyectoFinal_Android.apk`, `PharmaSoft` corriendo en puerto `8080`, AVD `Medium_Phone`.
- Produces: evidencia verificada de que R8 + serialización + Koin + Tink + SQLite + Firebase funcionan en build `release`, más matriz de pruebas y registro de defectos en `docs/sesion14/MATRIZ_PRUEBAS.md`.

- [ ] **Step 1: Verificar backend `PharmaSoft` activo y arrancar exclusivamente `Medium_Phone`**

Comprobar puerto `8080` en localhost (si no responde Swagger/login, iniciar `PharmaSoft` con perfil `dev`). Iniciar AVD `Medium_Phone` (`sys.boot_completed == 1`). Comprobar que no hay otro emulador activo.

- [ ] **Step 2: Instalación limpia del `.apk` firmado (`release`)**

Desinstalar versión `debug` previa (`adb uninstall pe.edu.upeu.pharmamobil` si existe), instalar directamente `entregas_s14/Equipo1_ProyectoFinal_Android.apk` con `adb install`, limpiar logcat y abrir app desde launcher.
Expected: arranca sin crash de Koin, Firebase ni Tink (`MasterKey` / `EncryptedSharedPreferences`). Capturar `s14_01_release_instalacion.png`.

- [ ] **Step 3: Recorrido funcional completo de los 8 pasos exigidos en build `release` vigilando `logcat`**

Ejecutar y capturar evidencia auténtica en `Medium_Phone`:
1. Login incorrecto (credenciales inválidas vs error de red) y login válido `admin / Admin123` (`s14_02_login_release.png`). Comprobar que `Test 403` y `Simular Token Alterado` NO aparecen (porque `esDepuracion == false` en release!).
2. CRUD completo: listar catálogo deserializado desde Ktor (prueba R8 de `PaginaResponseDto<ProductoResponseDto>` y `@Serializable`), crear/editar y provocar rechazo de validación HTTP 400 (`s14_03_crud_validacion_release.png`).
3. Operación sin privilegio real (iniciar sesión con `vendedor` o `almacen` que carezca de permiso de escritura/eliminación según roles PharmaSoft, o verificar control de rol real en backend sin cerrar sesión: `s14_04_rol_403_release.png`).
4. Modo sin red (`svc wifi disable && svc data disable`): leer datos locales de SQLite y registrar producto offline (`s14_05_offline_release.png`).
5. Reconexión y sincronización (`svc wifi enable && svc data enable`): reenviar pendiente confirmado y verificar conciliación sin duplicar (`s14_06_sync_release.png`).
6. Permisos de notificaciones (`Concedido` / `Denegado` / `DenegadoParaSiempre` -> Ajustes) y probar aviso/evento Firebase (`s14_07_permisos_release.png`).
7. Cerrar sesión, verificar limpieza de token seguro y reabrir app (`s14_08_logout_release.png`).
Revisar `adb logcat -d` buscando cualquier `ClassNotFoundException`, `SerializationException`, `MissingFieldException` o crash. Si aparece algún fallo R8, corregir `androidApp/proguard-rules.pro`, recompilar Task 4 y re-ejecutar este paso.

- [ ] **Step 4: Comprobar hardware USB / Auditoría iOS y documentar `docs/sesion14/MATRIZ_PRUEBAS.md`**

- Verificar si el usuario conectó dispositivos Android físicos (`adb devices`); si no hay teléfonos físicos conectados en esta estación, documentar honestamente en `MATRIZ_PRUEBAS.md`:
  - Dispositivo 1 (verificado aquí): Emulador `Medium_Phone` Android 14 (API 34), `androidApp-release.apk` (R8 activo, firma propia, 8 pasos verificados).
  - Dispositivos físicos Android (2 equipos del equipo + 3er dispositivo autónoma) e iOS (Xcode `Config.xcconfig` / `project.pbxproj` auditados en Windows): estado real (`Pendiente de prueba presencial en teléfono real / Pendiente de archivo en macOS Xcode`) + plantilla exacta de registro de defectos (`ID`, dispositivo/SO, pasos, esperado, obtenido, severidad, estado) con los defectos reales detectados (ej. `D-01` trampa `10.0.2.2` resuelta con `api.baseUrl`; `D-02` conflict DTO sin versión declarado como limitación).

- [ ] **Step 5: Commit de matriz y capturas release**

```powershell
git add androidApp/proguard-rules.pro docs/sesion14/MATRIZ_PRUEBAS.md docs/sesion14/capturas/
git commit -m "test(s14): validar build release minificado en recorrido completo"
```

---

### Task 6: Documentación (`README.md`), Generador UPeU (`generar_entregables_s14.py`), PDFs S14 y Etiqueta Final

**Files:**
- Modify: `README.md`
- Create: `docs/sesion14/generar_entregables_s14.py`
- Create: `docs/sesion14/S14_GuiaPractica_Mestanza_Bazan.pdf`
- Create: `docs/sesion14/S14_ActividadAutonoma_Mestanza_Bazan.pdf`

**Interfaces:**
- Consumes: estilos Times New Roman y `logo_upeu.png` de `docs/sesion11/`, resultados reales de Tareas 1–5 (huella SHA-256/SHA-1 y caducidad del `.jks`, capturas `docs/sesion14/capturas/`, commit SHA actual, `MATRIZ_PRUEBAS.md`).
- Produces: `README.md` actualizado (sin contraseñas) y dos informes PDF formales académicos de alta calidad (< 20 MB), verificados y listos para entrega.

- [ ] **Step 1: Actualizar `README.md` (configuración sin secretos + URL LAN + builds)**

Agregar sección clara en `README.md`:
- Versión de entrega (`versionCode = 1`, `versionName = 1.0.0`, `applicationId = pe.edu.upeu.pharmamobil`).
- Plantilla de `keystore.properties` (con `<ruta-al-jks>` y `<contraseña>`, jamás valores reales).
- Cómo compilar para teléfono físico usando `local.properties` (`api.baseUrl=http://<IP_LAN>:8080/api/v1/`) o `-PapiBaseUrl=...`, más nota de firewall en puerto `8080`.
- Comandos oficiales `:androidApp:bundleRelease`, `:androidApp:assembleRelease` y `apksigner verify --print-certs`.

- [ ] **Step 2: Implementar `docs/sesion14/generar_entregables_s14.py` heredando formato formal UPeU de Sesión 11**

Copiar la configuración visual exacta de `docs/sesion11/generar_informe.py`:
- Fuentes registradas: `Times`, `Times-Bold`, `Times-Italic`, `Times-BoldItalic` (`C:\Windows\Fonts\times*.ttf`).
- Paleta institucional `#17365A`, `#31577B`, `#F2F5F8`, `#C39635`, `#CBD5E1`.
- Logo `docs/sesion11/logo_upeu.png`, portada oficial UPeU (Andrey Fidel Mestanza Bazán, Código `202410351`, Grupo `1`, Mg. Benjamín David Reyna Barreto, VI Ciclo, 2026-2), márgenes equilibrados, encabezados/pies de página con numeración, tamaño Carta (`letter`).
- Contenido del **PDF 1 (`S14_GuiaPractica_Mestanza_Bazan.pdf`)**:
  1. Cierre de Ficha de Integración S13 y Congelación de Alcance (tabla de 6 huecos clasificados).
  2. Configuración de Almacén de Claves y Firma Segura (`.gitignore`, carga condicional en `build.gradle.kts`, URL LAN parametrizable).
  3. Generación de `.aab`/`.apk`, Verificación Criptográfica (`apksigner verify --print-certs` + captura) y Minificación R8 (`proguard-rules.pro` + pruebas host en verde).
  4. Situación Real iOS (`Config.xcconfig`, `Info.plist`, limitación declarada Windows sin macOS/Xcode).
  5. Matriz de Validación, Recorrido Release de 8 Pasos (capturas nítidas y descritas) y Registro de Defectos (`D-01`, `D-02`, ...).
  6. Lista de Cotejo de los 14 Criterios de la Guía Práctica N.º 14 + Referencias + Ficha de Repositorio/Rama/Commit.
- Contenido del **PDF 2 (`S14_ActividadAutonoma_Mestanza_Bazan.pdf`)**:
  1. Ficha de Versión y Firma (datos oficiales `versionCode = 1`, `versionName = "1.0.0"`, `applicationId`, titular, huella SHA-256/SHA-1, caducidad, artefacto `Equipo1_ProyectoFinal_Android.aab`, etiqueta Git, **cero contraseñas**).
  2. Guía de Instalación Paso a Paso (escrita para tercero/compañero: requisitos, arranque de PharmaSoft en LAN, firewall, configuración `api.baseUrl` o instalación directa de `Equipo1_ProyectoFinal_Android.apk`, verificación de huella, recorrido de comprobación).
  3. Checklist Completo de Entrega del Proyecto Final (lunes 16 nov 2026 / sustentación 17 nov: código, builds, firma, documentación, pruebas, dispositivos).
  4. Matriz Consolidada de 3 Dispositivos y Seguimiento de Defectos (emulador `release` verificado + casillas listas/verificadas para teléfonos físicos Android + limitación declarada iOS).

- [ ] **Step 3: Ejecutar generador PDF y validar extensión, peso y ausencia de secretos**

Run:
```powershell
py docs/sesion14/generar_entregables_s14.py
py -c "from pypdf import PdfReader; [print(f, len(PdfReader('docs/sesion14/'+f).pages)) for f in ['S14_GuiaPractica_Mestanza_Bazan.pdf', 'S14_ActividadAutonoma_Mestanza_Bazan.pdf']]"
git grep -i "storePassword\|keyPassword" -- ':!*.pdf' ':!docs/superpowers/'
```
Expected: ambos PDFs existen, tamaño `< 20 MB`, texto Times New Roman limpio, cero contraseñas en texto ni en PDFs.

- [ ] **Step 4: Verificación final de builds + suite completa, commit y etiqueta de entrega**

Re-ejecutar tras los últimos cambios (sin tocar código Kotlin desde Tarea 4/5):
```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
./gradlew.bat --no-daemon --console=plain :shared:testAndroidHostTest :androidApp:assembleDebug :androidApp:bundleRelease :androidApp:assembleRelease
```
Actualizar copias finales en `entregas_s14/Equipo1_ProyectoFinal_Android.aab` y `.apk`, commitear documentación/PDFs en `feature/builds-14` y crear la etiqueta Git anotada sobre el commit final compilado y verificado:
```powershell
git add README.md docs/sesion14/generar_entregables_s14.py docs/sesion14/S14_GuiaPractica_Mestanza_Bazan.pdf docs/sesion14/S14_ActividadAutonoma_Mestanza_Bazan.pdf
git commit -m "docs(s14): completar README, generador UPeU y entregables PDF sesion 14"
git tag -a v1.0-final -m "Entrega verificada Sesion 14 - PharmaMobil v1.0.0"
```
Nota: NO ejecutar `git push` salvo autorización explícita del usuario.

---

## Self-Review

1. **Spec coverage:** Todos los puntos de `2026-11-11-sesion14-builds-firmados-design.md` (Paso 1 cierre S13/congelación, URL LAN configurable, Paso 2-3 keystore fuera de Git y Gradle seguro, Paso 4 `.aab`/`.apk` + `apksigner`, Paso 5 R8/ProGuard + recorrido completo, Paso 6 iOS honesto, Paso 7 matriz/defectos, Entregables PDF formato Times New Roman S11 y `README.md`) quedan cubiertos entre las Tareas 1 y 6.
2. **Step scan:** Cada paso tiene acción concreta, firma o comando exacto y criterio verificable (`BUILD SUCCESSFUL`, `apksigner` output, `git check-ignore`, tests RED→GREEN).
3. **Type consistency:** `normalizarUrlBase(urlCruda: String?, defecto: String = URL_BASE_EMULADOR): String`, meta-data `pharmamobil.api_url`, placeholder `apiBaseUrl`, propiedad `api.baseUrl` y alias `equipo1` coinciden en todas las tareas.
4. **Review Focus:** Las 5 fallas críticas (clon sin `keystore.properties`, URL LAN mal formada, rotura R8 en runtime, conflicto debug/release + verificación firma y fuga de secretos) tienen pasos explícitos de prueba.
5. **Proportion:** 6 tareas enfocadas, sin sobreingeniería ni refactors fuera de alcance (Ponytail).
