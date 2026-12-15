# LOG — [ID de la tarea] — [AAAA-MM-DD HH:MM]

> Un fichero por ejecución: `docs/logs/<ID>_<AAAAMMDD-HHMM>.md`. Si una tarea se ejecuta varias veces (por ejemplo, tras volver de revisión), cada ejecución tiene su propio log. Nunca se edita un log anterior.
> Solo resultados reales. Lo que no se ha ejecutado se declara como no ejecutado. Sin secretos, credenciales ni datos personales o clínicos.
> Campos según el Estándar §4.9.

## Qué tienes que revisar

> Para el responsable técnico, 10 líneas como máximo. Se recoge en la descripción del Pull Request del grupo (fase o incremento).

- **Decisiones con más riesgo (3–5):** qué se decidió y dónde está (`ruta:líneas`).
- **Supuestos sin verificar:**
- **Lo que no se ha podido ejecutar o comprobar:**
- **Preguntas `ABIERTA` que esperan tu respuesta** (`docs/PREGUNTAS.md`):

## 1. Identificación

| Campo | Valor |
|---|---|
| Tarea | |
| Requisitos / controles | |
| Fecha y hora de inicio / fin | |
| Herramienta, modelo y versión | |
| Responsable técnico que lanzó la tarea | |
| Rama | |
| Commit inicial → commit final | |

## 2. Instrucciones recibidas
Petición que originó la tarea: `P-…` (`docs/peticiones/`).

Instrucción literal con la que el responsable técnico lanzó esta ejecución, y las indicaciones que dio durante ella (sin secretos ni datos personales o clínicos; si los hubiera, `[REDACTADO]`):

```text
[instrucción literal]
```

## 3. Fuentes leídas
-

## 4. Cambios realizados

| Fichero | Tipo (creado / modificado / borrado) | Motivo |
|---|---|---|
| | | |

**Dependencias añadidas o actualizadas:** ninguna / …

## 5. Comandos ejecutados y resultado real

```text
$ comando
resultado (resumido; enlazar el informe completo si existe)
```

**Controles que no se han podido ejecutar y por qué:**
-

### 5.1. Evidencia de test primero (tareas que escriben código)

Una fila por comportamiento. La salida en rojo debe mostrar que el test falla por el motivo esperado, no por un error de sintaxis o de configuración. El test en rojo y el código van en commits distintos, el del test primero; `git checkout <commit del test en rojo>` debe reproducir el fallo.

| # | Comportamiento / CA | Test | Salida en rojo (antes del código) | Commit del test en rojo | Salida en verde (después) | Commit del código |
|---|---|---|---|---|---|---|
| | | | | | | |

**Suite completa al final:** ejecutados … · superados … · fallidos … · cobertura …

**Solo en tareas de limpieza o refactorización:** línea base antes (resultados, cobertura, métricas de complejidad y duplicación) y después.

## 6. Resultado frente a los criterios de aceptación

| Criterio | Estado (PASS / FAIL / PENDING / N/A) | Evidencia (`ruta:líneas @ commit`, enlace a CI o informe) |
|---|---|---|
| | | |

## 7. Decisiones, supuestos y discordancias
- **Decisiones tomadas:**
- **Supuestos (requieren confirmación):**
- **Discordancias con el resumen o las specs** (propuestas como `Q-xxx` y registradas en `docs/PREGUNTAS.md`):

## 8. Riesgos, limitaciones y pendientes
-

**Tareas invalidadas por este cambio y devueltas a `pendientes/`** (regla de invalidación de `AGENTS.md` §4), con la fuente modificada que lo motiva. Si esta ejecución repite una tarea invalidada, indica si su salida ha cambiado:

| Tarea | Fuente modificada | Controles devueltos a PENDING |
|---|---|---|
| | | |

## 9. Estado propuesto
- Controles del checklist técnico actualizados: …
- Tarea movida a `tareas/revision/`: sí / no (si no, motivo)
- Rama del grupo (`fase/Fnn` o `incremento/Inn`) y Pull Request del grupo, si ya está abierto:
