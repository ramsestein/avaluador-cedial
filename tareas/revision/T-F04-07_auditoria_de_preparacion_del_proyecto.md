---
id: T-F04-07
fase: 4
tipo: auditoria
titulo: "Auditoría de preparación del proyecto"
controles: [CT-22]
depende_de: [T-F04-04, T-F04-05, T-F04-06]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F04-07 — Auditoría de preparación del proyecto

**Fase:** 4 · Preparación · **Tipo:** auditoría · **Cierra:** CT-22 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Comprobar que la base técnica cumple la estructura, la calidad, la observabilidad base, la CI, Docker y las reglas antes de implementar funcionalidades.

## Cuándo se ejecuta
Antes de abrir el primer incremento: ningún incremento empieza sin esta auditoría aprobada.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F04-04, T-F04-05, T-F04-06.

## Fuentes que debe leer
- Estructura y configuración base del repositorio (herramientas de calidad, logging base, CI, Docker)
- Resultados de CI del commit auditado
- `docs/specs/arquitectura.md`
- `docs/specs/estrategia_testing.md`
- `docs/specs/observabilidad.md`
- `docs/generada/reglas_desarrollo.md`

## Salida esperada
- `docs/auditorias/T-F04-07.md`

## Criterios de aceptación
- [ ] Existen y funcionan los entregables de T-F04-01 … T-F04-06 (evidencia de CI del commit auditado).
- [ ] No hay secretos en el repositorio.
- [ ] El build y los tests iniciales pasan en CI.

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
| 2026-12-14 | [`T-F04-07_20261214-2225.md`](../../docs/logs/T-F04-07_20261214-2225.md) | Auditoría independiente de la preparación del repositorio sobre 48f7b3e: dictamen propuesto CONDITIONAL. 29 criterios: 15 PASS, 3 FAIL, 10 PENDING, 1 N/A. Hallazgos H-01…H-24; correcciones en T-003, T-008, T-009 y T-010. CT-18 y CT-21 FAIL; CT-15, CT-16, CT-17, CT-19, CT-20 y CT-22 PENDING. Preguntas Q-044…Q-049 registradas. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
