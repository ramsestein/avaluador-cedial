---
id: T-F06-06
fase: 6
tipo: coordinacion
titulo: "Pruebas de aceptación de usuario (UAT)"
controles: [CT-40]
depende_de: [T-F05-03]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F06-06 — Pruebas de aceptación de usuario (UAT)

**Fase:** 6 · Testing · **Tipo:** coordinación · **Cierra:** CT-40 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Preparar y coordinar las pruebas de aceptación con usuarios o responsables funcionales según el plan de UAT, y registrar resultados y aceptación. La ejecución la realizan personas.

## Cuándo se ejecuta
Con la implementación cerrada. Necesita usuarios reales: coordinar la fecha con antelación.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F05-03.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §1, §4, §8
- `docs/specs/estrategia_testing.md`

## Salida esperada
- `docs/generada/informe_uat.md`

## Criterios de aceptación
- [ ] Participantes, fecha, versión probada y escenarios ejecutados.
- [ ] Resultado por CA o escenario y defectos registrados.
- [ ] Conformidad del responsable funcional registrada con nombre y fecha.

## Reglas de esta tarea
- La tarea la ejecutan personas o equipos externos; el agente prepara el material y registra resultados.
- No ejecutes pruebas intrusivas ni accedas a entornos sin autorización expresa.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| | | |
| 2026-12-15 | [`T-F06-06_20261214-2347`](../../docs/logs/T-F06-06_20261214-2347.md) | Preparación, sin ejecutar la UAT: plan con participantes, 11 precondiciones, 9 escenarios y acta vacía (docs/generada/informe_uat.md). Sigue en pendientes: la UAT la hacen personas. Su aviso del motor con contraseña se confirmó y se corrigió en T-014. Preguntas Q-088…Q-090. |
| 2026-12-15 | [`T-F06-06_20261215-0145`](../../docs/logs/T-F06-06_20261215-0145.md) | Plan de UAT rehecho contra el código congelado (N-6, N-8): §0 con los cambios desde 0b6f481, credencial corregida en T-014, ESC-09 con copia, restauración y prueba de humo, precondición P12 del límite de escrituras. Sigue sin ejecutar: la hacen personas. CT-40 PENDING. Preguntas Q-194, Q-195. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
