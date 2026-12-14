# Instrumentación de trazas — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-03`, petición `P-001`). Controla `CT-54`.
> **Código descrito:** commit `5c089f8`. Toda cita es `ruta:líneas @ 5c089f8`.
> Diseño de referencia: `docs/specs/observabilidad.md` §3 y ADR-008 (propone `N/A` para las trazas distribuidas).

## 1. Qué hay: identificadores de correlación en el registro

No hay trazas distribuidas, ni tramos (`span`), ni exportación a un recolector. **Hay dos identificadores por petición**, que salen en el registro, en la auditoría y en la respuesta.

| Identificador | De dónde sale | Dónde aparece | Cita |
|---|---|---|---|
| `trace_id` | Si llega la cabecera `traceparent` (W3C Trace Context) válida, su identificador de traza (32 hexadecimales); si no, uno nuevo de 32 hexadecimales (`secrets.token_hex(16)`) | Campo `trace_id` de cada línea del registro | `portal/serveix.py:172` (patrón), `:800`, `:826-828`, `:316` |
| `correlation_id` | Si llega `X-Correlation-ID` y cumple `[A-Za-z0-9._-]{8,64}`, ese valor; si no, igual al `trace_id` (el de `traceparent` si lo había) | Campo `correlation_id` de cada línea; campo `correlation_id` de cada registro de auditoría; cabecera `X-Correlation-ID` de **toda** respuesta | `:170`, `:800`, `:829-831`, `:315`, `:852` (`end_headers`) |
| Identificador del proceso | `secrets.token_hex(16)` al crear el `Registre` | `correlation_id` y `trace_id` de las líneas que no son de una petición (arranque, parada, conexión rota) | `:302-303`, `:315-316` |

Reglas de aceptación: un valor que no cumple el patrón se sustituye en silencio por uno generado; un `traceparent` con versión `ff` o identificadores a cero no se acepta (`:172`). Cualquiera puede fijar los dos valores: son una ayuda para seguir una petición, no una prueba de origen. Pruebas: `tests/test_observabilitat.py:137` (correlación del llamante o nueva, y siempre devuelta) y `:154` (traza del intermediario o nueva).

## 2. Qué no hay (y por qué)

| Elemento | Estado |
|---|---|
| Identificador de tramo (`span_id`), tramos padre e hijo | **No encontrado en el código ni en specs** |
| Propagación del contexto a otros servicios | No aplica: el servidor no llama a ningún otro servicio (`portal/serveix.py:25`) y no reenvía `traceparent` ni `X-Correlation-ID` a nadie |
| Procesos asíncronos y colas | No hay: un proceso, hilos por conexión (`ThreadingHTTPServer`, `portal/serveix.py:1161-1162`) |
| Exportación (OTLP u otra) a un recolector | **No encontrado en el código ni en specs** |
| Instrumentación en las páginas | **No encontrada.** Las páginas no envían `X-Correlation-ID` ni `traceparent`; cada petición del navegador recibe uno nuevo (búsqueda de `Correlation` en `motor/`, `formulari/` y `revisor/` a `5c089f8`: sin resultados) |
| El cálculo del motor | Ocurre en el navegador (ADR-005) y el servidor no lo ve. Su trazabilidad es de contenido: cada resultado lleva las huellas de la entrada, del paquete y del código (`motor_cedial/m00.py:49-50`, `docs/specs/observabilidad.md` §3) |

Con un solo proceso que no llama a nadie, una petición es una traza de un solo tramo y la línea del registro ya lleva operación, duración, resultado e identificadores (ADR-008). Propuesta del diseño: `N/A` para `CT-54`.

## 3. Operaciones críticas y errores correlacionables

