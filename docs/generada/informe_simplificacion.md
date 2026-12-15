# Informe de simplificación

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Tarea `T-F05-02`; control CT-29.
> **Describe:** el código fuera del motor en `75224f2` (rama `kodex/arranque-y-cierre`) y la única refactorización de esta tarea, en `3c26960`.
> **Documento de la matriz documental:** n.º 45 (`docs/MATRIZ_DOCUMENTAL.md`).
> **Citas:** `ruta:líneas` @ `75224f2` es el fichero antes de la refactorización; `ruta:líneas` sin commit, el fichero después.

## 1. Alcance y cómo se ha medido

Todo el Python fuera del motor: `portal/`, `scripts/`, `revisor/genera-guia.py` y los ayudantes de `tests/` que no son pruebas (`tests/actualitza_exemples.py`, `tests/performance/carrega.py`, `tests/servidor_de_prova.py`, `tests/m06_fixtures.py`). El motor (`motor_cedial/`) queda fuera por ADR-004: tiene su propia línea base, que `python scripts/qualitat.py motor` impide empeorar y que no cambia (57 / 13 / 163 / 12 / 4 antes y después).

Medido con un guion de la tarea, fuera del repositorio, que usa las mismas herramientas que `scripts/qualitat.py`: complejidad ciclomática y sentencias con `ruff` (`C901` y `PLR0915` con umbral 1, para leer el valor de cada función), anidamiento con el árbol sintáctico de Python (profundidad de `if`, `for`, `while`, `try` y `with`), y duplicación con `python scripts/qualitat.py duplicacio` (`pylint`, bloques de 8 líneas o más). Umbrales del proyecto: complejidad ≤ 15 y ≤ 50 sentencias por función (`pyproject.toml:31`, `pyproject.toml:34`; `docs/generada/reglas_desarrollo.md` §7), 0 bloques repetidos fuera del motor.

## 2. Métricas por módulo, antes y después

| Fichero | Líneas | Funciones | Complejidad máxima | Complejidad media | Sentencias máximas | Anidamiento máximo | Función más larga (líneas) |
|---|---|---|---|---|---|---|---|
| `portal/auditoria.py` | 236 | 13 | 5 | 2,15 | 14 | 3 | 26 |
| `portal/construeix.py` | 280 | 9 | 5 | 3,22 | 15 | 3 | 32 |
| `portal/copia.py` | 616 | 34 | 8 | 2,91 | 19 | 3 | 33 |
| `portal/expedient_demo.py` | 483 | 7 | 3 | 1,57 | 44 | 2 | 328 |
| `portal/fum.py` | 606 | 33 | 6 | 3,12 | 26 | 4 | 36 |
| `portal/obte_pyodide.py` | 148 | 9 | 8 | 2,56 | 20 | 3 | 26 |
| `portal/serveix.py` | 1254 | 73 | 12 | 2,55 | 37 | 4 | 99 |
| `scripts/qualitat.py` | 396 | 24 | 6 | 2,50 | 17 | 4 | 25 |
| `scripts/sbom.py` | 124 | 4 | 3 | 1,75 | 10 | 2 | 23 |
| **`revisor/genera-guia.py` antes** | 295 | 1 | **15** | 15,0 | **42** | **6** | **121** |
| **`revisor/genera-guia.py` después** | 317 | 6 | **7** | 3,5 | **16** | **4** | **35** |
| `tests/actualitza_exemples.py` | 214 | 9 | 9 | 4,67 | 22 | 4 | 40 |
| `tests/performance/carrega.py` | 1130 | 55 | 6 | 2,31 | 23 | 4 | 66 |
| `tests/servidor_de_prova.py` | 71 | 6 | 4 | 1,83 | 9 | 3 | 11 |
| `tests/m06_fixtures.py` | 156 | 4 | **21** | 6,0 | **62** | 3 | 127 |

Salvo `revisor/genera-guia.py`, cada fila es igual antes y después. Duplicación fuera del motor: 0 bloques antes y después.

## 3. Refactorización hecha

| # | Qué | Antes | Después | Por qué es seguro |
|---|---|---|---|---|
| S1 | `build()` del generador de la guía del revisor, partida en funciones con una responsabilidad cada una: `traca_de` (qué reglas leen la pregunta), `fonts_de` (sus fuentes), `valor_de` (cómo se elige el valor), `ajuda_de` (la ayuda de una pregunta) y `fets_addicionals` (los dos hechos de M05 sin pregunta propia). Dos listas que estaban dentro del bucle pasan a constantes con nombre, `SI_NO_M05` y `ADDICIONALS` | `revisor/genera-guia.py:166-286` @ `75224f2`: una función de 121 líneas, complejidad 15 (en el umbral), 42 sentencias y seis niveles de anidamiento; la lista de hechos de M05 se recalculaba en cada pregunta | `revisor/genera-guia.py:167-308`: la función más compleja, `valor_de` (`revisor/genera-guia.py:215-236`), tiene complejidad 7 y 22 líneas; `build()` (`revisor/genera-guia.py:294-308`) queda en complejidad 3 | **Prueba de caracterización previa:** `tests/test_guia_revisor.py:16-25` ejecuta el generador y compara su salida entera con la guía publicada, `revisor/guia-extraccio.js`; pasa antes y después. **Comprobación adicional:** la salida de `build()` antes y después, serializada con claves ordenadas, es idéntica (179 772 caracteres; 150 preguntas y los mismos dos hechos añadidos) |

