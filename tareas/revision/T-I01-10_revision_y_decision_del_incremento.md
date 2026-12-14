---
id: T-I01-10
fase: incremento
tipo: documentacion
titulo: "Revisión y decisión del incremento"
controles: [CT-27]
depende_de: [T-I01-09]
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-10 — Revisión y decisión del incremento

**Incremento:** `01` · **Etapa:** Decidir · **Tipo:** documentación · **Cierra:** CT-27 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Comparar el resultado con lo esperado, recoger lo aprendido y registrar la decisión del responsable técnico: adoptar, ajustar o descartar; cambios propuestos al resumen, al diseño base o al mapa de incrementos; y qué entra en el siguiente incremento o si se pasa al cierre del producto.

## Cuándo se ejecuta
Al cerrar el incremento. Abre el siguiente incremento o el cierre del producto.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-09.

## Fuentes que debe leer
- `docs/specs/incrementos/I01/alcance.md`
- `docs/auditorias/T-I01-09.md`
- `docs/specs/mapa_incrementos.md`
- `docs/RESUMEN_PROYECTO.md`

## Salida esperada
- `docs/generada/incrementos/I01/revision_incremento.md`
- `docs/specs/mapa_incrementos.md` (actualizado)
- Si se decide pasar al cierre del producto: `tareas/pendientes/T-F05-01_limpieza_global_de_codigo.md` con el marcador `T-Inn-10` de `depende_de` sustituido por el ID de esta tarea (p. ej. `T-I03-10`)

## Criterios de aceptación
- [ ] Resultado frente a lo esperado, con sus evidencias, y efecto observado en los KPI y resultados clave afectados.
- [ ] Decisión del responsable técnico registrada (adoptar / ajustar / descartar) con fecha.
- [ ] Los cambios al resumen se proponen como `Q-xxx` para una nueva versión; los cambios a la base se proponen como ADR y aplican la regla de invalidación.
- [ ] Mapa de incrementos actualizado con el siguiente incremento, o decisión de pasar al cierre del producto.
- [ ] Si se pasa al cierre, `T-F05-01` depende de esta tarea y ya no tiene el marcador `T-Inn-10`.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-I01-10_20261215-0255.md`](../../docs/logs/T-I01-10_20261215-0255.md) | Propuesta: adoptar I01 y pasar al cierre del producto; la decisión (fecha y decisión) queda en blanco para el responsable. 14 criterios de éxito (12 con PASS propuesto, el 7 sin propuesta, el 14 pendiente de la auditoría por T-017); ninguna meta de KPI/OKR medida en el entorno. Preguntas Q-213…Q-215. CT-27 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
