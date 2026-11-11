# Sesión 14: Alcance, Diseño Técnico y Criterios de Entrega

**Fecha:** 11 de noviembre de 2026  
**Estudiante:** Andrey Fidel Mestanza Bazán (Código: `202410351`, Grupo: `1`)  
**Docente:** Mg. Benjamín David Reyna Barreto  
**Fuentes:** `docs/sesion14/sesion14_guia_practica_builds_firmados_ljrojsptgf.pdf`, `docs/sesion14/sesion14_diapositivas_builds_firmados_ow4vgazg9r.pdf`, `docs/sesion13/INTEGRACION.md`.

---

## 1. Propósito y Meta

Sacar PharmaMobil del entorno de desarrollo (`debug` firmado automáticamente y apuntando solo al loopback del emulador) hacia un producto **congelado, firmado con certificado propio, compilado en modo `release` con minificación R8 verificada, empaquetado como `.aab` y `.apk`**, listo para instalarse en teléfonos reales Android, con documentación formal académica (Práctica y Autónoma) lista para la entrega del **16 de noviembre de 2026** y sustentación del **17 de noviembre de 2026**.

---

## 2. Alcance: Objetivos, No-Objetivos y Anti-Objetivos

### Objetivos (Sí entra)
1. **Paso 1 — Congelación del alcance y cierre de ficha S13:** actualizar `docs/sesion13/INTEGRACION.md` clasificando los 6 huecos de S13 en `cerrado`, `se cierra hoy` o `limitación declarada`; limpiar artefactos temporales de S13/S14 (sin borrar evidencias útiles) y crear la rama `feature/builds-14` desde `codex/feature/integrador-13`.
2. **Configurable URL de backend para teléfonos físicos (ajuste mínimo de congelación):** permitir inyectar la URL LAN del servidor PharmaSoft desde `local.properties` / parámetro Gradle `-PapiBaseUrl` (default seguro `http://10.0.2.2:8080/api/v1/` para emulador), evitando la trampa descrita en la guía ("La trampa de la dirección del servicio") sin modificar el contrato común ni requerir nuevas dependencias.
3. **Paso 2 y 3 — Keystore propio y firma sin exposición de secretos:** añadir reglas en `.gitignore` (`keystore.properties`, `*.jks`, `*.keystore`), generar un almacén JKS RSA-2048 fuera del repositorio, crear `keystore.properties` local fuera de Git, configurar `signingConfigs` en `androidApp/build.gradle.kts` con carga tolerante a ausencia del archivo (para que el proyecto compile en `debug` al clonarse), y fijar `versionCode = 1` y `versionName = "1.0.0"` manteniendo `applicationId = "pe.edu.upeu.pharmamobil"`.
4. **Paso 4 y 5 — Builds `release`, R8/ProGuard y verificación criptográfica:** activar `isMinifyEnabled = true`, generar `:androidApp:bundleRelease` (`.aab` exportado como `Equipo1_ProyectoFinal_Android.aab`) y `:androidApp:assembleRelease` (`.apk`), verificar la firma y huella SHA-256 con `apksigner verify --print-certs`, recorrer el flujo completo en la app minificada para confirmar que `kotlinx.serialization`, Ktor, Koin, SQLDelight, Firebase y `EncryptedSharedPreferences` funcionan sin roturas y añadir solo las reglas keep mínimas necesarias en `androidApp/proguard-rules.pro`.
5. **Paso 6 — Estado real y auditoría iOS:** verificar configuración de `iosApp/Configuration/Config.xcconfig` y `iosApp/iosApp.xcodeproj/project.pbxproj` (versión alineada a `1.0.0`, bundle ID y firma); documentar con evidencia verificable la limitación de entorno Windows (ausencia de macOS y Xcode).
6. **Paso 7 — Validación en dispositivos y registro de defectos:** recorrer el flujo completo de 8 pasos en el APK `release` (emulador `Medium_Phone` verificado aquí + paquete y guía listos para los 2+1 teléfonos Android físicos del equipo) y mantener plantilla/registro estructurado de defectos (`ID`, dispositivo/SO, pasos, esperado, obtenido, severidad, estado).
7. **Entregables documentales S14 en formato académico UPeU:** actualizar `README.md` (configuración sin contraseñas) y generar dos PDFs formales con ReportLab usando el formato de `docs/sesion11/generar_informe.py` (Times New Roman 12 pt justificado, títulos 16/15.5 pt, tablas 11 pt, paleta `#17365A` / `#31577B` / `#C39635`, logo UPeU, carta/A4 consistente con entrega):
   - `docs/sesion14/S14_GuiaPractica_Mestanza_Bazan.pdf`: evidencia de los 7 pasos de la práctica, ficha S13 cerrada, capturas de `apksigner`, verificación release R8, situación iOS, matriz inicial de dispositivos/defectos y lista de cotejo (14 criterios).
   - `docs/sesion14/S14_ActividadAutonoma_Mestanza_Bazan.pdf`: guía de instalación paso a paso para terceros, checklist de entrega del Proyecto Final, matriz de 3 dispositivos/defectos y ficha técnica de versión y firma (con huella SHA y caducidad, sin contraseñas).

