# Instalación y ejecución

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 29 y 32
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

Los resultados de comandos se citan como «ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0». En los comandos, `<repo>` es la raíz del clon y `<carpeta de salida>` una carpeta nueva situada fuera de él.

## 1. Qué se instala

| Pieza | Cómo se usa | Fuente |
|---|---|---|
| Motor `motor_cedial/` (módulos M00–M18) | CLI `python -m motor_cedial`; Python 3.9 o posterior y solo biblioteca estándar, sin red, cuenta ni modelo de IA | `motor_cedial/README.md:5`, `motor_cedial/__main__.py:8` |
| Herramientas HTML y página de entrada | Ficheros locales que se abren en un navegador | `MANUAL-CEDIAL.md:282`, `MANUAL-CEDIAL.md:295` |
| Portal estático | Se construye con `portal/construeix.py` | `portal/README.md:25-32` |
| Tests | `unittest`; las tres herramientas HTML se ejecutan con `node` | `MANUAL-CEDIAL.md:299-303` |

No hay dependencias que instalar. `git ls-files` no contiene `requirements.txt`, `pyproject.toml`, `setup.py`, `Pipfile`, `package.json` ni `Dockerfile` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). Gestor de dependencias y fichero de bloqueo de versiones: «No encontrado en el código ni en specs».

## 2. Estructura real del repositorio

Árbol de primer y segundo nivel obtenido con `git ls-files` (342 ficheros versionados; «ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). La columna «Función» procede de la documentación citada.

| Ruta | Segundo nivel (contenido versionado) | Función | Fuente |
|---|---|---|---|
| `.github/` | `workflows/tests.yml`, `workflows/portal.yml` | CI de pruebas y construcción/publicación del portal | `.github/workflows/tests.yml:1`, `.github/workflows/portal.yml:1` |
| `.gitattributes`, `.gitignore` | — | Finales de línea LF en todos los sistemas; ficheros ignorados | `.gitattributes:1-3`, `.gitignore:1-3` |
| `README.md` | — | Índice del proyecto y enlaces a cada módulo | `README.md:8-30` |
| `MANUAL-CEDIAL.md` | — | Manual de arquitectura, operación y gobernanza | `MANUAL-CEDIAL.md:7` |
| `AGENTS.md` | — | Indicaciones sobre la base documental para trabajos de clasificación | `AGENTS.md:1-3` |
| `index.html` | — | Página de entrada del portal | `portal/README.md:9` |
| `build_patient_discovery_dictamen.py`, `build_veuclin_cat_dictamen.py` | — | Función: «No encontrado en el código ni en specs» (ningún documento los menciona; véase la discordancia 7) | `build_patient_discovery_dictamen.py:4`, `build_veuclin_cat_dictamen.py:14` |
| `assets/` | `presentacio-cedial/` (3 PNG), `trayectoria-profesional/` (1 PNG) | «No encontrado en el código ni en specs» | — |
| `demo/` | `index.html` | Visor del expediente sintético; sus datos solo existen en el sitio construido | `portal/README.md:11`, `portal/README.md:34` |
| `disseny/` | `README.md`, `mapa-general-motor-cedial.md`, `mapa-motor.json`, `connexions-formulari-revisor-motor.md`, `decisions/` (15 ficheros), 19 carpetas `M00-context/` … `M18-seguiment/` | «Mapa del motor, formularis, taules de decisió, casos i decisions»; ADR en `decisions/` | `MANUAL-CEDIAL.md:73-74` |
| `exemples/` | 11 carpetas `M00/`, `M04/`–`M08/`, `M14/`–`M18/` (22 JSON), 3 JSON de formulario/revisor, `M14-18-README.md` | «Entrades sintètiques per provar cada mòdul» | `MANUAL-CEDIAL.md:77` |
| `formulari/` | `index.html`, `README.md` | Formulario HTML local de declaraciones y evidencias | `MANUAL-CEDIAL.md:76` |
| `motor_cedial/` | `__init__.py`, `__main__.py`, `m00.py` … `m18.py`, 19 `contracte-*.md`, 19 `paquet-mXX.lock.json`, `versions/0.1.0/` (4 locks), `README.md` | «Codi executable, contractes d’entrada i locks de paquets» | `MANUAL-CEDIAL.md:75` |
| `pipeline/` | `index.html` | Indica el módulo siguiente, sus antecedentes y el campo de huella | `MANUAL-CEDIAL.md:278` |
| `portal/` | `construeix.py`, `expedient_demo.py`, `__init__.py`, `README.md` | Constructor del sitio estático y expediente de demostración | `portal/__init__.py:1` |
| `referencies/` | `01_documents/` (10 PDF), `02_eines/`, `03_aportacions/`, `04_notes/`, `fitxes/` (24), `cataleg-fonts.json`, `cataleg-mdr-ivdr-ia.md`, `README.md` | «Fonts, fitxes, PDFs locals, eines aportades i notes de verificació» | `MANUAL-CEDIAL.md:72` |
| `revisor/` | `index.html`, 6 ficheros `.js`, `genera-guia.py`, `GUIA-EXTRACCIO.md`, `README.md` | Prototipo local de supervisión humana | `revisor/README.md:11` |
| `sortides/` | `M05/`, `M06/`, `M07/` con 11 carpetas `demo-*-v0.2.0/` (`entrada.json`, `resultat.json`, `informe.md`) | Resultados publicados; cada uno proviene de un ejemplo | `MANUAL-CEDIAL.md:79`, `tests/actualitza_exemples.py:30-43` |
| `tests/` | 30 `test_*.py`, `actualitza_exemples.py`, `m06_fixtures.py`, `casos_m05.json` | «Proves unitàries i de regressió» | `MANUAL-CEDIAL.md:78` |

