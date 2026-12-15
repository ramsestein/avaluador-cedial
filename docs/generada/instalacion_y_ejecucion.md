# Instalación y ejecución — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-02`, petición `P-001`).
> **Código descrito:** commit `5c089f8` (último cambio de código: `44207d0`). Toda cita es `ruta:líneas @ 5c089f8`.
> Sustituye al documento del 2026-12-06 (commit `0e73312`), que describía el repositorio anterior.
> Los comandos de §2 a §5 se han ejecutado en esta tarea salvo los que se indican como «no ejecutado» (§8).

## 1. Estructura real del repositorio

La estructura no es la canónica de Kodex y se conserva (ADR-002; `AGENTS.md` §17). Ficheros versionados por carpeta de primer nivel, contados con `git ls-files` a `5c089f8`.

| Ruta | Ficheros | Qué es |
|---|---|---|
| `motor_cedial/` | 64 | El motor determinista, módulos `m00.py` … `m18.py`, y su línea de órdenes (`__main__.py`). Solo biblioteca estándar. **No se toca** (ADR-004): su texto fija la huella `motor_sha256` de cada resultado |
| `disseny/` | 88 | Tablas de decisión y diseño por módulo (`M00-context` …); el motor las lee y las verifican sus paquetes |
| `portal/` | 11 | Construcción y servidor: `construeix.py` (escribe `_site/`), `serveix.py` (sirve el sitio y guarda el expediente), `obte_pyodide.py` + `pyodide.lock.json`, `auditoria.py`, `copia.py` (copia y restauración), `fum.py` (prueba de humo), `expedient_demo.py`, `README.md` |
| `formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/` | 2, 12, 6, 1, 1, 2 | Las páginas: HTML y JavaScript sin framework ni paso de compilación (`AGENTS.md` §2) |
| `scripts/` | 2 | `qualitat.py` (comprobaciones de calidad) y `sbom.py` (inventario de componentes). Solo desarrollo |
| `tests/` | 52 | La batería (`test_*.py`, 545 pruebas), ayudantes (`servidor_de_prova.py`, `dom_minim.js`, `m06_fixtures.py`) y `performance/carrega.py` (carga, fuera de la batería) |
| `exemples/`, `sortides/` | 31, 33 | Entradas de ejemplo y salidas publicadas del motor; las comprueba `tests/test_exemples.py` |
| `referencies/` | 61 | Documentos y fichas de fuentes normativas; los paquetes del motor verifican algunas |
| `assets/` | 4 | Imágenes de presentación |
| `docs/` | 161 | Capa Kodex, en español: resumen, controles, specs, auditorías, logs, documentación generada (`docs/generada/`) |
| `tareas/` | 75 | Tablero `pendientes/`, `revision/`, `terminadas/` |
| `.github/` | 6 | Cinco flujos de CI y la plantilla de Pull Request |
| Raíz | — | `AGENTS.md`, `CLAUDE.md` (importa `AGENTS.md`), `README.md`, `MANUAL-CEDIAL.md`, `GUIA-VALIDACIO.md`, `index.html`, `railpack.json`, `pyproject.toml`, `requirements-dev.in/.txt`, `.env.example`, `.gitattributes`, `.gitignore` |

Carpetas que genera la ejecución y Git ignora: `_site/` (sitio construido), `_dades/` (expediente), `.pyodide/` (intérprete), `_qualitat/` (informes), cachés de `ruff` y `mypy` (`.gitignore`). `infra/` no existe y no hay `Dockerfile` ni `docker-compose` (ADR-003).

## 2. Requisitos

| Qué | Para qué | Versión | Cita |
|---|---|---|---|
| Python | Todo: motor, servidor, construcción | 3.9 o posterior (3.12 en el despliegue y en la CI principal) | `AGENTS.md` §2; `railpack.json:5`; `.github/workflows/tests.yml:24-27` |
| Node | Solo las pruebas de las páginas y las del motor con Pyodide, y el control `js` de calidad | 24 | `railpack.json:6`; `.github/workflows/tests.yml:34-36` |
| Pyodide 314.0.8 (6,76 MB el archivo) | Ejecutar el motor en el navegador; se descarga a `.pyodide/` | Fijado por `portal/pyodide.lock.json` | `portal/pyodide.lock.json:1-10` |
| Herramientas de calidad (`ruff`, `mypy`, `coverage`, `pylint`, `pip-audit`) | Solo desarrollo y CI | Las de `requirements-dev.txt`, con huellas | `requirements-dev.in:4-8` |
| Navegador actual | Usar la aplicación | — | `AGENTS.md` §2 |

La aplicación no instala nada: no hay dependencias en ejecución (ADR-007). Máquina de esta comprobación: Python 3.12.10, Node 24.15.0.

