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
| 2026-12-14 | [`T-F03-01_20261214-2203.md`](../../docs/logs/T-F03-01_20261214-2203.md) | Mapa escrito en `docs/specs/mapa_incrementos.md`: un único incremento `I01` con RF-001 … RF-031; los 12 RNF y las 4 INT, asignados a la base, a I01 o al cierre. CT-14: propuesto PASS tras la auditoría `T-F03-02`. Pendiente de aprobación |
| 2026-12-15 | [`T-F03-01_20261215-0113`](../../docs/logs/T-F03-01_20261215-0113.md) | Mapa de incrementos re-sincronizado: arista F02→F04, RNF-002, T-001…T-014 con dependencias y requisitos, §6.1 cuenta el orden real (código de T-001…T-003 anterior al mapa; Q-027). Resueltos H-02, H-04…H-07 de T-F03-02. CT-14 PENDING. Pregunta Q-177. |
| 2026-12-15 | [`T-F03-01_20261215-0140`](../../docs/logs/T-F03-01_20261215-0140.md) | Tercera ejecución, por la auditoría T-F03-02 (H-08…H-12): T-015 en el mapa, requisitos de T-014 al día, dos asignaciones de RNF justificadas como juicio del mapa, §8 cita Q-172, Q-177, Q-188, §6.1 completo con el estado del tablero. Grafo igual a los depende_de, sin ciclos. CT-14 PENDING. |
| 2026-12-15 | [`T-F03-01_20261215-0159`](../../docs/logs/T-F03-01_20261215-0159.md) | Cuarta ejecución: T-016 en el mapa (RF-024, grafo, §6, §6.1, §8). CT-14 PENDING. |
| 2026-12-15 | [`T-F03-01_20261215-0239`](../../docs/logs/T-F03-01_20261215-0239.md) | Quinta ejecución: T-017 en el mapa (RF-024, grafo, §6, §6.1, §8). CT-14 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