## 3. Requisitos

| Requisito | Versión que consta | Dónde consta |
|---|---|---|
| Python | 3.9 o posterior | `MANUAL-CEDIAL.md:229`, `motor_cedial/README.md:5` |
| Python probado en CI | 3.9 y 3.12 | `.github/workflows/tests.yml:22-26` |
| Python con el que se construye el portal en CI | 3.12 | `.github/workflows/portal.yml:27-29` |
| Paquetes Python de terceros | Ninguno para el motor | `motor_cedial/README.md:5` |
| `node` (solo para los tests) | 24 en CI | `.github/workflows/tests.yml:32-35` |
| Versión mínima de `node` | «No encontrado en el código ni en specs» | — |
| Fichero que fije versiones (`.python-version`, `.nvmrc`, `pyproject.toml`) | «No encontrado en el código ni en specs» | — |
| Navegador (versión mínima) | «No encontrado en el código ni en specs»; el formulario solo pide «un navegador» | `formulari/README.md:3` |
| Red o cuenta externa | No se necesitan para ejecutar el motor | `MANUAL-CEDIAL.md:229` |

Versiones presentes en la máquina de la verificación: `python --version` devolvió `Python 3.12.10` y `node --version` devolvió `v24.15.0` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). Python 3.9 no se ha verificado localmente.

## 4. Instalación desde cero

1. **Obtener el código con git.** Comando de clonado o URL: «No encontrado en el código ni en specs». No verificado: el clon ya estaba hecho y la tarea no permite descargas.
2. **Conservar los finales de línea LF** que impone `.gitattributes:1-3`. Verificado: `git ls-files --eol` mostró 327 ficheros de texto con LF en índice y copia de trabajo y 15 binarios («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). El motivo se explica en `configuracion_entornos.md`.
3. **Comprobar `python` y `node`** (apartado 3). Verificado.
4. **No hay paso de instalación de paquetes.** Verificado: la CLI, el constructor del portal y los tests se ejecutaron sobre el clon sin instalar nada («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).
5. **Situarse en la raíz del repositorio**: la documentación da todos los comandos «des de l’arrel» (`motor_cedial/README.md:43`, `portal/README.md:27`).

La documentación del repo escribe `python3`; indica que en Windows suele ser `python` (`MANUAL-CEDIAL.md:245`). Aquí se usó `python`; `python3` no se ha verificado.

## 5. Ejecución local

### 5.1 CLI del motor

Forma general (`MANUAL-CEDIAL.md:239-243`): `python -m motor_cedial ENTRADA.json --modul MXX --sortida CARPETA_NOVA`.

