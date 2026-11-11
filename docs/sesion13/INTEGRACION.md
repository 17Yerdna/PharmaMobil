# Diagnóstico de integración y cierre de alcance - Sesión 13 → Sesión 14

Fecha apertura: 4 de noviembre de 2026. Cierre y congelación: 11 de noviembre de 2026.  
Estudiante: Andrey Fidel Mestanza Bazán (Código: 202410351, Grupo: 1).

## Entorno comprobado

- PharmaSoft: `C:/Users/andre/OneDrive/Desktop/PharmaSoft`, perfil dev, Spring Boot 4.0.7, H2 en memoria, puerto 8080. Swagger HTTP 200, login de desarrollo correcto y catálogo base comprobado por HTTP.
- Android: emulador exclusivo `Medium_Phone`, API 34, marco Pixel 7. No se modificaron los otros AVD.
- Firebase: archivo `androidApp/google-services.json` presente, paquete `pe.edu.upeu.pharmamobil` coincidente; integración Firebase Analytics/Crashlytics operativa.
- iOS: target KMP y proyecto Xcode `iosApp` configurados, pero la estación de desarrollo corre en Windows (sin macOS ni Xcode). No se atribuye compilación ni ejecución nativa iOS a este entorno.

## Ficha de huecos cerrada (Sesión 13 → Congelación Sesión 14)

| N.º | Momento | Hueco | Gravedad | Decisión inicial | Estado de cierre (11/11/2026) |
| --- | --- | --- | --- | --- | --- |
| 1 | Sincronizar un alta cuya respuesta no llegó | Se repetía POST sin idempotencia, con riesgo de duplicación | Alta | Cerrar en S13 con bloqueo y confirmación explícita | **Cerrado** (commits `0421f45`, `2a6f880`; `PoliticaReintento` y diálogo de confirmación probados en host y Android) |
| 2 | Servidor rechaza un pendiente | Faltaban intentos y último error por fila | Alta | Cerrar en S13 con persistencia y revisión | **Cerrado** (commits `57b813d`, `93f64d9`; migración `2.sqm`, límite 5 intentos y `EstadoSincronizacionCard`) |
| 3 | Solicitar avisos | No existía gestor de permisos ni ruta hacia Ajustes | Media | Cerrar en S13 con notificaciones `POST_NOTIFICATIONS` | **Cerrado** (commit `93f64d9`; `GestorPermisosAndroid` resuelve los 3 estados y enlace a Ajustes) |
| 4 | Cambiar de usuario con caché/cola | Faltaba comprobación de propiedad de la caché | Alta | Verificar y cerrar bloqueo seguro antes de finalizar S13 | **Cerrado** (commit `57b813d`; validación de propietario en cola/sesión cubierta por suite host) |
| 5 | Conflictos remotos | DTO actual no expone `updatedAt` ni número de versión | Media | Documentar restricción del contrato y conservar cambio local | **Limitación declarada** (backend PharmaSoft congelado sin campos de versión en DTO; se preserva local con revisión explícita) |
| 6 | Sustentación iOS | No hay entorno macOS/Xcode en la estación Windows | Media | Validar en equipo macOS cuando esté disponible | **Limitación declarada** (código compartido, `GestorPermisosIos` y `iosApp` revisados; pendiente firma/Archive en equipo macOS con Xcode) |

## Alcance congelado (Sesión 14 — 11/11/2026)

A partir del 11 de noviembre de 2026 queda **congelado el alcance funcional** de PharmaMobil previo a la entrega del 16 de noviembre y sustentación del 17 de noviembre:
- No se agregan funcionalidades nuevas, rediseños de UI ni migraciones de esquema SQLite.
- Únicamente se incorporan ajustes de empaquetado/entrega exigidos por la Guía Práctica N.º 14: firma `release` sin secretos en Git, versionado `1.0.0` (`versionCode = 1`), reglas R8/ProGuard mínimas y lectura parametrizable de URL del backend para pruebas en dispositivos físicos en red local.
- Los puntos 5 y 6 quedan formalmente declarados como limitaciones documentadas.
