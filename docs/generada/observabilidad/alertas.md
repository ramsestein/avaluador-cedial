# Alertas — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-03`, petición `P-001`). Controla `CT-57`.
> **Código descrito:** commit `5c089f8`. Toda cita es `ruta:líneas @ 5c089f8`.
> Diseño de referencia: `docs/specs/observabilidad.md` §6 y ADR-008. Sin plataforma externa de monitorización (ADR-008).

## 1. Qué existe hoy

**No hay ninguna alerta configurada ni evaluada.** El servicio produce las señales (métricas, log, auditoría, salud), pero nadie las consulta de forma continua: no hay flujo de vigilancia en `.github/workflows/` (los cinco flujos son `tests`, `qualitat`, `codeql`, `portal` y `desplegament`; el último solo se lanza a mano) ni sistema de alertas en el repositorio. Es la parte más débil del diseño y así lo dice el propio diseño (`docs/specs/observabilidad.md` §6.1; ADR-008, «Sin sistema de alertas»; riesgo R-015; `Q-024`). **No encontrado en el código ni en specs**: ningún umbral codificado, ninguna regla, ninguna prueba de alertas.

Lo que existe son las **señales** y las comprobaciones que una persona puede ejecutar:

| Mecanismo | Qué detecta | Cita |
|---|---|---|
| `GET /salut` | `200 ok`, o `503` `SAL-503` si falta una carpeta del expediente o no se puede escribir en ellas (comprobación con memoria de 5 s) | `portal/serveix.py:588-590`, `:1019-1024`, `:226` |
| Comprobación de salud de la plataforma sobre `/salut` | Lo que Sliplane haga con un fallo (reinicio, aviso, a quién): **no verificado** | `portal/README.md:91` |
| `python portal/fum.py <servicio> [--escriu] [--exigeix-moduls N]` | Nueve comprobaciones: salud, acceso (avisa si el sitio está abierto), página principal, cabeceras, carpetas, ficheros del motor, módulos evaluados, ciclo de escritura, métricas | `portal/fum.py:1-40` |
| Flujo manual «Verifica el desplegament» | Lanza `fum.py` contra una dirección; falla si una comprobación falla | `.github/workflows/desplegament.yml:1-52` |
| `python portal/auditoria.py verifica <carpeta>` | Código 1 si la cadena de auditoría no es íntegra | `portal/auditoria.py:218-232` |

## 2. Quién evalúa y quién responde

| Vía | Descripción | Estado |
|---|---|---|
| 1. La plataforma | Comprobación de salud de Sliplane sobre `/salut`; avisos de Sliplane | **No verificado**: el servicio no existe |
| 2. Vigilancia programada | Flujo de GitHub Actions que, en horario laboral, ejecuta `portal/fum.py`, lee `/metriques` y compara con los umbrales; si algo falla, el flujo falla y GitHub avisa al propietario del repositorio. Necesita la dirección y la credencial del entorno como secretos del repositorio | **Sin construir** (`Q-024`, fase 9) |
| 3. Revisión manual semanal | De la auditoría (`auditoria.py verifica`) y de las métricas, mientras no exista la vía 2 | Propuesta, sin responsable que lo haya aceptado |

**Responsable de responder en todos los casos:** `ramsestein`, responsable de operación (resumen §13, «Responsable de responder a alertas», propuesta P-001). **Canal y escalado:** incidencias del repositorio en GitHub, escalado a `ramsestein` (resumen §13). Horario del servicio: lunes a viernes de 8:00 a 18:00, hora de Barcelona; SLO 99 % mensual en ese horario (resumen §13). El procedimiento de cada alerta está en un runbook de `docs/generada/runbooks/` (`T-F10-01`, propuesto y pendiente de aprobación), enlazado en la última columna de §3; el mapa y el manual de operación están en [`../manual_operacion.md`](../manual_operacion.md) §10. `AL-04` y `AL-05` no tienen runbook propio y remiten al §9 del manual.

## 3. Catálogo propuesto con su implementación localizada

Los umbrales son los del diseño (`docs/specs/observabilidad.md` §6.2). «Señal» es lo que el código ya produce; «Evaluación» es lo que falta.

