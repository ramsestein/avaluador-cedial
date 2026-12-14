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

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
