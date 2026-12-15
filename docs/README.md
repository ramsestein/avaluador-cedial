# docs/ — la capa de Kodex del Avaluador CEDIAL

Esta carpeta guarda lo que pide **Kodex**, la plantilla y las normas de desarrollo de proyectos: el resumen funcional, los controles técnicos, el diseño, la documentación generada desde el código, las auditorías, los registros de cada ejecución y las peticiones del responsable. El proyecto adoptó el flujo de Kodex el 2026-12-14, con la petición [`P-001`](peticiones/P-001_20261214-2108.md) (`ADR-001`). Está en español, como las normas; el producto está en catalán.

**Estado:** todas las tareas que se pueden hacer sin otras personas están ejecutadas y esperan la aprobación del responsable técnico (`ramsestein`), que eligió revisarlas al final. **Nada está aprobado todavía:** ninguna tarea está en `tareas/terminadas/` y ningún control está en `PASS`. Lo que falta para cerrar, y quién lo hace, está en la [revisión final](generada/revision_final.md) §4 y en la [evidencia de entrega](auditorias/T-F11-03_evidencia_entrega.md).

## Qué es cada cosa

| Fichero o carpeta | Qué es |
|---|---|
| [RESUMEN_PROYECTO.md](RESUMEN_PROYECTO.md) | Especificación funcional y contrato del proyecto: objetivos, requisitos, usuarios, responsables. Borrador v0.3; la puerta 1 no está superada |
| [CHECKLIST_TECNICO.md](CHECKLIST_TECNICO.md) | Los 82 controles técnicos, con su estado, la tarea que los cierra y su evidencia. Al final, el resumen de estados |
| [PREGUNTAS.md](PREGUNTAS.md) | Registro único de preguntas `Q-xxx`, con quién debe responderlas y qué bloquean |
| [MATRIZ_DOCUMENTAL.md](MATRIZ_DOCUMENTAL.md) | Los 95 documentos que exige Kodex y la ruta exacta de cada uno |
| [basic_specs/](basic_specs/README.md) | Las normas de Kodex y su orden de precedencia. No se modifican |
| [prompts/](prompts/README.md) | Plantillas de tarea, de petición, de log y del ciclo de incremento |
| [peticiones/](peticiones/) | Cada petición del responsable que crea tareas, con su texto literal |
| [specs/](specs/) | El diseño: arquitectura, modelo de datos, API, observabilidad, seguridad, estrategia de pruebas, los ADR (`specs/adr/`), el [mapa de incrementos](specs/mapa_incrementos.md) y el diseño del incremento I01 (`specs/incrementos/I01/`) |
| [generada/](generada/) | Documentación escrita desde el código: instalación, entornos, despliegue y rollback, operación y [runbooks](generada/runbooks/), observabilidad, informes de pruebas, calidad, seguridad, la [trazabilidad completa](generada/trazabilidad_completa.md), la [revisión final](generada/revision_final.md) y los informes del incremento (`generada/incrementos/I01/`) |
| [auditorias/](auditorias/) | Los dictámenes de cada puerta de control y la auditoría de cierre con la evidencia de entrega |
| [logs/](logs/) | Un registro por cada ejecución de una tarea: qué se pidió, qué se hizo, qué salió y qué revisar |
| [../tareas/](../tareas/README.md) | El tablero de tareas: `pendientes/`, `revision/` y `terminadas/` |

## Cómo leer estos documentos

- **Todo es propuesta hasta que el responsable lo aprueba.** Los estados «Propuesto `PASS`» o «dictamen propuesto» de las tareas y auditorías no son estados de control; el estado de cada control es el de [CHECKLIST_TECNICO.md](CHECKLIST_TECNICO.md) y solo cambia con la aprobación del responsable técnico.
- **Cada afirmación cita su fuente**, como `ruta:líneas` y, en las auditorías, `@ commit`. Lo que no existe se dice: «No encontrado en el código ni en specs».
- **El despliegue es un entorno de validación con datos ficticios** (`ADR-009`). No hay producción, y las reglas del motor están pendientes de aprobación jurídica e institucional.
- **[auditorias/DIAGNOSTICO_KODEX_20261206.md](auditorias/DIAGNOSTICO_KODEX_20261206.md) es histórico:** el diagnóstico de 2026-12-06, anterior a la adopción de Kodex, que describe el commit `4de2ff5`. Sus cifras y su plan ya no son el estado del proyecto.