| Operación | Cómo se correlaciona | Cita |
|---|---|---|
| Guardar, quitar o vaciar el expediente | La línea de la petición (`carpetes.desa`, `carpetes.treu`, `carpetes.buida`), la copia del registro de auditoría en el log y el registro del fichero de auditoría llevan el **mismo** `correlation_id` | `portal/serveix.py:886-896`, `:960`, `:1114` |
| Error (cualquier código de `ERRORS`) | `X-Error-Code` en la respuesta, `error_code` en la línea y `X-Correlation-ID` en la respuesta permiten buscar la línea y su `detail` | `:937`, `:852`, `:913` |
| Copia y restauración | `portal/copia.py` envía su propio `X-Correlation-ID`, así que una copia se sigue en el log del servicio | `portal/copia.py:218` |
| Prueba de humo | Cada petición lleva `fum-<prueba>-<número>`; la primera línea de la salida dice el de la prueba | `portal/fum.py:34-35`, `:240` |
| Fallo de auditoría | Línea de error por la salida de errores con el mismo identificador y `error_code: AUD-500` | `portal/serveix.py:953-972` |

## 4. Traza de ejemplo (evidencia)

Servidor local de esta tarea (datos ficticios, sin credencial). Una petición `PUT /dades/M05/entrada.json` con `X-Correlation-ID: prova-doc-0001` y `traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01` dejó **tres** huellas con el mismo `correlation_id` y el mismo `trace_id`. Líneas literales (el tercer registro es el fichero de auditoría, ordenado alfabéticamente por la forma canónica del JSON):

```json
{"timestamp": "2026-12-14T15:38:32.507Z", "level": "INFO", "service": "avaluador-cedial", "environment": "validacio", "version": "exemple-1", "message": "Auditoria: desa M05/entrada.json (ok).", "correlation_id": "prova-doc-0001", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "operation": "auditoria", "audit": true, "status": 200, "n": 1, "accio": "desa", "recurs": "M05/entrada.json", "resultat": "ok", "despres_sha256": "015abd7f5cc57a2dd94b7590f04ad8084273905ee33ec5cebeae62276a97f862", "mida": 7, "anterior": "0000000000000000000000000000000000000000000000000000000000000000", "empremta": "f49264677f5fc708b01b43ed6d00ee6087f807d2b5b4cd3b222cff5b5b9c7dbe"}
{"timestamp": "2026-12-14T15:38:32.507Z", "level": "INFO", "service": "avaluador-cedial", "environment": "validacio", "version": "exemple-1", "message": "PUT /dades/M05/entrada.json 200", "correlation_id": "prova-doc-0001", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "operation": "carpetes.desa", "method": "PUT", "path": "/dades/M05/entrada.json", "status": 200, "duration_ms": 3.4, "bytes": 6}
{"abans_sha256":null,"accio":"desa","actor":"anonim","anterior":"0000…0000","correlation_id":"prova-doc-0001","despres_sha256":"015abd7f…","empremta":"f4926467…","estat":200,"mida":7,"n":1,"origen":"127.0.0.1","recurs":"M05/entrada.json","resultat":"ok","timestamp":"2026-12-14T15:38:32.507Z"}
```

(La tercera línea se ha abreviado con `…` en las huellas; las completas son las de la primera.) Esto es la evidencia de correlación entre petición, log y auditoría; **no es una traza distribuida** y no hay captura de un visor de trazas porque no existe ninguno.

## 5. Estado de `CT-54`

**`N/A` propuesto** (lo aprueba el responsable del proyecto): trazas distribuidas con propagación de contexto entre componentes y procesos asíncronos. Justificación: un solo proceso, sin llamadas a otros servicios ni procesos asíncronos (ADR-008; `portal/serveix.py:25`). Sí está implementada y probada la correlación por petición (`correlation_id`, `trace_id`, `X-Correlation-ID`, `traceparent`), que cubre «errores correlacionables» y «operaciones críticas trazables» del Checklist §7.2.

Condición para reabrirlo: si un día hay un proxy que inyecte `traceparent` o un segundo servicio, el `trace_id` ya se acepta y se conserva; faltaría reenviarlo y emitir tramos. No hay nada de eso hoy.

La fila actual de `CT-54` en el checklist («N/A propuesto, no hay servicio») debe sustituirse por esta justificación, que es la correcta.
