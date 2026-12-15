# Informe de calidad — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Tarea `T-F06-02` (controles CT-35 y CT-36). Sustituye entero al borrador del 2026-12-06 (commit `4de2ff5`, repositorio anterior).
> **Describe:** el commit congelado `5c089f8` (rama `kodex/arranque-y-cierre`). Su último cambio de código es `44207d0`; desde él solo han entrado documentos y movimientos del tablero, así que las mediciones de `44207d0` valen para `5c089f8` (comprobado con `git diff --stat 44207d0 5c089f8 -- . ":!docs" ":!tareas"` sin salida de código; ver §1).
> **Documentos de la matriz documental:** n.º 48 a 52.
> **Fuentes:** `scripts/qualitat.py`, `pyproject.toml`, `docs/specs/estrategia_testing.md`, los logs de las tareas y las mediciones que se citan en §1. Cada cifra dice quién la midió y dónde.

## 1. Origen de las cifras, entorno y método

**No hay ejecución de CI de origen.** La rama `kodex/arranque-y-cierre` no se ha subido a GitHub (el responsable dijo «No toques el repo»): ninguno de los cinco flujos de `.github/workflows/` se ha ejecutado, así que no existen artefactos de CI. Todas las cifras proceden de ejecuciones locales. Está pendiente de que el responsable suba la rama (Q-044).

| Medida | Quién y cuándo | Cómo |
|---|---|---|
| Batería, cobertura, `lint`, `tipus`, `motor`, `duplicacio`, `js`, `dependencies`, `llicencies`, `sbom` | El agente que coordina, el 2026-12-15, en el árbol de trabajo de `44207d0` (el mismo código que `5c089f8`) | `python scripts/qualitat.py` completo, código de salida 0. La salida íntegra se guardó fuera del repositorio. Las mediciones previas de la limpieza (534 pruebas, 95,0 %) están en `docs/generada/informe_limpieza.md:20-24` |
| Recuento de pruebas por fichero y tipo | Esta tarea, con `ast` sobre `git show 5c089f8:tests/…` | 545 métodos `test*` en 46 ficheros, igual que lo que ejecuta la batería |
| Construcción reproducible | Esta tarea, dos construcciones seguidas del sitio completo a carpetas fuera del repositorio | `python portal/construeix.py --sortida <carpeta> --versio 5c089f8`; huella SHA-256 de rutas y contenidos de cada árbol |

- **Entorno:** Windows 11, Python 3.12.10, node 24.15.0 (`docs/generada/informe_limpieza.md:16`, medido en la copia de `75224f2`; no se volvió a medir en `44207d0`), con las herramientas de `requirements-dev.txt`: `ruff` 0.17.7, `mypy` 2.4.1, `coverage` 7.18.0, `pylint` 4.2.0 y `pip-audit` 2.10.1 (`requirements-dev.in:4-8`).
- **El árbol de trabajo tiene documentos sin confirmar de otros agentes** mientras se escribe esto; ninguno es código. El código no cambia desde `44207d0`.
- **Umbrales:** cobertura ≥ 80 % global y ≥ 90 % en la lógica crítica (`scripts/qualitat.py:50-51`, `docs/specs/estrategia_testing.md` §5); complejidad ciclomática ≤ 15 y ≤ 50 sentencias por función fuera del motor (`pyproject.toml:27-34`); ningún bloque repetido de 8 líneas o más fuera del motor (`scripts/qualitat.py:70`).

## 2. Resumen

