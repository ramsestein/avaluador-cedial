---
id: T-009
fase: incremento
incremento: "01"
tipo: correccion
titulo: "Endurecimiento del servidor: entradas mal formadas, salud que prueba la escritura y campos del log acotados"
controles: [CT-17, CT-43]
depende_de: [T-I01-04, T-003]
requisitos: [RNF-004, RNF-009, RNF-010]
origen: auditoria
peticion: P-001
---

# T-009 — Endurecimiento del servidor: entradas mal formadas, salud que prueba la escritura y campos del log acotados

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** hallazgos del dictamen [`docs/auditorias/T-F04-07.md`](../../docs/auditorias/T-F04-07.md) §4. Es una tarea de corrección: el primer test reproduce el defecto.

## Objetivo
Ninguna petición mal formada termina en `INT-500`; `/salut` detecta que el expediente no se puede escribir aunque la carpeta exista; y ningún campo de una línea de log crece sin límite por lo que envía el cliente. Corrige H-04, H-14, H-15 y H-16 de la auditoría `T-F04-07` (H-05, el tiempo máximo por conexión, lo cierra `T-003`).

## Cuándo se ejecuta
Después de `T-003`: las dos cambian `portal/serveix.py` y van una detrás de otra.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-003.

## Alcance
- **Puede modificar:** `portal/serveix.py`, `tests/test_observabilitat.py`, `tests/test_desplegament.py`, `tests/test_metriques.py`, `tests/servidor_de_prova.py`, `portal/README.md` (solo la frase sobre `/salut`, H-21)
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/auditorias/T-F04-07.md` §4 (H-04, H-14, H-15, H-16, H-21)
- `docs/RESUMEN_PROYECTO.md` (RNF-004, RNF-009, RNF-010)
- `docs/specs/api/README.md` (catálogo de errores) y `docs/specs/observabilidad.md` (campos del log y salud)
- Código: `portal/serveix.py` (`Peticio.parse_request`, `Peticio.cos`, `Peticio.salut`, `Registre.linia`)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | Un `Content-Length` que no son de 1 a 10 cifras ASCII (cifras de otro alfabeto, signo, espacios, miles de cifras) recibe `400` con `PET-400`; nunca `INT-500` | H-04 | `tests/test_observabilitat.py`: `test_a_length_that_is_not_plain_digits_is_refused_and_is_not_an_internal_error` |
| 2 | Una dirección que no se puede descomponer (corchetes mal formados) recibe `400` con `PET-400`; nunca `INT-500` | H-04 | `test_an_address_that_cannot_be_read_is_refused_and_is_not_an_internal_error` |
| 3 | `/salut` escribe y borra un fichero de comprobación en la carpeta del expediente (con memoria de unos segundos, para no escribir en cada consulta): si no se puede, `503` con `SAL-503` y `storage: error` | H-14 | `test_health_notices_a_folder_that_exists_but_cannot_be_written` |
| 4 | El fichero de comprobación de `/salut` no aparece en el estado del expediente ni cuenta como fichero del expediente, y no se audita | H-14 | `test_the_health_probe_leaves_nothing_in_the_expedient` |
| 5 | Los campos `method` y `detail` de una línea de log se recortan a una longitud máxima; el resto de la línea no cambia | H-15 | `test_what_the_client_sends_cannot_make_a_log_line_grow_without_bound` |
| 6 | Las respuestas `PET-400` (petición ilegible), `PET-414` (dirección demasiado larga) y `PET-431` (cabeceras demasiado grandes) tienen su prueba: estado, código y línea `WARN` | H-16 | `test_an_unreadable_request_has_its_own_code`, `test_an_address_too_long_has_its_own_code`, `test_headers_too_big_have_their_own_code` |
| 7 | `portal/README.md` dice que `/salut` puede responder `503` | H-21 | Sin test: es documentación |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] H-04, H-14, H-15 y H-16 de `docs/auditorias/T-F04-07.md` quedan corregidos, cada uno con su test.
- [ ] Funciona en Python 3.9 y 3.12.
- [ ] `portal/serveix.py` sigue con cobertura ≥ 90 % (RNF-008).
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

**Cambio sensible** (registros y datos del expediente): necesita además la revisión de otra persona (Estándar §7.6; `AGENTS.md` §4). Hoy no hay una segunda persona (riesgo R-010, Q-018).

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-009_20261214-2257.md`](../../docs/logs/T-009_20261214-2257.md) | Corrección de H-04, H-14, H-15, H-16 y H-21 de la auditoría T-F04-07 con test primero (rojo 334b08e, verde 037db92): 9 pruebas. Propuesto, pendiente de aprobación; cambio sensible, falta segunda revisión. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
