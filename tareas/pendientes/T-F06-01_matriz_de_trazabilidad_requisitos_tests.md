---
id: T-F06-01
fase: 6
tipo: documentacion
titulo: "Matriz de trazabilidad requisitos → tests"
controles: [CT-31, CT-32, CT-33, CT-34]
depende_de: [T-F05-03]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F06-01 — Matriz de trazabilidad requisitos → tests

**Fase:** 6 · Testing · **Tipo:** documentación · **Cierra:** CT-31, CT-32, CT-33, CT-34 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Generar la matriz global que relaciona cada RF, CA e integración de todos los incrementos con los tests que lo verifican e identificar huecos y tests débiles.

## Cuándo se ejecuta
Con la implementación cerrada (`T-F05-03`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F05-03.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §4, §8, §9
- `tests/`
- `docs/specs/estrategia_testing.md`

## Salida esperada
- `docs/generada/matriz_trazabilidad_tests.md`

## Criterios de aceptación
- [ ] Cada CA tiene al menos un test identificado por ruta y nombre, del tipo previsto.
- [ ] Los RF críticos tienen E2E; cada INT tiene prueba de integración o de contrato.
- [ ] Los huecos se proponen como nuevas tareas en `tareas/pendientes/`.
- [ ] Se señalan tests que replican la implementación o abusan de mocks.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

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
