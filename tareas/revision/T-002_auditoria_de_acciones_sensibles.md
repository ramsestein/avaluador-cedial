---
id: T-002
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Auditoría de las acciones sensibles y verificación de la cadena"
controles: [CT-58]
depende_de: [T-I01-04, T-001]
requisitos: [RF-029, RNF-005, RNF-009, CA-029, RN-015]
origen: proyecto
peticion: P-001
---

# T-002 — Auditoría de las acciones sensibles y verificación de la cadena

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
Cada escritura, borrado, vaciado y autenticación fallida deja un registro encadenado por huellas en `<carpeta de datos>/.auditoria/registre.jsonl` y una copia en el log; una orden verifica la cadena; una acción que no puede auditarse no se hace (RF-029; riesgo R-011).

## Cuándo se ejecuta
Después de `T-001` (las dos cambian `portal/serveix.py` y esta añade dos métricas) y de `T-I01-04`.

**Estado al crear esta tarea (2026-12-14):** ya está implementada, en los commits `b1fc5e9` (tests, en rojo) y `9bdff5a` (código), anteriores a este fichero y a `T-I01-04`. La tabla de comportamientos describe lo implementado y cita sus pruebas reales. Falta su log.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-001.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `portal/auditoria.py` (nuevo), `portal/serveix.py`, `tests/test_auditoria.py`, `tests/test_metriques.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (RF-029, RNF-005, RNF-009, CA-029, R-011)
- `docs/specs/incrementos/I01/diseno_tecnico.md` §3, §5.2, §6 y §7
- `docs/specs/modelo_datos.md` §3.2; `docs/specs/observabilidad.md` §7
- `docs/specs/seguridad/modelo_amenazas.md` (A-04, A-11, A-12; RS-04, RS-06)
- Código: `portal/serveix.py` (`Peticio.canvia`, `Magatzem`, `Registre`, `Metriques`)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | Guardar, quitar, vaciar y un intento con credencial no válida dejan un registro con quién, qué, cuándo y sobre qué | CA-029 | `tests/test_auditoria.py`: `test_each_sensitive_action_leaves_who_what_when_and_on_what` |
| 2 | Cada registro lleva la huella del anterior | CA-029 | `test_each_record_carries_the_fingerprint_of_the_one_before` |
| 3 | Alterar, quitar o mover un registro rompe la cadena, y la verificación termina con código 1 | CA-029 | `test_a_record_changed_removed_or_moved_breaks_the_chain` |
| 4 | `python portal/auditoria.py verifica <carpeta>` dice cuántos registros hay y la última huella | CA-029 | `test_the_verification_says_how_many_records_and_the_last_fingerprint` |
| 5 | Ningún registro contiene lo guardado ni una credencial | CA-029 | `test_no_record_holds_what_was_stored_nor_any_credential` |
| 6 | Una escritura rechazada (`411`, `413`, `400`) queda registrada como error | CA-029 | `test_a_write_that_is_rejected_is_recorded_as_an_error` |
| 7 | Leer, y pedir sin credencial, no dejan registro | CA-029 | `test_reading_and_asking_without_a_credential_leave_no_record` |
| 8 | Lo que no se puede registrar no se hace: `500`, `AUD-500`, y el expediente queda como estaba | CA-029 | `test_what_cannot_be_recorded_is_not_done` |
| 9 | Una escritura que falla después de registrarse recibe un segundo registro que lo dice | CA-029 | `test_a_write_that_fails_after_its_record_gets_a_second_record_that_says_so` |
| 10 | Un servidor que vuelve a arrancar continúa la cadena | CA-029 | `test_a_server_that_starts_again_continues_the_chain` |
| 11 | El servicio no arranca sobre un registro que no puede continuar (`ENG-001`) | CA-029 | `test_the_service_does_not_start_over_a_record_it_cannot_continue` |
| 12 | La carpeta de auditoría no se sirve, no se escribe por HTTP y «vaciar» no la toca | CA-029 | `test_the_audit_folder_is_out_of_reach_of_the_api` |
| 13 | Cada registro es también una línea del log, marcada `"audit": true`, sin la dirección de quien se conecta | CA-029 | `test_each_record_is_also_a_line_of_the_log_marked_as_audit` |
| 14 | Las métricas dicen cuántos registros hay (`cedial_auditoria_registres`) | CA-029 | `test_the_metrics_say_how_many_records_there_are` |
| 15 | Un log que no se puede escribir se dice por la salida de errores y se cuenta (`cedial_errors_registre_total`) | CA-029 | `test_a_log_that_cannot_be_written_is_said_and_counted` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] Cada acción sensible deja una entrada de auditoría con su actor, y alterar una entrada anterior se detecta (CA-029).
- [ ] Ningún registro contiene credenciales ni el contenido de los ficheros (CA-029, RNF-005).
- [ ] La dirección de quien se conecta queda solo en el fichero de auditoría, nunca en el log (`AGENTS.md` §17; pregunta propuesta `Q-022`).
- [ ] `portal/serveix.py` sigue con cobertura ≥ 90 % (RNF-008).
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
python portal/auditoria.py verifica <carpeta de datos de una prueba>
```

**Cambio sensible** (autenticación, registros o datos del expediente): necesita además la revisión de otra persona (Estándar §7.6; `AGENTS.md` §4). Hoy no hay una segunda persona (riesgo R-010, Q-018).

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-002_20261214-2257.md`](../../docs/logs/T-002_20261214-2257.md) | Auditoría encadenada de las acciones sensibles con test primero (rojo b1fc5e9, verde 9bdff5a): 15 pruebas. Propuesto, pendiente de aprobación; cambio sensible, falta segunda revisión. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
