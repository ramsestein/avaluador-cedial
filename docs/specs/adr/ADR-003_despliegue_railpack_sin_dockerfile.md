# ADR-003 — Despliegue con Railpack en Sliplane, sin `Dockerfile`

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | INT-003; RF-028; RNF-002; resumen §12 («Despliegue en Docker»); decisión del responsable del 2026-12-14 (`docs/peticiones/P-001_20261214-2108.md:27`); control CT-19 |

## Contexto

El responsable decidió que el entorno de validación se despliega en Sliplane directamente desde GitHub, construido por Railpack, sin `Dockerfile` en el repositorio (resumen §12; Q-008). `railpack.json` fija el proveedor, las versiones (`railpack.json:4-7`: Python 3.12 y node 24), los pasos de construcción (`railpack.json:10-15`) y la orden de arranque (`railpack.json:19`). Un test falla si aparece un `Dockerfile` (`tests/test_desplegament.py:68`).

## Problema

CT-19 y el Estándar §9.5 piden contenedores Docker definidos en el repositorio (`infra/`), con imagen mínima, usuario no privilegiado, comprobación de salud y sin secretos. Sin `Dockerfile` esas propiedades no se pueden verificar leyendo un fichero del proyecto.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Añadir un `Dockerfile` | CT-19 literal | Contradice una decisión expresa del responsable; habría dos definiciones de la imagen (la de Railpack y la propia) y solo una se usaría |
| B. Mantener un `Dockerfile` solo para pruebas locales | Permite inspeccionar una imagen | La imagen probada no sería la desplegada: evidencia falsa |
| **C. Sin `Dockerfile`; `N/A` para CT-19 y verificación por otras vías** | Una sola definición del despliegue, la que se usa | La imagen la produce un tercero y no se inspecciona desde el repositorio |

## Decisión

Se propone la opción C y `N/A` para CT-19. Lo que el control persigue se verifica así:

| Propiedad que pide CT-19 / Estándar §9.5 | Cómo se verifica aquí | Estado |
|---|---|---|
| Construcción reproducible | Versiones fijadas en `railpack.json:4-7`; el intérprete del navegador se verifica contra `portal/pyodide.lock.json` (`portal/obte_pyodide.py:65-74`); un test comprueba que el sitio se construye con las versiones con las que se prueba (`tests/test_desplegament.py:61`) | Existente |
| No se despliega nada sin probar | La batería entera se ejecuta en la construcción, antes de construir el sitio (`railpack.json:10-15`; `tests/test_desplegament.py:42`) | Existente |
| Comprobación de salud | `GET /salut` responde sin credencial (`portal/serveix.py:313-314`); la plataforma la consulta (`portal/README.md:91`). `T-F04-03` la amplía para que responda `503` si no se puede escribir en las carpetas | Existente; ampliación a construir en `T-F04-03` |
| Sin secretos en la imagen | Usuario y contraseña llegan por variables de entorno de la plataforma (`portal/serveix.py:56`, `portal/serveix.py:223-233`); `.env.example` no lleva valores; escaneo de secretos en el CI (`.github/workflows/qualitat.yml:53-63`) | Existente |
| Parada ordenada | El servidor atiende `SIGTERM` (`portal/serveix.py:438-439`) | Existente |
| Verificación del despliegue | Prueba de humo `portal/fum.py` (RF-031) | **A construir** en `T-005` |
| Imagen mínima y usuario no privilegiado | **No verificable desde el repositorio**: depende de Railpack y de Sliplane. Se comprueba en el propio entorno en `T-F09-05` (qué usuario ejecuta el proceso) y se anota allí lo que no pueda comprobarse | Pendiente |

## Justificación

La decisión del responsable es explícita y el servicio no necesita nada que Railpack no dé: un proceso de Python sin dependencias que escucha en `PORT`. Mantener un `Dockerfile` que no se usa daría evidencia de una imagen que no es la desplegada.

## Consecuencias

- La tarea `T-F04-05` (contenedores Docker) se propone como `N/A` con este ADR; lo decide el responsable técnico.
- El proyecto depende de que Railpack siga interpretando `railpack.json` igual; un cambio de la plataforma puede cambiar la imagen sin que cambie el repositorio. Riesgo propuesto `R-014` (`docs/specs/seguridad/modelo_amenazas.md` §7).
- No hay pruebas locales con Docker: lo que se prueba en local y en el CI es el proceso (`python portal/serveix.py`), no la imagen.
- Si en el futuro hay producción, este ADR debe revisarse: la portabilidad a otra plataforma exigiría un `Dockerfile` (el manual lo contempla como opción, `MANUAL-CEDIAL.md:398-410`).
