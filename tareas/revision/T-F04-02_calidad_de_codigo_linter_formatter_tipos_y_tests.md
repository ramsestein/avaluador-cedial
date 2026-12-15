---
id: T-F04-02
fase: 4
tipo: preparacion
titulo: "Calidad de código: linter, formatter, tipos y tests"
controles: [CT-16]
depende_de: [T-F04-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F04-02 — Calidad de código: linter, formatter, tipos y tests

**Fase:** 4 · Preparación · **Tipo:** preparación técnica · **Cierra:** CT-16 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Configurar linter, formatter, comprobación de tipos, medición de complejidad y duplicación, y framework de tests con un test inicial y generación de informe de cobertura. Esta tarea **fija los umbrales** de complejidad, tamaño de funciones y duplicación del proyecto y los deja configurados en las herramientas; `T-F04-06` los recoge tal cual en `docs/generada/reglas_desarrollo.md`.

## Cuándo se ejecuta
Antes de abrir el primer incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F04-01.

## Fuentes que debe leer
- `docs/specs/estrategia_testing.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §3.4, §4.6, §5
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §4.1

## Salida esperada
- Ficheros de configuración de las herramientas
- Test inicial en `tests/unit/`
- Umbrales de complejidad, tamaño de funciones y duplicación, configurados en las herramientas y listados en el log

## Criterios de aceptación
- [ ] Linter, formatter y tipos se ejecutan sin errores sobre el código inicial.
- [ ] El framework de tests ejecuta el test inicial y genera informe de cobertura.
- [ ] La complejidad ciclomática, el tamaño de funciones y la duplicación se miden con umbrales fijados en esta tarea, configurados en las herramientas y justificados en el log.

## Validaciones obligatorias
Ejecutar linter, formatter en modo comprobación, tipos y tests.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F04-02_20261214-2136.md`](../../docs/logs/T-F04-02_20261214-2136.md) | CT-16: propuesto PASS. Linter, formatter, tipos, complejidad, duplicación y cobertura configurados; el motor queda con línea base (ADR-004). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
