# Testing — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-02`, petición `P-001`).
> **Código descrito:** commit `5c089f8` (último cambio de código: `44207d0`). Toda cita es `ruta:líneas @ 5c089f8`.
> Sustituye al documento del 2026-12-06 (commit `0e73312`). La estrategia aprobada es `docs/specs/estrategia_testing.md`; este documento dice qué hay hoy y cómo se ejecuta.
> **Resultados que se citan** los midió el agente que coordina sobre `44207d0`/`5c089f8`; en esta tarea no se ha vuelto a ejecutar la batería completa. Lo que sí se ejecutó aquí se marca como «ejecutado en esta tarea».

## 1. La batería

```sh
python -m unittest discover -s tests
```

`unittest` de la biblioteca estándar; las pruebas no importan ninguna herramienta, porque el despliegue las ejecuta sin instalar nada (`AGENTS.md` §17; `railpack.json:13 @ 5c089f8`). Nombres de las pruebas en inglés, como `test_a_file_is_text_of_limited_size`.

| Dato | Valor | Fuente |
|---|---|---|
| Pruebas | **545**, todas bien (medido sobre `44207d0`, dentro de la cobertura) | Medida del agente coordinador |
| Ficheros | 46 `tests/test_*.py` con 545 funciones `test_` (recuento ejecutado en esta tarea con `grep -c "def test_"`) | `tests/` a `5c089f8` |
| Mayores | `test_expedient_navegador` 29, `test_desplegament` 28, `test_observabilitat` 27, `test_limits` 27, `test_motor_navegador` 25, `test_copia` 25, `test_qualitat` 24, `test_accessibilitat` 23, `test_m06` 23, `test_m05` 22, `test_workflows` 22 | ídem |
| Duración | Unos 80 s con `node` y Pyodide | `normes_agents` regla 7 (medida de la máquina de desarrollo) |
| Salida | `Ran 545 tests … OK` | Medida del coordinador |

### 1.1. Qué cubre cada grupo

| Grupo | Ficheros | Qué prueba |
|---|---|---|
| Motor, un módulo cada uno | `test_m00.py` … `test_m18.py`, `test_contractes.py` | Validación, reglas, estados y huellas de cada módulo; cada contrato nombra la versión de esquema que acepta |
| Motor como proceso | `test_cli.py`, `test_exemples.py`, `test_pipeline.py` | Ficheros escritos y código de salida de `python -m motor_cedial`; los ejemplos y salidas publicadas dan los mismos bytes |
| Motor en el navegador | `test_motor_navegador.py` | Cada entrada evaluada con Pyodide (bajo `node`) da el mismo código de salida, texto y ficheros que la línea de órdenes; expediente encadenado (ver §2) |
| Servidor y despliegue | `test_desplegament.py`, `test_workflows.py` | `railpack.json`, rutas, cabeceras, lista cerrada de carpetas, credencial, arranque; los flujos de CI son lo que deben |
| Observabilidad | `test_observabilitat.py`, `test_metriques.py`, `test_auditoria.py`, `test_limits.py` | Línea JSON, correlación, códigos de error, métricas, auditoría encadenada, límites y tiempo máximo de petición, variables de entorno |
| Operación | `test_copia.py`, `test_fum.py` | Copia y restauración; prueba de humo contra un servidor local |
| Páginas | `test_formulari*.py`, `test_revisor_*.py`, `test_expedient_navegador.py`, `test_portal.py`, `test_guia_revisor.py`, `test_escapament_html.py` | El JavaScript de las páginas bajo `node` con un DOM simulado (`tests/dom_minim.js`); el sitio construido contiene exactamente lo que debe |
| Accesibilidad | `test_accessibilitat.py` | Idioma, título, texto alternativo, nombre accesible y contraste de la paleta |
| Calidad | `test_qualitat.py`, `test_sbom.py` | El propio `scripts/qualitat.py` (con herramientas simuladas) y el inventario de componentes |

Las pruebas HTTP usan el puerto 0 (puerto libre del sistema), un servidor en la misma máquina, datos ficticios y carpetas temporales; el ayudante común es `tests/servidor_de_prova.py`.

Correspondencia de cada criterio de aceptación con su prueba: `docs/generada/` de la fase 6 (`T-F06-01`), no repetida aquí.

