---
id: T-032
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "El expediente evalúa M19 en el navegador, muestra el dictamen o la orientación y su traza, lo firma y lo guarda en las carpetas"
controles: [CT-30]
depende_de: [T-028, T-031]
requisitos: [RF-026, RF-027, RF-023, OKR-02]
origen: proyecto
peticion: P-006
---

# T-032 — El expediente evalúa M19 en el navegador, muestra el dictamen o la orientación y su traza, lo firma y lo guarda en las carpetas

**Petición que la origina:** [`P-006`](../../docs/peticiones/P-006_20261217-1246.md) — «quiero modificar el main para darle coherencia e igualdad con el zip, añadir lo que falte y cambiar lo que esté mal en cada uno de los apartados que decidimos en el main actual».

**Origen:** En la rama del equipo, M19 solo se ejecuta por línea de órdenes; su panel (`evaluador/`) genera la orden y muestra las reglas aplicadas a partir del resultado. En `main` el expediente evalúa M00–M18 en el navegador y guarda cada parte en la lista cerrada de carpetas (ADR-006).

## Objetivo
- La página del expediente evalúa M19 con el motor en el navegador, con un resultado idéntico byte a byte al de la línea de órdenes.
- Muestra el dictamen, la orientación o el informe, y la traza: reglas activadas, condiciones, pendientes y revisiones manuales, como el panel del equipo.
- Con un dictamen favorable, pide nombre, cargo, fecha y confirmación, y firma con la misma función que la línea de órdenes.
- La carpeta `M19/` admite `dictamen.md`, `orientacio.md`, `dictamen-signat.md` y `signatura.json` (`ADR-012`, que esta tarea propone). El pipeline orienta también hacia M19.

## Cuándo se ejecuta
Cuando `T-028`, `T-031` están en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-028, T-031.

## Alcance
- **Puede modificar:** `motor/`, `pipeline/index.html`, portal/serveix.py (solo `MODULS` y `CARPETES`), portal/construeix.py (solo `PUBLICAT`), `portal/README.md`, docs/specs/adr/ADR-012_ficheros_de_m19_en_las_carpetas.md (nuevo), .github/workflows/desplegament.yml (solo el número de módulos), scripts de prueba de humo que cuenten módulos, las pruebas del motor en el navegador, del expediente, del servidor y del pipeline
- **Ampliado durante la ejecución:** `portal/fum.py` (solo el texto que cuenta los módulos: el número sale de `serveix.MODULS`); `portal/construeix.py` publica además `exemples/M19/baix-risc.json` (sintético, de un proveedor ficticio), que es la entrada de ejemplo de M19 en la página del expediente; las pruebas que cuentan 19 módulos o publican los ejemplos (`tests/test_fum.py`, `tests/test_portal.py`); el comportamiento 3 se prueba en `tests/test_desplegament.py`, donde están las pruebas de las carpetas del servidor, y no en `test_portal`; `tests/test_copia.py`, que cuenta los ficheros del expediente para el límite de escrituras de la restauración (de 79 a 87; la batería completa lo encontró después del verde), y su consecuencia en ADR-012
- **No debe modificar:** `motor_cedial/`, `disseny/`, `formulari/`, `revisor/` salvo lo que haga falta en `antecedents.js`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `evaluador/index.html` de la rama del equipo (qué muestra de la traza).
- `motor/`, `portal/serveix.py` y `docs/specs/adr/ADR-006_expediente_en_carpetas_compartidas.md` de `main`.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | El motor en el navegador evalúa M19 y su resultado coincide byte a byte con el de la línea de órdenes | OKR-02 | `test_motor_navegador` |
| 2 | La firma en el navegador genera los mismos `dictamen-signat.md` y `signatura.json` que `--signar-m19` | OKR-02 | `test_motor_navegador` |
| 3 | El servidor acepta los ficheros de M19 de la lista cerrada y rechaza los demás | RF-027 | `test_portal` |
| 4 | La página muestra el dictamen u orientación y la traza, y guarda la firma en `M19/`; la revisión comercial del revisor llega a `M19/entrada.json` (viene de `T-031`) | RF-026 | `test_expedient_navegador` |
| 5 | El pipeline propone M19 para una entrada o un resultado de software comercial | RF-023 | `test_pipeline` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] El expediente sintético se sigue evaluando entero y M19 se evalúa con los ejemplos del equipo.
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests -p "test_*navegador.py"
python -m unittest discover -s tests -p "test_portal.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-17 | [`T-032_20261217-1405.md`](../../docs/logs/T-032_20261217-1405.md) | Implementada con test primero: rojo 6cd9dcb → verde bd8d206, y 3128521 para la copia (87 ficheros); ADR-012 propuesto; batería completa en verde al final de P-006 (682 pruebas sobre e9dd31e). Puerta de calidad pendiente del CI. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
