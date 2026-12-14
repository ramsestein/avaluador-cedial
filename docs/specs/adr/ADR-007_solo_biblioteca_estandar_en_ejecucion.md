# ADR-007 — En ejecución, solo la biblioteca estándar; las herramientas de desarrollo, fijadas y fuera de la aplicación

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | Resumen §12 («Stack obligatorio»); RN-010; RNF-004; RNF-007; RNF-008; controles CT-15, CT-16, CT-45, CT-46 |

## Contexto

El motor y el servidor usan solo la biblioteca estándar de Python (`MANUAL-CEDIAL.md:229`, `portal/serveix.py:11`); las páginas son HTML y JavaScript sin dependencias; `node` se usa solo para ejecutar tests (`.github/workflows/tests.yml:32-35`). Kodex exige herramientas que la biblioteca estándar no trae: linter y formatter, tipos, cobertura, duplicación, auditoría de dependencias y SBOM.

## Problema

Cómo cumplir los controles de calidad y de cadena de suministro sin convertir la aplicación en un producto con dependencias de terceros en ejecución.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Adoptar un framework web y bibliotecas (registro, métricas, validación) | Menos código propio en RF-029 | Dependencias en ejecución que vigilar y actualizar; cambia el perfil de riesgo; el motor en el navegador solo dispone de la biblioteca estándar |
| B. No usar herramientas de calidad | Sin dependencias de ningún tipo | Incumple CT-16, CT-45 y CT-46 |
| **C. Ejecución sin dependencias; herramientas solo en local y en el CI, fijadas con huellas** | La aplicación desplegada no instala nada de terceros; las herramientas son reproducibles | Registro, métricas, auditoría y límite de peticiones se escriben a mano con la biblioteca estándar |

## Decisión

Se propone la opción C:

- **Ejecución:** ninguna dependencia. `railpack.json:10-15` no instala paquetes; la batería tampoco los necesita.
- **Desarrollo y CI:** `ruff` 0.17.7 (linter, formatter, complejidad y reglas de seguridad `S`), `mypy` 2.4.1, `coverage` 7.18.0, `pylint` 4.2.0 (solo para detectar duplicación) y `pip-audit` 2.10.1, declaradas en `requirements-dev.in` y fijadas con huellas, junto con sus transitivas, en `requirements-dev.txt`. Las ejecuta `scripts/qualitat.py`, en local y en el CI (`.github/workflows/qualitat.yml:21-51`).
- **SBOM:** `scripts/sbom.py` genera `docs/generada/sbom.json` en formato CycloneDX 1.5.
- **Componente de terceros que sí llega al usuario:** Pyodide, que no es una dependencia de Python sino un artefacto verificado por tamaño y huella (`portal/pyodide.lock.json`, `portal/obte_pyodide.py:65-83`; INT-004).
- **Lo que se construye en `T-F04-03` y en I01** (registro JSON, métricas en formato de texto, auditoría encadenada, límite de peticiones, copia en zip, prueba de humo) usa solo `json`, `hashlib`, `time`, `threading`, `zipfile`, `urllib` y `http.client`.

## Justificación

El resumen fija la restricción (§12) y el responsable la confirmó al aceptar herramientas solo para desarrollo (`docs/peticiones/P-001_20261214-2108.md:78`). Con la aplicación sin dependencias, la superficie de la cadena de suministro en ejecución se reduce al intérprete de Python de la plataforma y a Pyodide.

## Consecuencias

- El análisis de dependencias (CT-46) se hace sobre las herramientas de desarrollo y sobre Pyodide; para la aplicación no hay nada que analizar, y así debe constar en el informe de escaneos (`T-F07-02`).
- Sin un exportador de métricas ni un cliente de trazas: el formato de `/metriques` se escribe a mano (`docs/specs/observabilidad.md` §4) y no hay trazas distribuidas (ADR-008).
- Las herramientas no se instalan en la imagen desplegada: la construcción de Sliplane ejecuta la batería (`railpack.json:10-15`) pero no el linter ni la cobertura, que solo corren en GitHub Actions.
- Actualizar una herramienta es un cambio revisable: cambia `requirements-dev.in`, se regenera el fichero con huellas y puede cambiar lo que el linter marca. La línea base del motor (ADR-004) se mide con la versión fijada.
