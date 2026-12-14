---
id: T-F09-05
fase: 9
tipo: documentacion
titulo: "Despliegue en staging, verificación de infraestructura y smoke tests"
controles: [CT-68, CT-69]
depende_de: [T-F09-03, T-F09-04]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F09-05 — Despliegue en staging, verificación de infraestructura y smoke tests

**Fase:** 9 · Despliegue · **Tipo:** documentación · **Cierra:** CT-68, CT-69 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Registrar el despliegue en staging del artefacto candidato: verificación de infraestructura, health checks, smoke tests, integraciones, logs y métricas. El agente no ejecuta acciones en producción.

## Cuándo se ejecuta
Con el artefacto candidato final.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-03, T-F09-04.

## Fuentes que debe leer
- `docs/generada/despliegue.md`
- Resultados de CD
- `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md` §9, §10

## Salida esperada
- `docs/generada/evidencia_staging.md`

## Criterios de aceptación
- [ ] Se indica versión, commit y artefacto desplegado.
- [ ] Infraestructura verificada: recursos y límites, DNS, certificados, conectividad, accesos controlados y dependencias externas disponibles.
- [ ] Health checks y smoke tests superados con evidencia.
- [ ] Cada integración INT verificada en staging.
- [ ] Logs y métricas visibles tras el despliegue.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F09-05_20261215-0044.md`](../../docs/logs/T-F09-05_20261215-0044.md) | Plantilla de evidencia del entorno de validación, todo en PENDING: no hay entorno desplegado. CT-68 y CT-69 PENDING. Pregunta Q-109. |
| 2026-12-15 | [`T-F09-05_20261215-0117`](../../docs/logs/T-F09-05_20261215-0117.md) | Corrección de la auditoría T-F10-04 (H-06, H-09): la comprobación de alertas tras desplegar pasa de N/A a PENDING con qué mirar; texto real de fum.py. CT-69 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