### No-Objetivos (Fuera de alcance — Regla de Congelación)
- No generar los PDFs pendientes de la Sesión 13 (descartado explícitamente por el usuario).
- No agregar funcionalidades nuevas, pantallas nuevas, refactorizaciones de UI ni migraciones de esquema SQLite (`PharmaDb`).
- No modificar el código backend de PharmaSoft.
- No fabricar resultados de dispositivos físicos o Xcode que no hayan sido ejecutados realmente.

### Anti-Objetivos (Fallos inaceptables)
- Versionar en Git archivos `.jks`, `.keystore`, `keystore.properties` o escribir contraseñas reales en `README.md`, planes, código o PDFs.
- Desactivar `isMinifyEnabled = true` sin haber intentado diagnosticar y resolver reglas R8 mínimas (o sin justificación documentada si un bloqueante externo lo impidiera).
- Cambiar `applicationId` rompiendo el emparejamiento con `androidApp/google-services.json` de Firebase.
- Entregar builds `.aab`/`.apk` compilados antes del último cambio sin actualizar el tag o commit de trazabilidad.

---

## 3. Restricciones Globales y Llamados de Diseño (Ponytail)

1. **Rama Git base (`call` del diseñador):** No existe rama `develop` en el repo (solo `master` antiguo, `feature/offline-first-mestanza` y `codex/feature/integrador-13`). Se commitea el cierre de `docs/sesion13/INTEGRACION.md` en `codex/feature/integrador-13` (sin archivos temporales ni `respaldo/`) y se crea `feature/builds-14` desde `codex/feature/integrador-13`. No se hace push ni merge automático ni se crea el tag `v1.0-final` hasta terminar y verificar el último build.
2. **Conservación de `applicationId` (`call` del diseñador):** Mantener `pe.edu.upeu.pharmamobil` (en lugar del ejemplo genérico `pe.upeu.<proyecto>` de la guía) porque `androidApp/google-services.json` y Firebase están vinculados a `pe.edu.upeu.pharmamobil`. Documentar esta coincidencia en la ficha de versión.
3. **Inyección de URL base sin dependencias extra (`call` del diseñador):** Usar `<meta-data android:name="pharmamobil.api_url" android:value="${apiBaseUrl}" />` en `AndroidManifest.xml` combinado con `manifestPlaceholders["apiBaseUrl"]` en `androidApp/build.gradle.kts` (leyendo `-PapiBaseUrl` o `local.properties` `api.baseUrl`, default `"http://10.0.2.2:8080/api/v1/"`). `PlatformModule.android.kt` lee ese metadato vía `PackageManager.GET_META_DATA`. Coste: ~10 líneas, cero librerías, sin cambios en `:shared` Gradle ni en pruebas host.
4. **Carga segura de firma (`call` del diseñador):** En `androidApp/build.gradle.kts`, solo crear/asignar `signingConfigs["release"]` cuando `keystore.properties` exista y contenga las 4 claves (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`), para garantizar el criterio 4 del cotejo ("sigue abriendo y compilando para quien no tiene `keystore.properties`").
5. **Ubicación y respaldo del keystore (`call` del diseñador):** Crear el almacén fuera del repo en `C:\Users\andre\claves\pharmamobil_equipo1.jks` con alias `equipo1`, validez `10000` días, RSA `2048`. Contraseñas locales no se escriben en archivos versionados ni informes. Nomenclatura de artefacto entregable: `Equipo1_ProyectoFinal_Android.aab` (Grupo 1) y `Equipo1_ProyectoFinal_Android.apk` copiados en carpeta local `dist/` (excluida o ignorada según tamaño en Git — validar si `.gitignore` debe ignorar `dist/*.apk` / `dist/*.aab` o conservarse fuera para no inflar el repo). **Decisión:** ignorar `*.apk` y `*.aab` en `.gitignore` o guardar artefactos binarios entregables en `C:\Users\andre\claves\entregas\` / carpeta local `entregas_s14/` ignorada por Git para no subir binarios pesados al historial.
6. **Pruebas en dispositivos reales y entorno Windows (`call` del diseñador):** Como esta estación corre en Windows sin teléfonos USB físicos conectados en este instante y sin macOS/Xcode:
   - Se verifica el build firmado con R8 completo de punta a punta en el emulador `Medium_Phone` (API 34).
   - Se compila un segundo `.apk` apuntando a IP LAN si se provee, o se deja documentado en la guía de instalación el comando exacto `-PapiBaseUrl=http://<IP_LAN>:8080/api/v1/`.
   - La matriz de dispositivos físicos (2 Android reales + 3er dispositivo) e iOS quedan estructuradas con estado honesto: en Windows se aporta la compilación/verificación real ejecutada y el límite macOS/Xcode documentado conforme a la guía (Paso 6, pág. 8). Si el usuario conecta sus dispositivos Android físicos antes de generar los PDFs finales, se incorporan sus capturas/resultados reales; de lo contrario, se entrega el informe dejando constancia exacta de lo ejecutado y las casillas pendientes de ejecución presencial en hardware ajeno.
7. **Formato documental (`call` del usuario):** Reutilizar el motor ReportLab de `docs/sesion11/generar_informe.py` (Times New Roman 12/16/15.5/11 pt, paleta `#17365A` / `#31577B` / `#C39635`, logo `docs/sesion11/logo_upeu.png`, portada institucional UPeU y capturas nítidas con leyenda). Tamaño página Carta (`letter`) acorde al estándar de sesiones 13–14 y < 20 MB.

---

## 4. Verificación Técnica Base

- Suite unitaria actual (`:shared:testAndroidHostTest`): pasó al 100% en commit `2a6f880`.
- Herramientas locales comprobadas en el entorno:
  - JDK / `keytool`: `C:\Program Files\Android\Android Studio\jbr\bin\keytool.exe` (presente).
  - Android SDK `build-tools`: `34.0.0`, `35.0.0`, `36.0.0` (`apksigner` disponible).
  - Python + `reportlab` + `pypdf` (`py` launcher operativo).
  - Emulator AVD exclusivo: `Medium_Phone` (API 34).
  - Backend: `PharmaSoft` en `C:\Users\andre\OneDrive\Desktop\PharmaSoft` (puerto `8080`, perfil `dev`).

---

## 5. Criterios de Aceptación (Checklist Sesión 14)

- [ ] Ficha `docs/sesion13/INTEGRACION.md` cerrada (huecos 1–4 cerrados, 5–6 declarados como limitaciones; alcance congelado).
- [ ] `.gitignore` bloquea `keystore.properties`, `*.jks`, `*.keystore`, `*.apk`, `*.aab` y carpeta local de entregas.
- [ ] Almacén `.jks` creado fuera del repo; `keystore.properties` fuera de Git; proyecto compila `:androidApp:assembleDebug` sin `keystore.properties`.
- [ ] `versionCode = 1`, `versionName = "1.0.0"`, `applicationId = "pe.edu.upeu.pharmamobil"`.
- [ ] `:androidApp:bundleRelease` y `:androidApp:assembleRelease` generan artefactos firmados con `isMinifyEnabled = true`.
- [ ] `apksigner verify --print-certs` confirma titular y huella SHA-256/SHA-1; captura tomada.
- [ ] App `release` minificada instalada limpia en `Medium_Phone` ejecuta login, catálogo, CRUD, offline, sync, permisos y logout sin crashes ni fallos de serialización/DI.
- [ ] `PlatformModule.android.kt` acepta URL LAN configurable sin recompilar código Kotlin.
- [ ] `README.md` actualizado con instrucciones de firma (sin secretos), URL LAN y versión.
- [ ] PDFs `docs/sesion14/S14_GuiaPractica_Mestanza_Bazan.pdf` y `docs/sesion14/S14_ActividadAutonoma_Mestanza_Bazan.pdf` generados con estilo formal UPeU Times New Roman, sin secretos, con capturas reales y estado honesto de iOS/hardware físico.
