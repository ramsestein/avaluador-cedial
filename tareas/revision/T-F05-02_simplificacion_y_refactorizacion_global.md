---
id: T-F05-02
fase: 5
tipo: limpieza
titulo: "Simplificación y refactorización global"
controles: [CT-29]
depende_de: [T-F05-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F05-02 — Simplificación y refactorización global

**Fase:** 5 · Implementación · **Tipo:** limpieza y refactorización · **Cierra:** CT-29 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Reducir la complejidad innecesaria del producto completo, en especial la que aparece al juntar módulos: funciones demasiado largas o anidadas, duplicación, abstracciones, capas o patrones sin justificación en la arquitectura aprobada. Refactorizar protegido por tests de regresión, sin cambiar el comportamiento.

## Cuándo se ejecuta
Después de `T-F05-01` y antes de `T-F05-03`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F05-01.

## Fuentes que debe leer
- `docs/specs/arquitectura.md`
- `docs/specs/adr/`
- `docs/generada/reglas_desarrollo.md` (umbrales de complejidad y duplicación)
- Código y tests
- `docs/generada/informe_limpieza.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §4.6
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §4.1

## Salida esperada
- `docs/generada/informe_simplificacion.md`

## Criterios de aceptación
- [ ] Métricas antes y después por módulo: complejidad ciclomática, tamaño de funciones, anidamiento y duplicación.
- [ ] Antes de refactorizar una zona sin cobertura suficiente se escriben tests de caracterización que pasan con el código actual.
- [ ] Cada abstracción, capa o patrón eliminado o conservado se justifica frente a la arquitectura y los ADR.
- [ ] La suite completa sigue en verde después de cada refactorización y la cobertura no baja.
- [ ] Todo el código queda bajo los umbrales de `reglas_desarrollo.md`, o cada excepción está justificada.
- [ ] No cambia ningún contrato público sin tarea y aprobación propias; no se añaden dependencias.

## Validaciones obligatorias
Suite completa de tests tras cada refactorización; herramienta de métricas de complejidad y duplicación antes y después.

## Reglas de esta tarea
- No cambies el comportamiento: la suite completa debe dar el mismo resultado antes y después, y la cobertura no puede bajar.
- Antes de tocar una zona sin tests suficientes, escribe tests de caracterización que pasen con el código actual.
- Cada eliminación o simplificación se justifica con evidencia (herramienta, búsqueda de referencias, métrica).
- No cambies contratos públicos ni añadas dependencias.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F05-02_20261215-0030.md`](../../docs/logs/T-F05-02_20261215-0030.md) | Generador de la guía del revisor refactorizado (3c26960), complejidad 15 → 7, guía idéntica. Todo bajo los umbrales salvo una excepción justificada. qualitat.py completo en verde en 44207d0. CT-29 PENDING, propuesto PASS. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
