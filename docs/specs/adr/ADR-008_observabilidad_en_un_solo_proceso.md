# ADR-008 — Observabilidad en un solo proceso: log JSON, métricas y auditoría encadenada; sin trazas distribuidas

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit |
| Requisitos y restricciones | RF-029; RNF-009; RNF-005; RN-015; R-011; KPI-01 y KPI-03; Estándar §6.1–§6.6 y §7.7; controles CT-11, CT-17, CT-53, CT-54, CT-55, CT-57 |

## Contexto

El servicio es un único proceso de Python que no llama a ningún otro servicio (`portal/serveix.py:25` (`cap altre servei`)). El resumen pide registro estructurado con `correlation_id`, códigos de error, métricas y auditoría de las acciones sensibles (RF-029, RNF-009), sin dependencias en ejecución (ADR-007) y sin sistema externo de monitorización en el presupuesto (resumen §14). Cuando se propuso este ADR (commit `73e21de`) nada de eso existía; en `5c089f8` está construido: `T-F04-03` el log, los códigos y la salud, y `T-001` … `T-003` las métricas, la auditoría y el límite.

## Problema

Qué observabilidad es proporcionada para un proceso, hasta 10 personas y datos ficticios, y cómo se cumple el Estándar §6 sin pila de monitorización.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Pila completa (agente de trazas, servidor de métricas, agregador de logs) | Cumplimiento literal de §6.2–§6.3 | Dependencias, coste y operación desproporcionados; no hay llamadas entre servicios que trazar |
| B. Dejar el registro de acceso por defecto de `http.server` | Sin trabajo | No es estructurado, no correlaciona, no audita; incumple RF-029 |
| **C. Todo dentro del proceso, con la biblioteca estándar** | Proporcionado; se prueba con tests; la plataforma recoge la salida | Las métricas se pierden al reiniciar; nadie evalúa las alertas de forma continua |

## Decisión

Se propone la opción C. Detalle en `docs/specs/observabilidad.md`.

1. **Log estructurado** (`T-F04-03`): una línea JSON por petición, por la salida estándar, con los campos del Estándar §6.1, a través de `Registre` (`portal/serveix.py:287` (`class Registre`)).
2. **Identificadores** (`T-F04-03`): `trace_id` de la cabecera W3C `traceparent` si es válida, o uno nuevo; `correlation_id` del `X-Correlation-ID` del llamante si cumple `[A-Za-z0-9._-]{8,64}`, o igual al `trace_id` (`portal/serveix.py:826-831` (`traceparent`)). La respuesta devuelve siempre `X-Correlation-ID`.
3. **Códigos de error** (`T-F04-03`): toda respuesta de error lleva `X-Error-Code`, el mismo valor que va al log (`portal/serveix.py:175-196` (`ERRORS = {`)). El cuerpo es un texto breve para la persona, porque las páginas lo muestran tal cual (`motor/expedient.js:186-192` (`await resposta.text()`)); el detalle interno solo va al log.
4. **Salud** (`T-F04-03`, `T-009`): `/salut` responde por el proceso y por las carpetas, incluida una escritura de prueba.
5. **Métricas** (`T-001`): `GET /metriques`, formato de texto de Prometheus, en memoria (`portal/serveix.py:402` (`class Metriques`)).
6. **Auditoría** (`T-002`): un registro por acción sensible, encadenado por huellas, en un fichero aparte, con una orden que verifica la cadena (`portal/auditoria.py:163` (`class Auditoria`)). Una acción sensible que no puede auditarse **no se hace** (`AUD-500`).
7. **Límite de peticiones** (`T-003`, `T-013`): por dirección de cliente, la que ve el proceso; no se lee `X-Forwarded-For` (`portal/serveix.py:357` (`class Limit`)). No tiene requisito literal en el resumen (`Q-026`, `Q-042`).
8. **Sin trazas distribuidas:** `N/A` propuesto para CT-54. No hay tramos que enlazar; el `trace_id` se conserva en el log para correlacionar con un proxy o un cliente que envíe `traceparent`.

## Justificación

Con un solo proceso, una petición es una traza de un solo tramo: la línea del log ya contiene operación, duración, resultado e identificadores. Las métricas en memoria bastan para una instancia única (RNF-003), y la auditoría encadenada cubre lo que una credencial compartida no da: que una alteración posterior se detecte (R-011).

## Consecuencias

- **Reparto base / incremento.** RF-029 queda repartido entre `T-F04-03` y las tareas `T-001` … `T-003` de I01.
- **Sin sistema de alertas.** El proceso expone métricas pero nadie las consulta de forma continua. Las alertas de `docs/specs/observabilidad.md` §6 dependen de la plataforma y de una vigilancia programada propuesta para la fase 9 (`Q-024`). Es la parte más débil del diseño (R-015).
- **Las métricas se reinician con el proceso**: lo indica `cedial_engegat_segons`.
- **La auditoría vive en el mismo volumen que los datos.** La cadena detecta la alteración de registros, no la desaparición del fichero entero; la orden de verificación imprime la última huella para guardarla fuera (R-017).
- **El actor no identifica a la persona** (ADR-006); la auditoría guarda la dirección de red (`Q-022`).
- Los documentos de observabilidad de la fase 8 deben decir que no hay trazas y remitir a este ADR.
