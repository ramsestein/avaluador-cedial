---
id: T-F06-02
fase: 6
tipo: documentacion
titulo: "Informe de resultados de tests, cobertura y análisis estático"
controles: [CT-35, CT-36]
depende_de: [T-F06-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F06-02 — Informe de resultados de tests, cobertura y análisis estático

**Fase:** 6 · Testing · **Tipo:** documentación · **Cierra:** CT-35, CT-36 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Generar el informe de resultados de los tests por tipo, cobertura, linter, comprobación de tipos y análisis estático a partir de los artefactos de CI del commit indicado.

## Cuándo se ejecuta
Con la implementación cerrada.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F06-01.

## Fuentes que debe leer
- Artefactos de CI
- `docs/specs/estrategia_testing.md`

## Salida esperada
- `docs/generada/informe_calidad.md`

## Criterios de aceptación
- [ ] Se indica el commit y la ejecución de CI de origen.
- [ ] Resultado del build reproducible y versión del artefacto generado.
- [ ] Resultados (ejecutados, superados, fallidos) por tipo de test.
- [ ] Cobertura global y de lógica crítica frente a los umbrales; exclusiones listadas con su justificación.
- [ ] Resultados de linter, tipos y análisis estático por severidad.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F06-02_20261215-0100.md`](../../docs/logs/T-F06-02_20261215-0100.md) | Informe de calidad con las cifras medidas en 44207d0 (545/545, 95,0 % global, críticos 92,4–100 %, análisis estático y dependencias limpios) y construcción reproducible (dos construcciones, misma huella). Sin CI, Python 3.9, Linux ni navegador real. CT-35, CT-36 PENDING. Pregunta Q-164. |
| 2026-12-15 | [`T-F06-02_20261215-0149`](../../docs/logs/T-F06-02_20261215-0149.md) | Segunda medición con CEDIAL_EXIGEIX_PYODIDE=1 y salida íntegra (N-5 de T-F06-07): batería 545 OK, 0 omitidas; puerta completa bé salvo lint por un guion sin formato en la matriz (corregido en 3e10a04; lint bé en 81e04b7). CT-35, CT-36 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
