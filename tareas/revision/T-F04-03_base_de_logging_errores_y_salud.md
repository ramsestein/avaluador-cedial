---
id: T-F04-03
fase: 4
tipo: preparacion
titulo: "Base de logging, errores y salud"
controles: [CT-17]
depende_de: [T-F04-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F04-03 — Base de logging, errores y salud

**Fase:** 4 · Preparación · **Tipo:** preparación técnica · **Cierra:** CT-17 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Implementar el logging estructurado con los campos del Estándar §6.1, la propagación de `correlation_id`/`trace_id`, la gestión de errores normalizada con códigos identificables y el endpoint de salud.

## Cuándo se ejecuta
Antes de abrir el primer incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F04-02.

## Fuentes que debe leer
- `docs/specs/observabilidad.md`
- `docs/specs/api/`
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §6

## Salida esperada
- Módulo de logging, middleware de correlación, manejador de errores, endpoint `/health`

## Criterios de aceptación
- [ ] Los logs se emiten en JSON con los campos del Estándar §6.1 y sin datos sensibles.
- [ ] Cada petición tiene `correlation_id` propagado.
- [ ] Las respuestas de error usan el catálogo de códigos y no exponen detalles internos.
- [ ] `/health` comprueba el proceso y sus dependencias críticas.
- [ ] Tests unitarios de cada pieza.

## Validaciones obligatorias
Tests unitarios; arrancar el servicio y consultar `/health`.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F04-03_20261214-2149.md`](../../docs/logs/T-F04-03_20261214-2149.md) | CT-17: propuesto PASS. Registro JSON por petición, correlación, catálogo de errores y salud que comprueba las carpetas. Cambio sensible: pide segunda revisión. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
