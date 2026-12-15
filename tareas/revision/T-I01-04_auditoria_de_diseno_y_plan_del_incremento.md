---
id: T-I01-04
fase: incremento
tipo: auditoria
titulo: "Auditoría de diseño y plan del incremento"
controles: [CT-02, CT-25]
depende_de: [T-I01-03]
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-04 — Auditoría de diseño y plan del incremento

**Incremento:** `01` · **Etapa:** Planificar · **Tipo:** auditoría · **Cierra:** CT-02, CT-25 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Comprobar que el diseño y las tareas del incremento cubren su alcance, respetan la base y son ejecutables por separado.

## Cuándo se ejecuta
Antes de ejecutar la primera tarea `T-xxx` del incremento y cada vez que se añadan tareas.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-03.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/specs/`
- `docs/generada/plan_implementacion.md`
- `tareas/pendientes/`

## Salida esperada
- `docs/auditorias/T-I01-04.md`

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
| 2026-12-14 | [`T-I01-04_20261214-2303.md`](../../docs/logs/T-I01-04_20261214-2303.md) | Auditoría independiente del diseño y plan de I01 sobre ba74abb: dictamen propuesto CONDITIONAL. 5 criterios: 2 PASS, 2 FAIL, 1 PENDING. Hallazgos H-01…H-13. CT-02 y CT-25 PENDING. Preguntas Q-052…Q-058 registradas. |
| 2026-12-15 | [`T-I01-04_20261215-0052`](../../docs/logs/T-I01-04_20261215-0052.md) | Nueva auditoría sobre 5c089f8: CONDITIONAL propuesto (3 PASS, 1 FAIL por 11 parejas de tareas que comparten fichero sin dependencia, 1 PENDING). Condiciones: decidir Q-027, Q-054, Q-085; dependencias o excepción; integrar T-014 en alcance, diseño y plan; repetir acotada. CT-23…CT-25 PENDING. Preguntas Q-160, Q-161. |
| 2026-12-15 | [`T-I01-04_20261215-0136`](../../docs/logs/T-I01-04_20261215-0136.md) | Tercera auditoría (acotada, C-5) sobre e7644e2: CONDITIONAL propuesto; criterios 1, 4, 5 PASS, 2 y 3 PENDING, ninguno FAIL. T-014 y T-015 bien integradas. Condiciones: Q-027/Q-177, excepción de las 13 parejas (Q-053, Q-173, Q-189), Q-054/Q-077/Q-085/Q-172, rehacer §1.3 y §1.4 del diseño contra la base nueva (H-20), otra repetición acotada. CT-02, CT-23…CT-25 PENDING. |
| 2026-12-15 | [`T-I01-04_20261215-0231`](../../docs/logs/T-I01-04_20261215-0231.md) | Cuarta auditoría, acotada a T-016: CONDITIONAL propuesto. T-016 bien recogida, sin parejas nuevas; criterios sin cambio de estado (1, 4, 5 PASS propuesto; 2, 3 PENDING). T-017 llegó después y no está cubierta. Pregunta Q-209. |
| 2026-12-15 | [`T-I01-04_20261215-0310`](../../docs/logs/T-I01-04_20261215-0310.md) | Quinta auditoría, acotada a T-017: CONDITIONAL propuesto. T-017 bien recogida en alcance, diseños y plan; H-29 resuelto. Menores nuevos H-30 (tercera pareja T-006–T-017 sin dependencia) y H-31 (cuatro textos); siguen H-27 y H-28. Pregunta Q-216. CT-02, CT-23…CT-25 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
