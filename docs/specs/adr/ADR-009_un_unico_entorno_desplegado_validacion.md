# ADR-009 — Un único entorno desplegado, «Validación», que hace de preproducción; sin producción en este alcance

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian) |
| Requisitos y restricciones | Resumen §12 (entornos) y §13 (operación); S-001; Q-008; INT-003; RNF-002; R-002; decisión del responsable (`docs/peticiones/P-001_20261214-2108.md:86 @ 5c089f8` (`entorno de validación`)); controles CT-18, CT-63 … CT-76 |

## Contexto

El Estándar §3.3 pide entornos diferenciados: local, pruebas, preproducción y producción. El resumen decide que hay local, pruebas (CI) y un entorno de «Validación» en Sliplane, y propone producción como `N/A`: no hay producción con expedientes reales mientras las reglas no estén aprobadas (resumen §12). El entorno de validación con datos ficticios todavía no está desplegado ni verificado (`T-F09-05`).

## Problema

Varios controles piden evidencia de producción o de un paso preproducción → producción. Hay que decidir contra qué se evalúan.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Dos servicios en Sliplane (preproducción y producción) | Simetría con el Estándar | Doble coste con un límite de 20 €/mes (resumen §14); «producción» no tendría usuarios ni datos distintos; contradice R-001 y R-002 |
| **B. Un solo entorno desplegado, «Validación»; producción `N/A`** | Refleja lo que hay; un solo sitio que operar | No se puede ensayar un despliegue antes de que lo vean los validadores |

## Decisión

Se propone la opción B:

| Entorno | Dónde | Datos | Configuración |
|---|---|---|---|
| Local | El equipo de quien desarrolla: `python portal/construeix.py` y `python portal/serveix.py` (`portal/serveix.py:5-6` (`python portal/serveix.py`)) | Sintéticos | `.env.example`; `CEDIAL_ENTORN=local` por defecto |
| Pruebas | GitHub Actions: batería en cuatro combinaciones (`.github/workflows/tests.yml:23-27` (`windows-latest`)), calidad, servicio con prueba de humo y ZAP, CodeQL; además, la construcción de Sliplane ejecuta la batería | Sintéticos | Ninguna persistente |
| Validación (preproducción) | Un servicio en Sliplane, una instancia, con volumen para `CEDIAL_DADES` | Ficticios (S-002) | `CEDIAL_ENTORN=validacio` (`.env.example:27` (`CEDIAL_ENTORN=validacio`)), `CEDIAL_USUARI`, `CEDIAL_CONTRASENYA`, `CEDIAL_DADES`, `PORT`; opcionales `CEDIAL_VERSIO`, `CEDIAL_NIVELL`, `CEDIAL_ESCRIPTURES_PER_MINUT` |
| Producción | No existe | — | `N/A` |

- Los controles que piden evidencia de despliegue, salud, copias, restauración y operación se evalúan sobre el entorno de validación.
- Los que solo tienen sentido con producción (promoción entre entornos, despliegue progresivo) se proponen como `N/A`, uno a uno, en las tareas de la fase 9.
- Antes de los validadores, cada versión pasa por el CI y por la batería en la construcción; un despliegue con un test en rojo no llega a publicarse (`tests/test_desplegament.py:43` (`test_the_site_is_built_only_after_the_whole_suite_passes`)).
- Tras cada despliegue, una persona lanza `Verifica el desplegament`, que pasa la prueba de humo contra el servicio (`.github/workflows/desplegament.yml:7-11` (`workflow_dispatch`); `T-005`). Nunca se ha lanzado: no hay entorno desplegado.

## Justificación

Un entorno llamado «producción» con datos ficticios no añade garantías y aumenta el riesgo de que una propuesta se tome por un dictamen (R-001). El único entorno real es el que usan los juristas; operarlo con los controles de preproducción es lo proporcionado.

## Consecuencias

- **No hay ensayo previo:** un despliegue defectuoso que pase los tests lo ven los validadores. Mitigación: prueba de humo inmediata, ventana de mantenimiento fuera del horario laboral (resumen §13) y vuelta atrás redesplegando el commit anterior (`T-F09-03`).
- **El volumen es único:** la copia previa a un despliegue (`portal/copia.py`, RF-030) es la única red para el expediente (R-012, R-030).
- `CEDIAL_ENTORN` distingue en el log el entorno; sus valores previstos son `local`, `proves` y `validacio`.
- Si el CEDIAL aprueba las reglas y se plantea un uso real, hay que crear producción y revisar este ADR junto con ADR-003 y ADR-006.