## 3. Instalar

Desde la raíz del repositorio:

```sh
python -m pip install --require-hashes -r requirements-dev.txt   # opcional: solo para calidad
python portal/obte_pyodide.py                                    # el intérprete del navegador
```

- `obte_pyodide.py` descarga solo de la dirección del lock (`https://github.com/pyodide/pyodide/releases/download/314.0.8/…`), comprueba tamaño y huella del archivo y de cada fichero, extrae solo los que el lock enumera y no ejecuta nada (`portal/obte_pyodide.py:1-17`). Escribe en `.pyodide/`. `--arxiu FICHERO` usa un archivo ya descargado, sin red; `--desti CARPETA` cambia el destino.
- Sin Pyodide el sitio completo no se puede construir; con `python portal/construeix.py --sense-motor` se construye solo con las herramientas y la demostración (`portal/construeix.py:1-27`, `:254-259`).
- Comprobado: `.pyodide/` existía ya en la máquina de esta tarea (`pyodide-lock.json`, `pyodide.asm.mjs`, `pyodide.asm.wasm`, `pyodide.mjs`, `python_stdlib.zip`). La descarga de red **no se ha vuelto a ejecutar**.

## 4. Ejecutar en local

```sh
python portal/construeix.py          # escribe el sitio en _site/
python portal/serveix.py             # http://127.0.0.1:8080/ ; guarda el expediente en _dades/
```

Comandos de `AGENTS.md` §2, que existen. Variantes, todas comprobadas con `--help`:

| Orden | Efecto | Cita |
|---|---|---|
| `python portal/construeix.py --sortida CARPETA --versio ID` | Construye en otra carpeta y escribe la versión en el sitio (por defecto, los 7 primeros caracteres de `GITHUB_SHA`) | `portal/construeix.py:243-270` |
| `python portal/serveix.py --lloc CARPETA --dades CARPETA --adreca 0.0.0.0 --port N` | Sitio, carpeta del expediente, dirección y puerto | `portal/serveix.py:1197-1211` |
| `python -m http.server --directory _site` | Alternativa: cualquier servidor de ficheros; entonces el expediente queda en la pestaña del navegador | `portal/README.md:29` |

Abrir `_site/index.html` con doble clic **no funciona**: el navegador no carga el intérprete (`portal/README.md:29`).

Ejecutado en esta tarea (construcción a una carpeta temporal fuera del repositorio): `python portal/construeix.py --sortida <carpeta>` → `203 fitxers`, 1,6 s. Servidor con `--port 0`, `CEDIAL_ENTORN=validacio CEDIAL_VERSIO=exemple-1 CEDIAL_NIVELL=DEBUG`: la primera línea es

```json
{"timestamp": "2026-12-14T15:38:24.671Z", "level": "INFO", "service": "avaluador-cedial", "environment": "validacio", "version": "exemple-1", "message": "Servei engegat a http://127.0.0.1:40314/: 203 fitxers, obert.", "correlation_id": "7e130108dd9753113ec6aec2f65b3c96", "trace_id": "7e130108dd9753113ec6aec2f65b3c96", "operation": "servei.engega", "address": "http://127.0.0.1:40314/", "files": 203, "access": "obert", "data_folder": "<carpeta de datos, ruta abreviada aquí>", "audit_records": 0}
```

`GET /salut` → `200 ok`; `PUT /dades/M05/entrada.json` → `200 desat`; `GET /metriques` → 200; `python portal/auditoria.py verifica <carpeta de datos>` → «és íntegre: 1 registres», código 0. Un servidor de esta comprobación se paró a mano y no dejó ficheros en el repositorio.

Línea de órdenes del motor (sin servidor): `python -m motor_cedial ENTRADA.json --modul MXX --sortida CARPETA_NUEVA`; la carpeta de salida debe ser nueva y recibe `entrada.json`, `resultat.json` e `informe.md` (`MANUAL-CEDIAL.md:225-253`).

### Si el arranque falla

Una sola línea JSON con `error_code: ENG-001` por la salida de errores y código de salida 2. Causas (cada una comprobada ejecutándola con la variable mal puesta): `PORT` no válido; `CEDIAL_ESCRIPTURES_PER_MINUT` fuera de 1–100000; `CEDIAL_NIVELL` desconocido; solo una de `CEDIAL_USUARI`/`CEDIAL_CONTRASENYA`; usuario con `:`; falta `_site/index.html` (hay que construir antes); carpeta de datos no escribible; cadena de auditoría que no se puede continuar (`portal/serveix.py:246-250`, `:1212-1228`; `portal/auditoria.py:133-155`). Detalle de cada variable: `docs/generada/configuracion_entornos.md`.

