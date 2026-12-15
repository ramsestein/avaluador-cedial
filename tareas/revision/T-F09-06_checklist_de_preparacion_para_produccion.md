---
id: T-F09-06
fase: 9
tipo: auditoria
titulo: "Checklist de preparación para producción"
controles: [CT-70]
depende_de: [T-F09-05, T-F07-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F09-06 — Checklist de preparación para producción

**Fase:** 9 · Despliegue · **Tipo:** auditoría · **Cierra:** CT-70 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Cumplimentar `CHECKLIST_PREPARACION_PRODUCCION.md` con estado y evidencia de cada control y emitir el dictamen. La aprobación final es humana.

## Cuándo se ejecuta
Justo antes de pedir la aprobación de producción, con el artefacto candidato final. Se repite antes de cada despliegue a producción con cambios relevantes (Checklist §1).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-05, T-F07-07.

## Fuentes que debe leer
- `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md`
- `docs/CHECKLIST_TECNICO.md`
- `docs/auditorias/`
- `docs/generada/`

## Salida esperada
- `docs/auditorias/T-F09-06_checklist_produccion.md`

## Criterios de aceptación
- [ ] La información del despliegue (Checklist §2) está completa.
- [ ] Cada control de la checklist tiene estado y evidencia; los N/A están justificados.
- [ ] Plan de despliegue y de rollback referenciados (Checklist §13).
- [ ] Dictamen APPROVED / REJECTED / CONDITIONAL según Checklist §14–§15, con la tabla de aprobaciones por rol.

## Reglas de esta tarea
- No ejecutes código ni modifiques nada salvo el dictamen y el estado propuesto en `docs/CHECKLIST_TECNICO.md`.
- Cada criterio lleva estado `PASS` / `FAIL` / `N/A` (justificado) / `PENDING` y evidencia `ruta:líneas @ commit` con el fragmento literal.
- Sin evidencia verificable, el criterio es `PENDING`, nunca `PASS`.
- Lo "funcional" se demuestra con un resultado de ejecución ya existente (CI, informe) del mismo commit.
- Dictamen final: `APPROVED` / `REJECTED` / `CONDITIONAL`. La decisión final es del responsable técnico.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F09-06_20261215-0217.md`](../../docs/logs/T-F09-06_20261215-0217.md) | Checklist de preparación rellenada para el primer despliegue en el entorno de validación: REJECTED propuesto. 167 controles: 0 PASS, 15 FAIL, 12 N/A propuesto, 140 PENDING (72 con Propuesto PASS). Bloquean: sin entorno, sin PR ni CI, altos abiertos sin excepción aprobada, sin simulacro ni restauración en el entorno, sin alertas, sin UAT, sin contacto del proveedor. CT-70 PENDING. Preguntas nuevas: commit candidato y soporte de Sliplane. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
