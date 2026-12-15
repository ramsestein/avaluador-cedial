---
id: T-F07-07
fase: 7
tipo: auditoria
titulo: "Auditoría de seguridad y revisión técnica"
controles: [CT-52]
depende_de: [T-F07-03, T-F07-04, T-F07-05, T-F07-06]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F07-07 — Auditoría de seguridad y revisión técnica

**Fase:** 7 · Revisión técnica y seguridad · **Tipo:** auditoría · **Cierra:** CT-52 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Dictaminar si no quedan hallazgos bloqueantes de seguridad ni de revisión de código.

## Cuándo se ejecuta
Al terminar el resto de la fase 7.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F07-03, T-F07-04, T-F07-05, T-F07-06.

## Fuentes que debe leer
- `docs/generada/revision_seguridad.md`
- `docs/generada/seguridad/modelo_amenazas_actualizado.md`
- `docs/generada/informe_escaneos.md`
- `docs/generada/seguridad/excepciones.md`
- `docs/generada/revision_uso_ia.md`
- `docs/generada/informe_pentest.md`
- `docs/generada/revision_codigo.md`

## Salida esperada
- `docs/auditorias/T-F07-07.md`

## Criterios de aceptación
- [ ] No hay hallazgos críticos o altos abiertos sin excepción vigente y aprobada.
- [ ] Las excepciones no han caducado.
- [ ] Los controles del Checklist §4 y §6 tienen evidencia.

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
| 2026-12-15 | [`T-F07-07_20261215-0113.md`](../../docs/logs/T-F07-07_20261215-0113.md) | Auditoría de seguridad: REJECTED propuesto para la puerta 7 (1 FAIL: dos altos de gobierno sin excepción aprobada; 2 PENDING). 19 de 19 afirmaciones contrastadas son ciertas. Bloquean: escáneres del CI sin ejecutar, sin prueba de penetración, H-01 fuera de la revisión de seguridad, sin escala de severidad común. CT-52 PENDING. Preguntas Q-174, Q-175. |
| 2026-12-15 | [`T-F07-07_20261215-0205`](../../docs/logs/T-F07-07_20261215-0205.md) | Repetición acotada sobre 337288c: REJECTED propuesto de nuevo. Resueltos AU-04, AU-06, AU-09…AU-11; 13 de 13 afirmaciones nuevas ciertas en el código. Siguen 5 altos abiertos con la escala común (HS-01, HS-02, HS-05, HS-06, HS-15), excepciones sin aprobar, CT-46/48/50/51 sin evidencia y AU-12 (CT-46, CT-49, CT-51 con «Propuesto PASS» contra sus documentos). CT-52 PENDING; CT-43 cita el dictamen anterior @ 2a19c2e. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