- `--modul` admite `M00`–`M18` y por defecto es `M05` (`motor_cedial/__main__.py:8`, `motor_cedial/__main__.py:76`); `--sortida` es obligatoria (`motor_cedial/__main__.py:77`).
- La carpeta de salida debe ser nueva: se crea con `exist_ok=False` (`motor_cedial/__main__.py:82`) y el programa no sobrescribe (`MANUAL-CEDIAL.md:247`).
- Escribe `entrada.json`, `resultat.json` e `informe.md` en UTF-8 con LF (`motor_cedial/__main__.py:69-71`, `motor_cedial/__main__.py:83-85`).
- Imprime una línea con estado y conclusión y otra con la huella SHA-256 del resultado (`motor_cedial/__main__.py:87-89`); ante un error escribe en stderr y devuelve 2 (`motor_cedial/__main__.py:90-92`).

Comandos ejecutados desde `<repo>`, todos con `--sortida <carpeta de salida>/<módulo>`. Fuente de la columna «Resultado»: «ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0».

| Comando (sin el argumento `--sortida`) | Documentado en | Estado | Resultado (primera línea de salida, código) |
|---|---|---|---|
| `python -m motor_cedial exemples/M00/context-sintetic.json --modul M00` | `motor_cedial/README.md:12` | verificado | `resolt: context_fixat / base comuna. Prototip no aprovat.`, 0 |
| `python -m motor_cedial exemples/M04/entrada-actors-rols.json --modul M04` | `exemples/M04/README.md:11` | verificado | `resolt: rols_revisats / base comuna.`, 0 |
| `python -m motor_cedial exemples/M05/diagnostic-sintetic.json --modul M05` | `MANUAL-CEDIAL.md:239-243` (forma general) | verificado | `resolt: mdsw_propi / MDR.`, 0 |
| `python -m motor_cedial exemples/M05/diagnostic-sintetic.json` (sin `--modul`) | `motor_cedial/README.md:46` | verificado | Igual que la anterior, misma huella, 0 |
| `python -m motor_cedial exemples/M06/diagnostic-III.json --modul M06` | `motor_cedial/README.md:87` | verificado | `resolt: III / MDR.`, 0 |
| `python -m motor_cedial exemples/M07/ordinaria-IIa.json --modul M07` | `motor_cedial/README.md:100` | verificado | `resolt: ordinaria / MDR.`, 0 |
| `python -m motor_cedial exemples/M08/sistema-ia-ml.json --modul M08` | `motor_cedial/README.md:109` | verificado | `sistema_ia: sistema_ia / AI Act.`, 0 |
| `python -m motor_cedial exemples/M14/obligacions-pendent.json --modul M14` | `MANUAL-CEDIAL.md:260-261` | verificado | `pendent_informacio` … `MDR + AI Act.`, 0 |
| `python -m motor_cedial exemples/M15/evidencies-pendent.json --modul M15` | `MANUAL-CEDIAL.md:263-264` | verificado | `pendent_informacio`, 0 |
| `python -m motor_cedial exemples/M16/proposta-pendent.json --modul M16` | `MANUAL-CEDIAL.md:266-267` | verificado | `pendent_informacio`, 0 |
| `python -m motor_cedial exemples/M17/validacio-pendent.json --modul M17` | `MANUAL-CEDIAL.md:269-270` | verificado | `pendent_informacio`, 0 |
| `python -m motor_cedial exemples/M18/seguiment-sense-canvis.json --modul M18` | `MANUAL-CEDIAL.md:272-273` | verificado | `seguiment_actiu: seguiment_actiu / MDR + AI Act.`, 0 |
| Repetición del comando de M05 sobre la misma carpeta de salida | `motor_cedial/README.md:49` | verificado | Mensaje de error en stderr, código 2, carpeta intacta |

Otras comprobaciones de la misma sesión («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»):

- Cada carpeta de salida contiene exactamente `entrada.json`, `informe.md` y `resultat.json`.
- Los resultados de M14–M17 quedan pendientes y M18 devuelve `seguiment_actiu`, como anuncia `MANUAL-CEDIAL.md:276`.
- `resultat.json` de M05 y de M07 y `informe.md` de M06 son idénticos (`diff` sin diferencias) a los publicados en `sortides/M05/demo-diagnostic-v0.2.0/`, `sortides/M07/demo-ordinaria-IIa-v0.2.0/` y `sortides/M06/demo-diagnostic-III-v0.2.0/`.
- Con la salida capturada por una tubería y sin la variable `PYTHONUTF8`, los caracteres no ASCII de la línea de resumen se vieron mal codificados en la terminal; los ficheros escritos no se ven afectados. El test de la CLI fija esa variable al lanzar el proceso (`tests/test_cli.py:17`).

