---
id: T-I01-05
fase: incremento
tipo: limpieza
titulo: "Limpieza del incremento"
controles: [CT-28]
depende_de: [T-I01-04, T-001, T-002, T-003, T-004, T-005, T-006, T-007, T-008, T-009, T-010, T-011, T-012, T-013, T-014, T-015, T-016, T-017, T-019, T-020, T-022, T-023, T-024, T-025, T-026, T-027, T-028, T-029, T-030, T-031, T-032, T-033, T-034, T-035]   # T-I01-03 sustituyó aquí el marcador de la plantilla por los ID de las ocho tareas de implementación de I01; cada petición que añada tareas al incremento añade aquí su ID
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-05 — Limpieza del incremento

**Incremento:** `01` · **Etapa:** Construir · **Tipo:** limpieza y refactorización · **Cierra:** CT-28 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Con las tareas `T-xxx` del incremento terminadas, eliminar código muerto, duplicados, dependencias sin uso y complejidad innecesaria introducidos en el incremento, sin cambiar el comportamiento.

## Cuándo se ejecuta
Cuando todas las tareas `T-xxx` del incremento están terminadas.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04 y todas las tareas `T-xxx` del incremento. `T-I01-03` sustituye el marcador `T-xxx` de `depende_de` por sus ID, y cada petición que añade tareas al incremento las añade también aquí. Mientras quede el marcador, la tarea no puede ejecutarse.

## Fuentes que debe leer
- `docs/generada/plan_implementacion.md`
- `docs/generada/reglas_desarrollo.md`
- Código, tests y lockfile tocados en el incremento
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §4.6

## Salida esperada
- `docs/generada/incrementos/I01/informe_limpieza.md`

## Criterios de aceptación
- [ ] Línea base de la suite completa antes de tocar nada, en verde.
- [ ] Cada eliminación o simplificación tiene evidencia y justificación.
- [ ] Después, la suite completa da el mismo resultado y la cobertura no baja.
- [ ] El código del incremento queda bajo los umbrales de `reglas_desarrollo.md`, o cada excepción está justificada.

## Validaciones obligatorias
Suite completa de tests antes y después, linter, tipos y análisis de dependencias sin uso.

## Reglas de esta tarea
- No cambies el comportamiento: la suite completa debe dar el mismo resultado antes y después, y la cobertura no puede bajar.
- Antes de tocar una zona sin tests suficientes, escribe tests de caracterización que pasen con el código actual.
- Cada eliminación o simplificación se justifica con evidencia (herramienta, búsqueda de referencias, métrica).
- No cambies contratos públicos ni añadas dependencias.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-I01-05_20261215-0030.md`](../../docs/logs/T-I01-05_20261215-0030.md) | Ayudantes de prueba repetidos unidos (72eb708); nada del producto quitado. Misma batería antes y después; cobertura 95,0 %. Queda la constante ACCIONS (Q-099). CT-28 PENDING. |
| 2026-12-15 | [`T-I01-05_20261215-0139`](../../docs/logs/T-I01-05_20261215-0139.md) | Repetida tras T-015 (auditoría T-I01-04, H-21): T-015 solo cambia portal/README.md y GUIA-VALIDACIO.md; ningún código desde 44207d0; batería 545 OK, 0 omitidas, con CEDIAL_EXIGEIX_PYODIDE=1. CT-28 PENDING. |
| 2026-12-15 | [`T-I01-05_20261215-0200`](../../docs/logs/T-I01-05_20261215-0200.md) | Repetida por T-016: una línea de texto y una prueba; nada que limpiar; puerta completa con el intérprete exigido sobre a077c62 en verde (546 pruebas, código 0). CT-28 PENDING. |
| 2026-12-15 | [`T-I01-05_20261215-0239`](../../docs/logs/T-I01-05_20261215-0239.md) | Repetida por T-017: tres textos, un aviso y una prueba; nada que limpiar; puerta completa con el intérprete exigido sobre ad6c3bd en verde (547 pruebas, código 0). CT-28 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
