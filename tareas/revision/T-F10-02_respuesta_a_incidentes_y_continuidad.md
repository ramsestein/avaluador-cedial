---
id: T-F10-02
fase: 10
tipo: documentacion
titulo: "Respuesta a incidentes y continuidad"
controles: [CT-72]
depende_de: [T-F09-04]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F10-02 — Respuesta a incidentes y continuidad

**Fase:** 10 · Operación · **Tipo:** documentación · **Cierra:** CT-72 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Documentar qué es un incidente, su clasificación, avisos, escalado, contactos (incluidos proveedores), preservación de evidencias, contención, recuperación, rotación de credenciales comprometidas, lecciones aprendidas, RTO/RPO, dependencias críticas y el formato de registro de incidencias con análisis de causa raíz; registrar un simulacro.

## Cuándo se ejecuta
Tras la prueba de restauración y antes de producción.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-04.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §1, §9, §13
- `docs/generada/backups_y_restauracion.md`
- `docs/generada/arquitectura.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §7.8, §11
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §15.3

## Salida esperada
- `docs/generada/respuesta_incidentes.md`

## Criterios de aceptación
- [ ] Contactos y escalado coinciden con el resumen.
- [ ] RTO y RPO del resumen §13 verificados con la prueba de restauración.
- [ ] Simulacro de incidente registrado con fecha, escenario y resultado.
- [ ] Plantilla de incidencia con identificador, fecha, impacto, servicio, descripción, causa raíz, solución y medidas preventivas.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F10-02_20261215-0049.md`](../../docs/logs/T-F10-02_20261215-0049.md) | Respuesta a incidentes: severidades y plazos propuestos, plantilla y post-mortem; simulacro y RTO/RPO verificados pendientes; una sola persona responde (riesgo). CT-72 PENDING. |
| 2026-12-15 | [`T-F10-02_20261215-0119`](../../docs/logs/T-F10-02_20261215-0119.md) | Referencias corregidas según la auditoría T-F10-04 (H-03, H-09, H-10): sección correcta, una sola pregunta por cuestión, afirmaciones desfasadas. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