| Comprobación | Resultado | Umbral | Estado propuesto |
|---|---|---|---|
| Batería (`python -m unittest discover -s tests`) | 545 pruebas, 545 bien, 0 fallos, 0 errores, sin omitidas; 166,0 s | todas bien | `PASS` propuesto |
| Cobertura global (líneas y ramas) | 95,0 % (3944 sentencias, 170 sin ejecutar; 1232 ramas, 83 parciales) | ≥ 80 % | `PASS` propuesto |
| Cobertura de la lógica crítica (10 ficheros) | de 92,4 % (`m06`) a 100 % (`m11`, `m12`) | ≥ 90 % por fichero | `PASS` propuesto |
| `ruff check` y `ruff format --check` | «All checks passed!»; 317 ficheros con formato | 0 incidencias | `PASS` propuesto |
| `mypy` | «no issues found in 31 source files» | 0 errores | `PASS` propuesto |
| Motor frente a la línea base | 57 / 13 / 163 / 12 / 4, igual que la base | no empeorar | `PASS` propuesto |
| Duplicación fuera del motor | 0 bloques de 8 líneas o más | 0 | `PASS` propuesto |
| Sintaxis de JavaScript | 19 scripts, todos válidos | todos | `PASS` propuesto |
| Dependencias (`pip-audit`) | «No known vulnerabilities found» | 0 conocidas | `PASS` propuesto |
| Licencias | 43 componentes, 43 con licencia admitida | todas | `PASS` propuesto |
| SBOM | «L’inventari de components és vigent» | vigente | `PASS` propuesto |
| Build reproducible | Dos construcciones, misma huella (§7) | idéntica | `PASS` propuesto |
| CI en GitHub | **No ejecutado** | — | `PENDING` (depende de Q-044) |
| Python 3.9 y Linux | **No medidos** | — | `PENDING` |

## 3. Resultados de las pruebas por tipo

La batería es una sola ejecución: 545 pruebas, todas bien. **El resultado no se obtuvo por tipo**: unittest dio un total. El reparto por tipo es el recuento de pruebas de los ficheros que `docs/specs/estrategia_testing.md` §3 asigna a cada tipo, y «superadas» vale lo mismo que «ejecutadas» porque no hubo ningún fallo ni error ni prueba omitida (la salida termina en `OK`, sin `skipped=`).

| Tipo (estrategia §3) | Tipo del `CA` en el resumen | Ficheros | Ejecutadas | Superadas | Fallidas |
|---|---|---:|---:|---:|---:|
| Unitaria (módulos del motor y contratos de entrada) | Unit (CA-001…CA-019, CA-025) | 20 | 150 | 150 | 0 |
| Integración: línea de órdenes y ejemplos | Integración (CA-008, CA-020) | 2 | 14 | 14 | 0 |
| Integración: HTTP contra un servidor real en un puerto libre | Integración (CA-027…CA-029) | 5 | 107 | 107 | 0 |
| Integración: páginas con DOM simulado bajo `node` | Integración, DOM simulado (CA-021…CA-023, CA-026) | 11 | 124 | 124 | 0 |
| E2E: sitio construido y motor con el intérprete real bajo `node` (no es un navegador) | E2E (CA-024, CA-026) | 2 | 35 | 35 | 0 |
| Operación: copia, restauración y prueba de humo contra un servidor local | Integración y E2E local (CA-030, CA-031) | 2 | 39 | 39 | 0 |
| Accesibilidad (subconjunto comprobable de WCAG 2.1 AA) | Sin CA; RNF-006 | 1 | 23 | 23 | 0 |
| Configuración y herramientas de desarrollo (leen los flujos, `railpack.json`, simulan `ruff`, `mypy`…) | Sin CA; RNF-008, INT-001 | 3 | 53 | 53 | 0 |
| **Total** | | **46** | **545** | **545** | **0** |

- **Evolución de la batería** (logs de las tareas): 338 pruebas en `73e21de` (`docs/specs/estrategia_testing.md:10`); 430 tras `T-009` (`docs/logs/T-009_20261214-2257.md:71`); 543 tras `T-012` (log de `T-012`); 537 tras `T-013` (`docs/logs/T-013_20261214-2345.md:92`); 534 en la copia limpia de `75224f2`; 545 en `44207d0` (medición del agente que coordina, §1). La cifra de 534 es la de la copia limpia de `75224f2` (`docs/generada/informe_limpieza.md:20`).
- **Fuera de la batería:** `tests/performance/carrega.py` (medida de carga, `T-007`) se ejecuta aparte y no cuenta; su informe es `T-F06-04`.
- **Pruebas que necesitan el intérprete del navegador y `node`:** con `CEDIAL_EXIGEIX_PYODIDE=1` omitirlas es un error (`tests/test_motor_navegador.py:37`, `:434`); sin la variable se omiten. En la medición congelada estaban presentes y no se omitió ninguna.
- **Clasificación por tipo en el código:** no existe (todas comparten carpeta y ejecutor); la de arriba es de este informe. Lo mismo que el borrador del 2026-12-06 decía, ahora con la estrategia aprobable como guía.

