---
id: T-Inn-04
fase: incremento
tipo: auditoria
titulo: "Auditoría de diseño y plan del incremento"
controles: [CT-02, CT-25]
depende_de: [T-Inn-03]
requisitos: []
origen: incremento
peticion: P-nnn            # petición que abrió el incremento (docs/peticiones/)
---

# T-Inn-04 — Auditoría de diseño y plan del incremento

**Incremento:** `nn` · **Etapa:** Planificar · **Tipo:** auditoría · **Cierra:** CT-02, CT-25 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Comprobar que el diseño y las tareas del incremento cubren su alcance, respetan la base y son ejecutables por separado.

## Cuándo se ejecuta
Antes de ejecutar la primera tarea `T-xxx` del incremento y cada vez que se añadan tareas.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-Inn-03.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/specs/`
- `docs/generada/plan_implementacion.md`
- `tareas/pendientes/`

## Salida esperada
- `docs/auditorias/T-Inn-04.md`

## Criterios de aceptación
- [ ] Cada RF y CA del alcance tiene diseño y tarea.
- [ ] El diseño respeta la arquitectura base y sus convenciones, o los cambios base están identificados con su ADR.
- [ ] Ninguna tarea carece de requisitos, alcance, tests o validaciones; no hay tareas que modifiquen lo mismo sin dependencia declarada.
- [ ] Cada tarea nueva enlaza la petición que la originó en `docs/peticiones/`, y cada petición lista las tareas que generó.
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
| | | |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
