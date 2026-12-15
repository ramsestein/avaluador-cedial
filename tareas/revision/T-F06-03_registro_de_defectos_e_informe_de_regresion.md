---
id: T-F06-03
fase: 6
tipo: documentacion
titulo: "Registro de defectos e informe de regresión"
controles: [CT-37]
depende_de: [T-F06-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F06-03 — Registro de defectos e informe de regresión

**Fase:** 6 · Testing · **Tipo:** documentación · **Cierra:** CT-37 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Mantener el registro de defectos detectados y el resultado de la regresión.

## Cuándo se ejecuta
Con la implementación cerrada; se mantiene vivo hasta el cierre.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F06-01.

## Fuentes que debe leer
- Resultados de CI
- Logs de tareas en `docs/logs/`

## Salida esperada
- `docs/generada/registro_defectos.md`

## Criterios de aceptación
- [ ] Cada defecto tiene ID, severidad, RF afectado, estado y tarea de corrección.
- [ ] No quedan defectos críticos abiertos, o se indica explícitamente.
- [ ] La regresión se ha ejecutado sobre el commit candidato y su resultado está enlazado.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F06-03_20261215-0100.md`](../../docs/logs/T-F06-03_20261215-0100.md) | Registro de defectos: 100 (29 corregidos con rojo/verde, 71 abiertos; ningún crítico abierto según una escala propuesta, 7 altos abiertos). Regresión 545/545 local. CT-37 PENDING. Preguntas Q-165…Q-169. |
| 2026-12-15 | [`T-F06-03_20261215-0150`](../../docs/logs/T-F06-03_20261215-0150.md) | Registro rehecho como lista única (N-1, N-7 de T-F06-07): 127 defectos (29 corregidos, 98 abiertos), con HS-01…HS-15, H-01…H-21, E-05, rendimiento y accesibilidad; escala común propuesta (Q-174); 13 altos abiertos, 0 críticos (DEF-271 Crítica por la letra: Q-196); DEF-121 sin prueba que lo ejerza. CT-37 PENDING. Preguntas Q-196, Q-197. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
