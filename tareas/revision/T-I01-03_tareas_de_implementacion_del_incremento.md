---
id: T-I01-03
fase: incremento
tipo: documentacion
titulo: "Tareas de implementación del incremento"
controles: [CT-25]
depende_de: [T-I01-02]
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-03 — Tareas de implementación del incremento

**Incremento:** `01` · **Etapa:** Planificar · **Tipo:** documentación · **Cierra:** CT-25 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Crear en `tareas/pendientes/` las tareas de implementación `T-xxx` del incremento a partir del alcance y el diseño aprobados, pequeñas e independientes, con dependencias y orden, y actualizar el plan de implementación.

## Cuándo se ejecuta
Tras el diseño del incremento. Las peticiones nuevas dentro del incremento añaden tareas y vuelven a pasar por `T-I01-04`.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-02.

## Fuentes que debe leer
- `docs/specs/incrementos/I01/`
- `docs/RESUMEN_PROYECTO.md`
- `docs/prompts/TAREA.md`

## Salida esperada
- `tareas/pendientes/T-0xx_<slug>.md`
- `docs/generada/plan_implementacion.md` (acumulado: incrementos, tareas, matriz requisito → tarea)
- `depende_de` de la limpieza del incremento (`tareas/pendientes/T-I01-05_…`): el marcador `T-xxx` sustituido por los ID de todas las tareas creadas

## Criterios de aceptación
- [ ] Cada tarea usa la plantilla y cita los RF/RNF/CA que cubre y el incremento.
- [ ] Cada tarea indica ficheros o componentes que puede modificar, tests requeridos y validaciones.
- [ ] Ningún RF ni CA del alcance queda sin tarea.
- [ ] Las dependencias entre tareas no tienen ciclos y el orden minimiza riesgos.
- [ ] `T-I01-05` depende de todas las tareas `T-xxx` del incremento y ya no tiene el marcador `T-xxx`.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-I01-03_20261214-2229.md`](../../docs/logs/T-I01-03_20261214-2229.md) | Creadas `T-001` … `T-008` en `tareas/pendientes/` y `docs/generada/plan_implementacion.md`; marcador de `T-I01-05` sustituido. Dependencias sin ciclos (comprobado con un guion). `T-001`, `T-002` y el límite de `T-003` ya tenían código antes de esta tarea: pregunta propuesta `Q-027`. CT-25: propuesto PASS tras la auditoría `T-I01-04`. Pendiente de aprobación |
| 2026-12-15 | [`T-I01-03_20261215-0005`](../../docs/logs/T-I01-03_20261215-0005.md) | Segunda ejecución: plan corregido (tabla real de ficheros compartidos y orden seguido, tareas de corrección integradas, evidencia por tarea). Las nueve parejas siguen sin dependencia declarada (Q-053). Pregunta Q-087. |
| 2026-12-15 | [`T-I01-03_20261215-0111`](../../docs/logs/T-I01-03_20261215-0111.md) | Tercera ejecución: quince tareas; corregida la afirmación falsa de que no había solapes: trece parejas de tareas que comparten fichero sin dependencia, con una excepción escrita propuesta (Q-053, Q-087, Q-160). CT-25 PENDING. Pregunta Q-173. |
| 2026-12-15 | [`T-I01-03_20261215-0146`](../../docs/logs/T-I01-03_20261215-0146.md) | Cuarta ejecución (H-20, H-21): qué se repite por T-015 (T-I01-05 y T-I01-08, ya repetidas), frase del mapa al día con 31b7c1d, batería en la excepción de las parejas, Q-189. CT-25 PENDING. |
| 2026-12-15 | [`T-I01-03_20261215-0207`](../../docs/logs/T-I01-03_20261215-0207.md) | Quinta ejecución: T-016 en el plan (§1–§7, nodo T16, matriz de ficheros); último cambio de código a077c62 con su puerta (546 pruebas); §6 dice qué se repite. CT-25 PENDING. |
| 2026-12-15 | [`T-I01-03_20261215-0244`](../../docs/logs/T-I01-03_20261215-0244.md) | Sexta ejecución: T-017 en el plan (nodo T17, matriz de ficheros, §6); último cambio de código ad6c3bd (547 pruebas). CT-25 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