## 4. Cobertura

Medida con `coverage` 7.18.0, de **líneas y ramas** (`branch = true`, `pyproject.toml:80`), sobre `motor_cedial/` y `portal/` (`pyproject.toml:82`), con los subprocesos incluidos (`patch = ["subprocess"]`, `pyproject.toml:84`). Ejecución: la batería entera dentro de `python scripts/qualitat.py cobertura`.

**Global: 95,0 %** (3944 sentencias, 170 sin ejecutar; 1232 ramas, 83 parciales) frente a ≥ 80 %: cumple.

### 4.1. Lógica crítica (≥ 90 % por fichero)

Definición: los módulos M05 a M12 (`RF-006…RF-013`), la línea de órdenes que verifica los paquetes (`motor_cedial/__main__.py`, `RF-025`) y el servidor que guarda el expediente (`portal/serveix.py`, `RF-027`) (`scripts/qualitat.py:52-57`; `docs/specs/estrategia_testing.md` §5). La lista de requisitos críticos es propuesta (Q-006, Q-034).

| Fichero | Cobertura | Sentencias | Sin ejecutar | Ramas parciales | Líneas sin ejecutar |
|---|---:|---:|---:|---:|---|
| `motor_cedial/m05.py` | 95,2 % | 270 | 11 | 8 | 109, 117, 121, 157, 206-207, 214, 238-240, 286 |
| `motor_cedial/m06.py` | 92,4 % | 298 | 20 | 11 | 45, 60, 67, 223-225, 245-247, 259-261, 264, 283, 316, 318, 327-328, 343-344 |
| `motor_cedial/m07.py` | 97,2 % | 160 | 3 | 3 | 27, 31, 37, 74->76 |
| `motor_cedial/m08.py` | 94,6 % | 137 | 5 | 5 | 27, 34, 38, 45, 97->99, 138 |
| `motor_cedial/m09.py` | 93,9 % | 165 | 7 | 7 | 102, 108, 111, 113, 122, 134, 146 |
| `motor_cedial/m10.py` | 97,5 % | 55 | 1 | 1 | 19, 40->42 |
| `motor_cedial/m11.py` | 100,0 % | no listado por la herramienta | 0 | 0 | — |
| `motor_cedial/m12.py` | 100,0 % | no listado por la herramienta | 0 | 0 | — |
| `motor_cedial/__main__.py` | 97,5 % | 119 | 2 | 2 | 29, 55->40, 66 |
| `portal/serveix.py` | 98,1 % | 688 | 12 | 5 | 81, 346, 352-354, 648->650, 733-734, 758, 806, 946-951, 1194 |

Los 10 ficheros pasan el umbral; el más bajo es `motor_cedial/m06.py` (92,4 %). `m11` y `m12` estaban en 88,0 % y 88,1 % cuando la puerta nacía en rojo (`docs/auditorias/T-F04-07.md:276`, H-02); `T-008` los llevó a 100 % solo con pruebas (`docs/logs/T-008_20261214-2258.md`).

### 4.2. Resto de ficheros medidos

| Fichero | Cobertura | Sentencias | Sin ejecutar | Líneas sin ejecutar |
|---|---:|---:|---:|---|
| `motor_cedial/m00.py` | 95,2 % | 36 | 2 | 26-27 |
| `motor_cedial/m01.py` | 95,9 % | 45 | 2 | 25-26 |
| `motor_cedial/m02.py` | 97,2 % | 58 | 2 | 27-28 |
| `motor_cedial/m03.py` | 95,5 % | 68 | 3 | 26-27, 32 |
| `motor_cedial/m04.py` | 97,8 % | 75 | 2 | 25-26 |
| `motor_cedial/m13.py` | 87,4 % | 123 | 11 | 39-40, 45, 106->108, 115, 117, 121, 123, 132, 142, 146-147, 150->152 |
| `motor_cedial/m14.py` | 93,0 % | 35 | 2 | 21, 41 |
| `motor_cedial/m15.py` | 88,6 % | 100 | 9 | 24-25, 51-52, 74, 76, 85-88 |
| `motor_cedial/m16.py` | 98,2 % | 51 | 1 | 22 |
| `motor_cedial/m17.py` | 96,8 % | 27 | 1 | 16 |
| `motor_cedial/m18.py` | 94,2 % | 44 | 2 | 16, 43 |
| `portal/auditoria.py` | 89,1 % | 116 | 12 | 124-125, 145-146, 148, 207, 209-215 |
| `portal/construeix.py` | 84,9 % | 128 | 19 | 38, 117, 199, 200->204, 246-276 |
| `portal/copia.py` | 97,0 % | 352 | 10 | 171-172, 180-181, 263, 276, 281->294, 375-379 |
| `portal/expedient_demo.py` | 97,7 % | 80 | 1 | 17 |
| `portal/fum.py` | 93,7 % | 362 | 17 | 56, 263, 275, 284, 317, 328, 338, 340, 365-366, 375, 377-378, 444, 467, 479, 490 |
| `portal/obte_pyodide.py` | 88,1 % | 85 | 13 | 129-144 |

