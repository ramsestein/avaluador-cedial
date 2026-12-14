---
id: T-F07-05
fase: 7
tipo: coordinacion
titulo: "Prueba de penetración o revisión especializada"
controles: [CT-50]
depende_de: [T-F07-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F07-05 — Prueba de penetración o revisión especializada

**Fase:** 7 · Revisión técnica y seguridad · **Tipo:** coordinación · **Cierra:** CT-50 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Preparar el alcance, coordinar la ejecución por un equipo especializado y registrar los hallazgos y su tratamiento. La ejecución no la realiza el agente.

## Cuándo se ejecuta
Tras la revisión de seguridad. Necesita un equipo externo: solicitarlo con antelación.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F07-01.

## Fuentes que debe leer
- `docs/specs/seguridad/modelo_amenazas.md`
- `docs/generada/revision_seguridad.md`

## Salida esperada
- `docs/generada/informe_pentest.md` (resumen y tratamiento de hallazgos)

## Criterios de aceptación
- [ ] Alcance acordado por escrito con el responsable de seguridad.
- [ ] Informe del equipo especializado referenciado.
- [ ] Cada hallazgo tiene tarea de corrección o excepción en `seguridad/excepciones.md`.
- [ ] Los hallazgos corregidos se han vuelto a probar.

## Reglas de esta tarea
- La tarea la ejecutan personas o equipos externos; el agente prepara el material y registra resultados.
- No ejecutes pruebas intrusivas ni accedas a entornos sin autorización expresa.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| | | |
| 2026-12-15 | [`T-F07-05_20261214-2347`](../../docs/logs/T-F07-05_20261214-2347.md) | Preparación, sin ninguna prueba de ataque: encargo con alcance, 22 casos PP-01…PP-22, reglas y plantillas (docs/generada/informe_pentest.md). Sigue en pendientes: la prueba la hace alguien independiente. Preguntas Q-091…Q-094. |
| 2026-12-15 | [`T-F07-05_20261215-0133`](../../docs/logs/T-F07-05_20261215-0133.md) | Preparación actualizada a 5c089f8 (AU-02): copia y restauración, prueba de humo, flujo de verificación (HS-15), HS-01; PP-08 reescrito; casos nuevos PP-23…PP-31. Ningún caso ejecutado: la prueba la hace una persona o equipo independiente. Pregunta Q-183. CT-50 PENDING. |
| 2026-12-15 | [`T-F07-05_20261215-0213`](../../docs/logs/T-F07-05_20261215-0213.md) | El encargo usa la escala común propuesta; con ella HS-02 es alta (coherencia de T-F07-07). La prueba sigue sin hacer. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