No se ha añadido ninguna abstracción, capa ni dependencia: son funciones del mismo fichero. No cambia ningún contrato: la guía publicada es la misma, byte a byte.

## 4. Abstracciones, capas y patrones: qué se conserva y por qué

| Elemento | Decisión | Justificación frente a la arquitectura |
|---|---|---|
| Un solo módulo de servidor, `portal/serveix.py` (1254 líneas, 73 funciones) | Se conserva | ADR-007: solo biblioteca estándar y un servidor sin framework. Todas sus funciones están bajo los umbrales (máximo 12 de complejidad y 37 sentencias); partirlo en módulos sería una decisión de arquitectura, no una simplificación |
| `portal/copia.py` y `portal/fum.py`, dos clientes HTTP separados | Se conservan | Comparten menos de 8 líneas y se comportan distinto a propósito (la copia lanza `ErrorCopia`; la prueba de humo nunca lanza). Unirlos crearía un componente nuevo: queda como pregunta (`Q-102
`) |
| `portal/expedient_demo.py:151`, `executa`, de 328 líneas | Se conserva | Complejidad 3 y 44 sentencias, bajo los umbrales: casi todo son datos del expediente sintético escritos en línea. Su longitud no es complejidad |
| `tests/m06_fixtures.py:30`, `fixture` (complejidad 21, 62 sentencias) | Excepción declarada, se conserva | Está por encima de los dos umbrales y exceptuada para `tests/` en `pyproject.toml:46` («"tests/*.py" = ["S101", "S311", "S603", "S607", "C901", "PLR0915"]»). Construye la entrada de M06 de la que dependen huellas publicadas del motor; cambiarla sin una tarea propia arriesga esas huellas (ADR-004) |
| El motor (`motor_cedial/`) | Excepción declarada, no se toca | ADR-004: cualquier cambio de texto cambia la huella de los resultados publicados. Línea base 57 / 13 / 163 / 12 / 4, igual antes y después |
| Las páginas (`formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`) | Fuera de las métricas de Python | El JavaScript no tiene herramienta de complejidad en el proyecto (ADR-010: sin paso de compilación ni dependencias de Node). `python scripts/qualitat.py js` solo comprueba la sintaxis. Queda como limitación |

## 5. Resultado después

| Comprobación | Antes (`75224f2`) | Después |
|---|---|---|
| Batería | 534 pruebas, 534 bien | 534 pruebas, las mismas, 534 bien, en una copia limpia de `75224f2` con los cambios de las tres tareas de limpieza; y 545 de 545 en el árbol completo de la rama en `44207d0`, dentro de la cobertura |
| `lint` · `tipus` · `motor` · `duplicacio` | bien | bien, con las mismas cifras |
| Cobertura global | 95,0 % | 95,0 % (3944 sentencias; 169 sin ejecutar en la copia limpia, 170 en `44207d0`). El generador de la guía no entra en la medida de cobertura (`scripts/qualitat.py`), por eso la caracterización es la prueba de §3 |
| Funciones por encima de 15 de complejidad o de 50 sentencias, fuera del motor | 1 (`tests/m06_fixtures.py:30`, exceptuada) | 1, la misma |

## 6. Resultado frente a los criterios de aceptación (propuesto)

| Criterio | Estado | Evidencia |
|---|---|---|
| Métricas antes y después por módulo | `PENDING` | Propuesto `PASS`. §2 |
| Tests de caracterización antes de refactorizar una zona sin cobertura | `PENDING` | Propuesto `PASS`: ya existía uno que fija la salida entera (`tests/test_guia_revisor.py:16-25`), y se comprobó además la igualdad exacta (§3) |
| Cada abstracción, capa o patrón eliminado o conservado, justificado | `PENDING` | Propuesto `PASS`. §4 |
| La suite sigue en verde y la cobertura no baja | `PENDING` | Propuesto `PASS`. §5 |
| Todo el código bajo los umbrales, o cada excepción justificada | `PENDING` | Propuesto `PASS`: una excepción, justificada (§4) |
| No cambia ningún contrato público ni se añaden dependencias | `PENDING` | Propuesto `PASS`. §3 |

## 7. Lo que no cubre

- La complejidad del JavaScript de las páginas no se mide (§4).
- No se ha medido en Linux ni con Python 3.9: las métricas son de Windows 11 con Python 3.12.
