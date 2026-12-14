---
id: T-F11-01
fase: 11
tipo: documentacion
titulo: "Matriz de trazabilidad completa"
controles: [CT-77]
depende_de: [T-F09-06, T-F10-04]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F11-01 — Matriz de trazabilidad completa

**Fase:** 11 · Cierre · **Tipo:** documentación · **Cierra:** CT-77 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Generar la matriz requisito → tarea → commit / PR → test → despliegue → evidencia de operación para todos los requisitos del resumen.

## Cuándo se ejecuta
Al final, con todo lo demás terminado.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-06, T-F10-04.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `tareas/terminadas/`
- `docs/logs/`
- Historial de git y de Pull Requests
- `docs/generada/matriz_trazabilidad_tests.md`
- `docs/generada/evidencia_staging.md`

## Salida esperada
- `docs/generada/trazabilidad_completa.md`

## Criterios de aceptación
- [ ] Cada RF, RNF, HU y CA aparece con su cadena completa, y cada resultado clave (OKR) con los requisitos e incrementos que lo sostienen.
- [ ] Cada eslabón enlaza su evidencia (log, commit, PR, informe).
- [ ] Los requisitos con la cadena incompleta se listan explícitamente.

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
