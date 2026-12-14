# Plantillas de trabajo

| Plantilla | Uso |
|---|---|
| `TAREA.md` | Crear una tarea nueva en `tareas/pendientes/` (las de implementación `T-001`, `T-002`… o cualquier tarea adicional del proyecto). |
| `PETICION.md` | Registrar, en `docs/peticiones/`, cada petición del responsable técnico que crea tareas: texto literal, tareas creadas, plan y decisión. Cada tarea enlaza su petición. |
| `incremento/` | Las diez tareas del ciclo de un incremento (`T-Inn-01` … `T-Inn-10`). Al abrir un incremento se copian a `tareas/pendientes/` con su número (`T-I02-01`…). |
| `LOG.md` | Registrar cada ejecución de una tarea en `docs/logs/`, incluida la evidencia de test en rojo y en verde. |

## Cómo se generan tareas nuevas

Toda petición que modifica el repositorio se convierte en tareas. El responsable técnico pide algo al agente (por ejemplo, "implementa RF-004 a RF-007" o "corrige el error de la exportación"); el agente guarda la petición literal en `docs/peticiones/` a partir de `PETICION.md`, crea las tareas en `tareas/pendientes/` a partir de `TAREA.md`, cada una enlazada a su petición y citando los requisitos que cubre, presenta el plan y espera. El responsable técnico decide qué tareas se ejecutan y cuándo.

Cada incremento genera sus tareas de implementación en `T-Inn-03`, a partir de su alcance y su diseño; las peticiones nuevas dentro de un incremento abierto se le añaden y vuelven a pasar por `T-Inn-04`.

## Reglas que aplican a todas las tareas

- **Documentación:** cada afirmación cita su fuente (`ruta:líneas` o ID del resumen). Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- **Auditoría:** no ejecuta código. Cada criterio lleva estado (`PASS`/`FAIL`/`N/A`/`PENDING`) y evidencia `ruta:líneas @ commit` con el fragmento literal. Sin evidencia → `PENDING`. Lo "funcional" se demuestra con un resultado de ejecución ya existente (CI, informe) del mismo commit. Dictamen `APPROVED` / `REJECTED` / `CONDITIONAL`, según el vocabulario de `docs/basic_specs/README.md`.
- **Código:** siempre test primero. Para cada comportamiento, el test se ejecuta en rojo antes de escribir el código y en verde después; ambas salidas van al log.
- **Limpieza:** no cambia el comportamiento; la suite completa da el mismo resultado antes y después y la cobertura no baja.
- **Invalidación:** si una tarea modifica fuentes de tareas ya terminadas, las devuelve a `pendientes/`; al repetirlas, si su salida cambia, se invalidan las que la leen. Añadir un módulo no invalida la base; los incrementos cerrados no se invalidan (`AGENTS.md` §4).
- **Toda tarea** deja un log en `docs/logs/` y termina en `tareas/revision/`. Solo pasa a `terminadas/` cuando el responsable técnico la aprueba.
