# ADR-007 — En ejecución, solo la biblioteca estándar; las herramientas de desarrollo, fijadas y fuera de la aplicación

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian) |
| Requisitos y restricciones | Resumen §12 («Stack obligatorio»); RN-010; RNF-004; RNF-007; RNF-008; controles CT-15, CT-16, CT-45, CT-46 |

## Contexto

El motor y el servidor usan solo la biblioteca estándar de Python (`portal/serveix.py:11` (`només amb la biblioteca estàndard de Python`)); las páginas son HTML y JavaScript sin dependencias; `node` se usa solo para ejecutar tests (`.github/workflows/tests.yml:33-36` (`setup-node`)). Kodex exige herramientas que la biblioteca estándar no trae: linter y formatter, tipos, cobertura, duplicación, auditoría de dependencias y SBOM.

## Problema

Cómo cumplir los controles de calidad y de cadena de suministro sin convertir la aplicación en un producto con dependencias de terceros en ejecución.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Adoptar un framework web y bibliotecas (registro, métricas, validación) | Menos código propio en RF-029 | Dependencias en ejecución que vigilar; cambia el perfil de riesgo; el motor en el navegador solo dispone de la biblioteca estándar |
| B. No usar herramientas de calidad | Sin dependencias de ningún tipo | Incumple CT-16, CT-45 y CT-46 |
| **C. Ejecución sin dependencias; herramientas solo en local y en el CI, fijadas con huellas** | La aplicación desplegada no instala nada de terceros; las herramientas son reproducibles | Registro, métricas, auditoría, límite, copia y prueba de humo se escriben a mano |

## Decisión

Se propone la opción C:

- **Ejecución:** ninguna dependencia. `railpack.json` no instala paquetes (`railpack.json:9-15` (`unittest discover`)); la batería tampoco los necesita (`AGENTS.md` §17).
- **Desarrollo y CI:** `ruff` 0.17.7, `mypy` 2.4.1, `coverage` 7.18.0, `pylint` 4.2.0 (solo duplicación) y `pip-audit` 2.10.1, fijadas con huellas, con sus transitivas, en `requirements-dev.txt`. Las ejecuta `scripts/qualitat.py` en local y en el CI (`.github/workflows/qualitat.yml:33-42` (`--require-hashes -r requirements-dev.txt`)).
- **SBOM:** `scripts/sbom.py` genera `docs/generada/sbom.json` (CycloneDX 1.5); `scripts/qualitat.py` falla si no está al día (`T-010`).
- **Componente de terceros que llega al usuario:** Pyodide, un artefacto verificado por tamaño y huella (`portal/obte_pyodide.py:65` (`def verifica`); INT-004).
- **Lo construido en `T-F04-03` y en I01** (registro JSON, métricas, auditoría encadenada, límite, copia en zip, prueba de humo) usa solo la biblioteca estándar: `hashlib`, `hmac`, `json`, `threading`, `zipfile`, `http.client`, `ssl` y semejantes (`portal/serveix.py:75` (`from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer`), `portal/copia.py:44-54` (`import zipfile`), `portal/fum.py:39` (`import http.client`)).

## Justificación

El resumen fija la restricción (§12) y el plan de `P-001` la mantiene: dependencias nuevas «solo de desarrollo y de CI» (`docs/peticiones/P-001_20261214-2108.md:107 @ 5c089f8` (`Solo de desarrollo y de CI`)). Con la aplicación sin dependencias, la cadena de suministro en ejecución se reduce al intérprete de la plataforma y a Pyodide.

## Consecuencias

- El análisis de dependencias (CT-46) se hace sobre las herramientas de desarrollo y sobre Pyodide; para la aplicación no hay nada que analizar (`T-F07-02`). En `44207d0`, `pip-audit` sin vulnerabilidades y licencias 43 de 43 (`docs/logs/T-F05-01_20261215-0030.md:53-54 @ 337288c` (`No known vulnerabilities found`, `components: 43`); repetido con el intérprete exigido en `docs/logs/T-F06-02_20261215-0149.md:233-238 @ 337288c` (`components: 43`)).
- Sin exportador de métricas ni cliente de trazas: `/metriques` se escribe a mano (`docs/specs/observabilidad.md` §4) y no hay trazas distribuidas (ADR-008).
- Las herramientas no se instalan en la imagen desplegada: la construcción de Sliplane ejecuta la batería, no el linter ni la cobertura, que solo corren en GitHub Actions.
- Actualizar una herramienta es un cambio revisable: se regenera el fichero con huellas y puede cambiar lo que el linter marca. La línea base del motor (ADR-004) se mide con la versión fijada.
