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
| 2026-12-15 | [`T-F11-01_20261215-0235.md`](../../docs/logs/T-F11-01_20261215-0235.md) | Matriz requisito → tarea → commits → prueba → despliegue → operación para los 108 identificadores del resumen (31 RF·CA, 12 RNF, 10 HU, 15 RN, OKR, KPI) sobre e1a8e77, con T-017 como nota posterior. Despliegue y operación vacíos en todas las filas (sin PR, CI ni despliegue). Incompletos listados en §8 (grupos A y B). 0 citas fallidas. CT-77 PENDING (propuesto FAIL parcial). Preguntas Q-202…Q-205. |
| 2026-12-15 | [`T-F11-01_20261215-0257`](../../docs/logs/T-F11-01_20261215-0257.md) | Segunda ejecución: T-017 en revisión y con log, en RF-024, HU-007 y el apéndice A; lista de los logs posteriores a e1a8e77; último cambio de código ad6c3bd (547 pruebas). CT-77 PENDING (propuesto FAIL parcial, sin cambio). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
