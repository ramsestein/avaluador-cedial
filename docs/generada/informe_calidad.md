# Informe de calidad — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 48–52
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Alcance, entorno y método

- **Commit medido:** `4de2ff5`, árbol de trabajo sin cambios en ficheros versionados (`git status --short` antes y después de las ejecuciones; lo único sin versionar es la carpeta `docs/`).
- **Entorno de todas las ejecuciones de este informe:** ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0. No se instaló ni descargó nada.
- **Ejecución de CI de origen:** GitHub Actions sobre el mismo commit (§2.4). Los artefactos de CI no existen (§5.2), así que las cifras de este informe proceden de la ejecución local.
- **Salidas en bruto:** se guardaron fuera del repositorio (`<tmp>/agente-calidad/`: `tests_v.txt`, `trace_out.txt`, `trace2_out.txt`, carpetas `cov/` y `cov2/`, `estatico.txt`, `build.txt`). No están versionadas: quien audite debe repetir los comandos, que se dan literales.
- **Umbrales de referencia (Kodex):** cobertura ≥ 80 % global y ≥ 90 % en lógica crítica (Estándar §5.5; control CT-35); linter, tipos y análisis estático sin errores críticos (Estándar §5.6; control CT-36); build reproducible y artefacto versionado (Estándar §9.1).

## 2. Resultados de tests (n.º 49)

### 2.1. Ejecución completa

Comando (el mismo que documenta el repo en `motor_cedial/README.md:66-68` y `MANUAL-CEDIAL.md:299-301`, y el que lanza el CI en `.github/workflows/tests.yml:36-37`):

```sh
python -m unittest discover -s tests -v
```

| Métrica | Valor |
|---|---|
| Tests ejecutados | 195 |
| Pasados | 195 |
| Fallidos | 0 |
| Errores | 0 |
| Omitidos (`skip`) | 0 |
| Duración (unittest) | 94,323 s (1 min 36 s de reloj) |
| Resultado | `OK`, código de salida 0 |

Fuente: ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0; líneas finales de la salida: «Ran 195 tests in 94.323s» y «OK». La batería se ejecutó dos veces más bajo `trace` (§3) con el mismo resultado: 195 tests, `OK` (206,167 s y 233,386 s).

En `tests/` hay 195 métodos `def test_` y ningún marcador `skip` ni `expectedFailure` (búsqueda con `grep` sobre `tests/*.py`, ejecución local). Varios tests agrupan casos con `subTest` (por ejemplo `tests/test_exemples.py:14-19` y `tests/test_pipeline.py:69-75`); unittest los cuenta como un solo test.

### 2.2. Por fichero de test

Tipo de ejecución: **M** = llama al motor Python en el mismo proceso; **N** = ejecuta con `node` el JavaScript real de las herramientas HTML sobre un DOM simulado; **C** = lanza la CLI en un subproceso; **E** = comprueba el texto de un fichero.

