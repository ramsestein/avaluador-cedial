---
id: T-F07-04
fase: 7
tipo: documentacion
titulo: "Revisión del uso de IA"
controles: [CT-49]
depende_de: [T-F06-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F07-04 — Revisión del uso de IA

**Fase:** 7 · Revisión técnica y seguridad · **Tipo:** documentación · **Cierra:** CT-49 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Verificar que el uso de IA en el desarrollo se ajusta a lo autorizado y, si la aplicación incorpora modelos, revisar inyección de prompts, fuga de datos, permisos de herramientas, validación de salidas, límites de uso y coste, evaluación y fallback.

## Cuándo se ejecuta
Tras `T-F06-07`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F06-07.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §11
- `docs/logs/`
- Código
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §4.8, §7.9

## Salida esperada
- `docs/generada/revision_uso_ia.md`

## Criterios de aceptación
- [ ] Las herramientas registradas en los logs coinciden con las autorizadas en el resumen §11.1.
- [ ] Si aplica §11.2: cada riesgo listado tiene control con evidencia en el código.
- [ ] El plan de evaluación del modelo se ha ejecutado y su resultado está enlazado.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| | | |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
