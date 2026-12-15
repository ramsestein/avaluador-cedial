---
id: T-F05-03
fase: 5
tipo: auditoria
titulo: "Auditoría de implementación"
controles: [CT-02, CT-30]
depende_de: [T-F05-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F05-03 — Auditoría de implementación

**Fase:** 5 · Implementación · **Tipo:** auditoría · **Cierra:** CT-02, CT-30 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Comprobar que todos los incrementos están cerrados y auditados, que cada tarea de implementación cumple su requisito, el ciclo de test primero y la Definition of Done, y que la limpieza y la simplificación globales se han hecho sin cambiar el comportamiento.

## Cuándo se ejecuta
Después de la limpieza y la simplificación globales. Desde aquí el código se considera congelado y solo cambia mediante tareas de corrección.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F05-02.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `tareas/terminadas/`
- `docs/logs/`
- `docs/auditorias/` (auditorías de cada incremento)
- `docs/generada/incrementos/`
- `docs/generada/plan_implementacion.md`
- `docs/generada/informe_limpieza.md`
- `docs/generada/informe_simplificacion.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §4.4, §4.10, §13

## Salida esperada
- `docs/auditorias/T-F05-03.md`

## Criterios de aceptación
- [ ] Todas las tareas `T-xxx` y las de cada incremento están en `tareas/terminadas/` con la aprobación del responsable técnico registrada; cada incremento tiene su auditoría y su revisión del incremento.
- [ ] El log de cada tarea `T-xxx` muestra el test en rojo antes del código y en verde después, por cada función o comportamiento nuevo.
- [ ] Cada tarea tiene su commit o PR y cumple la Definition of Done del Estándar §13.
- [ ] No hay cambios fuera del alcance declarado en cada tarea.
- [ ] Cada tarea `T-xxx` enlaza su petición literal en `docs/peticiones/`, sin secretos ni datos sensibles.
- [ ] Cada RF del resumen está implementado o su exclusión consta en una revisión del incremento y en una nueva versión del resumen.
- [ ] La limpieza y la simplificación mantienen la suite en verde y la cobertura.

## Reglas de esta tarea
- No ejecutes código ni modifiques nada salvo el dictamen y el estado propuesto en `docs/CHECKLIST_TECNICO.md`.
- Cada criterio lleva estado `PASS` / `FAIL` / `N/A` (justificado) / `PENDING` y evidencia `ruta:líneas @ commit` con el fragmento literal.
- Sin evidencia verificable, el criterio es `PENDING`, nunca `PASS`.
- Lo "funcional" se demuestra con un resultado de ejecución ya existente (CI, informe) del mismo commit.
- Dictamen final: `APPROVED` / `REJECTED` / `CONDITIONAL`. La decisión final es del responsable técnico.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F05-03_20261215-0200.md`](../../docs/logs/T-F05-03_20261215-0200.md) | CONDITIONAL propuesto sobre b202ad6 (no cubre T-016, C-7). Rojo antes que verde, peticiones, RF y limpieza: PASS propuesto con reparos. FAIL propuesto en el criterio 4: T-005 tocó qualitat.yml y test_workflows.py, y T-010 docs/generada/sbom.json, fuera de su alcance (Q-087). Bloquean: aprobaciones y Q-027/Q-055/Q-177, Q-087, Definition of Done, T-I01-10, cubrir T-016. CT-02, CT-30 PENDING. Pregunta Q-198. |
| 2026-12-15 | [`T-F05-03_20261215-0245`](../../docs/logs/T-F05-03_20261215-0245.md) | Segunda auditoría, acotada a T-016 y T-017: CONDITIONAL propuesto. Las dos tocan solo sus ficheros, con rojo padre directo del verde; C-7 cumplida. Sigue el FAIL del criterio 4 (T-005, T-010, Q-087). Nuevas: C-8 (log y puerta de T-017), C-9 (T-017 en mapa, diseño y plan, y cubierta por T-I01-04/T-I01-09), C-10 (Q-206 también para la guía y la ayuda). CT-02, CT-30 PENDING. |
| 2026-12-15 | [`T-F05-03_20261215-0310`](../../docs/logs/T-F05-03_20261215-0310.md) | Tercera auditoría: CONDITIONAL propuesto. C-8 y C-9 cumplidas; sigue el FAIL del criterio 4 (T-005, T-010, Q-087). H-11: dos logs ya versionados se corrigieron con un commit propio (8cd559e, 4d85708), Q-217. CT-02, CT-30 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