| Fichero | Tests | Pasados | Tipo | Clase de test |
|---|---:|---:|---|---|
| `tests/test_cli.py` | 2 | 2 | C | `tests/test_cli.py:20` |
| `tests/test_escapament_html.py` | 2 | 2 | N | `tests/test_escapament_html.py:46` |
| `tests/test_exemples.py` | 4 | 4 | M | `tests/test_exemples.py:10` |
| `tests/test_formulari.py` | 6 | 6 | E | `tests/test_formulari.py:11` |
| `tests/test_formulari_respostes.py` | 5 | 5 | N | `tests/test_formulari_respostes.py:89` |
| `tests/test_formulari_revisor.py` | 9 | 9 | N + M | `tests/test_formulari_revisor.py:116` |
| `tests/test_guia_revisor.py` | 6 | 6 | N + subproceso Python | `tests/test_guia_revisor.py:13` |
| `tests/test_m00.py` | 2 | 2 | M | `tests/test_m00.py:12` |
| `tests/test_m01.py` | 3 | 3 | M | `tests/test_m01.py:11` |
| `tests/test_m02.py` | 3 | 3 | M | `tests/test_m02.py:23` |
| `tests/test_m03.py` | 3 | 3 | M | `tests/test_m03.py:20` |
| `tests/test_m04.py` | 7 | 7 | M | `tests/test_m04.py:13` |
| `tests/test_m05.py` | 22 | 22 | M | `tests/test_m05.py:15` |
| `tests/test_m06.py` | 23 | 23 | M + C (1 test) | `tests/test_m06.py:15` |
| `tests/test_m07.py` | 14 | 14 | M + C (1 test) | `tests/test_m07.py:33` |
| `tests/test_m08.py` | 11 | 11 | M | `tests/test_m08.py:40` |
| `tests/test_m09.py` | 6 | 6 | M | `tests/test_m09.py:44` |
| `tests/test_m10.py` | 4 | 4 | M | `tests/test_m10.py:11` |
| `tests/test_m11.py` | 3 | 3 | M | `tests/test_m11.py:59` |
| `tests/test_m12.py` | 3 | 3 | M | `tests/test_m12.py:24` |
| `tests/test_m13.py` | 3 | 3 | M | `tests/test_m13.py:30` |
| `tests/test_m14.py` | 6 | 6 | M | `tests/test_m14.py:18` |
| `tests/test_m15.py` | 9 | 9 | M | `tests/test_m15.py:26` |
| `tests/test_m16.py` | 5 | 5 | M | `tests/test_m16.py:29` |
| `tests/test_m17.py` | 2 | 2 | M | `tests/test_m17.py:7` |
| `tests/test_m18.py` | 2 | 2 | M | `tests/test_m18.py:7` |
| `tests/test_pipeline.py` | 7 | 7 | N + M | `tests/test_pipeline.py:42` |
| `tests/test_portal.py` | 7 | 7 | M + N (1 test) | `tests/test_portal.py:50` |
| `tests/test_revisor_actors.py` | 6 | 6 | N + M | `tests/test_revisor_actors.py:41` |
| `tests/test_revisor_exportacions.py` | 10 | 10 | N + M | `tests/test_revisor_exportacions.py:119` |
| **Total** | **195** | **195** | | |

Fuente del recuento: salida de `python -m unittest discover -s tests -v` (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0), agrupando las líneas «... ok» por módulo.

### 2.3. Por tipo de test (unitario / integración / E2E)

Clasificación de los tests por tipo: No encontrado en el código ni en specs. El repo solo distingue «Proves unitàries i de regressió» (`MANUAL-CEDIAL.md:78`) y todos los tests comparten carpeta y ejecutor. Agrupación de hecho, por cómo se ejecutan (tabla anterior):

- 131 tests en los 19 ficheros `test_m00.py`–`test_m18.py`, sobre el motor en proceso; dos de ellos lanzan además la CLI (`tests/test_m06.py:195-207`, `tests/test_m07.py:159-167`).
- 52 tests en los 8 ficheros que ejecutan JavaScript con `node` (por ejemplo `tests/test_escapament_html.py:49`, `tests/test_revisor_exportacions.py:122`, `tests/test_pipeline.py:38`).
- 12 tests restantes: CLI (2), ejemplos y salidas publicadas (4) y texto del formulario (6).
- Tests en un navegador real, de rendimiento, de carga o de accesibilidad: No encontrado en el código ni en specs. Los tests de las herramientas HTML usan un DOM simulado, no un navegador (`tests/test_formulari_respostes.py:3-4`, `tests/test_revisor_exportacions.py:3-4`).

### 2.4. CI de este commit

