# ADR-010 — JavaScript sin linter ni tipos propios: se comprueba la sintaxis y se prueba ejecutándolo

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | Resumen §12 («HTML y JavaScript sin dependencias»; `node` solo para tests); RNF-004; RNF-008; RF-021 … RF-023 y RF-026; controles CT-16 y CT-35 |

## Contexto

La interfaz es HTML con JavaScript sin dependencias: módulos en `motor/` (`executor.mjs`, `treballador.mjs`, `expedient.js`, `pont.js`), ficheros en `revisor/` y scripts dentro de las propias páginas (`portal/construeix.py:44-71`). No hay `package.json` ni cadena de `npm`. Kodex pide linter, formatter y tipos para todo el código (CT-16).

## Problema

Las herramientas habituales de JavaScript (ESLint, Prettier, TypeScript) se instalan con `npm` y traen cientos de dependencias transitivas, que habría que fijar, auditar e incluir en el SBOM.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Añadir `npm`, ESLint, Prettier y TypeScript (comprobación de tipos sobre JSDoc) | CT-16 literal también para JavaScript | Una segunda cadena de suministro, mayor que todo el proyecto; reformatear las páginas cambia ficheros publicados |
| **B. Sin cadena `npm`: sintaxis comprobada con `node` y comportamiento probado ejecutando el código** | Sin dependencias nuevas; lo que se comprueba es lo que se sirve | No hay reglas de estilo ni tipos para JavaScript |

## Decisión

Se propone la opción B:

- **Sintaxis:** `scripts/qualitat.py` comprueba con `node` la sintaxis de cada fichero `.js` y `.mjs` publicado y de cada script incluido en las páginas HTML (comprobación `js` del script; workflow `.github/workflows/qualitat.yml:21-51`).
- **Comportamiento:** las pruebas ejecutan el JavaScript real con `node` y un DOM simulado: formulario, revisor, pipeline, expediente y motor en el navegador (`tests/test_formulari*.py`, `tests/test_revisor_*.py`, `tests/test_pipeline.py`, `tests/test_expedient_navegador.py`, `tests/test_motor_navegador.py`; 29 + 23 pruebas en los dos últimos).
- **Seguridad:** el escapado de lo que se inserta en las páginas tiene su test (`tests/test_escapament_html.py`); CodeQL analiza JavaScript con el conjunto `security-extended` (`.github/workflows/codeql.yml`).
- **Estilo:** el del código existente; lo revisa quien revisa el cambio.

## Justificación

El riesgo que cubren linter y tipos —errores que llegan a ejecución— se cubre aquí ejecutando el código en las pruebas, que es una comprobación más fuerte para un conjunto pequeño de ficheros. Añadir `npm` contradice la restricción de no tener dependencias (ADR-007) para ganar reglas de estilo.

## Consecuencias

- CT-16 se propone como cumplido para Python y **con excepción para JavaScript**; lo decide el responsable técnico.
- La cobertura de pruebas (CT-37) se mide solo sobre Python (`pyproject.toml:68-71`): el JavaScript se prueba, pero no se mide qué porcentaje de sus líneas se ejecuta. Limitación declarada en `docs/specs/estrategia_testing.md` §5.
- Complejidad y duplicación del JavaScript no se miden (CT-35 solo sobre Python).
- No hay prueba automática en un navegador real (`motor/README.md:86`); se compensa con la revisión manual de `T-F06-05` y con la UAT.
- Si el JavaScript crece o lo mantiene más de una persona, este ADR debe revisarse.
