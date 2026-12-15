---
id: T-F06-05
fase: 6
tipo: preparacion
titulo: "Pruebas de accesibilidad y compatibilidad"
controles: [CT-39]
depende_de: [T-F05-03]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F06-05 — Pruebas de accesibilidad y compatibilidad

**Fase:** 6 · Testing · **Tipo:** preparación técnica · **Cierra:** CT-39 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Verificar los RNF de accesibilidad y compatibilidad (navegadores, dispositivos, versiones) con pruebas automatizadas y, cuando haga falta, manuales.

## Cuándo se ejecuta
Con la implementación cerrada.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F05-03.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §5
- `docs/specs/estrategia_testing.md`

## Salida esperada
- `docs/generada/informe_accesibilidad_compatibilidad.md`

## Criterios de aceptación
- [ ] Cada RNF de accesibilidad y compatibilidad tiene prueba y resultado.
- [ ] Las incidencias detectadas se registran en el registro de defectos.

## Validaciones obligatorias
Herramienta de accesibilidad automatizada y E2E en los entornos de compatibilidad declarados.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F06-05_20261215-0046.md`](../../docs/logs/T-F06-05_20261215-0046.md) | Pruebas automáticas de accesibilidad, 23 de 23; plan de revisión manual M-01…M-09 en PENDING; compatibilidad vista solo en Chromium. CT-39 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