La herramienta no lista 4 ficheros porque están al 100 % (`4 files skipped due to complete coverage`); entre ellos están `m11` y `m12`. Cinco ficheros quedan por debajo del 90 % sin incumplir nada, porque no son lógica crítica: `portal/construeix.py` 84,9 %, `motor_cedial/m13.py` 87,4 %, `portal/obte_pyodide.py` 88,1 %, `motor_cedial/m15.py` 88,6 % y `portal/auditoria.py` 89,1 %. Si se ampliara la lista de críticos (Q-034), `m13` y `m15` y `auditoria.py` no pasarían.

### 4.3. Exclusiones y lo que la cobertura no mide, con su justificación

| Qué no se mide | Dónde se declara | Justificación | Riesgo |
|---|---|---|---|
| `scripts/` (herramientas de desarrollo) | `pyproject.toml:82` | No son la aplicación. Tienen pruebas propias (`tests/test_qualitat.py`, `tests/test_sbom.py`) pero quedan fuera de la medida (Q-076) | Bajo |
| Las líneas `if __name__ == "__main__":` | `pyproject.toml:92` | Solo arrancan el programa; los subprocesos de las pruebas sí se miden | Ninguno |
| El JavaScript de las páginas y de `motor/` | ADR-010 (propuesto); `docs/specs/estrategia_testing.md` §5 | No hay herramienta de cobertura de JavaScript en el proyecto; se prueba ejecutándolo bajo `node`. Incluye el código de `RF-026` (crítico) | **Medio:** el código crítico del navegador no tiene cifra (hueco H-3 de la matriz de trazabilidad) |
| `tests/performance/` | estrategia §5 | Guion de medida, fuera de la batería | Bajo |
| Cualquier ejecución en un navegador real | `docs/specs/estrategia_testing.md` §1 | No hay ninguna prueba automática en un navegador real | **Medio** (H-2 de la matriz) |
| Cobertura de ramas de `motor_cedial/` | no excluida | Sí se mide: 95,0 % global incluye ramas | — |

No hay ficheros sacados de la medida con `omit`; la lista de fuentes es `motor_cedial` y `portal` (`pyproject.toml:82`).

## 5. Linter, tipos y análisis estático

### 5.1. Resultados por severidad

| Herramienta | Qué comprueba | Críticas / errores | Altas | Medias | Bajas | Cómo se obtiene |
|---|---|---:|---:|---:|---:|---|
| `ruff check` (`E4`, `E7`, `E9`, `F`, `B`, `S`, `C901`, `PLR0915`, `PLE`, `RUF100`) | Sintaxis, `pyflakes`, errores probables (`flake8-bugbear`), seguridad (`bandit`, reglas `S`), complejidad ≤ 15, ≤ 50 sentencias, errores de `pylint`, supresiones sobrantes (`pyproject.toml:27`) | 0 | 0 | 0 | 0 | «All checks passed!» |
| `ruff format --check` | Formato (excluye `motor_cedial/`, ADR-004) | — | — | — | — | 317 ficheros ya con formato |
| `mypy` | Tipos de `motor_cedial`, `portal` y `scripts` (31 ficheros) | 0 | — | — | — | «Success: no issues found in 31 source files» |
| `pylint` (solo `duplicate-code`) | Bloques repetidos de 8 líneas o más fuera del motor | 0 | — | — | — | 0 bloques |
| `node --check` | Sintaxis de todo el JavaScript, también el que va dentro de las páginas | 0 | — | — | — | 19 scripts |

