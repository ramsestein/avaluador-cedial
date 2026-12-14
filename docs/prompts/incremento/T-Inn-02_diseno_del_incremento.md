---
id: T-Inn-02
fase: incremento
tipo: diseno
titulo: "Diseño del incremento"
controles: [CT-07, CT-08, CT-09, CT-10, CT-11, CT-24]
depende_de: [T-Inn-01]
requisitos: []
origen: incremento
peticion: P-nnn            # petición que abrió el incremento (docs/peticiones/)
---

# T-Inn-02 — Diseño del incremento

**Incremento:** `nn` · **Etapa:** Planificar · **Tipo:** diseño (spec) · **Cierra:** CT-07, CT-08, CT-09, CT-10, CT-11, CT-24 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Diseñar el módulo dentro de la base: flujos, pantallas, estados, validaciones, mensajes de error y permisos por rol; entidades del módulo; endpoints; amenazas, métricas, alertas y eventos de auditoría del módulo; ADR de las decisiones nuevas.

## Cuándo se ejecuta
Tras el alcance del incremento.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-Inn-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §3, §4, §6, §7, §8
- `docs/specs/incrementos/Inn/alcance.md`
- `docs/specs/arquitectura.md`
- `docs/specs/modelo_datos.md`
- `docs/specs/api/`
- `docs/specs/seguridad/modelo_amenazas.md`
- `docs/specs/observabilidad.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §2
- `docs/basic_specs/documentos_arquitectura_ejemplos/06_diseno_funcional_y_prototipos.md`

## Salida esperada
- `docs/specs/incrementos/Inn/diseno_funcional.md`
- `docs/specs/incrementos/Inn/diseno_tecnico.md` (entidades, endpoints con fragmento OpenAPI, amenazas, observabilidad)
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
| | | |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
