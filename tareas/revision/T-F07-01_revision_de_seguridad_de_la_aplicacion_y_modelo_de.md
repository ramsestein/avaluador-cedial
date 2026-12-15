---
id: T-F07-01
fase: 7
tipo: documentacion
titulo: "Revisión de seguridad de la aplicación y modelo de amenazas actualizado"
controles: [CT-42, CT-43, CT-44, CT-45]
depende_de: [T-F06-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F07-01 — Revisión de seguridad de la aplicación y modelo de amenazas actualizado

**Fase:** 7 · Revisión técnica y seguridad · **Tipo:** documentación · **Cierra:** CT-42, CT-43, CT-44, CT-45 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Revisar autenticación, MFA, autorización, sesiones, recuperación de credenciales, validación de entradas, protección frente a inyecciones y ataques web, CORS, rate limiting, gestión de errores, secretos, protección de datos, permisos, configuración e infraestructura, con evidencia en el código; actualizar el modelo de amenazas con lo implementado.

## Cuándo se ejecuta
Tras la auditoría de testing (`T-F06-07`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F06-07.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §10
- `docs/specs/seguridad/modelo_amenazas.md`
- `docs/specs/incrementos/`
- `docs/generada/incrementos/`
- Código e `infra/`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §7.2–§7.5, §7.7
- `docs/basic_specs/BIBLIOTECA_PROMPTS.md` (prompt 09)

## Salida esperada
- `docs/generada/revision_seguridad.md`
- `docs/generada/seguridad/modelo_amenazas_actualizado.md`

## Criterios de aceptación
- [ ] Cada control del Estándar §7.2–§7.5 tiene evidencia `ruta:líneas` o hallazgo.
- [ ] Revisión de permisos, configuración e infraestructura con mínimo privilegio.
- [ ] Cada amenaza del modelo tiene su control verificado; el modelo actualizado refleja lo implementado.
- [ ] Los hallazgos se clasifican por criticidad y se proponen tareas de corrección.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F07-01_20261215-0051.md`](../../docs/logs/T-F07-01_20261215-0051.md) | Revisión de seguridad: 14 hallazgos (0 críticos; 2 altos de gobierno: repositorio público y rama principal sin proteger, sin segunda revisión; 4 medios). Modelo de amenazas actualizado (A-33…A-35). Correcciones propuestas que reabren código: CP-01 credencial por http, CP-02 expedient.js. CT-42…CT-45 PENDING. Preguntas Q-141, Q-142. |
| 2026-12-15 | [`T-F07-01_20261215-0128`](../../docs/logs/T-F07-01_20261215-0128.md) | Correcciones de la auditoría T-F07-07: HS-15 (el flujo de verificación envía la contraseña a la dirección que se le da) con amenaza A-36, escala de severidad común propuesta (altas abiertas: de 2 a 5, Q-174), referencias y cifras. HS-05, HS-06 siguen como decisión del responsable. CT-42…CT-45 PENDING. Preguntas Q-179, Q-180. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
