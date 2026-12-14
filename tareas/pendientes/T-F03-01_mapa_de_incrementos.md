---
id: T-F03-01
fase: 3
tipo: diseno
titulo: "Mapa de incrementos"
controles: [CT-14]
depende_de: [T-F02-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F03-01 — Mapa de incrementos

**Fase:** 3 · Planificación · **Tipo:** diseño (spec) · **Cierra:** CT-14 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Planificar el proyecto por módulos: qué incrementos se construirán, en qué orden, qué RF, HU, CA e INT cubre cada uno, qué dependencias tienen entre sí y qué se espera conseguir con cada uno. El detalle de cada incremento se planifica al abrirlo.

## Cuándo se ejecuta
Tras aprobar el diseño base. Se actualiza en la revisión de cada incremento (`T-Inn-10`) sin invalidar esta tarea.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F02-02.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §2, §3, §4, §7, §8, §9
- `docs/specs/arquitectura.md`
- `docs/basic_specs/PLAYBOOK_DESARROLLO_CON_IA.md` fase 3

## Salida esperada
- `docs/specs/mapa_incrementos.md`

## Criterios de aceptación
- [ ] Cada RF del resumen está asignado a un incremento; cada RNF e INT, a la base o a un incremento.
- [ ] Cada incremento tiene objetivo, módulo, requisitos que cubre, los resultados clave (OKR) a los que contribuye, dependencias y orden; el primero entrega un flujo útil de extremo a extremo.
- [ ] Las dependencias entre incrementos no tienen ciclos y el orden reduce primero los riesgos mayores.
- [ ] Las discordancias se proponen como `Q-xxx`.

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
| | | |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
