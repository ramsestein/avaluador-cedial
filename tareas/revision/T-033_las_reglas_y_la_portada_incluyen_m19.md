---
id: T-033
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "La página de reglas incluye M19 y las cláusulas de M16; la portada y la marca, como la rama del equipo"
controles: [CT-30]
depende_de: [T-029, T-032]
requisitos: [HU-009, USR-010, RF-024]
origen: proyecto
peticion: P-006
---

# T-033 — La página de reglas incluye M19 y las cláusulas de M16; la portada y la marca, como la rama del equipo

**Petición que la origina:** [`P-006`](../../docs/peticiones/P-006_20261217-1246.md) — «quiero modificar el main para darle coherencia e igualdad con el zip, añadir lo que falte y cambiar lo que esté mal en cada uno de los apartados que decidimos en el main actual».

**Origen:** La página de reglas de `main` (`regles/`) explica las reglas de M05 a M13 y las tablas vacías de M14 a M18. La rama del equipo tiene once reglas de M19, dos de M16 y sus condiciones, y un logo del hospital de más calidad (`assets/logo-clinic-barcelona-color.png`).

## Objetivo
- La página de reglas explica, para un jurista, las reglas de M19 y sus condiciones (artículos 4, 26, 27 y 49) y las cláusulas `M16-R01` y `M16-R02`, con el recorrido de sus datos. Se comentan y se aprueban como las demás.
- La portada nombra M19 en el circuito y en la tabla de módulos, y dice que el dictamen preparado necesita la firma.
- La marca usa el logo en color de la rama del equipo.

## Cuándo se ejecuta
Cuando `T-029`, `T-032` están en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-029, T-032.

## Alcance
- **Puede modificar:** regles/ (catálogo, `explicacions.json`, `genera-cataleg.py`, páginas), `index.html`, `marca/`, `tests/test_regles*.py`, `tests/test_portal.py`, portal/construeix.py (solo `PUBLICAT`)
- **Ampliado durante la ejecución:** la portada de `main` no tiene tabla de módulos (`P-005` la llevó a la página de reglas, y `tests/test_portal.py` lo vigila: `test_the_fourth_step_of_the_home_page_is_the_review_of_the_rules`). M19 se nombra en el aviso, en la entradilla y en los pasos 2 y 3 del circuito, y en la página de reglas como grupo propio. El circuito de la portada sin motor (`portal/circuit-sense-motor.html`) queda fuera del alcance y no cambia; el aviso, que está fuera del circuito, llega a las dos portadas. El logo en color se recorta de `assets/logo-clinic-barcelona-color.png` de la rama del equipo (fondo transparente, 315 × 120, el triple de la barra) y sustituye `marca/clinic-barcelona.png` con el mismo nombre, así que ninguna página cambia. `tests/test_regles_correccio.py` cuenta 106 reglas en lugar de 93.
- **No debe modificar:** `motor_cedial/`, `disseny/`, `formulari/`, `revisor/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `disseny/M19-revisio-comercial-ia/` y `disseny/M16-proposta-dictamen/` (`T-028`, `T-029`).
- `revisor/regles.html` de la rama del equipo (cómo presenta las reglas de M19).

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | El catálogo de reglas incluye las de M19 y las de M16, y cada una tiene su explicación | HU-009 | `test_regles` |
| 2 | La portada nombra M19 y la firma del dictamen preparado | RF-024 | `test_portal` |
| 3 | Todas las páginas usan el logo nuevo junto a «Regles pendents d’aprovació» | RF-024 | `test_portal` |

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
python -m unittest discover -s tests -p "test_portal.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-17 | [`T-033_20261217-1413.md`](../../docs/logs/T-033_20261217-1413.md) | Implementada con test primero: rojo 16d4041 → verde 807d7dc; batería completa en verde al final de P-006 (682 pruebas sobre e9dd31e). Puerta de calidad pendiente del CI. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