No verificado: los mismos comandos con `python3` y con las carpetas `sortides/...` que propone la documentación, porque en esta tarea las salidas debían quedar fuera del repositorio.

### 5.2 Herramientas HTML

| Herramienta | Cómo se abre | Fuente | Estado |
|---|---|---|---|
| `formulari/index.html` | Directamente en un navegador; sin red ni servidor; guarda un borrador local y descarga/importa un JSON | `MANUAL-CEDIAL.md:282`, `formulari/README.md:3-5` | no verificado en navegador |
| `revisor/index.html` | Directamente en el navegador; carga seis scripts de su carpeta | `revisor/README.md:11`, `revisor/index.html:53-57`, `revisor/index.html:404` | no verificado en navegador |
| `pipeline/index.html` | Fichero HTML local | `MANUAL-CEDIAL.md:295` | no verificado en navegador |
| `index.html` | Página de entrada que enlaza las tres herramientas y la demostración | `index.html:63`, `index.html:69`, `index.html:82`, `index.html:89` | no verificado en navegador |

- El formulario carga dos scripts de `../revisor/` (`formulari/index.html:175-176`): debe abrirse conservando la estructura de carpetas del repo.
- Abierto `index.html` desde la raíz del repo, la demostración no está disponible porque `demo/dades.js` solo existe en el sitio construido (`portal/README.md:34`, `demo/index.html:69`).
- No deben introducirse datos identificativos de pacientes (`MANUAL-CEDIAL.md:291`).
- Motivo de «no verificado»: en esta tarea no se ha abierto ningún navegador. El JavaScript de las tres herramientas sí se ejecutó con `node` dentro de la batería de tests (apartado 6).

### 5.3 Portal

| Comando | Documentado en | Estado | Resultado o motivo |
|---|---|---|---|
| `python portal/construeix.py --sortida <carpeta de salida>/portal-sitio` | `portal/construeix.py:6` | verificado | Imprime `70 fitxers a <carpeta de salida>/portal-sitio`, código 0, unos 4 s; en disco hay 72 ficheros («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0») |
| `python portal/construeix.py` (escribe en `_site/`) | `portal/README.md:30`, `portal/construeix.py:109` | no verificado | Escribiría dentro del repositorio (`_site/` está ignorado: `.gitignore:12`) |
| `python -m http.server 8765 --directory _site` | `portal/README.md:31` | no verificado | La tarea no permite arrancar servidores |
| Abrir `_site/index.html` sin servidor | `portal/README.md:34` | no verificado | No se ha abierto navegador |
| `python portal/expedient_demo.py` | `portal/README.md:48-50` | no verificado | Fuera de los comandos permitidos en esta tarea; su función `executa()` sí corrió durante la construcción (`portal/construeix.py:54`) |

- Los 72 ficheros son los 12 de `PUBLICAT` (`portal/construeix.py:30-43`), 58 generados de `demo/` (`portal/construeix.py:56-67`) y los dos auxiliares `.portal-cedial` y `.nojekyll` (`portal/construeix.py:96-97`); el programa solo cuenta los 70 primeros (`portal/construeix.py:104`, `portal/construeix.py:118`).
- El constructor se niega a escribir sobre el repositorio o sobre una carpeta no vacía que no haya creado él (`portal/construeix.py:71-80`, `portal/construeix.py:92-93`).
- `--versio` toma por defecto los siete primeros caracteres de `GITHUB_SHA` (`portal/construeix.py:110`); en la construcción local el campo `versio` de `demo/dades.js` quedó vacío («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).

## 6. Tests

| Comando | Documentado en | Estado | Resultado o motivo |
|---|---|---|---|
| `python -m unittest discover -s tests -v` | `MANUAL-CEDIAL.md:299-301`, `.github/workflows/tests.yml:36-37` | verificado (una ejecución) | `Ran 195 tests in 99.416s`, `OK`, código 0 («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0») |
| `python tests/actualitza_exemples.py` | `tests/actualitza_exemples.py:1-10`, `motor_cedial/README.md:70` | no verificado | Reescribe ejemplos y salidas dentro del repositorio |

