---
id: T-F07-03
fase: 7
tipo: documentacion
titulo: "Registro de excepciones de seguridad y revisión de riesgos"
controles: [CT-48]
depende_de: [T-F07-01, T-F07-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F07-03 — Registro de excepciones de seguridad y revisión de riesgos

**Fase:** 7 · Revisión técnica y seguridad · **Tipo:** documentación · **Cierra:** CT-48 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Mantener el registro de excepciones de seguridad y proponer la actualización del registro de riesgos del resumen.

## Cuándo se ejecuta
Tras la revisión y los escaneos; se mantiene vivo hasta el cierre.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F07-01, T-F07-02.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §15
- `docs/generada/revision_seguridad.md`
- `docs/generada/informe_escaneos.md`

## Salida esperada
- `docs/generada/seguridad/excepciones.md`

## Criterios de aceptación
- [ ] Cada excepción tiene riesgo, justificación, controles compensatorios, responsable, fecha de caducidad y aprobación humana.
- [ ] Ninguna excepción omite obligaciones legales o controles no dispensables.
- [ ] Los riesgos nuevos o cambiados se proponen como `R-xxx`.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F07-03_20261215-0051.md`](../../docs/logs/T-F07-03_20261215-0051.md) | Registro de excepciones: 15 de aplicación y 8 de herramientas, con riesgo, controles compensatorios y caducidad propuesta; ninguna aprobada. EX-12 (nombres en el historial público) pide decisión expresa. CT-48 PENDING. Preguntas Q-143, Q-144. |
| 2026-12-15 | [`T-F07-03_20261215-0128`](../../docs/logs/T-F07-03_20261215-0128.md) | Correcciones de la auditoría T-F07-07: las 28 excepciones tienen fecha de caducidad; nuevas EX-16…EX-19 y EX-T09 (H-01, H-10, A-18, A-23, avisos de escáneres). Ninguna aprobada. CT-48 PENDING. Pregunta Q-181. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