## 2. Node, Pyodide y las pruebas que se saltan

| Necesidad | Quién la usa | Si falta |
|---|---|---|
| `node` 24 | Las pruebas de las páginas y el control `js` de calidad (`tests/test_formulari_respostes.py:94`, `tests/test_escapament_html.py:94`, `tests/test_portal.py:255`, `tests/test_pipeline.py:78`, `scripts/qualitat.py:225-243`) | Esas pruebas **fallan**: llaman a `node` sin comprobar antes que exista y no tienen `skip`; `js` da `MALAMENT` |
| `node` + Pyodide en `.pyodide/` | `tests/test_motor_navegador.py`, la clase `MotorAlNavegadorTests` | **Se salta la clase** (`unittest.SkipTest`) con el motivo «no hi ha `node`» o «Pyodide no és a `.pyodide/`» |
| `git` | `tests/test_exemples.py:59` (distinguir salidas publicadas de las locales) | Se salta esa prueba |

Pyodide se obtiene con `python portal/obte_pyodide.py` (a `.pyodide/`, ignorado por Git). `MotorAlNavegadorTests` comprueba con la comprobación `obte_pyodide.falten(DESTI, lock)` (`tests/test_motor_navegador.py:420-436`).

**Con `CEDIAL_EXIGEIX_PYODIDE=1`, saltarse esas pruebas es un error** (`AssertionError: CEDIAL_EXIGEIX_PYODIDE=1 però …`; `tests/test_motor_navegador.py:37`, `:433-434`). Es lo que ponen la construcción de Sliplane (`railpack.json:13`), `portal.yml:47`, `qualitat.yml:41` y, solo en la combinación con Python 3.12, `tests.yml:44`. Sin la variable, una máquina sin Pyodide pasa la batería con esas pruebas saltadas: que pase no demuestra que el motor del navegador sea el de la línea de órdenes. `tests/test_workflows.py` fija que la exigencia no se pueda quitar de esos flujos (`:59-75`, `:189-196`).

**Las pruebas del motor en el navegador y la combinación 3.9:** en `tests.yml` solo se obtiene Pyodide cuando `matrix.python == '3.12'` (`:39-41`), por lo que en las combinaciones 3.9 esas pruebas se saltan (`:37-38`).

## 3. Pruebas de carga y rendimiento: fuera de la batería

```sh
python tests/performance/carrega.py                    # carga, concurrencia, límite, motor, expediente
python tests/performance/carrega.py --estres           # además, 100 clientes
python tests/performance/carrega.py --escenari motor   # uno solo
python tests/performance/carrega.py --adreca https://… # contra un servicio que ya funciona (solo lee)
```

No es un fichero `test_*.py`: la batería no lo ejecuta, porque el despliegue no puede depender de tiempos (`tests/performance/carrega.py:8-9`). Los umbrales son los del resumen y no se cambian desde la línea de órdenes: p95 ≤ 500 ms y cero errores con 20 clientes (RNF-001, RNF-003), ≤ 5 s por módulo (RNF-001), ≤ 120 s para el expediente completo en el intérprete del navegador (KPI-04). Salida: tabla e informe JSON en `_qualitat/rendiment.json`; códigos 0, 1 (umbral incumplido) y 2 (no se pudo medir) (`:46-52`). `--escriptura-a-trossos` es la prueba de la prueba: debe acabar con 1.

Resultado: `T-007` (`docs/logs/T-007_20261214-2332.md`), **medido en local, no en el entorno desplegado**. La medida contra el entorno de validación queda `PENDING` (`T-F06-04`, `T-F09-05`).

Las pruebas de la cola de escucha y del tiempo máximo de petición (60 conexiones a la vez, goteo de octetos) sí están en la batería, en `tests/test_limits.py:199-352`.

## 4. Calidad: `scripts/qualitat.py`

```sh
python -m pip install --require-hashes -r requirements-dev.txt   # un cop
python scripts/qualitat.py                  # las nueve comprobaciones
python scripts/qualitat.py lint tipus       # solo las que se nombran
```

