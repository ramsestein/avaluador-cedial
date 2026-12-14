---
id: T-F08-04
fase: 8
tipo: documentacion
titulo: "Documentación generada de arquitectura y diseño funcional"
controles: [CT-61]
depende_de: [T-F07-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F08-04 — Documentación generada de arquitectura y diseño funcional

**Fase:** 8 · Documentación · **Tipo:** documentación · **Cierra:** CT-61 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Generar desde el código y la infraestructura la arquitectura real (contexto, componentes, despliegue, integraciones, flujos críticos, stack, resiliencia, ADR vigentes) y el diseño funcional implementado (flujos y pantallas), y compararlos con el diseño.

## Cuándo se ejecuta
Con el código congelado tras `T-F07-07`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F07-07.

## Fuentes que debe leer
- Código
- `infra/`
- `docs/specs/arquitectura.md`
- `docs/specs/adr/`
- `docs/specs/incrementos/`
- `docs/generada/incrementos/`

## Salida esperada
- `docs/generada/arquitectura.md`
- `docs/generada/diseno_funcional.md`

## Criterios de aceptación
- [ ] Diagramas de contexto, componentes y despliegue generados a partir de lo implementado.
- [ ] Cada integración y flujo crítico localizado en el código.
- [ ] Lista de ADR con su estado y si la implementación los cumple.
- [ ] Flujos y pantallas implementados con los RF que cubren.
- [ ] Las diferencias con `docs/specs/` se listan como discordancias.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F08-04_20261215-0049.md`](../../docs/logs/T-F08-04_20261215-0049.md) | Arquitectura y diseño funcional tal como están construidos, con diagramas y 8 + 2 discordancias frente a las specs. RF-024 y RF-028 sin localizar en pantallas. CT-61 PENDING, propuesto PASS con reserva. Preguntas Q-117, Q-118. |
| 2026-12-15 | [`T-F08-04_20261215-0251`](../../docs/logs/T-F08-04_20261215-0251.md) | TP-1 de T-F08-05: arquitectura.md §5, §10, §11 y diseno_funcional.md §4, §5 rehechos contra 1e9e8da; RF-020, RF-023, RF-024 y RF-028 bien asignados; quedan A-06 (Q-207), F-D2 (Q-212) y dos defectos del §2 (A-09, F-D3) para la ejecución siguiente. CT-61 PENDING. |
| 2026-12-15 | [`T-F08-04_20261215-0253`](../../docs/logs/T-F08-04_20261215-0253.md) | Corrige A-09 (identificadores INT del resumen en arquitectura.md §2) y F-D3 (RF del portal y del expediente de ejemplo en diseno_funcional.md §2). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
