---
id: T-F10-04
fase: 10
tipo: auditoria
titulo: "Auditoría de operación"
controles: [CT-76]
depende_de: [T-F10-02, T-F10-03]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F10-04 — Auditoría de operación

**Fase:** 10 · Operación · **Tipo:** auditoría · **Cierra:** CT-76 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Dictaminar si la operación está preparada: procedimientos, responsables, riesgos comunicados y seguimiento definido.

## Cuándo se ejecuta
Al terminar el resto de la fase 10.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F10-02, T-F10-03.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §13
- `docs/generada/manual_operacion.md`
- `docs/generada/runbooks/`
- `docs/generada/respuesta_incidentes.md`
- `docs/generada/operacion_continua.md`

## Salida esperada
- `docs/auditorias/T-F10-04.md`

## Criterios de aceptación
- [ ] Existe responsable de operación, de soporte y de alertas con nombre.
- [ ] Cada alerta crítica tiene runbook.
- [ ] Hay simulacro de incidente y prueba de restauración registrados.
- [ ] Los riesgos residuales están comunicados al responsable del proyecto.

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
| 2026-12-15 | [`T-F10-04_20261215-0110.md`](../../docs/logs/T-F10-04_20261215-0110.md) | Auditoría de operación: CONDITIONAL propuesto (2 PASS, 1 FAIL: sin simulacro ni restauración en el entorno; 1 PENDING: riesgos residuales sin aceptar). Correcciones de documentación H-01…H-07, H-09. CT-76 PENDING. Preguntas Q-170, Q-171. |
| 2026-12-15 | [`T-F10-04_20261215-0204`](../../docs/logs/T-F10-04_20261215-0204.md) | Repetición acotada sobre 337288c: CONDITIONAL propuesto de nuevo. Corregidos H-01, H-02, H-04…H-07, H-09; criterio 2 PASS. Siguen el simulacro, la restauración en el entorno y la aceptación de riesgos (Q-170, Q-190). Nuevos: N-01 (despliegue.md pide la copia después de integrar), N-03 (AL-10 y AL-13 ampliadas en la base), menores N-02, N-04, N-05. CT-76 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
