---
id: T-F04-05
fase: 4
tipo: preparacion
titulo: "Contenedores Docker"
controles: [CT-19]
depende_de: [T-F04-03]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F04-05 — Contenedores Docker

**Fase:** 4 · Preparación · **Tipo:** preparación técnica · **Cierra:** CT-19 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Crear Dockerfiles, docker-compose (o equivalente) y health checks según el diseño, con imágenes ligeras, reproducibles y versionadas, usuario sin privilegios, límites de recursos y configuración externa.

## Cuándo se ejecuta
Antes de abrir el primer incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F04-03.

## Fuentes que debe leer
- `docs/specs/arquitectura.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §7.5, §9.5
- `docs/basic_specs/documentos_docker_produccion/`

## Salida esperada
- `infra/Dockerfile*`, `infra/docker-compose.yml`, `.dockerignore`

## Criterios de aceptación
- [ ] Las imágenes se construyen desde el lockfile y se ejecutan sin root.
- [ ] Cada servicio tiene health check y el compose espera a dependencias sanas.
- [ ] Se definen límites de CPU y memoria.
- [ ] No hay secretos en Dockerfiles, compose ni imágenes.

## Validaciones obligatorias
`docker compose build` y `docker compose up` con todos los servicios en estado healthy.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F04-05_20261214-2155.md`](../../docs/logs/T-F04-05_20261214-2155.md) | CT-19: propuesto N/A (ADR-003): la imagen la construye Railpack en Sliplane; sin Dockerfile por decisión del responsable. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
