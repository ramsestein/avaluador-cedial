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
| 2026-12-15 | [`T-F06-01_20261215-0100.md`](../../docs/logs/T-F06-01_20261215-0100.md) | Matriz requisitos–pruebas generada con guion sobre las 545 pruebas: 31 RF y 31 CA con alguna prueba; huecos H-1…H-6 (alteración del paquete en 7 de 19 módulos, nada en navegador real, JS sin cobertura, integraciones sin prueba contra el entorno). CT-31…CT-34 PENDING. Preguntas Q-162, Q-163. |
| 2026-12-15 | [`T-F06-01_20261215-0144`](../../docs/logs/T-F06-01_20261215-0144.md) | Correcciones de la auditoría T-F06-07 (N-2, N-3, N-4): 76 pruebas citan su requisito (no 157), con método; cobertura de m13 y m18 corregida en H-7; §7 recoge las siete pruebas que replican el fuente y CA-021 (Q-186). Bloques de Python con el formato de ruff (la puerta de calidad fallaba por ellos). CT-31…CT-34 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
