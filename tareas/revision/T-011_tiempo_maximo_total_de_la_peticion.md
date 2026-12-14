---
id: T-011
fase: incremento
incremento: "01"
tipo: correccion
titulo: "Tiempo máximo total para recibir una petición"
controles: [CT-43]
depende_de: [T-I01-04, T-009]
requisitos: [RNF-004]
origen: auditoria
peticion: P-001
---

# T-011 — Tiempo máximo total para recibir una petición

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** hallazgo H-04 del dictamen [`docs/auditorias/T-I01-04.md`](../../docs/auditorias/T-I01-04.md) y pregunta `Q-052`. Es una tarea de corrección: el primer test reproduce el defecto.

## Objetivo
Una petición tiene 30 s en total para llegar entera (cabeceras y cuerpo). Hoy el tiempo máximo es de inactividad entre lecturas: quien envía un octeto cada pocos segundos retiene un hilo del servidor sin límite, y el catálogo de errores, el diseño (`diseno_tecnico.md` §5.3) y el criterio de RS-12 describen un tope total. Se construye el tope total, que es lo que dicen las specs; `Q-052` queda abierta para que el responsable lo confirme.

## Cuándo se ejecuta
Después de `T-009`: las dos cambian `portal/serveix.py`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-009.

## Alcance
- **Puede modificar:** `portal/serveix.py`, `tests/test_limits.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/auditorias/T-I01-04.md` (H-04) y `docs/PREGUNTAS.md` (`Q-052`)
- `docs/specs/seguridad/modelo_amenazas.md` (RS-12) y `docs/specs/incrementos/I01/diseno_tecnico.md` §5.3
- Código: `portal/serveix.py` (`Peticio.setup`, `Peticio.parse_request`, `Peticio.canvia`); `socketserver.StreamRequestHandler.setup` y `http.server.BaseHTTPRequestHandler.handle_one_request` de la biblioteca estándar

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | Unas cabeceras que llegan octeto a octeto, sin dejar de llegar, reciben `408` (`PET-408`) y cierre al cumplirse el tiempo máximo contado desde que se abre la conexión | H-04 de `T-I01-04` | `tests/test_limits.py`: `test_headers_that_arrive_drop_by_drop_do_not_hold_the_thread_past_the_limit` |
| 2 | Un cuerpo que llega octeto a octeto recibe `408` (`PET-408`) y cierre al cumplirse el tiempo máximo, y no se guarda nada | H-04 de `T-I01-04` | `test_a_file_that_arrives_drop_by_drop_does_not_hold_the_thread_past_the_limit` |
| 3 | El tope es solo para recibir. Una respuesta grande se envía por trozos y cada trozo tiene su tiempo máximo: una descarga lenta que no se para no se corta (hoy `sendall` cuenta el tiempo máximo para la respuesta entera, así que un fichero grande tendría que acabar de bajar en 30 s) | Visto al ejecutar esta tarea; no estaba en el dictamen | `test_a_large_file_is_sent_in_pieces_so_each_piece_has_its_own_time` y `test_the_limit_is_for_what_arrives_not_for_what_is_sent` (esta segunda solo puede fallar donde el sistema no guarda de una vez todo lo que se le da a enviar: en Linux; en Windows pasa antes y después) |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] H-04 de `docs/auditorias/T-I01-04.md` queda corregido con su test.
- [ ] Las pruebas del tiempo máximo que ya existían (`TempsMaximTests`) siguen pasando sin cambios.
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
| 2026-12-14 | [`T-011_20261214-2318.md`](../../docs/logs/T-011_20261214-2318.md) | Tope total de 30 s para recibir una petición (H-04 de T-I01-04) y envío de la respuesta por trozos. Rojo e42b1b0 (3 fallos), verde 9efc532 (21 de 21). Suite en copia limpia: 426 sin fallos. Sin verificar: Python 3.9, Linux, CI. Q-052 sigue abierta. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
