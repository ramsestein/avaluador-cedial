---
id: T-010
fase: incremento
incremento: "01"
tipo: correccion
titulo: "Puerta de calidad que no falla abierta y cadena de suministro del CI"
controles: [CT-16, CT-18]
depende_de: [T-I01-04]
requisitos: [RNF-008]
origen: auditoria
peticion: P-001
---

# T-010 — Puerta de calidad que no falla abierta y cadena de suministro del CI

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** hallazgos del dictamen [`docs/auditorias/T-F04-07.md`](../../docs/auditorias/T-F04-07.md) §4. Es una tarea de corrección: el primer test reproduce el defecto.

## Objetivo
Las comprobaciones de `scripts/qualitat.py` fallan cuando la herramienta no se ejecuta o no devuelve lo esperado; `scripts/qualitat.py` y `scripts/sbom.py` tienen pruebas; las acciones de terceros del CI se fijan por huella de commit; la procedencia solo se firma al integrar en la rama principal; cada trabajo del CI tiene tiempo máximo; y las reglas de desarrollo dicen lo que la configuración comprueba. Corrige H-06, H-07, H-11, H-12, H-18, H-19, H-23 y H-24 de la auditoría `T-F04-07`.

## Cuándo se ejecuta
En cualquier momento después de `T-I01-04`. No toca `portal/serveix.py`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `scripts/qualitat.py`, `scripts/sbom.py`, `tests/test_qualitat.py` (nuevo), `tests/test_sbom.py` (nuevo), `tests/test_workflows.py`, `tests/test_desplegament.py` (solo la rama sin probar de `portal/obte_pyodide.py`), `.github/workflows/*.yml`, `pyproject.toml`, `docs/generada/reglas_desarrollo.md`, `.env.example`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/auditorias/T-F04-07.md` §4 (H-06, H-07, H-11, H-12, H-18, H-19, H-23, H-24)
- `docs/basic_specs/` (Estándar §3.4, §7.5, §9.1)
- `docs/specs/adr/` (ADR-004, ADR-010) y `docs/generada/reglas_desarrollo.md`
- Código: `scripts/qualitat.py`, `scripts/sbom.py`, `.github/workflows/`, `tests/test_workflows.py`

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | Las comprobaciones `motor` y `duplicacio` fallan si la herramienta no se ejecuta, termina con error propio o su salida no es la esperada (hoy pasan) | H-06 | `tests/test_qualitat.py`: `test_a_check_whose_tool_does_not_run_fails`, `test_a_check_whose_tool_answers_nonsense_fails` |
| 2 | `scripts/qualitat.py` tiene pruebas de lo que decide: código de salida, comprobación desconocida, y la línea base del motor (peor falla, igual o mejor pasa) | H-07 | `tests/test_qualitat.py` |
| 3 | `scripts/sbom.py` tiene pruebas: componentes del fichero de dependencias, del intérprete del navegador, y formato del documento | H-07 | `tests/test_sbom.py` |
| 4 | La rama de `portal/obte_pyodide.py` que no tenía prueba la tiene | H-07 | `tests/test_desplegament.py` |
| 5 | Toda acción de terceros de los flujos se fija por huella de commit de 40 cifras hexadecimales, con la versión en un comentario; la imagen que se usa en el análisis dinámico se fija por resumen | H-11 | `tests/test_workflows.py`: `test_every_action_is_pinned_to_a_commit` |
| 6 | La procedencia se firma solo al integrar en la rama principal, no en las Pull Requests; el comentario dice qué artefacto firma de verdad | H-12 | `tests/test_workflows.py`: `test_provenance_is_signed_only_on_the_main_branch` |
| 7 | Cada trabajo de cada flujo tiene `timeout-minutes` | H-24 | `tests/test_workflows.py`: `test_every_job_has_a_time_limit` |
| 8 | La longitud de línea (≤ 120) se comprueba, o la regla se reescribe para decir lo que se comprueba; lo mismo con las anotaciones de tipos | H-18 | `tests/test_qualitat.py` o `tests/test_workflows.py`, según la decisión |
| 9 | Las referencias a ficheros que no existen (`.env.example`, `qualitat.yml`) se corrigen o se marcan como pendientes de su tarea | H-19 | Sin test: es documentación y configuración |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] H-06, H-07, H-11, H-12, H-18, H-19 y H-24 de `docs/auditorias/T-F04-07.md` quedan corregidos; H-23 (alcance del SBOM), corregido o registrado como excepción propuesta.
- [ ] Las huellas de commit de las acciones se han leído del repositorio de cada acción (no se inventan) y el log dice de qué etiqueta sale cada una.
- [ ] Los flujos no se han ejecutado en GitHub mientras la rama no se suba: se declara como no verificado.
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

**Cambio sensible** (infraestructura: el CI): necesita además la revisión de otra persona (Estándar §7.6; `AGENTS.md` §4). Hoy no hay una segunda persona (riesgo R-010, Q-018).

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-010_20261214-2337.md`](../../docs/logs/T-010_20261214-2337.md) | Puerta de calidad que falla cuando no puede comprobar, 31 pruebas nuevas de scripts/, acciones fijadas por huella (12 de 12 comprobadas contra GitHub), tiempo máximo por trabajo, firma solo en main. Rojo e560ac7, verde a415f0d. Parcial: H-07 (scripts/ fuera de la cobertura) y H-23. Sin ejecutar en GitHub. Preguntas Q-076…Q-079. Cambio sensible (CI). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
