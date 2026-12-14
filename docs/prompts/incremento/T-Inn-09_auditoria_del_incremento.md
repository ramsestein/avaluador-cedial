---
id: T-Inn-09
fase: incremento
tipo: auditoria
titulo: "Auditoría del incremento"
controles: [CT-27, CT-30]
depende_de: [T-Inn-06, T-Inn-07, T-Inn-08]
requisitos: []
origen: incremento
peticion: P-nnn            # petición que abrió el incremento (docs/peticiones/)
---

# T-Inn-09 — Auditoría del incremento

**Incremento:** `nn` · **Etapa:** Comprobar · **Tipo:** auditoría · **Cierra:** CT-27, CT-30 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Dictaminar si el incremento está hecho: tareas terminadas con test primero, limpieza, tests, seguridad y documentación, y si el resultado cumple el criterio de éxito del alcance.

## Cuándo se ejecuta
Al terminar la comprobación del incremento.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-Inn-06, T-Inn-07, T-Inn-08.

## Fuentes que debe leer
- `docs/specs/incrementos/Inn/alcance.md`
- `tareas/terminadas/`
- `docs/logs/`
- `docs/generada/incrementos/Inn/`

## Salida esperada
- `docs/auditorias/T-Inn-09.md`

## Criterios de aceptación
- [ ] Todas las tareas `T-xxx` del incremento están en `tareas/terminadas/` con la aprobación del responsable técnico.
- [ ] El log de cada tarea `T-xxx` muestra el test en rojo antes del código y en verde después.
- [ ] Tests, regresión, cobertura y seguridad del incremento sin incumplimientos bloqueantes.
- [ ] Resultado medido frente al criterio de éxito del alcance (incluido, si lo hubo, el piloto en staging; nunca en producción).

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
