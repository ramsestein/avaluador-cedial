---
id: T-F09-02
fase: 9
tipo: documentacion
titulo: "Plan y procedimiento de despliegue"
controles: [CT-64]
depende_de: [T-F09-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F09-02 — Plan y procedimiento de despliegue

**Fase:** 9 · Despliegue · **Tipo:** documentación · **Cierra:** CT-64 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Documentar la secuencia de despliegue del Checklist §13, la estrategia elegida, el pipeline de CD, las aprobaciones y la operación de contenedores (requisitos previos, variables, build, arranque, actualización, parada, puertos, volúmenes, limpieza).

## Cuándo se ejecuta
Tras el pipeline de CD.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-01.

## Fuentes que debe leer
- `infra/`
- Configuración de CD
- `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md` §13
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §9.2–§9.5
- `docs/basic_specs/documentos_docker_produccion/04_documentacion_despliegue.md`

## Salida esperada
- `docs/generada/despliegue.md`

## Criterios de aceptación
- [ ] La secuencia sigue el Checklist §13.
- [ ] La estrategia (rolling, blue-green, canary) está justificada.
- [ ] Se indica quién aprueba el despliegue a producción.
- [ ] Los comandos documentados existen y se han probado en staging.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F09-02_20261215-0044.md`](../../docs/logs/T-F09-02_20261215-0044.md) | Despliegue documentado tal como es (Sliplane desde la rama principal con Railpack), con pasos para una persona y sus riesgos. Nunca se ha desplegado. CT-64 PENDING. Preguntas Q-103, Q-104. |
| 2026-12-15 | [`T-F09-02_20261215-0119`](../../docs/logs/T-F09-02_20261215-0119.md) | Referencias corregidas según la auditoría T-F10-04 (H-03, H-09, H-10): sección correcta, una sola pregunta por cuestión, afirmaciones desfasadas. |
| 2026-12-15 | [`T-F09-02_20261215-0210`](../../docs/logs/T-F09-02_20261215-0210.md) | Por N-01 de T-F10-04: la copia previa va antes de integrar en main (integrar despliega). CT-61 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
