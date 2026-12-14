---
id: T-F08-05
fase: 8
tipo: auditoria
titulo: "Auditoría de coherencia entre resumen, specs, documentación y código"
controles: [CT-62]
depende_de: [T-F08-01, T-F08-02, T-F08-03, T-F08-04]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F08-05 — Auditoría de coherencia entre resumen, specs, documentación y código

**Fase:** 8 · Documentación · **Tipo:** auditoría · **Cierra:** CT-62 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Detectar discordancias entre lo funcional (resumen), lo diseñado (specs), lo documentado (generada) y lo implementado (código).

## Cuándo se ejecuta
Al terminar el resto de la fase 8.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F08-01, T-F08-02, T-F08-03, T-F08-04.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/specs/`
- `docs/generada/`
- Código
- `README.md`

## Salida esperada
- `docs/auditorias/T-F08-05.md`

## Criterios de aceptación
- [ ] Cada RF del resumen tiene implementación y test localizados.
- [ ] No hay funcionalidad implementada sin requisito.
- [ ] La documentación generada y el README coinciden con el código del commit auditado.
- [ ] Están todos los documentos del Estándar §12 y del Checklist §12.
- [ ] Cada discordancia se propone como `Q-xxx` o como tarea nueva.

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
| 2026-12-15 | [`T-F08-05_20261215-0240.md`](../../docs/logs/T-F08-05_20261215-0240.md) | Coherencia sobre 6f70582: CONDITIONAL propuesto. Lo concreto coincide (0 discordancias en 24 documentos). FAIL en: funcionalidad sin requisito (publicación en GitHub Pages, Q-207; límites, Q-026/Q-042), secciones de diferencias escritas contra las specs anteriores (api.md §9, arquitectura.md §10-11, modelo_datos.md §10, diseno_funcional.md §4) y documentos de la matriz que faltan (fase 11, revisión del incremento; Q-208). CT-62 PENDING (propuesto FAIL). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
