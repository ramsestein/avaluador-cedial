# ADR-009 — Un único entorno desplegado, «Validación», que hace de preproducción; sin producción en este alcance

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | Resumen §12 (entornos) y §13 (operación); S-001; Q-008; INT-003; RNF-002; R-002; decisión del responsable (`docs/peticiones/P-001_20261214-2108.md:57`); controles CT-18, CT-63 … CT-76 |

## Contexto

El Estándar §3.3 pide entornos diferenciados: local, pruebas, preproducción y producción. El resumen decide que hay local, pruebas (CI) y un entorno de «Validación» en Sliplane, y propone producción como `N/A`: no hay producción con expedientes reales mientras las reglas no estén aprobadas (resumen §12). El entorno de validación todavía no está desplegado ni verificado (`T-F09-05`).

## Problema

Varios controles piden evidencia de producción o de un paso preproducción → producción. Hay que decidir contra qué se evalúan.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Crear dos servicios en Sliplane (preproducción y producción) | Simetría con el Estándar | Doble coste con un límite de 20 €/mes (resumen §14); «producción» no tendría usuarios ni datos distintos; llamar producción al entorno de validación contradice R-001 y R-002 |
| **B. Un solo entorno desplegado, «Validación»; producción `N/A`** | Refleja lo que hay; un solo sitio que operar | No se puede ensayar un despliegue antes de que lo vean los validadores |

## Decisión

Se propone la opción B:

| Entorno | Dónde | Datos | Configuración |
|---|---|---|---|
| Local | El equipo de quien desarrolla: `python portal/construeix.py` y `python portal/serveix.py` (`portal/serveix.py:5-7`) | Sintéticos | Variables de `.env.example`; `CEDIAL_ENTORN=local` por defecto |
| Pruebas | GitHub Actions: batería en cuatro combinaciones (`.github/workflows/tests.yml:22-26`), calidad y análisis (`qualitat.yml`, `codeql.yml`); además, la construcción de Sliplane ejecuta la batería (`railpack.json:10-15`) | Sintéticos | Ninguna persistente |
| Validación (preproducción) | Un servicio en Sliplane, una instancia, con volumen para `CEDIAL_DADES` | Ficticios (S-002) | `CEDIAL_ENTORN=validacio`, `CEDIAL_USUARI`, `CEDIAL_CONTRASENYA`, `CEDIAL_DADES`, `PORT`; `CEDIAL_VERSIO` y `CEDIAL_NIVELL` opcionales |
| Producción | No existe | — | `N/A` |

- Los controles que piden evidencia de despliegue, salud, copias, restauración y operación se evalúan sobre el entorno de validación.
- Los que solo tienen sentido con producción (promoción entre entornos, despliegue progresivo) se proponen como `N/A`, uno a uno, en el checklist, en las tareas de la fase 9.
- Antes de los validadores, cada versión pasa por el CI y por la batería en la construcción; un despliegue con un test en rojo no llega a publicarse (`tests/test_desplegament.py:42`).
- Tras cada despliegue se ejecuta la prueba de humo (`portal/fum.py`, **a construir** en `T-005`).

## Justificación

Un entorno llamado «producción» con datos ficticios no añade garantías y aumenta el riesgo de que una propuesta se tome por un dictamen (R-001). El único entorno real es el que usan los juristas; operarlo con los controles de preproducción es lo proporcionado.

## Consecuencias

- **No hay ensayo previo:** un despliegue defectuoso que pase los tests lo ven los validadores. Mitigación: prueba de humo inmediata, ventana de mantenimiento fuera del horario laboral (resumen §13) y vuelta atrás redesplegando el commit anterior (procedimiento en `T-F09-03`).
- **El volumen es único:** la copia previa a un despliegue (RF-030) es la única red para el expediente (R-012).
- La variable `CEDIAL_ENTORN` distingue en el log el entorno; sus valores previstos son `local`, `proves` y `validacio`.
- Si el CEDIAL aprueba las reglas y se plantea un uso real, hay que crear producción y revisar este ADR junto con ADR-003 y ADR-006.