- `node` debe estar en el PATH: ocho ficheros de test lo invocan con `node -e` (`tests/test_escapament_html.py:49`, `tests/test_formulari_respostes.py:92`, `tests/test_formulari_revisor.py:111`, `tests/test_guia_revisor.py:64`, `tests/test_pipeline.py:38`, `tests/test_portal.py:125`, `tests/test_revisor_actors.py:37`, `tests/test_revisor_exportacions.py:122`). No verificado qué ocurre sin `node`.
- Se lanza desde la raíz: varios tests importan `tests.test_m09` como paquete (`tests/test_m10.py:4`, `tests/test_m12.py:6-7`). No verificado desde otro directorio.
- Antes de aceptar un cambio deben ejecutarse todas las pruebas (`MANUAL-CEDIAL.md:303`).
- Inmediatamente después de la ejecución, `git status --short` (también con `--ignored`) no mostraba ningún fichero nuevo: los tests no dejaron residuos en el repositorio. La sesión tenía `PYTHONDONTWRITEBYTECODE=1`, así que esa ejecución no generó `__pycache__/`; si se genera, está ignorado (`.gitignore:2-3`) («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).

El detalle por fichero y el pipeline de CI están en `testing.md`, en esta misma carpeta.

## 7. Discordancias detectadas

No se resuelven aquí; solo se anotan.

1. **Tabla de carpetas del manual incompleta.** `MANUAL-CEDIAL.md:70-79` enumera ocho carpetas; `git ls-files` muestra además `revisor/`, `pipeline/`, `portal/`, `demo/`, `assets/`, `.github/` y dos scripts en la raíz («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).
2. **Ruta absoluta de otra máquina.** El único comando del apartado de requisitos del manual es un `cd` a una ruta absoluta local de quien lo redactó (`MANUAL-CEDIAL.md:231-233`); no es aplicable a otro clon. No se reproduce aquí.
3. **`node` no figura entre los requisitos.** El apartado de requisitos solo cita Python y la biblioteca estándar (`MANUAL-CEDIAL.md:227-229`), pero la batería completa necesita `node` (`MANUAL-CEDIAL.md:303`, `.github/workflows/tests.yml:32-35`).
4. **Carpeta de salida de los ejemplos frente a un test.** La documentación propone salidas dentro de `sortides/MXX/` (`motor_cedial/README.md:12`, `motor_cedial/README.md:46`, `motor_cedial/README.md:87`, `pipeline/index.html:69`), carpeta que no está ignorada por git (`.gitignore:1-20`). `tests/test_exemples.py:21-23` exige que las carpetas `sortides/M*/*/` con `resultat.json` sean exactamente las de `SORTIDES` (`tests/actualitza_exemples.py:31-43`). Deducido de la lectura del código; no verificado por ejecución.
5. **«Un único fichero».** `formulari/README.md:3` dice que el formulario es un único fichero; `formulari/index.html:175-176` carga dos scripts de la carpeta `revisor/`. No verificado en navegador qué ocurre si faltan.
6. **Versiones del motor.** `motor_cedial/README.md:1` y `motor_cedial/__init__.py:2` dicen «0.1.0» y `exemples/M04/README.md:6` dice «motor 0.2.0»; los resultados ejecutados informan `versio_motor` 0.2.0 en M05 (`motor_cedial/m05.py:10`) y 0.3.0 en M04 (`motor_cedial/m04.py:8`) («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). Ese mismo título habla de «M05–M18», mientras que la CLI acepta `M00`–`M18` (`motor_cedial/__main__.py:8`).
7. **Scripts con dependencia externa.** El manual afirma que el prototipo funciona con la biblioteca estándar (`MANUAL-CEDIAL.md:229`); los dos scripts de la raíz importan `docx` (`build_patient_discovery_dictamen.py:4`, `build_veuclin_cat_dictamen.py:4`) y un módulo que se busca en una ruta absoluta ajena al repo (`build_patient_discovery_dictamen.py:17-22`). No se han ejecutado; ningún test, workflow ni documento los referencia.
