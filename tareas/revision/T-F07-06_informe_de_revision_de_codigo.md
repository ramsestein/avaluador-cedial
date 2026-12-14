---
id: T-F07-06
fase: 7
tipo: documentacion
titulo: "Informe de revisión de código"
controles: [CT-51]
depende_de: [T-F06-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F07-06 — Informe de revisión de código

**Fase:** 7 · Revisión técnica y seguridad · **Tipo:** documentación · **Cierra:** CT-51 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Consolidar la evidencia de revisión de código: Pull Requests integrados, revisor, checklist del Estándar §8 y hallazgos, y comprobar que no hay cambios no autorizados ni dependencias innecesarias.

## Cuándo se ejecuta
Tras `T-F06-07`, sobre todo lo integrado hasta ese momento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F06-07.

## Fuentes que debe leer
- Historial de Pull Requests
- `tareas/terminadas/`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §8
- `docs/basic_specs/BIBLIOTECA_PROMPTS.md` (prompt 08)

## Salida esperada
- `docs/generada/revision_codigo.md`

## Criterios de aceptación
- [ ] Cada cambio integrado en la rama principal procede de un PR aprobado por el responsable técnico; los cambios sensibles (autenticación, autorización, datos personales o clínicos, secretos, infraestructura) tienen además la revisión de otra persona (Estándar §7.6).
- [ ] Cada PR cita su tarea y sus requisitos.
- [ ] Los hallazgos de revisión están cerrados o tienen tarea.
- [ ] No hay dependencias sin justificación ni cambios fuera del alcance de una tarea.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F07-06_20261215-0050.md`](../../docs/logs/T-F07-06_20261215-0050.md) | Revisión de código y proceso: 21 hallazgos propuestos (0 altos, 3 medios: el flujo de verificación envía la contraseña a la dirección que se le da, arranque abierto sin credencial, credencial por http en copia.py), test primero en 14 de 14 tareas con código; sin segunda revisión ni protección de la rama principal. CT-51 PENDING. Preguntas Q-148…Q-152. |
| 2026-12-15 | [`T-F07-06_20261215-0133`](../../docs/logs/T-F07-06_20261215-0133.md) | Correcciones de la auditoría T-F07-07 (AU-08, AU-10): el registro de excepciones existe; seis copias de la función de escapado; la línea del registro de H-09 existe. CT-51 PENDING. |
| 2026-12-15 | [`T-F07-06_20261215-0213`](../../docs/logs/T-F07-06_20261215-0213.md) | H-01, H-10 y H-12 ya tienen excepción propuesta (EX-16, EX-17, EX-T09); H-04 sigue sin ninguna (coherencia de T-F07-07). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
