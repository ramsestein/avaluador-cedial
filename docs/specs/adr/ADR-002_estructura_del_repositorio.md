# ADR-002 — Se conserva la estructura del repositorio

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | Q-014 del resumen (§16); RN-005 y RF-025 (integridad de los paquetes); RF-024 (sitio con lista cerrada); control CT-15; Estándar §3.2 |

## Contexto

La estructura canónica de Kodex (Estándar §3.2) pone el código en `src/`, las pruebas en `tests/unit`, `tests/integration`, `tests/e2e` y `tests/performance`, la infraestructura en `infra/` y la configuración por entorno en `config/`. El repositorio tiene otra forma, anterior a Kodex: el motor en `motor_cedial/`, las páginas en `formulari/`, `revisor/`, `motor/`, `pipeline/` y `demo/`, el servidor y la construcción en `portal/`, y las pruebas en un `tests/` plano (`ls` de la raíz).

## Problema

Mover ficheros no es neutro en este proyecto:

- Las rutas de publicación son parte del producto: la lista cerrada del sitio nombra cada fichero por su ruta (`portal/construeix.py:44-61`, `portal/construeix.py:65-71`) y las páginas se enlazan entre sí por rutas relativas (`portal/construeix.py:75-78`).
- El sitio lleva un manifiesto con la huella de cada fichero del motor (`portal/construeix.py:139-163`), que el navegador verifica antes de ejecutarlo (`motor/executor.mjs:79-99`).
- Los paquetes de reglas tienen un `lock` con huellas; si no coincide, el cálculo se detiene (RN-005).
- El despliegue arranca por ruta (`railpack.json:10-15`, `railpack.json:19`).

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Reestructurar a la forma canónica | CT-15 se cumple sin excepción | Cambia rutas publicadas, obliga a regenerar manifiestos y `lock`, a tocar todos los tests y la configuración de despliegue; riesgo de regresión sin beneficio funcional |
| **B. Conservar la estructura y documentar la correspondencia** | Sin riesgo para lo que funciona; las direcciones publicadas no cambian | CT-15 se cumple por equivalencia, no literalmente |

## Decisión

Se propone la opción B. No se crean `src/`, `infra/` ni `config/`, y `tests/` sigue plano, con una sola subcarpeta nueva, `tests/performance/`, para las pruebas que no forman parte de la batería (`T-007`). Correspondencia:

| Canónica (Estándar §3.2) | En este repositorio | Nota |
|---|---|---|
| `src/` (lógica de negocio) | `motor_cedial/` | Motor de reglas, módulos M00–M18 |
| `src/` (endpoints, acceso a datos) | `portal/serveix.py` | Servidor y almacén del expediente (`Magatzem`) |
| `src/` (interfaz) | `formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/`, `index.html` | Páginas HTML y JavaScript sin dependencias |
| `src/` (construcción) | `portal/construeix.py`, `portal/obte_pyodide.py`, `portal/expedient_demo.py` | Construyen `_site/` |
| `tests/unit`, `tests/integration`, `tests/e2e` | `tests/test_*.py` (plano) | El tipo de cada prueba lo fija `docs/specs/estrategia_testing.md` §3 |
| `tests/performance/` | `tests/performance/` | **A construir** en `T-007` |
| `infra/` | `railpack.json` en la raíz | No hay `Dockerfile` (ADR-003) |
| `config/` | `.env.example` y variables de entorno | No hay configuración por fichero; un solo entorno desplegado (ADR-009) |
| `scripts/` | `scripts/` | `scripts/qualitat.py`, `scripts/sbom.py` |
| `.github/workflows/` | `.github/workflows/` | `tests.yml`, `portal.yml`, `qualitat.yml`, `codeql.yml` |
| `docs/`, `tareas/`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `.env.example` | Igual | Capa de Kodex añadida en `f2ad4d4` |

## Justificación

El Estándar §3.2 dice que «la organización interna de `src/` depende de la arquitectura aprobada» y que no deben crearse carpetas vacías o capas artificiales. La separación que pide (negocio, datos, endpoints, interfaz, pruebas, documentación) ya existe, con otros nombres.

## Consecuencias

- CT-15 se propone como cumplido por equivalencia, con este ADR como evidencia; lo decide el responsable técnico.
- Quien llegue al proyecto necesita esta tabla: se enlaza desde `docs/specs/arquitectura.md` §2.
- Las herramientas de calidad se configuran por ruta (`pyproject.toml:49`, `pyproject.toml:71`) y no por la convención `src/`.
- Si el responsable rechaza la excepción, la reestructuración debe hacerse junto con una versión nueva del motor (ADR-004), para regenerar huellas una sola vez.
