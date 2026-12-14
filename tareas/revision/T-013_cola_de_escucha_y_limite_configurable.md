---
id: T-013
fase: incremento
incremento: "01"
tipo: correccion
titulo: "Cola de escucha del servidor y límite de escrituras configurable"
controles: [CT-38, CT-43]
depende_de: [T-I01-04, T-007, T-010, T-011]
requisitos: [RNF-001, RNF-003, RNF-004]
origen: auditoria
peticion: P-001
---

# T-013 — Cola de escucha del servidor y límite de escrituras configurable

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** los dos hallazgos de las medidas de `T-007` ([`docs/logs/T-007_20261214-2332.md`](../../docs/logs/T-007_20261214-2332.md)) y preguntas `Q-068` y `Q-070`. Es una tarea de corrección: el primer test reproduce el defecto.

## Objetivo
Dos correcciones pequeñas que salen de las medidas de rendimiento. Primera: el servidor hereda una cola de escucha de 5 conexiones; con 20 clientes a la vez hay conexiones que esperan hasta 1 s a ser aceptadas y con 100 se rechazan, sin que el servidor lo registre. Se pide al sistema una cola de 128. Segunda: una evaluación completa del expediente son 76 escrituras y el límite es de 300 por minuto y dirección, fijo en el código; si la plataforma presenta a todos los usuarios con la misma dirección (`Q-022`), cuatro evaluaciones en el mismo minuto frenan al resto. El límite pasa a poder configurarse con una variable de entorno, **sin cambiar su valor por defecto**: subirlo o no es decisión del responsable (`Q-070`).

## Cuándo se ejecuta
Después de `T-010` (que toca `.env.example` y la prueba que lo compara con el código) y de `T-011` (que toca `portal/serveix.py`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-007, T-010, T-011.

## Alcance
- **Puede modificar:** `portal/serveix.py`, `tests/test_limits.py`, `.env.example`, `portal/README.md`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/logs/T-007_20261214-2332.md` (hallazgos 1 y 2, y §5) y `docs/PREGUNTAS.md` (`Q-022`, `Q-068`, `Q-070`)
- `docs/RESUMEN_PROYECTO.md` (RNF-001, RNF-003, RNF-004) y `docs/specs/incrementos/I01/diseno_tecnico.md` §5.3
- Código: `portal/serveix.py` (`Servidor`, `Limit`, `LIMIT_ESCRIPTURES`, `port_de`, `main`); `socketserver.TCPServer.request_queue_size` de la biblioteca estándar

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | El servidor acepta 60 conexiones que llegan a la vez antes de que atienda ninguna (cola de escucha de 128) | Hallazgo 1 de `T-007`; `Q-068` | `tests/test_limits.py`: `test_sixty_connections_at_once_are_not_refused` |
| 2 | `CEDIAL_ESCRIPTURES_PER_MINUT` fija cuántas escrituras por minuto puede hacer cada dirección; sin la variable, las 300 del diseño | Hallazgo 2 de `T-007`; `Q-070` | `test_the_write_limit_can_be_set_from_the_environment`, `test_a_service_started_with_the_variable_brakes_at_that_number` y `test_without_the_variable_the_write_limit_is_the_one_of_the_design` |
| 3 | Un valor que no es un entero entre 1 y 100000 impide arrancar, con un mensaje que nombra la variable (como `PORT`) | — | `test_a_write_limit_that_is_not_a_number_stops_the_service_from_starting` |
| 4 | Un puerto escrito con cifras que no son un número (`PORT=²`) se rechaza con el mensaje de siempre, no con una traza (`str.isdigit` lo acepta e `int` no) | Visto al ejecutar esta tarea | `test_a_port_written_with_digits_that_are_not_a_number_is_refused_cleanly` |
| 5 | `.env.example` y `portal/README.md` describen la variable | — | Sin test propio: lo vigila la prueba de `T-010` que compara `.env.example` con el código, si existe; si no, es documentación |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] Los dos hallazgos de `T-007` quedan corregidos, cada uno con su test en rojo antes.
- [ ] El valor por defecto del límite no cambia (300 por minuto): las pruebas de `T-003` siguen pasando sin cambios.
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
| 2026-12-14 | [`T-013_20261214-2345.md`](../../docs/logs/T-013_20261214-2345.md) | Cola de escucha de 128 y límite de escrituras configurable con CEDIAL_ESCRIPTURES_PER_MINUT (por defecto sigue en 300). Rojo fc1e5fa (1 fallo, 12 errores), verde f75e6c3 (27 de 27); batería completa 537 en verde. Sin verificar: Python 3.9, Linux, CI. Q-070 sigue abierta. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
