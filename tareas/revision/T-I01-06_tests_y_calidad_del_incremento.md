---
id: T-I01-06
fase: incremento
tipo: documentacion
titulo: "Tests y calidad del incremento"
controles: [CT-26]
depende_de: [T-I01-05]
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-06 — Tests y calidad del incremento

**Incremento:** `01` · **Etapa:** Comprobar · **Tipo:** documentación · **Cierra:** CT-26 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Generar la trazabilidad de los RF y CA del incremento a sus tests y el resultado de la regresión completa, cobertura y análisis estático sobre el commit del incremento.

## Cuándo se ejecuta
Tras la limpieza del incremento.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-05.

## Fuentes que debe leer
- `docs/specs/incrementos/I01/alcance.md`
- `tests/`
- Artefactos de CI
- `docs/specs/estrategia_testing.md`

## Salida esperada
- `docs/generada/incrementos/I01/informe_tests.md`

## Criterios de aceptación
- [ ] Cada CA del incremento tiene al menos un test identificado por ruta y nombre, del tipo previsto; los RF críticos tienen E2E.
- [ ] La regresión completa (todos los incrementos) pasa en el commit del incremento.
- [ ] Cobertura global y de lógica crítica frente a los umbrales.
- [ ] Los defectos detectados se registran con su tarea de corrección.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-I01-06_20261215-0051.md`](../../docs/logs/T-I01-06_20261215-0051.md) | Informe de pruebas del incremento: los 31 CA con pruebas nombradas, 545 pruebas; test primero con rojo y verde separados en 13 de 14 tareas, con comportamientos sin rojo propio en varias (Q-055). Sin E2E en navegador real ni CI ejecutado. CT-26 PENDING. Preguntas Q-153…Q-155. |
| 2026-12-15 | [`T-I01-06_20261215-0143`](../../docs/logs/T-I01-06_20261215-0143.md) | Corrección de H-06 de la auditoría T-I01-09: 46 ficheros de pruebas, no 47; la cola de T-013 tiene su rojo (fc1e5fa). Controles sin cambios. |
| 2026-12-15 | [`T-I01-06_20261215-0200`](../../docs/logs/T-I01-06_20261215-0200.md) | Recoge T-016 (rojo 908cf97, verde a077c62) y T-015 (sin rojo, declarado) en §5.1, la regresión de a077c62 (546 OK, 0 omitidas) en §1 y el defecto corregido en §7. |
| 2026-12-15 | [`T-I01-06_20261215-0239`](../../docs/logs/T-I01-06_20261215-0239.md) | Recoge T-017 (rojo 3a86318, verde ad6c3bd) en §5.1, la regresión de ad6c3bd (547 OK, 0 omitidas) en §1 y el defecto corregido en §7. |
| 2026-12-15 | [`T-I01-06_20261215-0248`](../../docs/logs/T-I01-06_20261215-0248.md) | Por C-10 de T-I01-09: CA-024 nombra las pruebas de T-016 y T-017; §5.1 cuenta diecisiete tareas. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
