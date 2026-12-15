# ADR-003 — Despliegue con Railpack en Sliplane, sin `Dockerfile`

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit |
| Requisitos y restricciones | INT-003; RF-028; RNF-002; resumen §12; decisión del responsable del 2026-12-14 (`docs/peticiones/P-001_20261214-2108.md:27` (`Sliplane`)); control CT-19 |

## Contexto

El responsable decidió que el entorno de validación con datos ficticios se despliega en Sliplane directamente desde GitHub, construido por Railpack, sin `Dockerfile` en el repositorio (resumen §12; Q-008). `railpack.json` fija el proveedor, las versiones (`railpack.json:4-7` (`"node": "24"`)), los pasos de construcción (`railpack.json:9-15` (`construeix.py --sortida _site`)) y la orden de arranque (`railpack.json:19` (`startCommand`)). Un test falla si aparece un `Dockerfile` (`tests/test_desplegament.py:69` (`test_nothing_takes_the_place_of_railpack`)).

## Problema

CT-19 y el Estándar §9.5 piden contenedores definidos en el repositorio, con imagen mínima, usuario no privilegiado, comprobación de salud y sin secretos. Sin `Dockerfile` esas propiedades no se pueden verificar leyendo un fichero del proyecto.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Añadir un `Dockerfile` | CT-19 literal | Contradice una decisión expresa del responsable; Sliplane lo usaría en lugar de `railpack.json` y dejaría de ejecutar la batería antes de desplegar (`AGENTS.md` §17) |
| B. Mantener un `Dockerfile` solo para pruebas locales | Permite inspeccionar una imagen | La imagen probada no sería la desplegada |
| **C. Sin `Dockerfile`; `N/A` para CT-19 y verificación por otras vías** | Una sola definición del despliegue, la que se usa | La imagen la produce un tercero |

## Decisión

Se propone la opción C y `N/A` para CT-19. Lo que el control persigue se verifica así:

| Propiedad | Cómo se verifica aquí | Origen |
|---|---|---|
| Construcción reproducible | Versiones fijadas en `railpack.json`; el intérprete se verifica contra su `lock` (`portal/obte_pyodide.py:65` (`def verifica`)); el sitio se construye con las versiones con las que se prueba (`tests/test_desplegament.py:62` (`test_it_is_built_with_the_versions_the_suite_is_run_with`)) | Anterior a Kodex |
| No se despliega nada sin probar | La batería entera antes de construir el sitio (`tests/test_desplegament.py:43` (`test_the_site_is_built_only_after_the_whole_suite_passes`)) | Anterior a Kodex |
| Comprobación de salud | `GET /salut` sin credencial; `503` si no se puede escribir en la carpeta de datos (`portal/serveix.py:1019-1024` (`SAL-503`)); la plataforma la consulta (`portal/README.md:91` (`/salut`)) | `T-F04-03`, `T-009` |
| Sin secretos en la imagen | La credencial llega por variables de la plataforma (`portal/serveix.py:690-700` (`def credencial`)); `.env.example` sin valores; gitleaks en el CI (`.github/workflows/qualitat.yml:62` (`gitleaks`)) | Anterior; CI `T-F04-04` |
| Parada ordenada | `SIGTERM` (`portal/serveix.py:1230` (`SIGTERM`)) | Anterior a Kodex |
| Verificación del despliegue | Prueba de humo `portal/fum.py` (RF-031), a mano con `Verifica el desplegament` (`.github/workflows/desplegament.yml:10-11` (`workflow_dispatch`)) | `T-005` |
| Imagen mínima y usuario no privilegiado | **No verificable desde el repositorio**: depende de Railpack y de Sliplane. Se comprueba en el entorno en `T-F09-05` | Pendiente |

## Justificación

La decisión del responsable es explícita y el servicio no necesita nada que Railpack no dé: un proceso de Python sin dependencias que escucha en `PORT`. Mantener un `Dockerfile` que no se usa daría evidencia de una imagen que no es la desplegada.

## Consecuencias

- `T-F04-05` (contenedores Docker) se propone como `N/A` con este ADR; lo decide el responsable.
- El proyecto depende de que Railpack siga interpretando `railpack.json` igual (R-014, `docs/specs/seguridad/modelo_amenazas.md` §7).
- No hay pruebas locales con Docker: lo que se prueba es el proceso (`python portal/serveix.py`), no la imagen.
- Si en el futuro hay producción, este ADR debe revisarse.
