---
id: T-F03-02
fase: 3
tipo: auditoria
titulo: "Auditoría del mapa de incrementos"
controles: [CT-14]
depende_de: [T-F03-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F03-02 — Auditoría del mapa de incrementos

**Fase:** 3 · Planificación · **Tipo:** auditoría · **Cierra:** CT-14 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Comprobar que el mapa de incrementos cubre todo el resumen y es coherente con el diseño base.

## Cuándo se ejecuta
Tras el mapa de incrementos y antes de abrir el primer incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F03-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/specs/mapa_incrementos.md`
- `docs/specs/arquitectura.md`

## Salida esperada
- `docs/auditorias/T-F03-02.md`

## Criterios de aceptación
- [ ] Ningún RF queda sin incremento asignado.
- [ ] Cada incremento es construible sobre la base sin cambiar decisiones base, o el cambio está identificado.
- [ ] El orden y las dependencias son coherentes.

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
| 2026-12-14 | [`T-F03-02_20261214-2317.md`](../../docs/logs/T-F03-02_20261214-2317.md) | Auditoría independiente del mapa de incrementos sobre ba74abb: dictamen propuesto REJECTED (1 PASS, 1 FAIL, 1 PENDING). Hallazgos H-01…H-07. CT-14 PENDING. Sin preguntas nuevas (bloquean Q-026, Q-027, Q-062). |
| 2026-12-15 | [`T-F03-02_20261215-0135`](../../docs/logs/T-F03-02_20261215-0135.md) | Nueva auditoría sobre b1ab940: REJECTED propuesto por decisiones del responsable sobre la base (C-1: auditar y aprobar la base, Q-062; C-2: Q-054, Q-085, Q-172), no por el mapa. Criterios 1 y 3 PASS propuesto; desajustes menores H-08…H-12. CT-14 PENDING. Pregunta Q-188. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