| ID | Tipo | Condición y umbral | Gravedad | Señal implementada | Prueba de la señal | Evaluación | Runbook |
|---|---|---|---|---|---|---|---|
| AL-01 | Operativa | `/salut` no responde 200 en dos comprobaciones seguidas | Crítica | `/salut` (`portal/serveix.py:1019-1024`); `portal/fum.py:287` | `tests/test_observabilitat.py:300` | Sliplane (no verificado) y vía 2 (sin construir) | [servicio_no_responde](../runbooks/servicio_no_responde.md) |
| AL-02 | Operativa | `/salut` responde 503 (`SAL-503`) | Crítica | `portal/serveix.py:1022-1023`, `:187` | `tests/test_observabilitat.py:551` | Ídem | [salut_falla](../runbooks/salut_falla.md) |
| AL-03 | Operativa | Alguna respuesta 5xx (`DAD-500`, `INT-500`, `AUD-500`) en 15 min | Alta | `cedial_errors_total`, `cedial_peticions_total{estat=~"5.."}` (`portal/serveix.py:474-479`, `:459-467`) | `tests/test_metriques.py:69`, `:105` | Vía 2 (sin construir) | [errores_5xx](../runbooks/errores_5xx.md) |
| AL-04 | Operativa | Menos del 95 % de las peticiones por debajo de 0,5 s durante 15 min | Media | `cedial_durada_segons` (`portal/serveix.py:468-473`) | `tests/test_metriques.py:91` | Vía 2 | Sin runbook propio: [manual §9](../manual_operacion.md) |
| AL-05 | Operativa | CPU o memoria > 80 % durante 15 min | Media | **No encontrado**: el proceso no las mide | — | Vía 1; **no verificado** qué ofrece el plan | Sin runbook propio: [manual §9](../manual_operacion.md) |
| AL-06 | Operativa | Volumen > 80 %, o `cedial_auditoria_registres` > 100 000 | Media | `cedial_auditoria_registres` (`portal/serveix.py:510-516`); el uso del volumen, no | `tests/test_auditoria.py:313` | Vías 1 y 2 | [disco_o_volumen_lleno](../runbooks/disco_o_volumen_lleno.md), [auditoria_revisar_y_rotar](../runbooks/auditoria_revisar_y_rotar.md) |
| AL-07 | Operativa | `cedial_errors_registre_total` > 0 | Alta | `portal/serveix.py:501-509`; línea `REG-001` o `AUD-500` por la salida de errores (`:328-354`, `:964-971`) | `tests/test_auditoria.py:322` | Vía 2 | [disco_o_volumen_lleno](../runbooks/disco_o_volumen_lleno.md) |
| AL-08 | Negocio | Tras un despliegue, `cedial_moduls_avaluats` < 19 después de evaluar el expediente sintético | Alta | `portal/serveix.py:525-530`; `fum.py --exigeix-moduls 19` (`portal/fum.py:415`) | `tests/test_fum.py` | Manual con `fum.py` (flujo «Verifica el desplegament») | [motor_no_carga](../runbooks/motor_no_carga.md) |
| AL-09 | Seguridad | 10 o más autenticaciones fallidas en 5 min | Alta | `cedial_autenticacions_fallides_total` (`portal/serveix.py:489-494`); registros `autenticacio_fallida` en la auditoría (`:990-991`); el propio servicio frena a 10 intentos por 5 min y dirección (`:209`, `:985-988`) | `tests/test_metriques.py:194`, `tests/test_limits.py:100` | Vía 2 | [autenticaciones_fallidas](../runbooks/autenticaciones_fallidas.md) |
| AL-10 | Seguridad | `cedial_peticions_limitades_total` aumenta; vigilar a la vez `cedial_errors_total{codi="PET-408"}` (diseño: `docs/specs/observabilidad.md:209 @ e8d12cc`) | Media | `portal/serveix.py:495-500`; `PET-408`: `:191`, `:870-872`, métrica `:425-427`, `:475-478` | `tests/test_limits.py:119`; `PET-408`: `tests/test_limits.py:225-237` | Vía 2 | [limite_escrituras_429](../runbooks/limite_escrituras_429.md) |
| AL-11 | Seguridad | Vaciado del expediente (`accio: buida`) | Informativa | Registro de auditoría y línea de log con `"audit": true` (`portal/serveix.py:1114`, `:1125`, `:885-896`) | `tests/test_auditoria.py:67` | Revisión manual de la auditoría (vía 3) | [restaurar_expediente](../runbooks/restaurar_expediente.md) |
| AL-12 | Seguridad | `auditoria.py verifica` termina con 1, o la última huella no coincide con la guardada fuera | Crítica | `portal/auditoria.py:218-232` | `tests/test_auditoria.py:128`, `:155` | Vía 3 (manual) | [auditoria_revisar_y_rotar](../runbooks/auditoria_revisar_y_rotar.md) |
| AL-13 | Seguridad | `cedial_engegat_segons` baja sin despliegue; la línea de arranque da `audit_records` menor que el último conocido (diseño: `docs/specs/observabilidad.md:212 @ e8d12cc`) | Media | `portal/serveix.py:453-458`; línea `servei.engega` (`:1233`), campo `audit_records` (`:1241`) | `tests/test_metriques.py:156`; el campo `audit_records` de la línea de arranque no tiene prueba propia | Vía 2 | [servicio_no_responde](../runbooks/servicio_no_responde.md) |
| AL-14 | Seguridad | El servicio de validación arranca con acceso abierto (`access: obert`) o `fum.py` entra sin credencial | Alta | Campo `access` de la línea de arranque (`portal/serveix.py:1232-1241`); comprobación «Accés» de `fum.py` (`portal/fum.py:325`; avisa y no falla) | `tests/test_observabilitat.py:378`, `tests/test_fum.py` | Manual con `fum.py` | [cambiar_contrasena](../runbooks/cambiar_contrasena.md) |

