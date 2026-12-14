---
id: T-F11-03
fase: 11
tipo: auditoria
titulo: "Auditoría de cierre y evidencia de entrega"
controles: [CT-79, CT-80, CT-81, CT-82]
depende_de: [T-F11-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F11-03 — Auditoría de cierre y evidencia de entrega

**Fase:** 11 · Cierre · **Tipo:** auditoría · **Cierra:** CT-79, CT-80, CT-81, CT-82 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Verificar que todas las tareas están terminadas, que el checklist técnico no tiene controles en FAIL o PENDING, que existe cada documento de la matriz documental, y generar la evidencia de entrega.

## Cuándo se ejecuta
Última tarea del proyecto.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F11-02.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §2
- `docs/CHECKLIST_TECNICO.md`
- `docs/MATRIZ_DOCUMENTAL.md`
- `tareas/`
- `docs/logs/`
- `docs/auditorias/`
- `docs/generada/trazabilidad_completa.md`
- `docs/basic_specs/EJEMPLO_EVIDENCIAS_ENTREGA.md`

## Salida esperada
- `docs/auditorias/T-F11-03_evidencia_entrega.md`

## Criterios de aceptación
- [ ] Todas las tareas están en `tareas/terminadas/`.
- [ ] Cada tarea terminada tiene al menos un log en `docs/logs/` con los campos del Estándar §4.9.
- [ ] Ningún control del checklist técnico está en FAIL o PENDING.
- [ ] Ninguna pregunta de `docs/PREGUNTAS.md` está `ABIERTA`.
- [ ] Cada documento de `docs/MATRIZ_DOCUMENTAL.md` existe en la ruta indicada.
- [ ] Cada afirmación de la evidencia de entrega enlaza su evidencia.
- [ ] La evidencia de entrega recoge el estado de cada OKR y KPI frente a su meta en el momento del cierre.
- [ ] El README final y la revisión final (`T-F11-02`) están terminados.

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
| 2026-12-15 | [`T-F11-03_20261215-0341.md`](../../docs/logs/T-F11-03_20261215-0341.md) | Auditoría de cierre sobre 66eecad: REJECTED propuesto. 0 de 76 tareas terminadas (nada aprobado por el ritmo elegido), 4 FAIL y 78 PENDING, 199 preguntas abiertas; existen los documentos de la matriz (59 de 59 con este) y la evidencia de entrega enlaza cada afirmación; ninguna meta de OKR/KPI medida en el entorno. Condiciones C-1…C-12 por responsable. Preguntas Q-219, Q-220. CT-79 y CT-82 propuesto FAIL; CT-80 y CT-81 propuesto PASS. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