Las herramientas no clasifican por severidad: devuelven incidencias o no. Aquí no hay ninguna, así que todas las columnas de severidad valen 0. El análisis estático de seguridad que se ha ejecutado es el de las reglas `S` de `ruff` (equivalente a `bandit`).

### 5.2. Motor: línea base que no puede empeorar

El texto de `motor_cedial/` forma parte de la huella de cada resultado (ADR-004): no se reformatea, no se anota con tipos y no se refactoriza; sus medidas no pueden empeorar (`scripts/qualitat.py:59-70`).

| Medida | Hoy | Línea base | Umbral del resto del código |
|---|---:|---:|---:|
| Complejidad ciclomática de la función mayor | 57 | 57 | 15 |
| Funciones por encima de 15 | 13 | 13 | 0 |
| Sentencias de la función mayor | 163 | 163 | 50 |
| Funciones por encima de 50 sentencias | 12 | 12 | 0 |
| Bloques repetidos de 8 líneas o más | 4 | 4 | 0 |

El motor incumple por diseño los umbrales de calidad que se exigen al resto: es una **excepción declarada** (ADR-004, propuesto), no un incumplimiento oculto. Su corrección exige una versión nueva del motor.

### 5.3. Exclusiones de la configuración y su justificación

| Exclusión | Dónde | Justificación |
|---|---|---|
| `motor_cedial/*.py` fuera del formateo | `pyproject.toml:17` | Cambiar el formato cambia la huella de todos los resultados publicados (ADR-004) |
| `motor_cedial/*.py`: `C901`, `PLR0915`, `E401`, `E701`, `E702`, `E731` | `pyproject.toml:40` | Complejidad y estilo: se vigila con la línea base de §5.2. Medido en la limpieza: 142 `E702`, 63 `E701`, 13 `C901`, 12 `PLR0915`, 6 `E401` y 1 `E731` en el motor (`docs/generada/informe_limpieza.md:36`) |
| `m08` `F401`, `m10` `F841`, `m13` `F841` | `pyproject.toml:41-43` | Importación y variables sin uso en el motor, anotadas para su próxima versión |
| `tests/*.py`: `S101`, `S311`, `S603`, `S607`, `C901`, `PLR0915` | `pyproject.toml:46` | Las pruebas usan `assert`, lanzan procesos y tienen datos complejos |
| `mypy` con `check_untyped_defs = false` en el motor; `call-overload` desactivado en `m06` | `pyproject.toml:64-77` | El motor no lleva anotaciones y no se le pueden añadir |
| `mypy` con `python_version = "3.10"` | `pyproject.toml:50` | `mypy` ya no admite 3.9 como objetivo; que el código funciona en 3.9 lo debe comprobar la batería en CI, que **no se ha ejecutado** (§8) |
| `E501` (longitud de línea 120) no está activada | `pyproject.toml:7-9` | El formateador ajusta a 120 pero nada falla por una línea larga: la regla se reescribió en `T-010` en lugar de endurecerla (Q-077) |
| Anotaciones de tipos exigidas solo en `scripts/` | `pyproject.toml:70-71` | `portal/` tiene 110 funciones sin anotar (`docs/logs/T-010_20261214-2337.md`, «Qué tienes que revisar»; Q-077) |
| `tests/` sin umbral de complejidad | `pyproject.toml:46` | RNF-008 fija ≤ 30 y nada lo comprueba (Q-021) |

## 6. Dependencias, licencias e inventario

| Comprobación | Resultado | Cómo |
|---|---|---|
| Vulnerabilidades conocidas de las herramientas de desarrollo | «No known vulnerabilities found» | `pip-audit` 2.10.1; necesita red, se ejecutó con ella |
| Licencias | 43 componentes, 43 con licencia admitida | `scripts/qualitat.py llicencies` (incluye Pyodide 314.0.8, MPL-2.0, y las herramientas) |
| SBOM | Vigente: coincide con `docs/generada/sbom.json` (CycloneDX 1.5, 43 componentes) | `scripts/sbom.py`; el inventario declara su alcance desde `T-010` |
| Dependencias de la aplicación | Ninguna: solo biblioteca estándar (ADR-007) | `requirements-dev.in` solo lista herramientas |

