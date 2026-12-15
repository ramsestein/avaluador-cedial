---
id: T-020
fase: incremento
incremento: "01"
tipo: correccion
titulo: "El pipeline lee el expediente de las carpetas y lleva a evaluar en el navegador"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RF-023, RF-026, RF-027, CA-023, CA-027, USR-010]
origen: proyecto
peticion: P-002
---

# T-020 — El pipeline lee el expediente de las carpetas y lleva a evaluar en el navegador

**Petición que la origina:** [`P-002`](../../docs/peticiones/P-002_20261215-0501.md) — «Corrige el botón Desa supervisió y el pipeline. No pondremos contraseña ni disco persistente.»

**Origen:** la comprobación del entorno desplegado (`P-002` §3). La página del pipeline del sitio con el motor es la misma del repositorio, sin el puente que reciben el formulario y el revisor (`portal/construeix.py`, `AFEGITS`):
- **No lee el expediente:** no ve las carpetas, y con 19 módulos evaluados dice «Encara no hi ha cap expedient carregat» (`pipeline/index.html:24`).
- **Solo propone la terminal:** como siguiente paso da órdenes de `python` (`pipeline/index.html:31-35`), y quien valida no usa la terminal (`USR-010`, RF-026).

## Objetivo
En el sitio con el motor, la página del pipeline:
- muestra la barra del circuito;
- muestra el recorrido del expediente: lo evaluado, lo desfasado y los módulos siguientes que declaran los resultados;
- lleva a evaluarlos a la página del expediente, en el navegador.

La orden de la línea de órdenes queda plegada, para el equipo técnico. Cargar un JSON sigue funcionando igual. La página del repositorio, que se abre sola, no cambia de comportamiento: allí la orden sigue a la vista.

## Cuándo se ejecuta
Después de `T-019` (los dos tocan `motor/pont.js` y `tests/test_expedient_navegador.py`). Antes de la auditoría del incremento (`T-I01-09`) y de la revisión final (`T-F11-02`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:**
  - `pipeline/index.html`: solo meter la orden en un bloque plegable, abierto por defecto, y exponer el recorrido de un expediente;
  - `motor/pont.js`;
  - `portal/construeix.py`: solo `AFEGITS`;
  - `tests/test_expedient_navegador.py`, `tests/test_pipeline.py`.
- **No debe modificar:** `motor_cedial/` (ADR-004), `portal/serveix.py`, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior.

## Fuentes que debe leer
- `pipeline/index.html` (`nextModules`, `render`, `reset`).
- `motor/pont.js`.
- `motor/expedient.js` (`sessio`, `vigencia`).
- `portal/construeix.py` (`PONT`, `AFEGITS`).
- `tests/test_pipeline.py`, `tests/test_expedient_navegador.py` (`LlocEnllacatTests`, `PONT`).
- RF-023, RF-026, RF-027.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | El sitio con el motor añade al pipeline el puente y las huellas (`revisor/antecedents.js`); el del repositorio y el sitio sin motor no cambian | RF-024, RF-027 | `LlocEnllacatTests` |
| 2 | Con las carpetas, al abrirse muestra los módulos evaluados (estado, o desfasado y por qué) y los siguientes que declaran los resultados y aún no tienen un resultado vigente | RF-023, RF-027 | prueba nueva del pipeline con el puente |
| 3 | «Com continuar» lleva a evaluar los siguientes en la página del expediente. La orden de terminal queda en un bloque plegado | RF-026 | la misma prueba |
| 4 | Sin ningún módulo evaluado, lo dice y lleva al formulario o al expediente sintético. «Neteja» después de cargar un fichero vuelve al recorrido del expediente | RF-023 | la misma prueba |
| 5 | La página del repositorio sigue mostrando la orden y reconociendo cada entrada y resultado como antes | CA-023 | `tests/test_pipeline.py` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] Las pruebas nuevas fallan antes de la corrección porque el pipeline no recibe el puente ni lee las carpetas, y pasan después.
- [ ] `tests/test_pipeline.py` sigue en verde.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest tests.test_expedient_navegador tests.test_pipeline
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-020_20261215-0535.md`](../../docs/logs/T-020_20261215-0535.md) | Propuesta: cumple. En el sitio con el motor, el pipeline muestra el recorrido de las carpetas y lleva a evaluar en la página del expediente; la orden queda plegada (rojo 34ad416 → verde 346b4bf). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
