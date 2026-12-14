---
id: T-I01-02
fase: incremento
tipo: diseno
titulo: "Diseño del incremento"
controles: [CT-07, CT-08, CT-09, CT-10, CT-11, CT-24]
depende_de: [T-I01-01]
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-02 — Diseño del incremento

**Incremento:** `01` · **Etapa:** Planificar · **Tipo:** diseño (spec) · **Cierra:** CT-07, CT-08, CT-09, CT-10, CT-11, CT-24 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Diseñar el módulo dentro de la base: flujos, pantallas, estados, validaciones, mensajes de error y permisos por rol; entidades del módulo; endpoints; amenazas, métricas, alertas y eventos de auditoría del módulo; ADR de las decisiones nuevas.

## Cuándo se ejecuta
Tras el alcance del incremento.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §3, §4, §6, §7, §8
- `docs/specs/incrementos/I01/alcance.md`
- `docs/specs/arquitectura.md`
- `docs/specs/modelo_datos.md`
- `docs/specs/api/`
- `docs/specs/seguridad/modelo_amenazas.md`
- `docs/specs/observabilidad.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §2
- `docs/basic_specs/documentos_arquitectura_ejemplos/06_diseno_funcional_y_prototipos.md`

## Salida esperada
- `docs/specs/incrementos/I01/diseno_funcional.md`
- `docs/specs/incrementos/I01/diseno_tecnico.md` (entidades, endpoints con fragmento OpenAPI, amenazas, observabilidad)
- `docs/specs/adr/ADR-nnn_<tema>.md` (si hay decisiones nuevas)

## Criterios de aceptación
- [ ] Cada flujo, pantalla, entidad y endpoint cita los RF y HU que implementa; cada RF del alcance está cubierto.
- [ ] Se definen estados y transiciones; los permisos por rol son coherentes con los perfiles USR.
- [ ] Sigue las convenciones de la base (datos, API, observabilidad); si necesita cambiar una decisión base, lo indica y propone el ADR: ese cambio invalida las tareas base afectadas.
- [ ] Las amenazas nuevas tienen control propuesto; las métricas y alertas nuevas tienen umbral y responsable.

## Validaciones obligatorias
Validar el fragmento OpenAPI con un linter de OpenAPI.

## Reglas de esta tarea
- Es una propuesta: no es válida hasta que el responsable técnico aprueba la tarea y pasa a `terminadas/`.
- Cada decisión cita el requisito (`RF`, `RNF`, `INT`…) o la restricción del resumen que la justifica.
- No inventes requisitos: lo que falte se propone como pregunta `Q-xxx`.
- No escribas código de la aplicación.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-I01-02_20261214-2222.md`](../../docs/logs/T-I01-02_20261214-2222.md) | Diseño funcional y técnico de I01 en `docs/specs/incrementos/I01/` (flujos, estados, mensajes, entidades, rutas con fragmento OpenAPI, amenazas A-24 … A-28, observabilidad y el diseño de `T-001` … `T-008`). Sin ADR nuevos. CT-24: propuesto PASS tras la auditoría `T-I01-04`. Pendiente: validar el fragmento OpenAPI con un linter estándar. Pendiente de aprobación |
| 2026-12-15 | [`T-I01-02_20261215-0005`](../../docs/logs/T-I01-02_20261215-0005.md) | Segunda ejecución: diseño corregido según el dictamen T-I01-04 (H-02…H-13). Un apartado por tarea de corrección; ninguna cambia una decisión base (propuesta; Q-054, Q-085). Falta repetir la auditoría. Preguntas Q-084…Q-086. |
| 2026-12-15 | [`T-I01-02_20261215-0111`](../../docs/logs/T-I01-02_20261215-0111.md) | Tercera ejecución, por la auditoría repetida T-I01-04 (H-14…H-19): T-014 y T-015 con su sitio en alcance y diseño (§5.15, §5.16), T-012 como ejecutada, T-010 descrita como lo que hizo (reescribió las reglas base), remisiones corregidas. Abiertas Q-027, Q-054, Q-085, Q-077. CT-23, CT-24 PENDING. Pregunta Q-172. |
| 2026-12-15 | [`T-I01-02_20261215-0146`](../../docs/logs/T-I01-02_20261215-0146.md) | Cuarta ejecución, por la tercera auditoría de T-I01-04 (H-20, H-22…H-25): §1.3 y §1.4 del diseño técnico rehechos contra la base re-sincronizada (sin auditar), batería con T-014 citada, citas con commit, fila de T-015 completa, Q-189. CT-23, CT-24 PENDING. |
| 2026-12-15 | [`T-I01-02_20261215-0207`](../../docs/logs/T-I01-02_20261215-0207.md) | Quinta ejecución: T-016 en el alcance (dieciséis tareas, ocho de corrección, criterio 13), el diseño funcional (RF-024) y el técnico (§5.17, matrices). Sin parejas nuevas sin dependencia. CT-23, CT-24 PENDING. |
| 2026-12-15 | [`T-I01-02_20261215-0244`](../../docs/logs/T-I01-02_20261215-0244.md) | Sexta ejecución: T-017 en el alcance (diecisiete tareas, nueve de corrección, criterio 14), el diseño funcional y el técnico (§5.18). Dos parejas nuevas sin dependencia (T-012–T-017, T-016–T-017) en la excepción propuesta (Q-189). CT-23, CT-24 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