Límites: el SBOM no incluye el intérprete de Python ni `node` (H-23 de `T-F04-07`; Q-079); `pip-tools` no está fijado y `railpack.json` no fija versiones exactas (Q-079). Las huellas de las acciones de GitHub están fijadas por commit desde `T-010`, pero nadie actualizará las versiones (Q-078).

## 7. Build reproducible y versión del artefacto

El artefacto es el sitio que construye `python portal/construeix.py` (`portal/construeix.py:213`). La versión es el identificador que se le pasa con `--versio`, que queda escrita en `demo/dades.js` y en `motor/paquet.json` del sitio (`portal/construeix.py:153`, `:182`); si no se da, el servidor deriva un nombre de las huellas de los ficheros (`portal/serveix.py:267-272`).

| Medida (esta tarea) | Resultado |
|---|---|
| Orden | `python portal/construeix.py --sortida <carpeta> --versio 5c089f8`, dos veces, a dos carpetas distintas fuera del repositorio |
| Ficheros publicados | 203 (205 en disco con `.nojekyll` y la marca `MARCA`) |
| Tamaño | 22 327 641 bytes |
| Huella SHA-256 de rutas y contenidos | `7a7300cfa3dab0b5847353cb89797c6aea3f689c6d0e965bd9b6ed886703eb1e` en las dos construcciones |
| Versión del artefacto | `5c089f8` (en `demo/dades.js` y `motor/paquet.json`); intérprete Pyodide 314.0.8 |
| Veredicto | **Reproducible en esta máquina**: dos construcciones, mismo árbol, byte a byte |

Además, la batería lo comprueba en cada ejecución: `tests/test_portal.py:227` `test_build_is_reproducible_and_embeds_no_machine_paths`. Lo que **no** se ha comprobado: que dos máquinas distintas (Windows y Linux) den la misma huella, y que lo que construye Sliplane sea lo mismo que lo que construiría el CI (`docs/auditorias/T-F04-07.md` H-12; Q-047). No hay procedencia firmada de este commit: se firma solo en un `push` a `main` de un flujo que no se ha ejecutado (`.github/workflows/portal.yml:102-117`).

## 8. Lo que no se ha medido

| Qué | Por qué | Quién lo cierra |
|---|---|---|
| **Python 3.9** | No hay intérprete 3.9 en la máquina de desarrollo. El proyecto lo declara como versión mínima (`AGENTS.md` §2); el CI lo prueba en Ubuntu 24.04 y Windows (`.github/workflows/tests.yml:22-26`). Allí, las pruebas del motor con el intérprete del navegador se omiten (`.github/workflows/tests.yml:37-39`). En 3.9 `socket.timeout` no es `TimeoutError` (T-011) | Subir la rama (Q-044) |
| **Linux** | Todo se midió en Windows 11. La prueba de la descarga lenta (`T-011`) solo puede fallar en Linux; la cola de escucha de 128 la recorta el sistema si su máximo es menor (`T-013`) | Subir la rama (Q-044) |
| **CI en GitHub** (`Proves`, `Qualitat`, `CodeQL`, `Portal`, `Verifica el desplegament`) | La rama no se ha subido. Incluye `CodeQL`, la búsqueda de secretos (`gitleaks`) y el análisis dinámico (ZAP): **ningún análisis estático de CodeQL, de secretos ni dinámico se ha ejecutado** | Responsable (Q-044) |
| Cobertura del JavaScript | ADR-010 | Matriz de trazabilidad, H-3 |
| Pruebas en navegador real, lector de pantalla | No hay | `T-F06-05` |
| Rendimiento en el entorno desplegado | La medida de `T-007` es local (`docs/logs/T-007_20261214-2332.md`) | `T-F06-04`, `T-F09-05` |
| Mutaciones (que las pruebas fallen si el código cambia) | No se hizo, salvo la que declara `T-008` para 21 líneas de `m11`/`m12`, declarada por un agente auxiliar y no repetida (`docs/logs/T-008_20261214-2258.md:10`) | — |
| Variación de la cobertura de `portal/serveix.py` | Da 98,1 % o 98,2 % según la ejecución (`docs/generada/informe_limpieza.md:112`); no se ha investigado qué sentencia cambia | — |

## 9. Estado propuesto de los controles

