---
id: T-F01-01
fase: 1
tipo: auditoria
titulo: "Auditoría de completitud y coherencia del resumen del proyecto"
controles: [CT-03, CT-04, CT-05]
depende_de: [T-F00-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F01-01 — Auditoría de completitud y coherencia del resumen del proyecto

**Fase:** 1 · Requisitos · **Tipo:** auditoría · **Cierra:** CT-03, CT-04, CT-05 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Comprobar que el resumen del proyecto contiene toda la información que exigen las normas y que es coherente internamente, antes de iniciar cualquier otra tarea.

## Cuándo se ejecuta
Tras preparar el repositorio y antes que cualquier otra tarea, en cuanto el resumen esté relleno.

## Antes de empezar
- Esta tarea puede ejecutarse aunque la puerta 1 no esté superada: su función es comprobarla.
- Tareas de las que depende, en `tareas/terminadas/`: T-F00-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §1, §4.2, §7.1
- `docs/basic_specs/documentos_requisitos_ejemplos/`

## Salida esperada
- `docs/auditorias/T-F01-01.md`

## Criterios de aceptación
- [ ] Cada control C-01 … C-16 tiene estado y, si es N/A, justificación.
- [ ] El bloque 18 identifica a los tres responsables del resumen (del proyecto, técnico y funcional).
- [ ] Todos los IDs son únicos y siguen el formato del resumen.
- [ ] Cada RF tiene actor, entrada, resultado esperado, reglas, errores, al menos un CA, prioridad y marca de criticidad; cada CA cita un RF existente.
- [ ] Cada RF de prioridad Must aparece en al menos una HU; cada RN está enlazada a un RF.
- [ ] Cada RNF tiene umbral medible y método de verificación, o N/A justificado.
- [ ] Cada objetivo tiene resultados clave medibles con valor de partida, meta y plazo; cada KPI tiene definición, fuente de datos, línea base, meta y frecuencia, y se relaciona con un OKR, RF o RNF.
- [ ] Cada riesgo tiene responsable, tratamiento y fecha de revisión; cada integración tiene responsable y contacto.
- [ ] No quedan preguntas bloqueantes abiertas.
- [ ] Las incoherencias detectadas se proponen como preguntas `Q-xxx` en el dictamen y en `docs/PREGUNTAS.md`, continuando la numeración del resumen (no se editan en el resumen).
- [ ] Si el dictamen es favorable, las preguntas no bloqueantes que sigan abiertas en el resumen §16 están trasladadas a `docs/PREGUNTAS.md`, con su ID original.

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
| 2026-12-14 | [`T-F01-01_20261214-2221.md`](../../docs/logs/T-F01-01_20261214-2221.md) | Auditoría independiente del resumen v0.3: dictamen propuesto REJECTED (puerta 1 no superada: nueve preguntas bloqueantes sin respuesta). 11 criterios: 4 PASS, 5 FAIL, 1 PENDING, 1 N/A. CT-03 y CT-04 PENDING, CT-05 FAIL. Preguntas Q-028…Q-043 registradas. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