## 5. Herramientas de copia, prueba de humo y rendimiento

| Orden | Para qué | Cita |
|---|---|---|
| `python portal/copia.py desa --origen <dirección o carpeta> --sortida FICHERO.zip` | Copia del expediente | `portal/copia.py:1-40` |
| `python portal/copia.py comprova FICHERO.zip` | Comprueba una copia sin tocar nada | `portal/copia.py:1-40` |
| `python portal/copia.py restaura --copia FICHERO.zip --desti <dirección o carpeta> [--substitueix]` | Restaura; sin `--substitueix` no escribe si ya hay expediente | `portal/copia.py:1-40` |
| `python portal/fum.py https://servicio [--escriu] [--exigeix-moduls N]` | Prueba de humo del servicio desplegado: nueve comprobaciones | `portal/fum.py:1-40` |
| `python portal/auditoria.py verifica <carpeta de datos>` | Comprueba la cadena de auditoría | `portal/auditoria.py:218-232` |
| `python tests/performance/carrega.py [--estres] [--escenari E] [--adreca URL]` | Medida de carga; fuera de la batería | `tests/performance/carrega.py:1-60` |

`copia.py` y `fum.py` toman la credencial de `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`. Salidas: 0 bien, 1 fallo, 2 uso incorrecto (`portal/copia.py:36-40`; `portal/fum.py:15-17`).

## 6. Qué ejecuta Railpack en Sliplane (`railpack.json`)

```json
"packages": {"python": "3.12", "node": "24"},
"build": ["...", "python portal/obte_pyodide.py",
          "env CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests",
          "python portal/construeix.py --sortida _site"],
"deploy": {"startCommand": "python portal/serveix.py --adreca 0.0.0.0"}
```

(`railpack.json:4-20 @ 5c089f8`)

1. Instala Python 3.12 y Node 24.
2. `"..."`: los pasos propios de Railpack para un proyecto Python. **No se ven en el repositorio**: qué hacen exactamente es «No encontrado en el código ni en specs». Como no hay `requirements.txt`, no se espera ninguna instalación de dependencias.
3. Obtiene Pyodide, verificado contra el lock.
4. Pasa la batería entera con `CEDIAL_EXIGEIX_PYODIDE=1`: si falla una prueba o faltan `node` o Pyodide, la construcción falla y Sliplane deja la versión anterior (`tests/test_desplegament.py:43-57`; `portal/README.md:72-80`).
5. Construye el sitio en `_site/`.
6. Arranca el servidor escuchando en todas las direcciones; el puerto sale de `PORT`.

Reglas del proyecto: sin `Dockerfile` ni `docker-compose` (Sliplane los usaría en lugar de `railpack.json`; un test falla si aparecen) y no se prueba Docker en local (ADR-003; `AGENTS.md` §17; `tests/test_desplegament.py:69-80`). Comprobación de salud de la plataforma: `/salut` (`portal/README.md:91`). Sin volumen en `CEDIAL_DADES`, el expediente se vacía en cada despliegue (`portal/README.md:120`). Rollback: «No encontrado en el código ni en specs» como procedimiento probado; Sliplane conserva la versión anterior si la construcción falla (`portal/README.md:80`). Los flujos y el despliegue en `docs/generada/despliegue.md`.

## 7. Cómo se prueba

Ver `docs/generada/testing.md`: batería (`python -m unittest discover -s tests`), calidad (`python scripts/qualitat.py`), carga y los cinco flujos de CI.

## 8. Lo que no se ha ejecutado o verificado

| Qué | Motivo | Quién lo cierra |
|---|---|---|
| Despliegue real en Sliplane (variables, volumen, `/salut` como comprobación) | El servicio no existe todavía; el responsable pidió no tocar el repositorio remoto | Responsable de operación, `T-F09-05` |
| `python portal/obte_pyodide.py` con descarga de red | Pyodide ya estaba en `.pyodide/`; no se vuelve a descargar | Se ejecuta en cada construcción de CI y de Sliplane |
| `python -m pip install --require-hashes -r requirements-dev.txt` | Herramientas ya instaladas en un entorno aparte de la máquina | CI |
| `copia.py`, `fum.py` contra un servicio desplegado | No hay servicio desplegado; sus pruebas locales están en `tests/test_copia.py` y `tests/test_fum.py` | `T-F09-04`, `T-F09-05` |
| Python 3.9 | No se ha comprobado con 3.9 en esta tarea (solo 3.12); lo comprueba la matriz de `tests.yml` cuando se ejecute en GitHub | CI |
| Los pasos `"..."` de Railpack | No están en el repositorio | Primer despliegue |
