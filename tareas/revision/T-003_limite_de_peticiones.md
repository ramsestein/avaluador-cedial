---
id: T-003
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Límite de peticiones, tiempo máximo por conexión y ningún otro origen"
controles: [CT-43, CT-38]
depende_de: [T-I01-04, T-002]
requisitos: [RNF-004, RNF-002]
origen: proyecto
peticion: P-001
---

# T-003 — Límite de peticiones, tiempo máximo por conexión y ningún otro origen

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
El servidor limita las escrituras y los intentos con credencial no válida por dirección de cliente (`429`, `LIM-429`, `Retry-After`), no retiene un hilo más de 30 s por una petición que no llega entera (`PET-408`) y ninguna respuesta habilita el uso desde otro origen (RS-07, RS-08 y RS-12 del modelo de amenazas).

## Cuándo se ejecuta
Después de `T-002` (el límite se comprueba antes de auditar) y de `T-I01-04`.

**Estado al crear esta tarea (2026-12-14, 22:29):** el límite (filas 1 a 11) ya está implementado, en los commits `32c80e5` (tests, en rojo) y `552385d` (código), anteriores a este fichero y a `T-I01-04`. Las filas 12 y 13 (tiempo máximo y origen) no están hechas. Falta su log.

**Pendiente de una respuesta:** el resumen no tiene RF, RNF ni CA para el límite de peticiones; lo piden el control CT-43 y el Estándar §7.3. Pregunta propuesta `Q-026` (log de `T-I01-01`). También la afectan `Q-022` (de dónde se toma la dirección del cliente) y `Q-023` (bloqueo permisivo o estricto).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-002.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `portal/serveix.py`, `tests/test_limits.py` (nuevo), `tests/servidor_de_prova.py`, `tests/test_metriques.py`, `tests/test_desplegament.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (RNF-004, RNF-002)
- `docs/specs/incrementos/I01/diseno_tecnico.md` §3, §5.3, §6 y §7
- `docs/specs/api/README.md` §5 y §6; `docs/specs/api/openapi.yaml` (respuesta `Limitado`)
- `docs/specs/seguridad/modelo_amenazas.md` (A-02, A-09, A-10, A-16; RS-07, RS-08, RS-12)
- Código: `portal/serveix.py` (`Peticio.canvia`, `Peticio.autoritzada`, `Peticio.handle_one_request`, `Servidor`)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | La escritura (`PUT` o `DELETE` bajo `/dades/`) que pasa del máximo de una dirección (300 por minuto) recibe `429`, `LIM-429` y `Retry-After`; no se hace y no se audita | — (RS-07; `Q-026`) | `tests/test_limits.py`: `test_the_write_after_the_last_allowed_is_refused_and_not_done` |
| 2 | La ventana es deslizante y `Retry-After` dice los segundos que faltan | — (RS-07) | `test_the_window_slides_and_the_answer_says_how_long_to_wait` |
| 3 | Una escritura rechazada por su contenido (`400`, `411`, `413`) también cuenta para el límite | — (RS-07) | `test_a_rejected_write_counts_too` |
| 4 | Las lecturas, `/salut` y `/metriques` no se limitan | — (RS-07) | `test_reading_is_never_limited` |
| 5 | Las diez primeras credenciales no válidas de una dirección en 5 minutos reciben `401`; las siguientes, `429` sin `WWW-Authenticate`. La credencial correcta entra durante el bloqueo, y una petición sin credencial recibe `401` y no cuenta. Solo se auditan los intentos que reciben `401` | — (RS-07; `Q-023`) | `test_after_too_many_failed_attempts_a_wrong_credential_is_refused` |
| 6 | Lo rechazado deja una línea `WARN` y suma en `cedial_peticions_limitades_total`, en `cedial_errors_total{codi="LIM-429"}` y, si era un intento de entrada, en `cedial_autenticacions_fallides_total` | — (RS-07) | `test_what_is_refused_is_counted_and_logged` |
| 7 | Cada dirección tiene su propia cuenta | — (RS-07; `Q-022`) | `test_each_address_has_its_own_count` |
| 8 | La espera son segundos enteros y nunca 0 mientras se rechaza | — (RS-07) | `test_the_wait_is_whole_seconds_and_never_zero_while_refused` |
| 9 | Una petición rechazada no alarga la espera | — (RS-07) | `test_what_is_refused_does_not_lengthen_the_wait` |
| 10 | La tabla de direcciones no pasa de su máximo: se recuerdan las últimas vistas | — (amenaza A-27) | `test_the_table_of_addresses_cannot_grow_without_bound` |
| 11 | Si no se indica otra cosa, el servicio usa los límites del diseño (300 en 60 s; 10 en 300 s) | — (RS-07) | `test_the_service_has_the_limits_of_the_design_unless_told_otherwise` |
| 12 | Una petición que no llega entera en el tiempo máximo (30 s por defecto) recibe `408` con `PET-408`, o se cierra si no ha llegado ni la primera línea; queda una línea `WARN`, no un `INT-500` | — (RS-12) | Por escribir (no está en `32c80e5` ni en `552385d`); nombre propuesto: `test_a_request_that_does_not_arrive_whole_is_closed_in_time` |
| 13 | Ninguna respuesta lleva `Access-Control-Allow-Origin`, tampoco a una petición con cabecera `Origin` | — (RS-08) | Por escribir (no está en `32c80e5` ni en `552385d`); nombre propuesto: `test_no_answer_lets_another_site_use_the_service` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] RS-07, RS-08 y RS-12 de `docs/specs/seguridad/modelo_amenazas.md` §6 se cumplen con sus tests.
- [ ] Evaluar el expediente sintético completo no alcanza el límite de escrituras.
- [ ] Funciona en Python 3.9 y 3.12 (el error de tiempo agotado de un `socket` no es `TimeoutError` en 3.9).
- [ ] `portal/serveix.py` sigue con cobertura ≥ 90 % (RNF-008).
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

**Cambio sensible** (autenticación, registros o datos del expediente): necesita además la revisión de otra persona (Estándar §7.6; `AGENTS.md` §4). Hoy no hay una segunda persona (riesgo R-010, Q-018).

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-003_20261214-2257.md`](../../docs/logs/T-003_20261214-2257.md) | Límite de peticiones, tiempo máximo por conexión y guarda del origen con test primero (rojos 32c80e5 y 18c153e, verdes 552385d y 645d45e): 17 pruebas. Propuesto, pendiente de aprobación; cambio sensible, falta segunda revisión. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