Conclusión del cruce: **las 14 alertas tienen su condición de diseño; 13 tienen señal implementada y probada (AL-05 no, depende de la plataforma); ninguna tiene evaluador automático** salvo lo que Sliplane haga con `/salut`, que no se ha verificado.

Cobertura de seguridad (Estándar §7.7), según el diseño: repetición de fallos de autenticación (AL-09), patrones anómalos (AL-10, AL-13), cambios no autorizados (AL-11, AL-12) y caída de controles (AL-07, AL-14). No aplican «escalada de privilegios» ni «cambios de permisos»: no hay permisos (ADR-006).

## 4. Procedimiento para probar las alertas (evidencia pendiente)

El Checklist §7.4 exige «alertas probadas». Hoy solo están probadas las señales (columna «Prueba de la señal»). Probar la alerta de extremo a extremo exige que exista el evaluador. Procedimiento propuesto contra un servidor local o, después, contra el entorno de validación, sin tocar el expediente de nadie:

| Alerta | Cómo provocarla | Qué debe ocurrir |
|---|---|---|
| AL-01, AL-02 | Parar el proceso; o quitar los permisos de escritura de la carpeta de datos | `/salut` sin respuesta, o `503` con `error_code: SAL-503` en el log |
| AL-03 | Provocar un fallo de escritura (carpeta no escribible) y hacer un `PUT` | Respuesta 500 `DAD-500`; `cedial_errors_total{codi="DAD-500"}` sube |
| AL-09 | Enviar una credencial errónea 11 veces en 5 min | `cedial_autenticacions_fallides_total` sube; los diez primeros reciben `401` y se cuentan, el undécimo recibe `429` `LIM-429` (`portal/serveix.py:209`, `:376-386`, `:984-988`) |
| AL-10 | Superar `CEDIAL_ESCRIPTURES_PER_MINUT`; para `PET-408`, enviar la primera línea de una petición y no terminarla | `cedial_peticions_limitades_total` sube; `cedial_errors_total{codi="PET-408"}` sube (`tests/test_limits.py:225-237`) |
| AL-11 | `DELETE /dades/` | Registro `buida` en la auditoría |
| AL-12 | Alterar una línea del fichero de auditoría y ejecutar `verifica` | Código de salida 1 |
| AL-14 | Arrancar sin `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` | `access: obert` en la línea de arranque; aviso de `fum.py` |

**Ejecutado en esta tarea:** AL-12 (se alteró una copia de un fichero de auditoría de prueba: `verifica` acabó con código 1 y «La línia 1 del registre d’auditoria no és un registre sencer o s’ha canviat») y AL-14 (la línea de arranque real dice `"access": "obert"`). No ejecutados: el resto; las señales las cubren las pruebas de la tabla.

## 5. Estado de `CT-57`

**`PENDING`.** Hay diseño completo (14 alertas con umbral, gravedad, responsable y canal), señales implementadas y probadas, y comprobaciones manuales. No hay evaluador continuo ni alertas probadas de extremo a extremo.

Cómo se cierra, y de quién depende:

1. **Responsable técnico:** responder `Q-024` (vigilancia programada con un flujo de GitHub Actions) y `Q-042` (requisitos de alertas que faltan en el resumen).
2. **Responsable (propietario del repositorio):** crear los secretos de dirección y credencial del entorno en GitHub. Nadie más puede hacerlo.
3. **Responsable de operación:** tras el primer despliegue, anotar qué avisos y qué métricas de recursos ofrece Sliplane (AL-01, AL-02, AL-05, AL-06) y ejecutar el procedimiento de §4.
4. Si el responsable decide que un entorno de validación con datos ficticios se vigila a mano, la propuesta es `N/A` con esa justificación y las comprobaciones de §1 como sustituto.

La fila actual del checklist («N/A propuesto, no hay alertas») no dice por qué ni ofrece el diseño; este documento la sustituye.
