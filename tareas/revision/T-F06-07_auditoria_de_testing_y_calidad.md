---
id: T-F06-07
fase: 6
tipo: auditoria
titulo: "Auditoría de testing y calidad"
controles: [CT-41]
depende_de: [T-F06-02, T-F06-03, T-F06-04, T-F06-05, T-F06-06]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F06-07 — Auditoría de testing y calidad

**Fase:** 6 · Testing · **Tipo:** auditoría · **Cierra:** CT-41 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Dictaminar si la validación es suficiente para avanzar.

## Cuándo se ejecuta
Al terminar el resto de la fase 6.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F06-02, T-F06-03, T-F06-04, T-F06-05, T-F06-06.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/generada/matriz_trazabilidad_tests.md`
- `docs/generada/informe_calidad.md`
- `docs/generada/registro_defectos.md`
- `docs/generada/informe_rendimiento.md`
- `docs/generada/informe_accesibilidad_compatibilidad.md`
- `docs/generada/informe_uat.md`

## Salida esperada
- `docs/auditorias/T-F06-07.md`

## Criterios de aceptación
- [ ] Todos los tests obligatorios pasan en el commit auditado.
- [ ] Se cumplen los umbrales de cobertura.
- [ ] No hay defectos críticos abiertos ni regresiones críticas.
- [ ] Cada RNF verificable tiene resultado medido.
- [ ] La UAT tiene conformidad registrada.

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
| 2026-12-15 | [`T-F06-07_20261215-0131.md`](../../docs/logs/T-F06-07_20261215-0131.md) | Dictamen REJECTED propuesto. Bloquean: no hay UAT (B-1), RNF-001 en navegador y entorno, RNF-002, RNF-006 y RNF-007 sin medir (B-2), CT-33 FAIL parcial: 7 de 19 módulos con prueba de alteración y sin navegador real para RF-026/RF-027 (B-3). Batería, cobertura y defectos PASS propuesto con reservas. CT-41 PENDING (propuesto FAIL). Preguntas Q-184…Q-187. |
| 2026-12-15 | [`T-F06-07_20261215-0229`](../../docs/logs/T-F06-07_20261215-0229.md) | Repetición acotada sobre 6f70582: REJECTED propuesto de nuevo. Pruebas (546 OK en a077c62) y cobertura PASS propuestos con reservas; defectos críticos PENDING por Q-196 (DEF-271); RNF sin medir y sin UAT, FAIL. Resueltos N-1…N-5, N-7, N-8; T-016 bien hecha. Nuevos N-9…N-14 no bloquean. CT-41 PENDING (propuesto FAIL). Pregunta Q-201. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
