---
id: T-I01-09
fase: incremento
tipo: auditoria
titulo: "Auditoría del incremento"
controles: [CT-27, CT-30]
depende_de: [T-I01-06, T-I01-07, T-I01-08]
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-09 — Auditoría del incremento

**Incremento:** `01` · **Etapa:** Comprobar · **Tipo:** auditoría · **Cierra:** CT-27, CT-30 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Dictaminar si el incremento está hecho: tareas terminadas con test primero, limpieza, tests, seguridad y documentación, y si el resultado cumple el criterio de éxito del alcance.

## Cuándo se ejecuta
Al terminar la comprobación del incremento.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-06, T-I01-07, T-I01-08.

## Fuentes que debe leer
- `docs/specs/incrementos/I01/alcance.md`
- `tareas/terminadas/`
- `docs/logs/`
- `docs/generada/incrementos/I01/`

## Salida esperada
- `docs/auditorias/T-I01-09.md`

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
| 2026-12-15 | [`T-I01-09_20261215-0141.md`](../../docs/logs/T-I01-09_20261215-0141.md) | CONDITIONAL propuesto. Rojo antes que verde comprobado en las 15 parejas; batería, regresión y cobertura PASS propuesto; 11 de 12 criterios de éxito con PASS propuesto. Bloquean: aprobación de tareas y Q-055/Q-027, segunda revisión de cambios sensibles (Q-018), hallazgos S-01…S-06 y CI (Q-044), medida de rendimiento estable (Q-110). CT-27 PENDING; CT-30 de FAIL a PENDING. Pregunta Q-193. |
| 2026-12-15 | [`T-I01-09_20261215-0234`](../../docs/logs/T-I01-09_20261215-0234.md) | Segunda auditoría, acotada a T-016: CONDITIONAL propuesto. Test primero de T-016 verificado (rojo padre directo del verde) y puerta completa sobre a077c62 en verde: H-04 resuelto, C-7 cumplida. Faltan fila de CA-024 y recuento en el informe (H-09). T-017 no está cubierta. CT-27, CT-30 PENDING. |
| 2026-12-15 | [`T-I01-09_20261215-0310`](../../docs/logs/T-I01-09_20261215-0310.md) | Tercera auditoría, acotada a T-017: CONDITIONAL propuesto. Test primero de T-017 verificado y puerta sobre ad6c3bd registrada; C-10 cumplida; criterios 13 y 14 con PASS propuesto. Menor H-11 (dos citas sin commit). CT-27, CT-30 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