| Control | Estado | Evidencia |
|---|---|---|
| CT-35 Resultados por tipo y cobertura ≥ 80 % global y ≥ 90 % en lógica crítica, sin exclusiones injustificadas | `PENDING`. Propuesto `PASS` | §3 y §4: 545 de 545; 95,0 % global; los 10 críticos entre 92,4 % y 100 %; exclusiones listadas y justificadas (§4.3). Reservas: el desglose por tipo es por fichero y no una medición; el JavaScript crítico no se mide (ADR-010); no hay ejecución de CI |
| CT-36 Linter, tipos y análisis estático sin errores críticos | `PENDING`. Propuesto `PASS` para lo ejecutado en local | §5: `ruff` (con reglas de seguridad `S`), `mypy`, `pylint`, `node --check` y `pip-audit` sin incidencias. Reserva: CodeQL, `gitleaks` y ZAP no se han ejecutado (§8), y el motor queda como excepción declarada (§5.2) |

Preguntas relacionadas, abiertas: Q-044 (subir la rama), Q-006 y Q-034 (qué es crítico), Q-076 y Q-077 (cobertura de `scripts/` y reglas de longitud y tipos), Q-079 (SBOM y versiones). Propuesta: `Q-164` (ver el log de la tarea). Segunda medición con el intérprete exigido: §10.

## 10. Segunda medición: puerta completa con el intérprete del navegador exigido (2026-12-15)

Responde a N-5 de la auditoría de testing (`docs/auditorias/T-F06-07.md`, `Q-185`): la primera medición solo constaba resumida y la puerta local no exige el intérprete del navegador (`scripts/qualitat.py:276`, `CEDIAL_EXIGEIX_PYODIDE` vale `'0'` si no se da). Esta vez se dio `CEDIAL_EXIGEIX_PYODIDE=1`, como hacen el despliegue y el CI (`tests/test_desplegament.py:52`, `tests/test_workflows.py:64`), y la salida íntegra está en el log de esta ejecución (`docs/logs/T-F06-02_20261215-0149.md` §5).

| Medición | Commit | Resultado |
|---|---|---|
| Batería sola, `CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests` (Python 3.12.10, node 24.15.0) | `a7dee0e` (código idéntico a `44207d0`) | «Ran 545 tests in 135.097s» · «OK», sin `skipped`: 0 fallos, 0 errores, **0 omitidas**; código 0 |
| Puerta completa, `CEDIAL_EXIGEIX_PYODIDE=1 python scripts/qualitat.py` | `42f4619` | Todas las etapas «bé» **salvo `lint`**: 545 pruebas OK bajo cobertura (157,1 s), 95,0 % global, críticos de 92,4 % a 100 %, `mypy` sin incidencias en 31 ficheros, motor igual que la línea base, 0 duplicados, 19 scripts, «No known vulnerabilities found», 43 de 43 licencias admitidas, inventario vigente. Código 1 |
| Causa del fallo de `lint` | — | `ruff format --check` también comprueba los bloques de Python de los Markdown, y el guion de `docs/generada/matriz_trazabilidad_tests.md` (documentación de `T-F06-01`, no código del producto) no tenía su formato: «1 file would be reformatted, 402 files already formatted» |
| Etapa `lint` repetida tras corregir la matriz (`3e10a04`) | `81e04b7` | «All checks passed!» · «414 files already formatted» · «lint: bé» |

**Lo que cambia respecto a §2:**

- «Sin omitidas» ya tiene registro versionado, y con el intérprete exigido: las pruebas del motor en el navegador (Pyodide bajo node) se ejecutaron todas.
- El número de ficheros con formato pasa de 317 (§2, medido en `44207d0`) a 414: son los documentos Markdown de Kodex que han entrado desde entonces, que `ruff` también formatea. **Un documento con un bloque de Python sin formato rompe la puerta de calidad** (y el flujo `Qualitat` del CI cuando se suba la rama); quien escriba documentación con guiones tiene que pasar `ruff format --check` sobre sus ficheros.
- La puerta completa con código 0 no se ha ejecutado de una sola vez después de la corrección: la batería, la cobertura y el resto de etapas son de `42f4619` y el `lint` de `81e04b7`. Entre los dos commits solo cambian documentos (`git diff --stat 42f4619 81e04b7 -- . ":!docs" ":!tareas"`: `portal/README.md` y `GUIA-VALIDACIO.md`, de `T-015`).
