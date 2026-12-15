---
id: T-F04-01
fase: 4
tipo: preparacion
titulo: "Estructura del repositorio y dependencias"
controles: [CT-15]
depende_de: [T-F02-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F04-01 — Estructura del repositorio y dependencias

**Fase:** 4 · Preparación · **Tipo:** preparación técnica · **Cierra:** CT-15 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Crear la estructura de código según la arquitectura aprobada dentro de la estructura canónica, con dependencias de versión fijada, lockfile, inventario de dependencias, `.gitignore` y `.env.example` sin valores de secretos.

## Cuándo se ejecuta
Tras aprobar el diseño base (`T-F02-02`); puede ir en paralelo a la planificación. Antes de abrir el primer incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F02-02.

## Fuentes que debe leer
- `docs/specs/arquitectura.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §3
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §4.3
- `docs/basic_specs/documentos_preparacion_repositorio/`

## Salida esperada
- `src/`, `tests/`, `infra/`, `config/`, lockfile, `.env.example`

## Criterios de aceptación
- [ ] La estructura coincide con el Estándar §3.2 y con la arquitectura.
- [ ] El lockfile está versionado; no hay dependencias sin uso.
- [ ] `.env.example` documenta todas las variables sin valores de secretos.
- [ ] No se crean capas sin uso.

## Validaciones obligatorias
Instalación limpia de dependencias desde el lockfile.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F04-01_20261214-2134.md`](../../docs/logs/T-F04-01_20261214-2134.md) | CT-15: propuesto PASS si se aprueba ADR-002 (se conserva la estructura). Herramientas fijadas con huellas; .env.example completo. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
