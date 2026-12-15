---
id: T-001
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Métricas del servicio en /metriques"
controles: [CT-55]
depende_de: [T-I01-04]
requisitos: [RF-029, RNF-002, RNF-009, CA-029, KPI-01, KPI-03]
origen: proyecto
peticion: P-001
---

# T-001 — Métricas del servicio en /metriques

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
El servidor publica en `GET /metriques`, en el formato de texto de Prometheus, cuánto tráfico atiende, cuánto tarda, qué errores da, cuántas escrituras y fallos de credencial ha habido y cuántos ficheros y módulos evaluados hay en el expediente (RF-029; KPI-01, KPI-03).

## Cuándo se ejecuta
Tras la base de log, errores y salud (`T-F04-03`), sobre la que se apoya, y la auditoría de diseño y plan del incremento (`T-I01-04`).

**Estado al crear esta tarea (2026-12-14):** ya está implementada, en los commits `c5676e1` (tests, en rojo) y `77d3cf3` (código), anteriores a este fichero y a `T-I01-04`. La tabla de comportamientos describe lo implementado y cita sus pruebas reales. Falta su log.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `portal/serveix.py`, `tests/test_metriques.py`, `tests/servidor_de_prova.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (RF-029, RNF-002, RNF-009, CA-029, KPI-01, KPI-03)
- `docs/specs/incrementos/I01/diseno_tecnico.md` §5.1 y §7
- `docs/specs/observabilidad.md` §4
- `docs/specs/api/README.md` §5; `docs/specs/api/openapi.yaml` (`/metriques`)
- Código: `portal/serveix.py` (`Registre`, `Peticio.anota`, `Magatzem`)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | Cada respuesta se cuenta por método y estado (`cedial_peticions_total`) | CA-029 | `tests/test_metriques.py`: `test_every_answer_is_counted_by_method_and_status` |
| 2 | La duración de cada respuesta va a un histograma con cubos 0,05 … 2,5 s y +Inf (`cedial_durada_segons`) | CA-029 | `test_the_time_each_answer_takes_is_a_histogram` |
| 3 | Los errores se cuentan por su código del catálogo (`cedial_errors_total`) | CA-029 | `test_errors_are_counted_by_their_code` |
| 4 | Las escrituras se cuentan por operación, y se publican los ficheros que hay y los módulos con resultado (`cedial_escriptures_total`, `cedial_fitxers_expedient`, `cedial_moduls_avaluats`) | CA-029 | `test_what_is_stored_is_counted_as_writes_and_as_files` |
| 5 | Ninguna etiqueta lleva algo escrito por quien hace la petición: un método desconocido es `altres` | CA-029 | `test_no_label_carries_what_the_caller_wrote` |
| 6 | Versión, entorno y tiempo en marcha (`cedial_info`, `cedial_engegat_segons`) | CA-029 | `test_the_service_says_what_it_is_and_how_long_it_has_been_up` |
| 7 | Leer las métricas no llena el log (nivel `DEBUG`) y la ruta es de solo lectura (`405`, `MTR-405`, `Allow: GET, HEAD`) | CA-029 | `test_reading_the_metrics_does_not_fill_the_log_and_is_read_only` |
| 8 | Con contraseña, las métricas piden la credencial, y los intentos con una credencial no válida se cuentan (`cedial_autenticacions_fallides_total`); pedir sin credencial no cuenta | CA-029 | `test_with_a_password_the_metrics_are_closed_and_failed_attempts_are_counted` |
| 9 | Un intento fallido queda en el log, sin la credencial | CA-029 | `test_a_failed_attempt_says_so_in_the_log_without_the_credential` |
| 10 | Sin carpetas de expediente solo se mide el tráfico | CA-029 | `test_without_the_folders_only_the_traffic_is_measured` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] `GET /metriques` refleja el tráfico, los errores y la latencia (CA-029).
- [ ] Ninguna métrica lleva rutas, usuarios, direcciones ni nada escrito por quien hace la petición (RNF-005).
- [ ] `portal/serveix.py` sigue con cobertura ≥ 90 % (RNF-008).
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-001_20261214-2257.md`](../../docs/logs/T-001_20261214-2257.md) | Métricas en /metriques con test primero (rojo c5676e1, verde 77d3cf3): 10 pruebas. Propuesto, pendiente de aprobación; cambio sensible, falta segunda revisión. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
