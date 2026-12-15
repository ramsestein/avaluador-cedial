---
id: T-F02-02
fase: 2
tipo: auditoria
titulo: "Auditoría del diseño base"
controles: [CT-13]
depende_de: [T-F02-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F02-02 — Auditoría del diseño base

**Fase:** 2 · Diseño · **Tipo:** auditoría · **Cierra:** CT-13 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Comprobar que el diseño base cubre lo que comparten todos los módulos sin contradecir el resumen y que todos sus entregables existen.

## Cuándo se ejecuta
Al terminar el diseño base y antes de planificar los incrementos o preparar el repositorio.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F02-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/specs/arquitectura.md`
- `docs/specs/modelo_datos.md`
- `docs/specs/api/`
- `docs/specs/adr/`
- `docs/specs/seguridad/modelo_amenazas.md`
- `docs/specs/observabilidad.md`
- `docs/specs/estrategia_testing.md`

## Salida esperada
- `docs/auditorias/T-F02-02.md`

## Criterios de aceptación
- [ ] Existen las siete partes de T-F02-01 (A–G), cada una en su fichero.
- [ ] Las siete partes son coherentes entre sí (catálogo de errores, campos de log, operaciones y ADR coinciden en todas).
- [ ] Cada RNF, INT y restricción transversal del resumen tiene respuesta en la base; lo propio de un módulo queda para su incremento.
- [ ] No hay elementos de diseño sin requisito que los justifique.
- [ ] Las discordancias se proponen como `Q-xxx`.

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
| 2026-12-14 | [`T-F02-02_20261214-2316.md`](../../docs/logs/T-F02-02_20261214-2316.md) | Auditoría independiente del diseño base sobre ba74abb: dictamen propuesto REJECTED (3 PASS, 1 FAIL, 1 PENDING; 28 de 33 criterios de T-F02-01 en PASS). Hallazgos H-01…H-11; condiciones C-1…C-9. CT-13 PENDING. Preguntas Q-062…Q-064. |
| 2026-12-15 | [`T-F02-02_20261215-0140`](../../docs/logs/T-F02-02_20261215-0140.md) | Nueva auditoría sobre b1ab940: REJECTED propuesto sin ningún criterio en FAIL (1, 2, 3, 5 PASS; 4 PENDING por Q-026, Q-042). H-01…H-11 resueltos; bloquean decisiones del responsable: puerta 1, ADR y N/A, Q-026/Q-042, numeración de riesgos (Q-063, Q-190). Nuevos N-01…N-06 no bloqueantes. CT-13 PENDING. Preguntas Q-190…Q-192. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
