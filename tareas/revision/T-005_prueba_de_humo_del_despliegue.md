---
id: T-005
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Prueba de humo de un despliegue (portal/fum.py)"
controles: [CT-69]
depende_de: [T-I01-04, T-001]
requisitos: [RF-031, RN-014, RN-015, CA-031, KPI-01]
origen: proyecto
peticion: P-001
---

# T-005 — Prueba de humo de un despliegue (portal/fum.py)

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
Una orden, `python portal/fum.py <dirección> [--escriu]`, comprueba contra una dirección la salud, la página principal, las cabeceras de seguridad, las carpetas del expediente, los ficheros del motor, las métricas y, si se pide, un ciclo guardar–leer–quitar; dice el resultado de cada comprobación y termina con 0 solo si todas pasan (RF-031).

## Cuándo se ejecuta
Después de `T-001` (comprueba `/metriques`) y de `T-I01-04`. No cambia el servidor: puede hacerse a la vez que `T-002` … `T-004`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-001.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `portal/fum.py` (nuevo), `tests/test_fum.py` (nuevo), `tests/servidor_de_prova.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (RF-031, RN-014, RN-015, CA-031, KPI-01, OKR-01.1)
- `docs/specs/incrementos/I01/diseno_funcional.md` §5.5 y §6
- `docs/specs/incrementos/I01/diseno_tecnico.md` §5.5 y §6 (A-20, A-24, A-26)
- Código: `portal/serveix.py` (`CAPCALERES`, `TIPUS`, `ESTAT`, `FORMAT_CARPETES`, `SALUT`, `METRIQUES`)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | Contra un servidor sano, cada comprobación da `BÉ` y la orden termina con 0 | CA-031 | `tests/test_fum.py`: `test_a_healthy_service_passes_every_check` |
| 2 | Si falla la salud, lo dice y termina con 1 | CA-031 | `test_a_service_that_is_not_healthy_fails_and_says_so` |
| 3 | Si falta una cabecera de seguridad, dice cuál y termina con 1 | CA-031 | `test_a_missing_security_header_is_named` |
| 4 | Si las carpetas no traen el formato `cedial-carpetes-1.0`, o un fichero del motor no llega con su tipo exacto, termina con 1 | CA-031 | `test_folders_or_engine_files_served_wrong_fail_the_check` |
| 5 | Informa de cuántos módulos tienen resultado («n de 19»); con `--exigeix-moduls`, falla si son menos | CA-031 (KPI-01) | `test_it_says_how_many_modules_are_evaluated_and_can_require_them` |
| 6 | Sin `--escriu` no escribe nada en el servidor | CA-031 (RF-031) | `test_without_asking_it_writes_nothing` |
| 7 | Con `--escriu` guarda, lee y quita `formulari/pendent-de-revisio.txt`, y el expediente queda como estaba | CA-031 | `test_the_write_cycle_leaves_the_folders_as_they_were` |
| 8 | Con `--escriu`, si ese fichero ya existe, la comprobación se omite, lo dice y no lo toca | CA-031 (RF-031) | `test_the_write_cycle_is_skipped_when_its_file_already_exists` |
| 9 | Avisa, sin fallar, si el servicio responde sin credencial o si la dirección no es `https` ni local | — (amenazas A-01, A-03; RS-13) | `test_it_warns_about_an_open_or_plain_http_service` |
| 10 | La credencial se toma del entorno y no aparece en la salida; argumentos incorrectos terminan con 2 | — (amenaza A-26) | `test_the_password_comes_from_the_environment_and_is_never_shown` |
| 11 | Comprueba que `/metriques` responde y dice la versión y el entorno | — (HU-010) | `test_it_reads_the_version_from_the_metrics` |
| 12 | Cada petición lleva un `X-Correlation-ID` propio (`fum-…`) y un tiempo máximo de 30 s | — (RNF-009) | `test_every_request_carries_its_own_correlation_id` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] Comprueba la salud, las páginas, las cabeceras y un ciclo guardar–leer–quitar y termina con código 0; si una comprobación falla, dice cuál y termina con un código distinto de 0 (CA-031).
- [ ] El ciclo guardar–leer–quitar no destruye nada del expediente compartido (RF-031).
- [ ] Solo biblioteca estándar (ADR-007). La orden no evalúa módulos: el motor se ejecuta en el navegador (RN-015).
- [ ] `portal/fum.py` tiene cobertura ≥ 80 %.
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
| 2026-12-14 | [`T-005_20261214-2326.md`](../../docs/logs/T-005_20261214-2326.md) | Prueba de humo portal/fum.py con 14 pruebas. Rojo 68103c6 (el módulo no existía), verde dc402cd (14 de 14). Cobertura del fichero 94,7 % (medida por el agente). Sin verificar: HTTPS real, entorno desplegado, Python 3.9, CI. Preguntas Q-057, Q-065…Q-067. Cambio sensible (credencial). |
| 2026-12-14 | [`T-005_20261214-2346`](../../docs/logs/T-005_20261214-2346.md) | Segunda ejecución: el CI comprueba el servicio arrancado con la prueba de humo (rojo `b3c48fa`). Sin ejecutar en GitHub; la misma secuencia en local termina con 0. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
