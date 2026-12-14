# ADR-002 — Se conserva la estructura del repositorio

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit |
| Requisitos y restricciones | Q-014 del resumen (§16); RN-005 y RF-025 (integridad de los paquetes); RF-024 (sitio con lista cerrada); control CT-15; Estándar §3.2 |

## Contexto

La estructura canónica de Kodex (Estándar §3.2) pone el código en `src/`, las pruebas en `tests/unit`, `tests/integration`, `tests/e2e` y `tests/performance`, la infraestructura en `infra/` y la configuración en `config/`. El repositorio tiene otra forma, anterior a Kodex: el motor en `motor_cedial/`, las páginas en `formulari/`, `revisor/`, `motor/`, `pipeline/` y `demo/`, el servidor, la construcción y las órdenes de operación en `portal/`, y las pruebas en un `tests/` plano.

## Problema

Mover ficheros no es neutro en este proyecto:

- Las rutas de publicación son parte del producto: la lista cerrada del sitio nombra cada fichero por su ruta (`portal/construeix.py:44-61` (`PUBLICAT`), `portal/construeix.py:65-71` (`MOTOR_PAGINA`)) y las páginas se enlazan por rutas relativas (`portal/construeix.py:75-78` (`PONT`)).
- El sitio lleva un manifiesto con la huella de cada fichero del motor (`portal/construeix.py:139` (`def lloc_motor`)), que el navegador verifica antes de ejecutarlo (`motor/executor.mjs:79` (`export async function munta`)).
- Los paquetes de reglas tienen un `lock` con huellas; si no coincide, el cálculo se detiene (RN-005).
- El despliegue arranca por ruta (`railpack.json:19` (`python portal/serveix.py`)).

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Reestructurar a la forma canónica | CT-15 sin excepción | Cambia rutas publicadas, obliga a regenerar manifiestos y `lock`, a tocar todos los tests y el despliegue; riesgo de regresión sin beneficio funcional |
| **B. Conservar la estructura y documentar la correspondencia** | Sin riesgo para lo que funciona | CT-15 se cumple por equivalencia, no literalmente |

## Decisión

Se propone la opción B. No se crean `src/`, `infra/` ni `config/`, y `tests/` sigue plano, con una subcarpeta, `tests/performance/`, para las pruebas que no forman parte de la batería. Correspondencia:

| Canónica (Estándar §3.2) | En este repositorio | Nota |
|---|---|---|
| `src/` (lógica de negocio) | `motor_cedial/` | Motor de reglas, M00–M18 |
| `src/` (endpoints, acceso a datos) | `portal/serveix.py`, `portal/auditoria.py` | Servidor, almacén del expediente (`Magatzem`) y auditoría (`T-002`) |
| `src/` (interfaz) | `formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/`, `index.html` | Páginas HTML y JavaScript |
| `src/` (construcción) | `portal/construeix.py`, `portal/obte_pyodide.py`, `portal/expedient_demo.py` | Construyen `_site/` |
| `src/` (operación) | `portal/copia.py`, `portal/fum.py` | Copia y prueba de humo (`T-004`, `T-005`) |
| `tests/unit`, `tests/integration`, `tests/e2e` | `tests/test_*.py` (plano) | El tipo de cada prueba lo fija `docs/specs/estrategia_testing.md` §3 |
| `tests/performance/` | `tests/performance/carrega.py` | `T-007`; fuera de la batería |
| `infra/` | `railpack.json` en la raíz | Sin `Dockerfile` (ADR-003) |
| `config/` | `.env.example` y variables de entorno | Un solo entorno desplegado (ADR-009) |
| `scripts/` | `scripts/` | `scripts/qualitat.py`, `scripts/sbom.py` |
| `.github/workflows/` | `.github/workflows/` | `tests.yml`, `qualitat.yml`, `codeql.yml`, `portal.yml`, `desplegament.yml` |
| `docs/`, `tareas/`, `AGENTS.md`, `CLAUDE.md`, `README.md` | Igual | Capa de Kodex añadida en `f2ad4d4` |

## Justificación

El Estándar §3.2 dice que la organización de `src/` depende de la arquitectura aprobada y que no deben crearse carpetas vacías o capas artificiales. La separación que pide (negocio, datos, endpoints, interfaz, pruebas, documentación) ya existe, con otros nombres.

## Consecuencias

- CT-15 se propone como cumplido por equivalencia, con este ADR como evidencia; lo decide el responsable.
- Esta tabla se enlaza desde `docs/specs/arquitectura.md` §2.
- Las herramientas de calidad se configuran por ruta (`pyproject.toml:79-82` (`source = ["motor_cedial", "portal"]`), `pyproject.toml:46` (`"tests/*.py"`)), no por la convención `src/`.
- Si el responsable rechaza la excepción, la reestructuración debe hacerse junto con una versión nueva del motor (ADR-004), para regenerar huellas una sola vez.