El workflow «Proves» ejecuta la batería en cuatro combinaciones (`.github/workflows/tests.yml:22-26`) en cada pull request y en cada push a `main` (`.github/workflows/tests.yml:3-6`). Para `4de2ff5` (ejecuciones n.º 47532555492, «Proves», y n.º 47532555493, «Portal»): las cuatro combinaciones terminaron en `SUCCESS`; el job «Construeix el lloc» del workflow «Portal» terminó en `SUCCESS` y «Publica a GitHub Pages» en `SKIPPED` (GitHub, PR #3, consultado el 2026-12-06).

## 3. Cobertura (n.º 50)

### 3.1. Método

`coverage.py` no está instalado (`python -m coverage --version` → «No module named coverage») y no se instaló. Se midió cobertura **de líneas** con el módulo `trace` de la biblioteca estándar, en dos ejecuciones:

```sh
# Ejecución A (la indicada): ignora la biblioteca estándar
python -m trace --count --summary --missing -C <tmp>/cov --ignore-dir '$prefix' --module unittest discover -s tests
# Ejecución B: sin --ignore-dir (traza también la biblioteca estándar)
python -m trace --count --summary --missing -C <tmp>/cov2 --module unittest discover -s tests
```

Fuente: ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0. `'$prefix'` lo expande el propio `trace` al directorio de la biblioteca estándar. Ambas terminaron con código 0 en unos 3,5 y 4 minutos. Los ficheros `.cover` se escribieron fuera del repo; dentro no quedó ninguno.

**Por qué hay dos ejecuciones.** En la ejecución A, `motor_cedial/__init__.py`, `motor_cedial/__main__.py` y `portal/__init__.py` no aparecen en el resumen ni generan `.cover`, aunque los tests sí los ejecutan en proceso (`tests/actualitza_exemples.py:22`, `portal/construeix.py:26`, `portal/expedient_demo.py:110`). Es un límite de `trace`: decide qué ignorar por el nombre base del módulo y lo memoriza, de modo que al ignorar `__init__` y `__main__` de la biblioteca estándar ignora también los del repo (el propio fuente de `trace` lo avisa: «_modname() doesn't work right for packages»). La ejecución B no ignora nada y sí los mide. Para los otros 21 ficheros, A y B dan exactamente las mismas cifras línea a línea. La tabla usa la ejecución B.

El resumen de `trace` trunca el porcentaje a entero; los porcentajes de la tabla se recalcularon desde los `.cover` (líneas con contador frente a líneas marcadas `>>>>>>`).

### 3.2. Resultado por fichero (`motor_cedial/` y `portal/`)

| Fichero | Líneas ejecutables | Ejecutadas | % líneas |
|---|---:|---:|---:|
| `motor_cedial/__init__.py` | 2 | 2 | 100,0 |
| `motor_cedial/__main__.py` | 79 | 57 | 72,2 |
| `motor_cedial/m00.py` | 50 | 48 | 96,0 |
| `motor_cedial/m01.py` | 46 | 44 | 95,7 |
| `motor_cedial/m02.py` | 83 | 81 | 97,6 |
| `motor_cedial/m03.py` | 71 | 68 | 95,8 |
| `motor_cedial/m04.py` | 80 | 78 | 97,5 |
| `motor_cedial/m05.py` | 312 | 301 | 96,5 |
| `motor_cedial/m06.py` | 349 | 328 | 94,0 |
| `motor_cedial/m07.py` | 185 | 182 | 98,4 |
| `motor_cedial/m08.py` | 142 | 137 | 96,5 |
| `motor_cedial/m09.py` | 179 | 172 | 96,1 |
| `motor_cedial/m10.py` | 53 | 52 | 98,1 |
| `motor_cedial/m11.py` | 174 | 160 | 92,0 |
| `motor_cedial/m12.py` | 170 | 157 | 92,4 |
| `motor_cedial/m13.py` | 157 | 146 | 93,0 |
| `motor_cedial/m14.py` | 37 | 35 | 94,6 |
| `motor_cedial/m15.py` | 109 | 100 | 91,7 |
| `motor_cedial/m16.py` | 52 | 51 | 98,1 |
| `motor_cedial/m17.py` | 28 | 27 | 96,4 |
| `motor_cedial/m18.py` | 45 | 43 | 95,6 |
| `portal/__init__.py` | 1 | 1 | 100,0 |
| `portal/construeix.py` | 74 | 59 | 79,7 |
| `portal/expedient_demo.py` | 159 | 156 | 98,1 |

| Agregado (ponderado por líneas) | Líneas ejecutables | Ejecutadas | % líneas |
|---|---:|---:|---:|
| Módulos del motor `m00.py`–`m18.py` | 2 322 | 2 210 | 95,18 |
| `motor_cedial/` completo | 2 403 | 2 269 | 94,42 |
| `portal/` completo | 234 | 216 | 92,31 |
| **Global `motor_cedial/` + `portal/`** | **2 637** | **2 485** | **94,24** |

Qué queda sin ejecutar en proceso: los puntos de entrada de línea de órdenes (`motor_cedial/__main__.py:73-93`, `portal/construeix.py:107-119`), ramas de error de paquete (`motor_cedial/m05.py:109`, `motor_cedial/m06.py:45`, `motor_cedial/m00.py:26-27`) y ramas de regla sin caso de test (`motor_cedial/m05.py:206-207`, `motor_cedial/m06.py:223-225`, `motor_cedial/m11.py:124-132`, `motor_cedial/m15.py:74-76`).

### 3.3. Límites de la medición

1. **No mide ramas.** Es cobertura de líneas. En `motor_cedial/` y `portal/` hay 145 líneas físicas con más de una sentencia y 507 expresiones condicionales u operadores booleanos (recuento con `ast`, ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0); una línea cuenta como cubierta aunque solo se recorra una de sus ramas. Ejemplos: `motor_cedial/m15.py:74` (tres sentencias en una línea), `motor_cedial/m10.py:57` y `motor_cedial/m08.py:141` (una línea de 1 194 caracteres). La cifra de líneas sobreestima la cobertura real de decisiones.
2. **No cuenta los subprocesos.** La CLI se prueba lanzando `python -m motor_cedial` en otro proceso (`tests/test_cli.py:15-17`); por eso `main()` figura como no ejecutada (`motor_cedial/__main__.py:73-93`) aunque cuatro tests la ejercitan. Lo mismo ocurre con `revisor/genera-guia.py`, que solo se ejecuta en subproceso (`tests/test_guia_revisor.py:15-16`) y queda sin medir.
3. **No mide JavaScript.** La lógica de `formulari/index.html`, `revisor/index.html`, `pipeline/index.html`, `demo/index.html` y los seis `.js` de `revisor/` la ejecutan 52 tests con `node`, pero su cobertura no se mide en absoluto. Herramienta de cobertura de JavaScript: No encontrado en el código ni en specs.
4. **El ámbito lo fija este informe, no el repo.** Configuración de cobertura (ámbito, exclusiones, umbral): No encontrado en el código ni en specs. Quedan fuera de la tabla `build_patient_discovery_dictamen.py` y `build_veuclin_cat_dictamen.py` (788 líneas ejecutables que ningún test importa) y `revisor/genera-guia.py` (119). Si se contaran con cero líneas ejecutadas, el global de Python bajaría a 2 485 de 3 544 líneas, un 70,12 %.
5. **Herramienta distinta de la habitual.** `trace` cuenta como ejecutable la línea del docstring de módulo y no admite configuración de exclusiones; las cifras no son comparables una a una con las de `coverage.py`.
6. **No se mide en CI.** El workflow solo ejecuta los tests (`.github/workflows/tests.yml:27-37`); no hay informe de cobertura como artefacto.

### 3.4. Comparación con los umbrales de Kodex

| Umbral | Medido | ¿Se alcanza? |
|---|---|---|
| Global ≥ 80 % | 94,24 % de líneas en `motor_cedial/` + `portal/` | Sí para ese ámbito y solo en líneas. No se puede afirmar para el producto completo: el JavaScript no se mide y, con todos los `.py` del repo, la cifra sería 70,12 %. |
| Lógica crítica ≥ 90 % | Cada módulo `m00.py`–`m18.py` está entre 91,7 % y 98,4 % de líneas; conjunto 95,18 % | Sí en líneas, módulo a módulo. Definición de «lógica crítica» en el repo: No encontrado en el código ni en specs. Sin cobertura de ramas no se puede afirmar el umbral en sentido estricto. |
| Exclusiones justificadas | No hay exclusiones declaradas | Las exclusiones de hecho son las del punto 4 de §3.3. |

## 4. Linter, formatter, tipos y análisis estático (n.º 51)

### 4.1. Configuración en el repo

Se buscaron, entre los 342 ficheros versionados (`git ls-files`, ejecución local): `pyproject.toml`, `setup.cfg`, `setup.py`, `.flake8`, `ruff.toml`, `mypy.ini`, `tox.ini`, `.pylintrc`, `.eslintrc*`, `eslint.config.*`, `package.json`, `.pre-commit-config.yaml`, `.editorconfig`, `.prettierrc`, `.coveragerc`, `requirements*.txt`. Resultado: ninguno existe.

- Linter, formatter, comprobación de tipos y análisis estático configurados: No encontrado en el código ni en specs.
- Lo más parecido son comentarios `# noqa: E402` en dos ficheros (`portal/construeix.py:26-27`, `tests/actualitza_exemples.py:22-23`), sin herramienta que los interprete.

### 4.2. En CI

El workflow de tests tiene cuatro pasos: checkout, Python, Node y la batería (`.github/workflows/tests.yml:27-37`). El del portal construye el sitio (`.github/workflows/portal.yml:31-32`). Ninguno ejecuta linter, tipos, análisis estático, escaneo de dependencias ni de secretos: No encontrado en el código ni en specs.

### 4.3. Herramientas disponibles en el entorno

`python -m pyflakes --version`, `ruff`, `mypy`, `flake8`, `pylint`, `pycodestyle`, `bandit` y `black` devolvieron «No module named …»; `eslint` no está en el `PATH` (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0). No se instalaron. **No hay análisis estático configurado ni disponible.**

### 4.4. Comprobaciones hechas con lo disponible

| Comando | Resultado | Qué demuestra |
|---|---|---|
| `python -m compileall -q motor_cedial portal tests` | código 0, sin salida | Todo el Python de esas carpetas compila (sintaxis). |
| `python -W error -m compileall -q -f motor_cedial portal tests` | código 0, sin salida | Compila sin `SyntaxWarning`. |
| `python -W error -c "import motor_cedial"` | código 0, sin salida | El paquete se importa sin avisos. |
| `python -m py_compile build_patient_discovery_dictamen.py build_veuclin_cat_dictamen.py revisor/genera-guia.py` | código 0 | El resto del Python compila. |
| `node --check` sobre los seis `revisor/*.js` | código 0 en los seis | Sintaxis JavaScript válida. |

Fuente: ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0. Son comprobaciones de sintaxis e importación: **no sustituyen** a un linter, a un comprobador de tipos ni a un análisis de seguridad. No se puede informar de hallazgos «por severidad» porque no se ha ejecutado ningún analizador.

### 4.5. Indicadores de formato medidos

Sobre las 3 056 líneas físicas de `motor_cedial/` y `portal/`: 255 superan 120 caracteres y 60 superan 200; la más larga tiene 1 194 (`motor_cedial/m08.py:141`), seguida de `motor_cedial/m04.py:88` con 1 049 (recuento con Python, ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0). Es coherente con la ausencia de formatter. Anotaciones de tipos y umbral de complejidad: No encontrado en el código ni en specs.

## 5. Build reproducible y artefacto versionado (n.º 48)

### 5.1. Qué hay

- **Sin dependencias que instalar.** El motor usa solo la biblioteca estándar con Python 3.9 o posterior (`motor_cedial/README.md:5`, `MANUAL-CEDIAL.md:229`); el CI no tiene paso de instalación (`.github/workflows/tests.yml:27-37`).
- **Finales de línea fijados** para que las huellas no dependan del sistema (`.gitattributes:1-3`), con Windows en la matriz de CI para comprobarlo (`.github/workflows/tests.yml:18-19`).
- **Huellas de los paquetes.** Cada módulo tiene un lock con el SHA-256 de sus ficheros (`motor_cedial/paquet-m05.lock.json:5-38`) y el motor se detiene si alguno cambia (`motor_cedial/m05.py:118-123`); hay tests de ello (`tests/test_m05.py:142-153`, `tests/test_m07.py:147-157`).
- **Resultados reproducibles.** Cada resultado incluye las huellas de la entrada, del paquete y del código del motor (`motor_cedial/m05.py:307-309`); la serialización ordena las claves (`motor_cedial/__main__.py:24-25`) y escribe en UTF-8 con LF (`motor_cedial/__main__.py:69-71`). Tests de determinismo y de ausencia de red: `tests/test_m05.py:64-73`, `tests/test_m07.py:140-145`, `tests/test_m14.py:56-57`.
- **Salidas de ejemplo reproducibles.** Un test recalcula las 11 salidas publicadas y exige igualdad exacta (`tests/test_exemples.py:25-30`, `tests/actualitza_exemples.py:31-43`) y otro que no contengan rutas de máquina (`tests/test_exemples.py:32-36`).
- **Portal reproducible.** Un test construye el sitio dos veces y compara todos los ficheros byte a byte (`tests/test_portal.py:100-109`); otro exige que el sitio contenga solo la lista cerrada y la demostración (`tests/test_portal.py:62-70`). El CI construye el sitio en cada pull request (`.github/workflows/portal.yml:31-32`).
- **Comprobación adicional de este informe.** `python portal/construeix.py --sortida <tmp>/sitio_a --versio 4de2ff5` y lo mismo en `<tmp>/sitio_b`: «70 fitxers» en ambas; 72 ficheros en disco (los 70 más los dos marcadores de `portal/construeix.py:96-97`), 984 903 bytes, y manifiestos de ruta + SHA-256 idénticos (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0).

### 5.2. Qué no hay

- **Versión única del producto.** Hay varias y no coinciden: `motor_cedial/__init__.py:2` declara `'0.1.0'`, igual que el título de `motor_cedial/README.md:1`, mientras cada módulo lleva la suya (`motor_cedial/m05.py:10` `'0.2.0'`, `motor_cedial/m04.py:8` `'0.3.0'`, `motor_cedial/m12.py:11` `'0.1.1'`) y cada lock otra (`motor_cedial/paquet-m05.lock.json:2`). Ningún código lee `__version__` (búsqueda con `grep`, ejecución local).
- **Paquete instalable** (metadatos de empaquetado, wheel, imagen): No encontrado en el código ni en specs. El manual lo describe solo como posibilidad futura (`MANUAL-CEDIAL.md:371-383`).
- **Etiquetas y releases:** 0 etiquetas git (`git tag`, ejecución local) y 0 releases (GitHub, API del repositorio, consultado el 2026-12-06).
- **Artefacto publicado por el CI:** 0 artefactos en GitHub Actions (GitHub, API del repositorio, consultado el 2026-12-06). El único paso que sube un artefacto es condicional a que GitHub Pages esté activado (`.github/workflows/portal.yml:48-52`) y no se ha ejecutado: el job de publicación quedó en `SKIPPED` (GitHub, PR #3, consultado el 2026-12-06). La propia PR declara «No verificat: la publicació real a GitHub Pages» (GitHub, PR #3, consultado el 2026-12-06).
- **Identificador de build en el artefacto:** el sitio admite un identificador de versión que por defecto es el commit en CI (`portal/construeix.py:110-111`), pero el test lo fija a un valor de prueba (`tests/test_portal.py:55`).
- **Entorno de build fijado:** las acciones se referencian por etiqueta mayor, no por SHA (`.github/workflows/tests.yml:28-33`); SBOM y procedencia del artefacto: No encontrado en el código ni en specs.

## 6. Evidencias de validación (n.º 52)

| Afirmación | Evidencia |
|---|---|
| Los 195 tests pasan en este commit en Windows | §2.1; comando `python -m unittest discover -s tests -v`, ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0 |
| Pasan también en Linux y Windows con Python 3.9 y 3.12 | GitHub, PR #3, consultado el 2026-12-06; matriz en `.github/workflows/tests.yml:22-26` |
| Cobertura de líneas del Python medido: 94,24 % | §3.2; ejecución B de `trace` |
| El JavaScript se prueba pero no se mide su cobertura | §3.3 punto 3; `tests/test_revisor_exportacions.py:122` |
| No hay linter, tipos ni análisis estático | §4.1–§4.3; `.github/workflows/tests.yml:27-37` |
| El código compila y se importa sin avisos | §4.4 |
| El portal se construye dos veces igual | `tests/test_portal.py:100-109` y §5.1 (doble construcción local) |
| Las salidas publicadas coinciden con el motor | `tests/test_exemples.py:25-30` (pasa, §2.2) |
| No hay artefacto versionado ni publicado | §5.2 |
| El propio registro de verificación del repo está desfasado | `disseny/M05-qualificacio-mdr-ivdr/verificacio-tecnica.md:7` dice «140 proves correctes»; hoy son 195 (§2.1). `disseny/M06-classificacio-mdr-ivdr/verificacio-tecnica.md:7` dice 21 tests de M06; hoy son 23 (§2.2) |
| Los tests no validan jurídicamente las reglas | Lo declara el repo: `disseny/M05-qualificacio-mdr-ivdr/verificacio-tecnica.md:17` |

### 6.1. Dictamen de calidad propuesto

Valoración de quien redacta, aspecto por aspecto, pendiente de la decisión del responsable técnico. No es el estado de ningún control: «Se cumple, sin formalizar» no equivale a un `PASS` de Kodex, que exige una tarea y la confirmación del responsable técnico.

| Aspecto (n.º de la matriz) | Dictamen | Motivo |
|---|---|---|
| Resultados de tests (49) | Se cumple, sin formalizar | 195 de 195 en local y CI en verde en cuatro combinaciones. Falta la clasificación por tipo de test. |
| Cobertura (50) | `PENDING` | En líneas de Python se superan ambos umbrales, pero no hay cobertura de ramas, no se mide el JavaScript, el ámbito y la «lógica crítica» no están definidos y no se mide en CI. No se puede afirmar el cumplimiento para el producto completo. |
| Linter, tipos y análisis estático (51) | `FAIL` | No hay ninguna herramienta configurada ni ejecutada en CI; solo se ha comprobado sintaxis. |
| Build reproducible (48, primera parte) | Se cumple, sin formalizar | Tests de reproducibilidad en verde y doble construcción local idéntica. |
| Artefacto versionado y publicado (48, segunda parte) | `FAIL` | Sin versión única, sin paquete, sin etiquetas ni releases y sin artefactos de CI. |
| Evidencias de validación (52) | `PENDING` | Existen para tests y reproducibilidad; faltan para análisis estático y artefacto, y las salidas en bruto no están versionadas. |

### 6.2. No verificado

- Python 3.9 y Linux: solo constan por el CI; en local se usó Python 3.12.10 en Windows.
- Comportamiento de las herramientas HTML en un navegador real: la PR lo declara probado a mano (GitHub, PR #3, consultado el 2026-12-06); no hay test automatizado que lo repita.
- Cobertura de ramas y cobertura del JavaScript: no medibles con lo disponible sin instalar nada.
- La publicación real en GitHub Pages y el job «Publica a GitHub Pages».
