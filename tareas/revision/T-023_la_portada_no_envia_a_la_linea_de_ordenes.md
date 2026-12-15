---
id: T-023
fase: incremento
incremento: "01"
tipo: correccion
titulo: "La portada de la aplicación completa no envía a la línea de órdenes"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RF-026, USR-010]
origen: proyecto
peticion: P-004
---

# T-023 — La portada de la aplicación completa no envía a la línea de órdenes

**Petición que la origina:** [`P-004`](../../docs/peticiones/P-004_20261215-1207.md) — «borra esto:», con el bloque «Fora del navegador» de la portada pegado.

**Origen:** la portada de la aplicación completa termina la sección del circuito con un bloque, «Fora del navegador» (`index.html:107-111` @ `12b326d`). El bloque:
- da la orden de terminal del motor;
- enlaza el pipeline como la herramienta que dice qué órdenes siguen.

El responsable pide quitarlo. Quien valida usa la aplicación sin terminal (`USR-010`).

## Objetivo
La portada de la aplicación completa no lleva el bloque «Fora del navegador» ni la orden de terminal. La portada del sitio sin motor no cambia: allí la terminal es la única forma de evaluar.

## Cuándo se ejecuta
En cuanto se registra `P-004`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `index.html`, `tests/test_portal.py`
- **No debe modificar:** `portal/circuit-sense-motor.html` (la portada sin motor), `pipeline/`, `motor/pont.js`, `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `index.html:40-50` (estilos propios), `:84-112` (sección del circuito).
- `portal/construeix.py:96-97` (`CIRCUIT`, `SENSE_MOTOR`) y `portal/circuit-sense-motor.html`.
- `tests/test_portal.py:138-162` (`test_without_the_engine_the_home_page_changes_only_the_circuit`).

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | La portada de la aplicación completa no lleva el bloque «Fora del navegador» ni la orden `python -m motor_cedial` | RF-026, USR-010 | `test_portal`, prueba nueva |
| 2 | La portada del sitio sin motor sigue explicando la línea de órdenes y enlazando el pipeline | RF-023 | `test_without_the_engine_the_home_page_changes_only_the_circuit` y la prueba nueva |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] La prueba nueva falla antes del cambio porque la portada lleva el bloque, y pasa después.
- [ ] La regla de estilo que solo usaba el bloque desaparece con él.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p test_portal.py
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-023_20261215-1215.md`](../../docs/logs/T-023_20261215-1215.md) | Propuesta: cumple. La portada de la aplicación completa ya no lleva el bloque «Fora del navegador»; la portada sin motor no cambia (rojo e3c142c → verde 4a13742). El pipeline queda sin enlace en el sitio con motor. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
