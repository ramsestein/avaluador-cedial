---
id: T-I01-01
fase: incremento
tipo: diseno
titulo: "Alcance y resultado esperado del incremento"
controles: [CT-23]
depende_de: [T-F03-02, T-F04-07]   # I01 es el primer incremento: el marcador T-I<nn-1>-10 de la plantilla se ha eliminado
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-01 — Alcance y resultado esperado del incremento

**Incremento:** `01` · **Etapa:** Planificar · **Tipo:** diseño (spec) · **Cierra:** CT-23 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Fijar qué entra en el incremento según el mapa: módulo, RF, HU, CA e INT incluidos y excluidos; qué resultado se espera conseguir y con qué criterio medible se comprobará al final del incremento.

## Cuándo se ejecuta
Al abrir el incremento, con `T-F03-02` y `T-F04-07` terminadas y, desde el segundo incremento, la revisión del incremento anterior (`T-I<nn-1>-10`).

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: `T-F03-02`, `T-F04-07` y, desde el segundo incremento, `T-I<nn-1>-10`. Al copiar la plantilla, el marcador `T-I<nn-1>-10` de `depende_de` se sustituye por el ID real o se elimina en I01: si se queda, la tarea no puede ejecutarse.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `docs/specs/mapa_incrementos.md`
- `docs/generada/incrementos/` (revisiones de los incrementos anteriores)
- `docs/basic_specs/PLAYBOOK_DESARROLLO_CON_IA.md` fase 3

## Salida esperada
- `docs/specs/incrementos/I01/alcance.md`

## Criterios de aceptación
- [ ] Lista cerrada de RF, HU, CA e INT del incremento, y lo que queda fuera.
- [ ] Los RF y CA del incremento están completos y vigentes en el resumen; lo que falte se propone como `Q-xxx` y bloquea el incremento.
- [ ] Resultado esperado explícito y criterio de éxito medible, ligado a los resultados clave y KPI del resumen que el incremento mueve.
- [ ] Dependencias con incrementos anteriores y riesgos del incremento.

## Reglas de esta tarea
- Es una propuesta: no es válida hasta que el responsable técnico aprueba la tarea y pasa a `terminadas/`.
- Cada decisión cita el requisito (`RF`, `RNF`, `INT`…) o la restricción del resumen que la justifica.
- No inventes requisitos: lo que falte se propone como pregunta `Q-xxx`.
- No escribas código de la aplicación.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-I01-01_20261214-2213.md`](../../docs/logs/T-I01-01_20261214-2213.md) | Alcance escrito en `docs/specs/incrementos/I01/alcance.md`: RF-001 … RF-031 (28 a verificar, 3 a construir), nueve criterios de éxito y lista de lo que queda fuera. CT-23: PENDING, propuesto PASS cuando se responda la pregunta propuesta Q-026 (límite de peticiones sin requisito en el resumen). Pendiente de aprobación |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
