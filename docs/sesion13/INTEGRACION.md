# Diagnóstico de integración - sesión 13

Fecha: 4 de noviembre de 2026. Estudiante: Andrey Fidel Mestanza Bazán.

## Entorno comprobado

- PharmaSoft: `C:/Users/andre/OneDrive/Desktop/PharmaSoft`, perfil dev, Spring Boot 4.0.7, H2 en memoria, puerto 8080. Swagger HTTP 200, login de desarrollo correcto y catálogo con cinco productos comprobados por HTTP.
- Android: usar exclusivamente Medium_Phone, API 34, marco Pixel 7. No se modificaron los otros AVD.
- Firebase: archivo Android presente, paquete coincidente. Integración y recepción de eventos aún por verificar.
- iOS: target configurado, pero Windows no dispone de Xcode ni simulador iOS. No se atribuye ejecución nativa a este entorno.

## Huecos detectados por inspección, pendientes de contrastar con recorrido final

| N.º | Momento | Hueco | Gravedad | Decisión | Fecha de cierre prevista |
| --- | --- | --- | --- | --- | --- |
| 1 | Sincronizar un alta cuya respuesta no llegó | Se repite POST sin idempotencia, con riesgo de duplicación | Alta | Cerrar en sesión 13 con bloqueo y confirmación explícita | 04/11/2026 |
| 2 | Servidor rechaza un pendiente | No hay intentos ni último error por fila; el fallo no tiene recuperación visible | Alta | Cerrar en sesión 13 con persistencia y revisión | 04/11/2026 |
| 3 | Solicitar avisos | No existe gestor de permisos ni recuperación hacia Ajustes | Media | Cerrar en sesión 13 con notificaciones | 04/11/2026 |
| 4 | Cambiar de usuario con caché/cola | Falta comprobación explícita de propiedad de la caché | Alta | Verificar y cerrar bloqueo seguro antes de dar por terminada la sesión | 04/11/2026 |
| 5 | Conflictos remotos | DTO actual no tiene updatedAt ni versión | Media | Documentar restricción del contrato; conservar el local y revisión explícita; coordinación de backend en sesión 14 | 10/11/2026 |
| 6 | Sustentación iOS | No hay entorno macOS/Xcode para compilar y capturar | Media | Sesión 14: validar en equipo macOS y aportar evidencias | 10/11/2026 |

Ningún hueco se declara cerrado solo porque existe código. El recorrido y las pruebas deben demostrar su cierre.

## Recorrido pendiente

Registrar primera apertura sin sesión; credencial inválida; catálogo vacío; alta offline; recuperación de red sin duplicación; validación de servidor; token vencido con formulario; logout. La evidencia autónoma amplía el recorrido a diez pasos incluyendo alta online y denegación 403.
