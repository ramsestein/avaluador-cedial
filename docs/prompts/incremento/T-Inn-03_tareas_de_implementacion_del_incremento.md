---
id: T-Inn-03
fase: incremento
tipo: documentacion
titulo: "Tareas de implementación del incremento"
controles: [CT-25]
depende_de: [T-Inn-02]
requisitos: []
origen: incremento
peticion: P-nnn            # petición que abrió el incremento (docs/peticiones/)
---

# T-Inn-03 — Tareas de implementación del incremento

**Incremento:** `nn` · **Etapa:** Planificar · **Tipo:** documentación · **Cierra:** CT-25 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Crear en `tareas/pendientes/` las tareas de implementación `T-xxx` del incremento a partir del alcance y el diseño aprobados, pequeñas e independientes, con dependencias y orden, y actualizar el plan de implementación.

## Cuándo se ejecuta
Tras el diseño del incremento. Las peticiones nuevas dentro del incremento añaden tareas y vuelven a pasar por `T-Inn-04`.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-Inn-02.

## Fuentes que debe leer
- `docs/specs/incrementos/Inn/`
- `docs/RESUMEN_PROYECTO.md`
- `docs/prompts/TAREA.md`

## Salida esperada
- `tareas/pendientes/T-0xx_<slug>.md`
- `docs/generada/plan_implementacion.md` (acumulado: incrementos, tareas, matriz requisito → tarea)
- `depende_de` de la limpieza del incremento (`tareas/pendientes/T-Inn-05_…`): el marcador `T-xxx` sustituido por los ID de todas las tareas creadas

## Criterios de aceptación
- [ ] Cada tarea usa la plantilla y cita los RF/RNF/CA que cubre y el incremento.
- [ ] Cada tarea indica ficheros o componentes que puede modificar, tests requeridos y validaciones.
- [ ] Ningún RF ni CA del alcance queda sin tarea.
- [ ] Las dependencias entre tareas no tienen ciclos y el orden minimiza riesgos.
- [ ] `T-Inn-05` depende de todas las tareas `T-xxx` del incremento y ya no tiene el marcador `T-xxx`.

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
