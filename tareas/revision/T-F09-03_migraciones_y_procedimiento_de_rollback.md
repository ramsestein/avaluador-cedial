---
id: T-F09-03
fase: 9
tipo: documentacion
titulo: "Migraciones y procedimiento de rollback"
controles: [CT-65, CT-66]
depende_de: [T-F09-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F09-03 — Migraciones y procedimiento de rollback

**Fase:** 9 · Despliegue · **Tipo:** documentación · **Cierra:** CT-65, CT-66 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Revisar las migraciones y documentar el rollback: condiciones, responsable, versión estable, procedimiento, impacto de migraciones, recuperación de datos y verificaciones. Registrar la prueba de rollback.

## Cuándo se ejecuta
Tras el plan de despliegue.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-02.

## Fuentes que debe leer
- Migraciones
- `docs/generada/despliegue.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §9.4
- `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md` §8, §13

## Salida esperada
- `docs/generada/rollback.md`

## Criterios de aceptación
- [ ] Cada migración es versionada, revisada y tiene estrategia de compatibilidad o reversión.
- [ ] El procedimiento no asume que revertir código revierte la base de datos.
- [ ] Hay evidencia de una prueba de rollback en staging.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F09-03_20261215-0044.md`](../../docs/logs/T-F09-03_20261215-0044.md) | Procedimiento de rollback escrito (redesplegar un commit anterior o revertir con PR; recuperación con copia.py). Sin migraciones: CT-65 N/A propuesto. Prueba del procedimiento sin hacer: CT-66 PENDING. Preguntas Q-105, Q-106. |
| 2026-12-15 | [`T-F09-03_20261215-0119`](../../docs/logs/T-F09-03_20261215-0119.md) | Referencias corregidas según la auditoría T-F10-04 (H-03, H-09, H-10): sección correcta, una sola pregunta por cuestión, afirmaciones desfasadas. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
