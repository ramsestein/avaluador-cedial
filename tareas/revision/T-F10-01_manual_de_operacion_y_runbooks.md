---
id: T-F10-01
fase: 10
tipo: documentacion
titulo: "Manual de operación y runbooks"
controles: [CT-71]
depende_de: [T-F09-05]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F10-01 — Manual de operación y runbooks

**Fase:** 10 · Operación · **Tipo:** documentación · **Cierra:** CT-71 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Documentar arranque, parada, actualización, diagnóstico y recuperación del servicio (incluida la recuperación de un contenedor caído), la política de escalado y capacidad, y un runbook por alerta crítica.

## Cuándo se ejecuta
Tras el despliegue en staging y antes de producción.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-05.

## Fuentes que debe leer
- `infra/`
- `docs/generada/observabilidad/alertas.md`
- `docs/generada/despliegue.md`
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §15.2

## Salida esperada
- `docs/generada/manual_operacion.md`
- `docs/generada/runbooks/`

## Criterios de aceptación
- [ ] Cada alerta crítica tiene runbook con diagnóstico y actuación.
- [ ] Política de escalado y capacidad documentada.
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
| 2026-12-15 | [`T-F10-01_20261215-0049.md`](../../docs/logs/T-F10-01_20261215-0049.md) | Manual de operación y 10 runbooks, con los comandos probados en local (no en el entorno desplegado). CT-71 PENDING. |
| 2026-12-15 | [`T-F10-01_20261215-0117`](../../docs/logs/T-F10-01_20261215-0117.md) | Correcciones de la auditoría T-F10-04: copia obligatoria antes de cada despliegue, paso manual para verificar un archivo de auditoría rotado, regla correcta para distinguir los dos 429, referencias y preguntas duplicadas. CT-71 PENDING. Pregunta Q-178. |
| 2026-12-15 | [`T-F10-01_20261215-0210`](../../docs/logs/T-F10-01_20261215-0210.md) | Rotación y verificación del archivo de auditoría ejecutadas en local con datos de prueba; runbooks con PET-408 y audit_records; AL-12 es S1; cita de ADR-009 corregida (N-02…N-04 de T-F10-04). CT-74, CT-75 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