Salida `bé` o `MALAMENT` por comprobación; código de salida 0 si todas bien, 1 si alguna mal, 2 si se pide una que no existe. **Una comprobación que no se puede hacer (la herramienta no está, no responde JSON, no mide nada) cuenta como `MALAMENT`**, no como buena (`scripts/qualitat.py:1-28`, `:369-392`). Escribe sus informes en `_qualitat/` (ignorado por Git).

| Comprobación | Qué verifica | Umbral | Cita | Resultado (medido por el coordinador sobre `44207d0`) |
|---|---|---|---|---|
| `lint` | `ruff check` (errores, seguridad `S`, complejidad, mida de funciones) y `ruff format --check` | Sin hallazgos | `scripts/qualitat.py:114-115`; `pyproject.toml:19-27` | Bien |
| `tipus` | `mypy` sobre `motor_cedial`, `portal`, `scripts` | Sin errores | `scripts/qualitat.py:118-119`; `pyproject.toml:48-77` | Bien |
| `motor` | Complejidad, tamaño y duplicación del motor frente a una línea base que no puede empeorar | 57 / 14 / 163 / 13 / 4 (desde `P-006`, con M19) | `scripts/qualitat.py:59-72`, `:175-191` | Bien (57 / 13 / 163 / 12 / 4) |
| `duplicacio` | Ningún bloque repetido de 8 líneas o más fuera del motor (`pylint`) | 0 | `scripts/qualitat.py:47-48`, `:192-197` | Bien: 0 |
| `js` | Todo el JavaScript, también el de dentro de las páginas, es sintácticamente válido (`node --check`) | Sin errores y al menos un script | `scripts/qualitat.py:200-243` | Bien: 19 scripts |
| `cobertura` | La batería entera con `coverage`: global ≥ 80 %, lógica crítica ≥ 90 % por fichero | 80 % / 90 % | `scripts/qualitat.py:49-58`, `:246-286` | Bien: global 95,0 % (3944 sentencias, 170 sin ejecutar); m05 95,2 · m06 92,4 · m07 97,2 · m08 94,6 · m09 93,9 · m10 97,5 · m11 100 · m12 100 · `__main__.py` 97,5 · `portal/serveix.py` 98,1 |
| `dependencies` | `pip-audit` sobre `requirements-dev.txt` (necesita red) | Sin vulnerabilidades conocidas | `scripts/qualitat.py:289-290` | Bien |
| `llicencies` | Cada componente declara una licencia admitida (lo que se distribuye y las herramientas) | Todas admitidas | `scripts/qualitat.py:297-348` | Bien: 43 componentes, 43 admitidas |
| `sbom` | El inventario de `docs/generada/sbom.json` es el que genera `scripts/sbom.py` | Vigente | `scripts/qualitat.py:293-294`; `scripts/sbom.py` | Bien |

La cobertura excluye `scripts/` (herramientas de desarrollo) y mide `motor_cedial` y `portal` (`pyproject.toml:79-92`). Lógica crítica: M05 a M12, `motor_cedial/__main__.py` y `portal/serveix.py` (`scripts/qualitat.py:52-58`). Los datos de cobertura son `.coverage*` en la raíz y se borran al empezar (`:269-270`). Salida completa de la medida: informe del coordinador (`qualitat_congelacio.txt`, fuera del repositorio).

En esta tarea no se ha ejecutado ninguna comprobación de `scripts/qualitat.py` (varios agentes escriben a la vez en `_qualitat/`); las órdenes se han comprobado con `--help`.

## 5. Los cinco flujos de CI (`.github/workflows/`)

**Ninguno se ha ejecutado en GitHub**: la rama `kodex/arranque-y-cierre` no se ha subido. Lo que sigue es lo que dicen los ficheros y lo que comprueba `tests/test_workflows.py` (22 pruebas). Todas las acciones están fijadas por huella de commit y todos los trabajos tienen límite de tiempo (`tests/test_workflows.py:246`, `:267`).

