---
id: T-F05-01
fase: 5
tipo: limpieza
titulo: "Limpieza global de código"
controles: [CT-28]
depende_de: [T-F04-07, T-I01-10]   # el marcador de la plantilla (revisión del último incremento) se sustituyó al abrir I01, único incremento del mapa (docs/specs/mapa_incrementos.md)
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F05-01 — Limpieza global de código

**Fase:** 5 · Implementación · **Tipo:** limpieza y refactorización · **Cierra:** CT-28 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Con todos los incrementos cerrados, eliminar del producto completo lo que no aporta: código muerto, funciones y ficheros sin uso, dependencias no utilizadas, configuración y flags obsoletos, código comentado, TODO/FIXME resueltos o sin dueño, ficheros temporales o generados por error. Sin cambiar el comportamiento.

## Cuándo se ejecuta
Cuando la revisión del incremento del último incremento (`T-Inn-10`) decide pasar al cierre del producto y todas las tareas `T-xxx` están terminadas. Abre el cierre del producto.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F04-07 y la revisión del último incremento. El marcador `T-Inn-10` de `depende_de` lo sustituye esa revisión por su ID real cuando decide pasar al cierre; mientras siga el marcador, la tarea no puede ejecutarse.
- Además, todos los incrementos están cerrados (su `T-Inn-10` en `tareas/terminadas/`) y todas las tareas `T-xxx` están terminadas.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/generada/plan_implementacion.md`
- `docs/generada/reglas_desarrollo.md`
- Código, tests y lockfile
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §4.6
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §4.1, §4.3

## Salida esperada
- `docs/generada/informe_limpieza.md`

## Criterios de aceptación
- [ ] Antes de tocar nada se ejecuta la suite completa y se registra la línea base (resultados y cobertura); debe estar en verde.
- [ ] Cada eliminación tiene evidencia de no uso (herramienta de detección o búsqueda de referencias) y su justificación.
- [ ] Las dependencias sin uso se eliminan también del lockfile.
- [ ] Después se ejecuta la suite completa: mismo resultado que la línea base y la cobertura no baja.
- [ ] Solo se eliminan tests que probaban código eliminado, con justificación; ningún test se elimina para que el pipeline pase.
- [ ] No cambia ningún contrato público (API, esquema de datos) sin tarea y aprobación propias.

## Validaciones obligatorias
Suite completa de tests antes y después, linter, tipos y análisis de dependencias sin uso.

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
| 2026-12-15 | [`T-F05-01_20261215-0030.md`](../../docs/logs/T-F05-01_20261215-0030.md) | Siete frases de los manuales corregidas (550e07f), ayudantes de prueba repetidos (bf4b3a3) y dos nombres de JavaScript sin uso (44207d0). Quedan assets/ (Q-013), --amb-motor (Q-100) y «prototip» en el expediente sintético (Q-101). CT-28 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
