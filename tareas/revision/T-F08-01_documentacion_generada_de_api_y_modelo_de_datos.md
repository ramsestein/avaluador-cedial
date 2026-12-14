---
id: T-F08-01
fase: 8
tipo: documentacion
titulo: "Documentación generada de API y modelo de datos"
controles: [CT-59]
depende_de: [T-F07-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F08-01 — Documentación generada de API y modelo de datos

**Fase:** 8 · Documentación · **Tipo:** documentación · **Cierra:** CT-59 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Generar desde el código la documentación real de la API (con catálogo de códigos de error) y del modelo de datos (con migraciones), y compararla con el diseño.

## Cuándo se ejecuta
Con el código congelado tras la auditoría de seguridad (`T-F07-07`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F07-07.

## Fuentes que debe leer
- Código
- Migraciones
- `docs/specs/api/`
- `docs/specs/modelo_datos.md`
- `docs/specs/incrementos/`
- `docs/generada/incrementos/`

## Salida esperada
- `docs/generada/api.md` (u OpenAPI exportado)
- `docs/generada/modelo_datos.md`

## Criterios de aceptación
- [ ] Cada endpoint, código de error y entidad documentados citan su fuente en el código.
- [ ] Se listan las migraciones con su versión.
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
| 2026-12-15 | [`T-F08-01_20261215-0049.md`](../../docs/logs/T-F08-01_20261215-0049.md) | API y modelo de datos documentados desde el código (20 códigos de error, 21 carpetas del expediente), con 11 y 8 discordancias frente al contrato y las specs. Sonda real en local. CT-59 PENDING, propuesto PASS. Preguntas Q-113…Q-116. |
| 2026-12-15 | [`T-F08-01_20261215-0251`](../../docs/logs/T-F08-01_20261215-0251.md) | TP-1 de T-F08-05: api.md §9 (queda D-11, Q-210) y modelo_datos.md §10 (quedan M-03…M-06, Q-211, Q-115) rehechos contra las specs de 1e9e8da. CT-59 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
