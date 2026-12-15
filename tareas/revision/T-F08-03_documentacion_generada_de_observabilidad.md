---
id: T-F08-03
fase: 8
tipo: documentacion
titulo: "Documentación generada de observabilidad"
controles: [CT-53, CT-54, CT-55, CT-56, CT-57, CT-58]
depende_de: [T-F07-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F08-03 — Documentación generada de observabilidad

**Fase:** 8 · Documentación · **Tipo:** documentación · **Cierra:** CT-53, CT-54, CT-55, CT-56, CT-57, CT-58 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Generar desde el código y la configuración la documentación real de cada entregable de observabilidad del Estándar §6, con sus evidencias, y compararla con el diseño.

## Cuándo se ejecuta
Con el código congelado tras `T-F07-07`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F07-07.

## Fuentes que debe leer
- Código
- Configuración de monitorización
- `docs/specs/observabilidad.md`
- `docs/specs/incrementos/`
- `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md` §7

## Salida esperada
- `docs/generada/observabilidad/estandar_logging.md`
- `docs/generada/observabilidad/instrumentacion_trazas.md`
- `docs/generada/observabilidad/catalogo_metricas.md`
- `docs/generada/observabilidad/dashboards.md`
- `docs/generada/observabilidad/alertas.md`
- `docs/generada/observabilidad/politica_auditoria.md`

## Criterios de aceptación
- [ ] Cada métrica, SLI, alerta y dashboard del diseño tiene su implementación localizada o se marca como no encontrada.
- [ ] Evidencias del Checklist §7: log de prueba, captura de dashboard, traza de ejemplo, configuración y prueba de alertas, prueba de auditoría.
- [ ] Se documentan retención y acceso de logs y de auditoría.
- [ ] Ningún ejemplo de log contiene secretos ni datos sensibles.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F08-03_20261215-0049.md`](../../docs/logs/T-F08-03_20261215-0049.md) | Seis documentos de observabilidad desde el código, con evidencias locales (log, métricas, traza, auditoría). Sin dashboards ni alertas configurados: CT-53, CT-55…CT-58 PENDING; CT-54 N/A propuesto. Preguntas Q-121…Q-123. |
| 2026-12-15 | [`T-F08-03_20261215-0117`](../../docs/logs/T-F08-03_20261215-0117.md) | Corrección de la auditoría T-F10-04 (H-01): alertas.md enlaza el runbook de cada una de las 14 alertas. CT-57 PENDING. |
| 2026-12-15 | [`T-F08-03_20261215-0210`](../../docs/logs/T-F08-03_20261215-0210.md) | Por N-03 y N-05 de T-F10-04: AL-10 con PET-408 y AL-13 con audit_records, como el diseño vigente; el límite de intentos refusa el undécimo. CT-57 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
