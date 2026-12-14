---
id: T-F10-03
fase: 10
tipo: documentacion
titulo: "Procedimiento operativo de monitorización, mantenimiento y costes"
controles: [CT-73, CT-74, CT-75]
depende_de: [T-F10-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F10-03 — Procedimiento operativo de monitorización, mantenimiento y costes

**Fase:** 10 · Operación · **Tipo:** documentación · **Cierra:** CT-73, CT-74, CT-75 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Documentar la operación continua: revisión periódica de logs, métricas, KPI, alertas e incidentes, gestión de cambios y parches, revisión de dependencias y vulnerabilidades, revisión de accesos y permisos, deuda técnica, verificación de backups, plan de mantenimiento con impacto en producción y control de costes.

## Cuándo se ejecuta
Tras el manual de operación.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F10-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §2.2, §13, §14
- `docs/generada/observabilidad/`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §6.8, §11
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §15

## Salida esperada
- `docs/generada/operacion_continua.md`

## Criterios de aceptación
- [ ] Periodicidad y responsable de cada revisión.
- [ ] Plan de mantenimiento y comunicación del impacto en producción.
- [ ] Seguimiento de costes y consumo frente al límite del resumen §14.
- [ ] Seguimiento periódico de cada KPI del resumen frente a su meta, con frecuencia, responsable y qué se hace si se desvía.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F10-03_20261215-0049.md`](../../docs/logs/T-F10-03_20261215-0049.md) | Operación continua: calendario de revisiones con responsable, costes y KPI con meta y fuente; nada medido aún. CT-73…CT-75 PENDING. |
| 2026-12-15 | [`T-F10-03_20261215-0119`](../../docs/logs/T-F10-03_20261215-0119.md) | Referencias corregidas según la auditoría T-F10-04 (H-03, H-09, H-10): sección correcta, una sola pregunta por cuestión, afirmaciones desfasadas. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
