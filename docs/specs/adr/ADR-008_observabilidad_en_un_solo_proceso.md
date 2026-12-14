# ADR-008 — Observabilidad en un solo proceso: log JSON, métricas y auditoría encadenada; sin trazas distribuidas

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | RF-029; RNF-009; RNF-005; RN-015; R-011; KPI-01 y KPI-03; Estándar §6.1–§6.6 y §7.7; controles CT-11, CT-17, CT-53, CT-54, CT-55, CT-57 |

## Contexto

El servicio es un único proceso de Python que no llama a ningún otro servicio (`portal/serveix.py:25`). En el commit `73e21de` no tiene registro propio: no redefine `log_message`, así que escribe la línea de acceso por defecto de `http.server` en la salida de errores; no tiene métricas ni auditoría, y el error de escritura devuelve al cliente el texto de la excepción (`portal/serveix.py:397`). El resumen pide, a construir, registro estructurado con `correlation_id`, códigos de error, métricas y auditoría de las acciones sensibles (RF-029, RNF-009), sin dependencias en ejecución (ADR-007) y sin sistema externo de monitorización en el presupuesto (resumen §14).

## Problema

Qué observabilidad es proporcionada para un proceso, hasta 10 personas y datos ficticios, y cómo se cumple el Estándar §6 sin pila de monitorización.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Pila completa (agente de trazas, servidor de métricas, agregador de logs) | Cumplimiento literal de §6.2–§6.3 | Dependencias en ejecución, coste y operación desproporcionados; no hay llamadas entre servicios que trazar |
| B. Dejar el registro de acceso por defecto | Sin trabajo | No es estructurado, no correlaciona, no audita; incumple RF-029 |
| **C. Todo dentro del proceso, con la biblioteca estándar** | Proporcionado; se prueba con tests; la plataforma recoge la salida | Las métricas se pierden al reiniciar; no hay quien evalúe las alertas de forma continua |

## Decisión

Se propone la opción C. El detalle está en `docs/specs/observabilidad.md`.

1. **Log estructurado** (base, `T-F04-03`): una línea JSON por petición, por la salida estándar, con los campos del Estándar §6.1, incluido `trace_id`.
2. **Identificadores** (base, `T-F04-03`): `trace_id` es el identificador de traza (32 dígitos hexadecimales) de la cabecera W3C `traceparent` si llega y es válida; si no, se genera. `correlation_id` es el `X-Correlation-ID` del llamante si cumple `^[A-Za-z0-9._-]{8,64}$`; si no, es igual al `trace_id`. La respuesta devuelve siempre `X-Correlation-ID`.
3. **Códigos de error** (base, `T-F04-03`): toda respuesta de error lleva `X-Error-Code`, el mismo valor que va al log; el catálogo está en `docs/specs/api/README.md` §5. El cuerpo sigue siendo un texto breve para la persona, porque las páginas lo muestran tal cual (`motor/expedient.js:186-194`): el código para máquinas va en la cabecera y el detalle interno, solo en el log.
4. **Salud** (base, `T-F04-03`): `/salut` responde por el proceso y por las carpetas del expediente.
5. **Métricas** (I01, `T-001`): `GET /metriques`, en el formato de texto de Prometheus, mantenidas en memoria.
6. **Auditoría** (I01, `T-002`): un registro por acción sensible, encadenado por huellas, en un fichero aparte del log técnico, con una orden que verifica la cadena. Una acción sensible que no puede auditarse **no se hace** (`AUD-500`): RF-029 deja esta decisión al diseño.
7. **Límite de peticiones** (I01, `T-003`): por dirección de cliente, la que ve el proceso. No se lee `X-Forwarded-For`, que cualquiera puede falsificar; la misma dirección es el `origen` de la auditoría.
8. **Sin trazas distribuidas:** se propone `N/A` para CT-54. El proceso no llama a otros servicios, de modo que no hay tramos que enlazar; el `trace_id` se conserva en el log para poder correlacionar con un proxy o un cliente que envíe `traceparent`, pero no se emiten ni se exportan tramos.

## Justificación

Con un solo proceso, una petición es una traza de un solo tramo: el log por petición ya contiene todo lo que diría una traza (operación, duración, resultado, identificadores). El Estándar §6.1 pide `trace_id` «cuando exista»; conservarlo no cuesta nada y permite enlazar con lo que haya delante. Las métricas en memoria bastan para una instancia única (RNF-003), y la auditoría encadenada cubre lo que una cuenta compartida no puede dar por sí sola: que una alteración posterior se detecte (R-011).

## Consecuencias

- **Reparto base / incremento.** El log, los identificadores, los códigos de error y la salud los construye la tarea base `T-F04-03`; las métricas, la auditoría y el límite de peticiones, el incremento I01. RF-029 queda repartido entre los dos, y así lo recoge el resumen (RF-029, RNF-009).
- **Sin sistema de alertas.** El proceso expone métricas pero nadie las consulta de forma continua. Las alertas de `docs/specs/observabilidad.md` §6 se evalúan con la comprobación de salud de la plataforma y con una vigilancia programada que está por construir en la fase 9 (propuesta `Q-024`). Es la parte más débil del diseño.
- **Las métricas se reinician con el proceso.** Las de estado del expediente se recalculan leyendo las carpetas; los contadores empiezan de cero y así lo indica `cedial_engegat_segons`.
- **La auditoría vive en el mismo volumen que los datos.** Quien pueda escribir en el volumen puede borrarla entera; la cadena detecta la alteración de registros, no la desaparición del fichero completo. Mitigación: la copia de RF-030 no la incluye, pero la orden de verificación imprime la última huella para poder guardarla fuera (`docs/specs/observabilidad.md` §7).
- **El actor no identifica a la persona** (ADR-006).
- Los documentos de observabilidad de la fase 8 (`docs/generada/observabilidad/instrumentacion_trazas.md`) deben decir que no hay trazas y remitir a este ADR.
