# Tablero de tareas

Cada tarea es un fichero `.md`. Su estado es la carpeta en la que está **en la rama principal** o, mientras su grupo está abierto, en la rama de ese grupo (`fase/Fnn` o `incremento/Inn`), que se integra con un único Pull Request:

```text
pendientes/  ──(el agente termina)──▶  revision/  ──(el responsable técnico lo aprueba)──▶  terminadas/
     ▲                                     │                                                │
     ├──────(el responsable técnico la devuelve)                                            │
     └───────────────(invalidada: una tarea posterior cambió sus fuentes)───────────────────┘
```

| Carpeta | Contiene | Quién mueve las tareas aquí |
|---|---|---|
| `pendientes/` | Tareas sin empezar, en ejecución, devueltas o invalidadas | El agente (al crearlas o al invalidarlas); el responsable técnico (al devolverlas de revisión) |
| `revision/` | Tareas ejecutadas, a la espera de revisión | El agente, al terminar |
| `terminadas/` | Tareas aceptadas | El agente, **solo con la aprobación expresa del responsable técnico** |

> **Las reglas del flujo están en `AGENTS.md` §4, que es la única fuente:** quién trabaja con el agente, cómo nace una tarea, qué se hace antes, durante y al terminar, la aceptación, la invalidación, los marcadores de `depende_de` y el fin del proyecto. Este fichero es una referencia rápida del tablero; si algo no coincide, manda `AGENTS.md`.

## Los tres bloques

No hay un único momento de diseño. El proyecto avanza en tres bloques:

```text
ARRANQUE (una vez)          INCREMENTOS (fase 5, uno por módulo)                     CIERRE DE PRODUCTO (una vez)
F00 Repositorio privado     ┌────────── Planificar ──────────┐                       F05 Consolidación
F01 Requisitos              │ alcance · diseño · tareas      │◀───┐                  F06 Testing
F02 Diseño base      ──▶    │ auditoría de diseño y plan     │    │          ──▶    F07 Seguridad y revisión
F03 Mapa de                 └───────────────┬────────────────┘    │                  F08 Documentación
    incrementos                 Construir: T-xxx con test         │                  F09 Despliegue
F04 Preparación                     primero y limpieza            │                  F10 Operación
                                Comprobar: tests, seguridad,      │                  F11 Revisión final,
                                                                  │                      README y cierre
                                    documentación, auditoría      │
                                Decidir: revisión del incremento ─┘ siguiente incremento o cierre
```

Las fases y sus puertas son las del Playbook; las fases 2 a 7 se aplican de forma incremental (Estándar §4.3).

## Ejemplos de invalidación

| Cambio | Tareas que vuelven a `pendientes/` |
|---|---|
| Nueva versión del resumen | `T-F01-01` y las tareas base que leen los bloques modificados; después, solo las que leen salidas que cambien |
| Un incremento cambia una decisión base (con su ADR) | El diseño base `T-F02-01`, su auditoría `T-F02-02` y, si su salida cambia, las de planificación y preparación que la leen |
| Corrección de código después de `T-F05-03` | `T-F05-03` y las tareas de las fases 6 a 11 que leen el código |
| Cambio de una dependencia o de la infraestructura | Las que leen el lockfile, `infra/` o la CI (por ejemplo `T-F04-07`, `T-F07-02`, `T-F09-*`) |

## Cuándo se ejecuta cada tarea

Además de `depende_de`, cada tarea tiene un apartado "Cuándo se ejecuta". Las restricciones importantes son:

| Momento | Tareas | Restricción |
|---|---|---|
| **Paso 0, antes de cualquier tarea** | — | El responsable técnico crea el repositorio git desde la plantilla, solo con `git` (clonar la plantilla, `git init` con historial propio y, cuando haya conexión, `git remote add origin` y `git push` a un repositorio **privado** de GitHub; pasos en el README) |
| **Antes de nada** | `T-F00-01` → `T-F01-01` | Repositorio git propio; en cuanto está en GitHub, privado y protegido. Después, auditoría del resumen |
| **Tras la puerta 1** | `T-F02-01`, `T-F02-02`, `T-F03-01`, `T-F03-02` | Diseño base (solo lo que comparten todos los módulos) y mapa de incrementos |
| **Antes del primer incremento** | `T-F04-01` … `T-F04-07` | Ningún incremento se abre sin `T-F04-07` terminada |
| **En cada incremento** | `T-Inn-01` … `T-Inn-10` y sus `T-xxx` | Planificar → construir → comprobar → decidir; ninguna `T-xxx` se ejecuta sin `T-Inn-04` del incremento |
| **Tras el último incremento** | `T-F05-01` → `T-F05-02` → `T-F05-03` | Limpieza y simplificación globales y auditoría; después el código queda congelado |
| **Con el código congelado** | Fases 6, 7 y 8 | Cualquier corrección posterior las invalida |
| **Necesitan personas externas: pedir con antelación** | `T-F06-06` (usuarios para la UAT), `T-F07-05` (equipo de pentest) | El agente prepara y registra; no ejecuta |
| **Justo antes de producción** | `T-F09-06` | Con el artefacto candidato final; se repite antes de cada despliegue a producción con cambios relevantes |
| **Nunca en producción** | Toda la fase 9 y los pilotos de los incrementos | El agente no despliega en producción; los incrementos se prueban como mucho en staging |
| **Al final** | `T-F11-01` → `T-F11-02` → `T-F11-03` | Trazabilidad completa, revisión final con README claro y auditoría de cierre |

## Tareas base y plantillas de incremento

`pendientes/` trae de serie las 48 tareas del arranque y del cierre de producto (`origen: base`). `docs/prompts/incremento/` trae las 10 plantillas del ciclo de incremento (`origen: incremento`), que se copian una vez por incremento. Cada tarea indica cuándo se ejecuta, qué fuentes debe leer, qué salida produce y qué controles de `docs/CHECKLIST_TECNICO.md` cierra.

Las tareas del proyecto (`T-001`, `T-002`…) no vienen de serie: las crea el agente a petición del responsable técnico, sobre todo en `T-Inn-03` de cada incremento.

## Nomenclatura

| ID | Tipo | Ejemplo |
|---|---|---|
| `T-Fnn-mm` | Tarea base de la fase `nn` del Playbook (00 = repositorio; 01–10; 11 = cierre) | `T-F03-01_mapa_de_incrementos.md` |
| `T-Inn-mm` | Plantilla de incremento; al copiarla, `nn` es el número del incremento | `T-I02-03_tareas_de_implementacion_del_incremento.md` |
| `T-nnn` | Tarea del proyecto: implementación, corrección u otras | `T-012_login.md` |
| `P-nnn` | Petición del responsable técnico que creó tareas, con su texto literal | `docs/peticiones/P-007_20261116-1030.md` |