| Flujo (`name`) | Fichero | Cuándo | Qué hace | Permisos |
|---|---|---|---|---|
| **Proves** | `.github/workflows/tests.yml:1-45` | `push` a `main`; `pull_request` | Matriz de 4: Ubuntu y Windows con Python 3.12; Ubuntu 24.04 y Windows con 3.9. Instala Node 24; solo con 3.12 obtiene Pyodide; ejecuta `python -m unittest discover -s tests -v` con `CEDIAL_EXIGEIX_PYODIDE=1` solo con 3.12 | `contents: read` |
| **Qualitat** | `.github/workflows/qualitat.yml:1-107` | `push` a `main`; `pull_request`; cancela la anterior del mismo ref | Trabajo `qualitat`: instala las herramientas con `--require-hashes`, obtiene Pyodide, ejecuta `python scripts/qualitat.py` con la exigencia activada y guarda `_qualitat/` y `sbom.json` 90 días. Trabajo `secrets`: gitleaks sobre todo el historial. Trabajo `servei`: construye el sitio, arranca el servidor, pasa `python portal/fum.py http://127.0.0.1:8080 --escriu` y el análisis dinámico de ZAP (**informa y no bloquea**: `fail_action: false`) | `contents: read` |
| **CodeQL** | `.github/workflows/codeql.yml:1-37` | `push` a `main`; `pull_request`; lunes 04:17 (cron) | Análisis estático de Python y JavaScript con `security-extended` | `contents: read`, `security-events: write` |
| **Portal** | `.github/workflows/portal.yml:1-127` | `push` a `main`; `pull_request`; manual | Construye el sitio; fuera de las `pull_request` pasa antes la batería con Pyodide exigido; guarda el sitio como artefacto `lloc-<commit>` 90 días; publica en GitHub Pages **solo si** el administrador lo ha activado; certifica la procedencia (atestación) solo en `push` a `main` | `contents: read`; `pages`, `id-token`, `attestations` en los trabajos que lo necesitan |
| **Verifica el desplegament** | `.github/workflows/desplegament.yml:1-52` | Solo manual (`workflow_dispatch`) con la dirección, `escriu` y `moduls` | **No despliega nada**: pasa `portal/fum.py` contra la dirección dada, con los secretos `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` si el servicio los pide. Lo lanza una persona tras cada despliegue de Sliplane | `contents: read` |

Los pasos de CI coinciden con la configuración (criterio de la tarea): lo fijan `tests/test_workflows.py:53-75` (la batería corre antes de construir y publicar), `:140-170` (el flujo de verificación solo se lanza a mano y no despliega), `:182-234` (las herramientas se instalan tal como están fijadas, ninguna comprobación se puede saltar, los informes se guardan aunque falle una, el servicio se arranca y se explora) y `:238-267` (permisos de solo lectura por defecto, acciones fijadas, límite de tiempo). El despliegue no está en GitHub: lo hace Sliplane desde la rama principal (`railpack.json`).

Cobertura de CI que **falta**: no hay prueba en un navegador real (`motor/README.md`, citado en `docs/specs/estrategia_testing.md`); la UAT la hacen personas (`T-F06-06`).

## 6. Cómo se prueba cada cosa (resumen)

| Quiero comprobar | Orden |
|---|---|
| Todo, como el despliegue | `env CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests` (en bash; en PowerShell, `$env:CEDIAL_EXIGEIX_PYODIDE='1'` antes) |
| Un fichero | `python -m unittest discover -s tests -p 'test_auditoria.py'` |
| Estilo y tipos | `python scripts/qualitat.py lint tipus` |
| Cobertura y umbrales | `python scripts/qualitat.py cobertura` |
| Carga | `python tests/performance/carrega.py` |
| Un servicio desplegado | `python portal/fum.py https://servicio --exigeix-moduls 19` |

Antes de dar una tarea por terminada: batería y `qualitat.py`, las dos en verde (`AGENTS.md` §17).

## 7. Lo que queda `PENDING`

| Qué | De quién depende | Cómo se cierra |
|---|---|---|
| Ejecución de los cinco flujos en GitHub y su resultado | Responsable técnico (subir la rama; «No toques el repo») | Subir la rama o abrir el Pull Request; guardar la salida de `Proves`, `Qualitat`, `CodeQL` y `Portal` |
| Lanzar «Verifica el desplegament» contra el servicio | Responsable de operación | Tras el primer despliegue (`T-F09-05`) |
| Batería con Python 3.9 y en Windows | CI | La matriz de `tests.yml` |
| Rendimiento en el entorno desplegado | Responsable de operación | `carrega.py --adreca` contra el servicio, sin escrituras |
