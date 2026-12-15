---
id: T-000                # T-001, T-002… para tareas del proyecto
fase: incremento         # incremento (tareas de un incremento) o el número de fase de cierre (4-10) para correcciones tras la congelación
incremento: "nn"          # número del incremento al que pertenece (si aplica)
tipo: implementacion     # implementacion | correccion | limpieza | documentacion | diseno | preparacion | auditoria | coordinacion
titulo: ""
controles: []            # CT-xx de docs/CHECKLIST_TECNICO.md que contribuye a cerrar (si aplica)
depende_de: [T-Inn-04]   # toda tarea que escribe código depende, como mínimo, de la auditoría de diseño y plan de su incremento (p. ej. T-I02-04)
requisitos: []           # IDs de docs/RESUMEN_PROYECTO.md: RF-001, RNF-002, CA-003…
origen: proyecto         # base | incremento (plantillas T-Inn-mm) | proyecto (creada durante el proyecto)
peticion: P-000          # petición que originó la tarea (docs/peticiones/P-nnn_….md)
---

# [ID] — [Título]

**Petición que la origina:** [`P-000`](../../docs/peticiones/) — copia aquí la frase clave de la petición literal.

## Objetivo
[Resultado concreto que debe existir al terminar.]

## Cuándo se ejecuta
[Cuando sus dependencias estén terminadas / otra condición.]

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: …

## Alcance
- **Puede modificar:** [ficheros o carpetas]
- **No debe modificar:** [ficheros o carpetas fuera de alcance]

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (bloques: …)
- `docs/specs/…`
- Código: …

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | | | |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] … (cada criterio cita el CA del resumen que verifica, si existe)
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
[comandos que deben ejecutarse: suite de tests, linter, tipos…]
```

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
