---
id: T-035
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Las reglas de M19 se revisan con la ficha de la página del equipo, y sus condiciones prospectivas también se revisan"
controles: [CT-30]
depende_de: [T-033]
requisitos: [HU-009, USR-010, RF-024]
origen: proyecto
peticion: P-007
---

# T-035 — Las reglas de M19 se revisan con la ficha de la página del equipo, y sus condiciones prospectivas también se revisan

**Petición que la origina:** [`P-007`](../../docs/peticiones/P-007_20261218-2204.md) — «Yo había adaptado esta interfaz para revisar las reglas del motor M19, mostrando más información sobre cada regla e incluyendo la revisión de las obligaciones derivadas» y «quiero que mantengas M00 a M18 también, corrije el resto».

**Origen:** La página de reglas de `main` (`regles/`) explica M00–M19. Cada regla de M19 tiene un párrafo propio y después repite el recorrido del módulo. Las condiciones prospectivas se listan dentro de `M19-R09`, sin revisión. La página del equipo (`revisor/regles.html`, commit `d424dba`) da una ficha por regla de M19 y deja revisar las condiciones.

## Objetivo
- Cada regla de M19 muestra la ficha de la página del equipo:
  - el título y el objetivo;
  - «Com s’aplica»: los datos de entrada con su campo, qué contrasta, qué activa y la rama de riesgo;
  - el límite explícito y la rama;
  - además, el origen, la fuente con el localizador y la redacción de la tabla.
- Ninguna regla de M19 repite el recorrido del módulo.
- Las condiciones prospectivas de la tabla de M19 se muestran en una sección propia, con la clasificación que las activa, cuándo se incorporan y la fuente. Se aprueban con el tic, se comentan y figuran en la corrección.
- La cabecera de M19 da las fuentes y los límites de la revisión.
- M00–M18 no cambian.

## Cuándo se ejecuta
Cuando `T-033` está en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-033.

## Alcance
- **Puede modificar:**
  - `regles/` (`explicacions.json`, `genera-cataleg.py`, `cataleg-regles.js`, `index.html`, `pagina.js`, `revisio.js`, `correccio.js`, `README.md`);
  - `tests/test_regles*.py` y `tests/test_guies.py`;
  - las guías: `GUIA-VALIDACIO.md` y `MANUAL-CEDIAL.md` §7.4.1.
- **No debe modificar:** `motor_cedial/`, `disseny/`, `formulari/`, `revisor/`, `motor/` ni ningún fichero que no esté en la lista anterior.

## Fuentes que debe leer
- `revisor/regles.html` (rama del equipo, commit `d424dba`): las reglas, `ruleFlow`, las condiciones y `conditionScope`.
- `disseny/M19-revisio-comercial-ia/taules-decisio.json`: las reglas y los cuatro grupos de condiciones.
- `regles/README.md` y `ADR-011`: el modelo de la corrección.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Cada regla de M19 tiene en el catálogo la ficha de la página del equipo | HU-009 | `test_regles` |
| 2 | La página muestra la ficha de cada regla de M19 sin repetir el recorrido del módulo; M00–M18 no cambian | HU-009 | `test_regles` |
| 3 | Las condiciones de la tabla de M19 están en el catálogo y en una sección propia de la página, con su clasificación, cuándo se incorporan y la fuente | HU-009 | `test_regles` |
| 4 | Cada condición se aprueba y se comenta como una regla, y figura en la corrección en md y en pdf | USR-010 | `test_regles_correccio` |
| 5 | Las guías explican la ficha de M19 y la revisión de las condiciones | RF-024 | `test_regles` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p "test_regles*.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-18 | [`T-035_20261218-2227.md`](../../docs/logs/T-035_20261218-2227.md) | Implementada con test primero: rojo 320754f → verde 88fd175; batería completa en verde (688 pruebas). Puerta de calidad pendiente del CI. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
