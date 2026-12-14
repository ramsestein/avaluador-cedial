---
id: T-F06-04
fase: 6
tipo: preparacion
titulo: "Pruebas de rendimiento, carga y estrés"
controles: [CT-38]
depende_de: [T-F05-03]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F06-04 — Pruebas de rendimiento, carga y estrés

**Fase:** 6 · Testing · **Tipo:** preparación técnica · **Cierra:** CT-38 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Diseñar y ejecutar pruebas de rendimiento, carga, estrés y concurrencia contra los RNF de rendimiento y escalabilidad, y verificar timeouts y consultas críticas.

## Cuándo se ejecuta
Con la implementación cerrada y un entorno representativo disponible.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F05-03.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §3.2, §5
- `docs/specs/estrategia_testing.md`
- `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md` §5.5

## Salida esperada
- Scripts en `tests/performance/`
- `docs/generada/informe_rendimiento.md`

## Criterios de aceptación
- [ ] Cada RNF de rendimiento o escalabilidad tiene prueba y resultado medido.
- [ ] Se identifica el límite del sistema (estrés).
- [ ] Los timeouts están definidos y probados.
- [ ] Las consultas críticas están identificadas y optimizadas si no cumplen.

## Validaciones obligatorias
Ejecución de las pruebas en un entorno representativo; resultados enlazados en el log.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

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
