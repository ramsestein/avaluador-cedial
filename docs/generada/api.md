# Contratos de interfaz (API) — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 25 y 26
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

Los nombres de argumentos, claves y mensajes se dejan en catalán, como en el código. La forma de los documentos JSON de entrada y de resultado se describe en «modelo_datos.md», en esta misma carpeta.

## 1. Alcance: no hay API HTTP ni OpenAPI

- El motor es una biblioteca Python con una orden de terminal: solo importa biblioteca estándar, sin módulos de red (`motor_cedial/__main__.py:1-6`, `motor_cedial/m05.py:2-5`), y su README declara que no necesita red, cuenta ni modelo de IA (`motor_cedial/README.md:5`). Los tests evalúan con la creación de sockets bloqueada (`tests/test_m05.py:71-73`).
- Las tres herramientas HTML son ficheros locales que no envían datos: formulario (`formulari/README.md:3`), revisor (`revisor/README.md:11`) y pipeline, que no ejecuta Python y solo compone la orden siguiente (`pipeline/index.html:27`, `pipeline/index.html:69`).
- El portal es un sitio estático; el motor no se ejecuta en él (`portal/README.md:13`). La única mención de un servidor HTTP es la sugerencia de servir `_site` en local con el módulo estándar de Python (`portal/README.md:29-32`).
- Un servicio interno aparece solo como posibilidad futura (`MANUAL-CEDIAL.md:358-369`).
- Rutas HTTP, especificación OpenAPI o Swagger, cliente o servidor de red: No encontrado en el código ni en specs. Las interfaces reales son la CLI del motor (§2), las funciones Python (§3) y la CLI del constructor del portal (§4).

## 2. CLI del motor: `python -m motor_cedial`

Forma general documentada: `python3 -m motor_cedial ENTRADA.json --modul MXX --sortida CARPETA_NOVA` (`MANUAL-CEDIAL.md:237-245`).

### 2.1 Argumentos

| Argumento | Tipo | Obligatorio | Valor por defecto | Fuente |
|---|---|---|---|---|
| `entrada` (posicional) | Ruta de un fichero JSON | Sí | — | `motor_cedial/__main__.py:75` |
| `--modul` | Uno de `M00` … `M18` | No | `M05` | `motor_cedial/__main__.py:8`, `motor_cedial/__main__.py:76` |
| `--sortida` | Ruta de una carpeta que no exista | Sí | — | `motor_cedial/__main__.py:77` |

No se declaran más argumentos que estos tres (`motor_cedial/__main__.py:74-78`). Opción de versión, lectura por la entrada estándar, salida del JSON por la salida estándar o modo de solo validación: No encontrado en el código ni en specs.

### 2.2 Qué hace, en orden

1. Lee el fichero como UTF-8 y lo analiza rechazando claves JSON duplicadas (`motor_cedial/__main__.py:80`, `motor_cedial/__main__.py:10-16`).
2. Importa `motor_cedial.mXX` y llama a `evaluate` y después a `report` (`motor_cedial/__main__.py:18-22`, `motor_cedial/__main__.py:81`).
3. Crea la carpeta de salida, con sus carpetas padre, y falla si ya existe (`motor_cedial/__main__.py:82`).
4. Escribe `entrada.json` y `resultat.json` (JSON con claves ordenadas y sangría de 2) e `informe.md`, en UTF-8 con saltos LF (`motor_cedial/__main__.py:24-25`, `motor_cedial/__main__.py:69-71`, `motor_cedial/__main__.py:83-85`).
5. Imprime dos líneas por la salida estándar (§2.3) y devuelve 0 (`motor_cedial/__main__.py:86-89`, `motor_cedial/__main__.py:93`); el valor devuelto por `main` es el código de salida del proceso (`motor_cedial/__main__.py:95-96`).

Consecuencias del orden:

- La evaluación precede a la creación de la carpeta: con una entrada inválida no se crea nada (`tests/test_cli.py:45-50`).
- Si la carpeta de salida ya existe, aunque esté vacía, la orden termina con código 2 y no escribe en ella (`tests/test_cli.py:41-44`, `motor_cedial/README.md:49`).
- `entrada.json` es la entrada reserializada, no una copia byte a byte (`motor_cedial/__main__.py:83-84`); el test compara su contenido JSON con el original (`tests/test_cli.py:36`).

### 2.3 Salida estándar

| Línea | Formato | Fuente |
|---|---|---|
| 1 | `<estat>: <conclusió> / <règim>. Prototip no aprovat.` | `motor_cedial/__main__.py:87`, `tests/test_cli.py:31` |
| 2 | `Empremta del resultat (sha256): <64 hexadecimales>` | `motor_cedial/__main__.py:89`, `tests/test_cli.py:34` |

La huella de la línea 2 es `digest` del resultado escrito y es el valor que la entrada de un módulo posterior debe declarar en `resultat_mXX_sha256` o `sha_mXX` (`motor_cedial/__main__.py:88`, `tests/test_cli.py:32-37`, `MANUAL-CEDIAL.md:278`). Comprobado al ejecutar `exemples/M05/diagnostic-sintetic.json`: la primera línea fue «resolt: mdsw_propi / MDR. Prototip no aprovat.».

`<conclusió>` y `<règim>` los calcula `summary`:

| Módulos | `<conclusió>` | Fuente |
|---|---|---|
| M00 | Literal `context_fixat` | `motor_cedial/__main__.py:44-45` |
| M01–M04, M14–M17 | Una etiqueta fija si `estat` es el esperado; si no, `pendent/revisió` | `motor_cedial/__main__.py:28-33`, `motor_cedial/__main__.py:46-48` |
| M08, M11, M12 | Etiqueta según un campo booleano del resultado; nulo da `pendent/revisió` | `motor_cedial/__main__.py:35-39`, `motor_cedial/__main__.py:49-51` |
| M07 | `via_producte` o `pendent/no aplicable` | `motor_cedial/__main__.py:52-53` |
| M09 | `ambit_ia` o `pendent/revisió` | `motor_cedial/__main__.py:54-55` |
| M10 | `estat_cribratge` o `pendent/revisió` | `motor_cedial/__main__.py:56-57` |
| M13 | Disparadores unidos con `; `, o `sense_disparador` | `motor_cedial/__main__.py:58-59` |
| M18 | `reavaluacio_requerida` o `seguiment_actiu` | `motor_cedial/__main__.py:60-61` |
| M05, M06 | `qualificacio`, o `classe_proposada`, o `pendent/no aplicable` | `motor_cedial/__main__.py:62-63` |

`<règim>` es el campo `regim` del resultado o, si falta, `base comuna` (M00–M04), `MDR + AI Act` (M14–M18) o `AI Act` (`motor_cedial/__main__.py:64-66`).

### 2.4 Códigos de salida

| Código | Cuándo | Salida de error | Fuente |
|---|---|---|---|
| 0 | La evaluación termina y se escriben los tres ficheros. Un `estat` como `pendent_informacio` o `revisio_experta` también devuelve 0: es un resultado, no un error | — | `motor_cedial/__main__.py:87`, `motor_cedial/__main__.py:93` |
| 2 | `InputError`, `PackageError`, `OSError`, `UnicodeError` o `json.JSONDecodeError` | «No s’ha completat l’avaluació: » seguido del mensaje | `motor_cedial/__main__.py:90-92`, `tests/test_cli.py:42-43`, `tests/test_cli.py:48-49` |
| 2 | Argumentos mal formados (falta `--sortida`, `--modul` fuera de la lista): los rechaza `argparse` con su texto de uso. Comprobado por ejecución | Texto de uso de `argparse` | `motor_cedial/__main__.py:74-78` |
| 1 | Cualquier otra excepción: no se captura y Python muestra la traza. Comprobado por ejecución con `fase` como lista en M01 y con `estat` como lista en M02: la pertenencia a un conjunto lanza `TypeError`, que no está en la lista capturada | Traza de Python | `motor_cedial/__main__.py:90`, `motor_cedial/m01.py:10`, `motor_cedial/m01.py:35`, `motor_cedial/m02.py:11`, `motor_cedial/m02.py:51` |

## 3. API Python

Declaración formal de API pública (lista de exportación, documentación de referencia o garantía de estabilidad): No encontrado en el código ni en specs. El README presenta `evaluate` como función utilizable sin escribir ficheros (`motor_cedial/README.md:95`, `motor_cedial/README.md:117`) y el portal y los tests evalúan del mismo modo a través de `evaluate_module` (`portal/expedient_demo.py:18-20`, `tests/test_exemples.py:17`).

### 3.1 Funciones comunes

| Función | Qué recibe | Qué devuelve | Fuente |
|---|---|---|---|
| `motor_cedial.m05.canonical(value)` | Valor serializable | Texto JSON canónico | `motor_cedial/m05.py:35-36` |
| `motor_cedial.m05.digest(value)` | Valor serializable | SHA-256 hexadecimal del JSON canónico | `motor_cedial/m05.py:38-39` |
| `motor_cedial.m05.require(condition, message)` | Condición y mensaje | Nada; lanza `InputError(message)` si la condición es falsa | `motor_cedial/m05.py:41-43` |
| `motor_cedial.m05.nonempty(value)` | Cualquier valor | `True` si es texto con algún carácter no blanco | `motor_cedial/m05.py:45-46` |
| `motor_cedial.m05.valid_date(value)` | Cualquier valor | `True` si es una fecha ISO exacta | `motor_cedial/m05.py:48-52` |
| `motor_cedial.__main__.evaluate_module(modul, data)` | Código de módulo y entrada | Tupla (resultado, informe), sin escribir ficheros | `motor_cedial/__main__.py:18-22` |
| `motor_cedial.__main__.serialize(value)` | Valor serializable | Texto JSON con claves ordenadas y salto final | `motor_cedial/__main__.py:24-25` |
| `motor_cedial.__main__.summary(modul, result)` | Código de módulo y resultado | Tupla (conclusión, régimen) | `motor_cedial/__main__.py:41-67` |
| `motor_cedial.__main__.no_duplicates(pairs)` | Pares clave-valor de `json.loads` | Diccionario; lanza `InputError` si una clave se repite | `motor_cedial/__main__.py:10-16`, `tests/test_m05.py:155-156` |

### 3.2 Funciones de cada módulo

Todos los módulos exponen las mismas cuatro funciones:

- `load_package(root=ROOT)` comprueba el lock del módulo y devuelve lo que la tabla indica; lanza `PackageError` (`motor_cedial/m05.py:105-125`).
- `validate(…)` no devuelve nada y lanza `InputError` (`motor_cedial/m05.py:54-55`).
- `evaluate(data)` valida, carga el paquete, recalcula los antecedentes si los hay y devuelve el resultado como diccionario, sin escribir ficheros ni mutar la entrada (`motor_cedial/m05.py:127-131`, `motor_cedial/m06.py:155-159`, `motor_cedial/m08.py:89-90`).
- `report(result)` devuelve el informe como texto Markdown (`motor_cedial/m05.py:314`, `motor_cedial/m05.py:340`).

| Mód. | `load_package` devuelve | Firma de `validate` | `evaluate` | `report` |
|---|---|---|---|---|
| M00 | lock (`motor_cedial/m00.py:13`, `motor_cedial/m00.py:25`) | `validate(data)` (`motor_cedial/m00.py:30`) | `motor_cedial/m00.py:37` | `motor_cedial/m00.py:55` |
| M01 | lock (`motor_cedial/m01.py:14`, `motor_cedial/m01.py:24`) | `validate(data)` (`motor_cedial/m01.py:29`) | `motor_cedial/m01.py:46` | `motor_cedial/m01.py:54` |
| M02 | lock (`motor_cedial/m02.py:14`, `motor_cedial/m02.py:26`) | `validate(data)` (`motor_cedial/m02.py:31`) | `motor_cedial/m02.py:68` | `motor_cedial/m02.py:88` |
| M03 | lock, preguntas (`motor_cedial/m03.py:13`, `motor_cedial/m03.py:25`) | `validate(data, questions=None)` (`motor_cedial/m03.py:30`) | `motor_cedial/m03.py:59` | `motor_cedial/m03.py:79` |
| M04 | lock (`motor_cedial/m04.py:14`, `motor_cedial/m04.py:24`) | `validate(data)` (`motor_cedial/m04.py:41`) | `motor_cedial/m04.py:69` | `motor_cedial/m04.py:91` |
| M05 | lock, reglas por id, fuentes (`motor_cedial/m05.py:105`, `motor_cedial/m05.py:125`) | `validate(data)` (`motor_cedial/m05.py:54`) | `motor_cedial/m05.py:127` | `motor_cedial/m05.py:314` |
| M06 | lock, reglas, fuentes, preguntas (`motor_cedial/m06.py:41`, `motor_cedial/m06.py:65`) | `validate(data)` (`motor_cedial/m06.py:70`) | `motor_cedial/m06.py:153` | `motor_cedial/m06.py:377` |
| M07 | lock, tablas, preguntas, fuentes (`motor_cedial/m07.py:15`, `motor_cedial/m07.py:34-35`) | `validate(data, questions)`, con `questions` obligatorio (`motor_cedial/m07.py:40`) | `motor_cedial/m07.py:80` | `motor_cedial/m07.py:193` |
| M08 | lock, reglas, preguntas, fuentes (`motor_cedial/m08.py:23`, `motor_cedial/m08.py:43`) | `validate(data, questions=None)` (`motor_cedial/m08.py:48`) | `motor_cedial/m08.py:88` | `motor_cedial/m08.py:144` |
| M09 | lock, reglas, preguntas, fuentes (`motor_cedial/m09.py:25`, `motor_cedial/m09.py:42`) | `validate(data, questions=None)` (`motor_cedial/m09.py:47`) | `motor_cedial/m09.py:85` | `motor_cedial/m09.py:195` |
| M10 | lock, reglas, fuentes (`motor_cedial/m10.py:11`, `motor_cedial/m10.py:18`) | `validate(data)` (`motor_cedial/m10.py:21`) | `motor_cedial/m10.py:31` | `motor_cedial/m10.py:59` |
| M11 | lock, reglas, preguntas (`motor_cedial/m11.py:17`, `motor_cedial/m11.py:33`) | `validate(data, questions=None)` (`motor_cedial/m11.py:38`) | `motor_cedial/m11.py:93` | `motor_cedial/m11.py:182` |
| M12 | lock, reglas, preguntas (`motor_cedial/m12.py:18`, `motor_cedial/m12.py:34`) | `validate(data, questions=None)` (`motor_cedial/m12.py:39`) | `motor_cedial/m12.py:92` | `motor_cedial/m12.py:177` |
| M13 | lock, reglas, preguntas, fuentes (`motor_cedial/m13.py:20`, `motor_cedial/m13.py:38`) | `validate(data, questions=None)` (`motor_cedial/m13.py:43`) | `motor_cedial/m13.py:89` | `motor_cedial/m13.py:169` |
| M14 | lock, tabla (`motor_cedial/m14.py:8`, `motor_cedial/m14.py:20`) | `validate(data)` (`motor_cedial/m14.py:23`) | `motor_cedial/m14.py:30` | `motor_cedial/m14.py:46` |
| M15 | lock (`motor_cedial/m15.py:12`, `motor_cedial/m15.py:23`) | `validate(data)` (`motor_cedial/m15.py:31`) | `motor_cedial/m15.py:92` | `motor_cedial/m15.py:123` |
| M16 | lock, tabla (`motor_cedial/m16.py:10`, `motor_cedial/m16.py:21`) | `validate(data)` (`motor_cedial/m16.py:24`) | `motor_cedial/m16.py:38` | `motor_cedial/m16.py:59` |
| M17 | lock (`motor_cedial/m17.py:8`, `motor_cedial/m17.py:15`) | `validate(data)` (`motor_cedial/m17.py:18`) | `motor_cedial/m17.py:27` | `motor_cedial/m17.py:32` |
| M18 | lock (`motor_cedial/m18.py:8`, `motor_cedial/m18.py:15`) | `validate(data)` (`motor_cedial/m18.py:26`) | `motor_cedial/m18.py:40` | `motor_cedial/m18.py:50` |

Particularidades:

- Donde `questions` es opcional, `validate` carga el paquete por su cuenta si no se le pasa (`motor_cedial/m03.py:31-32`, `motor_cedial/m08.py:49-50`). M07 no tiene ese valor por defecto; M11 obtiene las preguntas con `m07.load_package()` antes de validar la entrada M07 embebida (`motor_cedial/m11.py:47-48`).
- `evaluate` usa siempre la raíz del propio repositorio; el parámetro `root` de `load_package` solo sirve para comprobar otra copia del árbol (`motor_cedial/m05.py:105-106`, `motor_cedial/m05.py:130`, `tests/test_m05.py:142-153`).
- M05 y M06 validan la entrada antes de cargar el paquete (`motor_cedial/m05.py:129-130`, `motor_cedial/m06.py:155-156`); los demás cargan primero el paquete (`motor_cedial/m00.py:38`, `motor_cedial/m07.py:81-82`). El orden decide qué error aparece si fallan las dos cosas.
- M15 expone además `validate_obligations(obligations)`, que devuelve el conjunto de identificadores, y `verify(obligations, revisions)`, que devuelve filas, carencias y conflictos (`motor_cedial/m15.py:54-63`, `motor_cedial/m15.py:65-90`). M10 construye su resultado con `result(…)` (`motor_cedial/m10.py:56-57`).
- Cada módulo declara `VERSION` como constante y, donde las hay, sus tablas de hechos (por ejemplo `motor_cedial/m05.py:10-27`, `motor_cedial/m17.py:6`); el paquete declara `__version__` (`motor_cedial/__init__.py:2`). Versión mínima de Python: 3.9 (`motor_cedial/README.md:5`); la integración continua prueba 3.9 y 3.12 en Linux y Windows (`.github/workflows/tests.yml:22-26`).

### 3.3 Otras funciones y órdenes del repositorio

| Elemento | Interfaz | Fuente |
|---|---|---|
| `portal.expedient_demo.executa()` | Sin argumentos; ejecuta los 19 módulos y devuelve una lista con módulo, estado, conclusión, régimen, entrada, resultado e informe de cada paso | `portal/expedient_demo.py:104-116`, `portal/expedient_demo.py:210` |
| `python portal/expedient_demo.py` | Imprime una línea por módulo | `portal/expedient_demo.py:213-215` |
| `python revisor/genera-guia.py [--javascript]` | Imprime por la salida estándar la guía del revisor en JSON o, con la opción, como asignación a `window.CEDIAL_REVIEW_GUIDE`; no sobrescribe ficheros | `revisor/genera-guia.py:1`, `revisor/genera-guia.py:127-133` |
| `python tests/actualitza_exemples.py` | Sin argumentos; recalcula las huellas de `exemples/` y regenera `sortides/` | `tests/actualitza_exemples.py:1-10`, `tests/actualitza_exemples.py:93-109` |
| `build_patient_discovery_dictamen.py`, `build_veuclin_cat_dictamen.py` | Sin argumentos; escriben un DOCX en una ruta absoluta fija. Requieren el paquete externo `docx` y un módulo auxiliar situado fuera del repositorio; no forman parte del motor | `build_patient_discovery_dictamen.py:4`, `build_patient_discovery_dictamen.py:13-22`, `build_patient_discovery_dictamen.py:784-785`, `build_veuclin_cat_dictamen.py:14-16` |
| Objetos globales de las herramientas HTML | `window.CEDIAL_PIPELINE`, `window.CEDIAL_ACTORS` y `window.CEDIAL_DEMO` | `pipeline/index.html:93`, `revisor/actors-rols.js:38`, `portal/construeix.py:65-67` |

## 4. `portal/construeix.py`

| Argumento | Obligatorio | Valor por defecto | Fuente |
|---|---|---|---|
| `--sortida` | No | `_site/` en la raíz del repositorio | `portal/construeix.py:109` |
| `--versio` | No | Los 7 primeros caracteres de la variable de entorno `GITHUB_SHA`, o cadena vacía | `portal/construeix.py:110-111` |

Qué genera en la carpeta de salida:

| Fichero | Origen | Fuente |
|---|---|---|
| `.portal-cedial` | Marca de carpeta escrita por el programa | `portal/construeix.py:45`, `portal/construeix.py:96` |
| `.nojekyll` | Fichero vacío | `portal/construeix.py:97` |
| Los 12 ficheros de `PUBLICAT` | Copia byte a byte del repositorio | `portal/construeix.py:30-43`, `portal/construeix.py:98-101` |
| `demo/MXX/entrada.json`, `resultat.json`, `informe.md` por módulo | Ejecución del motor sobre el expediente sintético | `portal/construeix.py:52-60` |
| `demo/dades.js` | Asignación a `window.CEDIAL_DEMO` con versión, expediente, unidad y resumen por módulo | `portal/construeix.py:61-67` |

Comportamiento:

- Imprime `<n> fitxers a <sortida>` y devuelve 0 (`portal/construeix.py:118-119`).
- Ante `ErrorPortal` imprime «No s’ha construït el portal: » con el mensaje por la salida de error y devuelve 2 (`portal/construeix.py:113-117`). No captura otras excepciones.
- Calcula la demostración antes de tocar la salida (`portal/construeix.py:94`), se niega a escribir sobre el repositorio o una carpeta que lo contenga (`portal/construeix.py:92-93`) y solo vacía una carpeta no vacía si lleva su marca (`portal/construeix.py:73-79`); un test lo comprueba (`tests/test_portal.py:111-121`).
- La función `construeix(sortida, versio='')` devuelve la lista ordenada de rutas publicadas (`portal/construeix.py:89-104`).
- La integración continua lo ejecuta con `--sortida _site` (`.github/workflows/portal.yml:31-32`).

## 5. Catálogo de errores

**Códigos de error identificables (`error_code`): No encontrado en el código ni en specs.** Los errores son excepciones con un mensaje de texto libre en catalán; no hay objeto de error estructurado, identificador de correlación ni registro de errores. Lo único distinguible por programa es la clase de la excepción y el código de salida (§2.4).

### 5.1 Clases de excepción

| Clase | Base | Uso | Fuente |
|---|---|---|---|
| `InputError` | `ValueError` | Entrada inválida. La lanzan `require`, el cargador de claves duplicadas y M06 de forma directa | `motor_cedial/m05.py:29-30`, `motor_cedial/m05.py:41-43`, `motor_cedial/__main__.py:14`, `motor_cedial/m06.py:316` |
| `PackageError` | `ValueError` | Paquete de reglas incompatible, incompleto, modificado o ilegible | `motor_cedial/m05.py:32-33`, `motor_cedial/m05.py:108-123` |
| `ErrorPortal` | `Exception` | Carpeta de salida del portal no admisible | `portal/construeix.py:48-49` |
| `Error` (JavaScript) | — | Importación o exportación rechazada en las herramientas HTML; se muestra en pantalla | `formulari/index.html:438-439`, `revisor/index.html:292`, `pipeline/index.html:72` |

Como las dos clases del motor heredan de `ValueError`, los tests las capturan juntas (`tests/test_exemples.py:18`).

### 5.2 Lectura y análisis del fichero (CLI)

Todos salen por la salida de error tras el prefijo «No s’ha completat l’avaluació: » y con código 2 (`motor_cedial/__main__.py:90-92`).

| Causa | Mensaje | Fuente |
|---|---|---|
| Clave JSON duplicada | «Clau JSON duplicada: » y la clave | `motor_cedial/__main__.py:14`, `tests/test_cli.py:46-49` |
| JSON mal formado | Texto de `json.JSONDecodeError` de la biblioteca estándar | `motor_cedial/__main__.py:80`, `motor_cedial/__main__.py:90` |
| Fichero inexistente, ilegible o no UTF-8 | Texto de `OSError` o `UnicodeError` del sistema | `motor_cedial/__main__.py:80`, `motor_cedial/__main__.py:90` |
| La carpeta de salida ya existe | Texto de `OSError` del sistema | `motor_cedial/__main__.py:82`, `tests/test_cli.py:41-43` |

### 5.3 Estructura raíz, cabecera y listas (`InputError`)

La lista completa de cada módulo está en el rango citado; se dan los mensajes más frecuentes.

| Mód. | Mensajes | Fuente |
|---|---|---|
| M00 | «M00: camps arrel invàlids.», «M00: capçalera invàlida.» | `motor_cedial/m00.py:31-34` |
| M01 | «M01: camps arrel invàlids.», «M01: capçalera invàlida.», «M01: unitat invàlida.», «M01: fase o sol·licitant invàlid.», «M01: evidència invàlida o duplicada.» | `motor_cedial/m01.py:31-42` |
| M02 | «M02: camps arrel invàlids.», «M02: capçalera invàlida.», «M02: evidència invàlida o duplicada.», «M02: fets invàlids.» | `motor_cedial/m02.py:33-46` |
| M03 | «M03: camps arrel invàlids.», «M03: classificació prèvia invàlida.», «M03: unitat prèvia invàlida.», «M03: fet desconegut.» | `motor_cedial/m03.py:34-47` |
| M04 | «M04: camps arrel invàlids.», «M04: actor invàlid o duplicat.», «M04: rol invàlid per al règim.», «M04: rol duplicat.», «M04: rol verificat sense evidència sustentadora.» | `motor_cedial/m04.py:44-66` |
| M05 | «L’entrada ha de ser un objecte JSON.», «Camp arrel desconegut.», «schema_version ha de ser 2.0.», «Data d’avaluació ISO requerida.», «Falta unitat.», «Fets absents o amb noms desconeguts.», «Context invàlid.», «Qualificació prèvia invàlida.» | `motor_cedial/m05.py:55-71`, `motor_cedial/m05.py:87-103` |
| M06 | «M06: camps arrel absents o desconeguts.», «Esquema o expedient invàlid.», «Data M06 invàlida.», «Unitat M06 invàlida.», «Fets M06 desconeguts.», «Cribratge: regla desconeguda.», «M06 només classifica sota MDR.» | `motor_cedial/m06.py:73-91`, `motor_cedial/m06.py:126-150`, `motor_cedial/m06.py:316` |
| M07 | «Camps M07 absents o desconeguts.», «Esquema/expedient M07 invàlid.», «Data M07 invàlida.», «Fets M07 desconeguts.», «Resultat M06 no admès.» | `motor_cedial/m07.py:43-61`, `motor_cedial/m07.py:125` |
| M08 | «M08: camps arrel absents o desconeguts.», «M08: esquema o expedient invàlid.», «M08: perfil de model invàlid.», «M08: ID de model duplicat.» | `motor_cedial/m08.py:52-62`, `motor_cedial/m08.py:76-84` |
| M09 | «M09: camps arrel absents o desconeguts.», «M09: esquema o expedient invàlid.», «M09: fet desconegut.» | `motor_cedial/m09.py:52-67` |
| M10 | «M10: camps arrel invàlids.», «M10: capçalera invàlida.», «M10: fet desconegut.» | `motor_cedial/m10.py:22-26` |
| M11 | «M11: camps arrel absents o desconeguts.», «M11: capçalera invàlida.», «M11: fet desconegut.» | `motor_cedial/m11.py:44-69` |
| M12 | «M12: camps arrel absents o desconeguts.», «M12: capçalera invàlida.», «M12: fet desconegut.» | `motor_cedial/m12.py:44-67` |
| M13 | «M13: camps arrel absents o desconeguts.», «M13: capçalera invàlida.», «M13: fet desconegut.» | `motor_cedial/m13.py:48-69` |
| M14 | «M14: camps arrel invàlids.», «M14: capçalera invàlida.», «M14: unitat invàlida.», «M14: antecedents invàlids.», «M14: fase o paquet invàlid.» | `motor_cedial/m14.py:25-28` |
| M15 | «M15: camps arrel invàlids.», «M15: capçalera o unitat invàlida.», «M15: revisió incompleta o inconsistent.», «M15: derivació invàlida.», «M15: obligació invàlida.» | `motor_cedial/m15.py:33-52`, `motor_cedial/m15.py:56-61` |
| M16 | «M16: camps arrel invàlids.», «M16: capçalera o unitat invàlida.», «M16: resultats, bloquejos o seguiment invàlids.», «M16: paquet » + clave + « invàlid.» | `motor_cedial/m16.py:26-36` |
| M17 | «M17: camps arrel invàlids.», «M17: capçalera invàlida.», «M17: deliberació o participants invàlids.», «M17: decisió invàlida.», «M17: decisió adoptada incompleta.» | `motor_cedial/m17.py:20-25` |
| M18 | «M18: camps arrel invàlids.», «M18: capçalera invàlida.», «M18: decisió M17 invàlida.», «M18: condició invàlida.», «M18: incident invàlid.», «M18: canvi invàlid.», «M18: font nova invàlida.» | `motor_cedial/m18.py:19-38` |

### 5.4 Observaciones de hechos (`InputError`)

El mensaje empieza por el nombre del hecho, salvo en M10, que usa mensajes genéricos (`motor_cedial/m10.py:28-29`).

| Causa | Mensaje (tras el nombre del hecho) | Fuente |
|---|---|---|
| No es un objeto o tiene claves no admitidas | «observació requerida.», «camp desconegut.» u «observació invàlida.» | `motor_cedial/m05.py:73-74`, `motor_cedial/m02.py:48-49`, `motor_cedial/m06.py:96` |
| `estat` fuera de los admitidos | «estat invàlid.» | `motor_cedial/m05.py:76`, `motor_cedial/m06.py:97`, `motor_cedial/m07.py:64` |
| Valor de tipo o dominio incorrecto | «valor invàlid.» | `motor_cedial/m05.py:79`, `motor_cedial/m06.py:100`, `motor_cedial/m08.py:68` |
| `desconegut` con valor | «desconegut requereix valor nul.» o «desconegut requereix null.» | `motor_cedial/m05.py:80`, `motor_cedial/m06.py:101` |
| Evidencia enlazada que no existe | «evidència inexistent.» | `motor_cedial/m05.py:82`, `motor_cedial/m06.py:103` |
| Hecho `verificat` incompleto | «un fet verificat necessita valor i evidència.», «revisor i justificació obligatoris.», «verificació incompleta.», «revisió incompleta.» | `motor_cedial/m05.py:84-85`, `motor_cedial/m02.py:63-65`, `motor_cedial/m07.py:76-77`, `motor_cedial/m09.py:81-82` |
| Fecha de revisión inválida o posterior a la evaluación | «data de revisió invàlida o posterior a l’avaluació.», «data de revisió invàlida.», «data invàlida.» | `motor_cedial/m05.py:86`, `motor_cedial/m06.py:120-121`, `motor_cedial/m07.py:74-75` |
| Fila de cribado derivada mal formada (M06) | «derivació incompleta.», «una derivació no pot aparentar revisió humana.», «derivació d’abast no vàlida.», «derivació de fets no vàlida.» | `motor_cedial/m06.py:104-116` |
| Revisión de actor o de rol (M04) | Prefijo `actor.<id>` o `rol.<n>` y «revisió invàlida.», «estat invàlid.», «revisió incompleta.» | `motor_cedial/m04.py:29-38`, `motor_cedial/m04.py:58`, `motor_cedial/m04.py:65` |

### 5.5 Antecedentes, huellas y fechas (`InputError`)

Además de estos mensajes, una entrada embebida inválida produce el mensaje del validador del módulo antecedente (`motor_cedial/m06.py:77`, `motor_cedial/m11.py:47-50`).

| Mód. | Huella mal formada | Fecha anterior al antecedente | Huella distinta del resultado recalculado | Fuente |
|---|---|---|---|---|
| M06 | «Empremta M05 invàlida.» | «M06 no pot precedir M05.» | «L’empremta no correspon al resultat M05 recalculat.» | `motor_cedial/m06.py:78`, `motor_cedial/m06.py:83`, `motor_cedial/m06.py:158` |
| M07 | «Empremta M06 invàlida.» | «M07 no pot precedir M06.» | «Empremta M06 diferent del resultat recalculat.» | `motor_cedial/m07.py:47`, `motor_cedial/m07.py:52`, `motor_cedial/m07.py:84` |
| M09 | «M09: empremta M08 invàlida.» | «M09 no pot precedir M08.» | «M09: empremta M08 diferent del resultat recalculat.» | `motor_cedial/m09.py:56`, `motor_cedial/m09.py:60`, `motor_cedial/m09.py:89` |
| M10 | «M10: empremta M09 invàlida.» | «M10 no pot precedir M09.» (y «M10: unitat diferent de M09.») | «M10: empremta M09 diferent.» | `motor_cedial/m10.py:23-24`, `motor_cedial/m10.py:32` |
| M11 | «M11: empremta invàlida.» | «M11 no pot precedir un mòdul antecedent.» | «M11: cadena d’antecedents alterada.» | `motor_cedial/m11.py:51-59`, `motor_cedial/m11.py:99-100` |
| M12 | «M12: empremta invàlida.» | «M12 no pot precedir un mòdul antecedent.» | «M12: cadena d’antecedents alterada.» | `motor_cedial/m12.py:49-57`, `motor_cedial/m12.py:97-98` |
| M13 | «M13: empremta invàlida.» | «M13 no pot precedir un antecedent.» | «M13: cadena d’antecedents alterada.» | `motor_cedial/m13.py:52-60`, `motor_cedial/m13.py:94-95` |
| M15 | «M15: empremta M14 invàlida.» | «M15 no pot precedir M14.» | «M15: empremta M14 diferent del resultat recalculat.» (y «M15: revisió d’una obligació que no és a la matriu M14.») | `motor_cedial/m15.py:36-38`, `motor_cedial/m15.py:95`, `motor_cedial/m15.py:105` |
| M16 | «M16: empremta M15 invàlida.» | «M16 no pot precedir M15.» | «M16: empremta M15 diferent del resultat recalculat.» (y «M16: resultats invàlids; M15 s’aporta a entrada_m15.») | `motor_cedial/m16.py:30-33`, `motor_cedial/m16.py:41` |

### 5.6 Paquete de reglas (`PackageError`)

| Causa | Mensaje | Fuente |
|---|---|---|
| Versión o módulo del lock distintos de los del código | «Versió de paquet M05 incompatible.»; en otros módulos «Paquet MXX incompatible.» | `motor_cedial/m05.py:108-109`, `motor_cedial/m00.py:17`, `motor_cedial/m06.py:44-45` |
| El inventario del lock no coincide con el exigido | «Inventari de paquet M05 incomplet o duplicat.»; «Inventari MXX incomplet.» | `motor_cedial/m05.py:116-117`, `motor_cedial/m00.py:19`, `motor_cedial/m06.py:55-56` |
| Fichero ausente o fuera de la raíz | «Font/fitxer absent o fora del paquet: » y la ruta; «Fitxer absent o fora del paquet: » | `motor_cedial/m05.py:120-121`, `motor_cedial/m06.py:59-60` |
| Huella de un fichero distinta de la fijada | «El paquet ha canviat; cal revisió i nou versionat: » y la ruta; «Paquet MXX modificat: » y la ruta | `motor_cedial/m05.py:122-123`, `motor_cedial/m00.py:22-24`, `motor_cedial/m06.py:61-62` |
| Tabla de aprobaciones mal formada | «Taula M14 invàlida.», «Taula M16 invàlida: » y la clave | `motor_cedial/m14.py:18-19`, `motor_cedial/m16.py:19-20` |
| Error de lectura o de formato del lock o de sus tablas | Envoltorio «No es pot llegir MXX: » (o «No es pot llegir el paquet MXX: ») y la causa original | `motor_cedial/m00.py:26-27`, `motor_cedial/m06.py:66-67`, `motor_cedial/m07.py:36-37` |

Los módulos que comprueban el lock con `require` (M00–M04 y M09–M18) entregan los mensajes internos dentro del envoltorio de la última fila, porque este captura `InputError` (`motor_cedial/m00.py:17-27`, `motor_cedial/m09.py:43-44`). M05, M06, M07 y M08 lanzan `PackageError` de forma directa y esos mensajes llegan sin envoltorio (`motor_cedial/m05.py:109`, `motor_cedial/m06.py:45`, `motor_cedial/m07.py:27`, `motor_cedial/m08.py:27`). El `load_package` de M05 no captura ninguna excepción (`motor_cedial/m05.py:105-125`).

### 5.7 Constructor del portal (`ErrorPortal`)

| Causa | Mensaje | Fuente |
|---|---|---|
| La salida existe y no es una carpeta | La ruta y « no és una carpeta.» | `portal/construeix.py:74-75` |
| La salida no está vacía y no lleva la marca | La ruta y « no és buida i no l’ha escrit aquest programa; no s’esborra.» | `portal/construeix.py:76-78` |
| La salida es el repositorio o lo contiene | «La sortida no pot ser el repositori ni una carpeta que el contingui.» | `portal/construeix.py:92-93` |

### 5.8 Herramientas HTML

| Herramienta | Causa | Mensaje | Fuente |
|---|---|---|---|
| Formulario | El fichero importado no es de este formato o no tiene su estructura | «El fitxer no és un expedient d’aquest formulari.», «El fitxer no té l’estructura d’un expedient d’aquest formulari.», mostrados tras «No s’ha pogut importar el fitxer: » | `formulari/index.html:438-439`, `formulari/index.html:461` |
| Revisor | El fichero no contiene un objeto; exportación M06 sin entrada M06 con antecedente y huella; fecha anterior a M05 | «el fitxer no conté un objecte JSON d’un expedient.», «Per exportar M06, carrega una entrada M06-2.0 amb l’entrada M05 i la seva empremta.», «La data M06 ha de ser vàlida i no anterior a M05.» | `revisor/index.html:292`, `revisor/index.html:302-308` |
| Revisor | Exportación con errores de validación o sin fichero cargado | «No es pot exportar: » y la lista de errores; «Primer has de carregar un JSON.» | `revisor/index.html:337`, `revisor/actors-rols.js:30-34` |
| Pipeline | El fichero no es un objeto, o es un registro del revisor o un formulario | «el fitxer no conté un objecte JSON d’un resultat o d’una entrada del motor.» y avisos en pantalla | `pipeline/index.html:72`, `pipeline/index.html:77` |

### 5.9 Resultados que no son errores

Los nombres que aparecen en `preguntes_pendents`, `mancances` o `bloquejos` (por ejemplo `unitat_o_expedient`, `data_fora_cobertura`, `M06`) identifican qué falta o qué entra en conflicto dentro de un resultado válido; no son códigos de error y la CLI devuelve 0 (`motor_cedial/m07.py:110-111`, `motor_cedial/m07.py:126-127`, `motor_cedial/m07.py:180-181`, `motor_cedial/__main__.py:93`).

## 6. Validación de entradas, autenticación, autorización y versionado

| Aspecto | Lo que hay | Fuente |
|---|---|---|
| Validación de entradas | Toda evaluación valida antes de calcular; las entradas embebidas se validan con el validador de su módulo; la CLI añade el rechazo de claves duplicadas y la lista cerrada de módulos | `motor_cedial/m05.py:129`, `motor_cedial/m06.py:77`, `motor_cedial/__main__.py:76`, `motor_cedial/__main__.py:80` |
| Validación previa en el revisor | Antes de exportar comprueba tipos, estados, referencias de evidencia y metadatos de los hechos verificados; para los módulos distintos de M05 hay que completar los antecedentes y comprobar el contrato correspondiente | `revisor/README.md:19-20`, `revisor/index.html:304-305`, `revisor/index.html:337` |
| Autenticación | No encontrado en el código ni en specs. El contrato advierte de que el estado `verificat` no autentica al revisor y de que hace falta integrar control de acceso antes de un uso institucional; el resultado lo repite en sus límites | `motor_cedial/contracte-entrada.md:32`, `motor_cedial/m05.py:311`, `MANUAL-CEDIAL.md:291` |
| Autorización por rol | No encontrado en el código ni en specs. El manual la lista como requisito previo a un despliegue institucional | `MANUAL-CEDIAL.md:536-539` |
| Permisos de la integración continua | Los flujos declaran `contents: read`; el trabajo de publicación añade escritura en Pages | `.github/workflows/tests.yml:8-9`, `.github/workflows/portal.yml:9-10`, `.github/workflows/portal.yml:59-61` |
| Límite de peticiones, CORS, sesiones | No aplican: no hay servicio de red (§1) | `motor_cedial/README.md:5` |
| Versionado de las entradas | `schema_version` exacto por módulo; otro valor se rechaza | `motor_cedial/m05.py:57`, `motor_cedial/m07.py:44`, `motor_cedial/m15.py:34` |
| Versionado de los resultados | `versio_motor` y las tres huellas de `reproduccio`; como incluyen la huella del código, cualquier cambio de código cambia la huella del resultado y obliga a recalcular las que declaran los módulos posteriores | `motor_cedial/m05.py:295`, `motor_cedial/m05.py:307-309`, `tests/actualitza_exemples.py:7-9` |
| Versionado de la CLI | Opción de versión o versión propia de la CLI: No encontrado en el código ni en specs. El paquete declara `__version__` | `motor_cedial/__init__.py:2` |
| Política de compatibilidad y de retirada | No encontrado en el código ni en specs. El manual solo da una regla práctica de incremento de versión | `MANUAL-CEDIAL.md:466-472` |

## 7. Discordancias detectadas

1. **`schema_version` de M07.** El contrato indica `M07-1.0` (`motor_cedial/contracte-m07.md:1`, `motor_cedial/contracte-m07.md:5`); el validador exige `M07-2.0` (`motor_cedial/m07.py:44`). Comprobado por ejecución: la CLI rechaza una entrada `M07-1.0` con código 2.
2. **Tipos erróneos (caso no descrito, no contradicción literal).** El contrato de M05 dice que los tipos erróneos se rechazan (`motor_cedial/contracte-entrada.md:15`) y el de M02 enumera los estados admitidos (`motor_cedial/contracte-m02.md:5`). En M01 y M02, comprobado por ejecución, una lista donde se espera un texto no produce `InputError`: la pertenencia a un conjunto lanza un `TypeError` que la CLI no captura, con traza y código de salida 1 (`motor_cedial/m01.py:35`, `motor_cedial/m02.py:51`, `motor_cedial/__main__.py:90`). No se ha comprobado en qué otros módulos ocurre.
3. **Observaciones de M10.** El contrato remite al contrato de M09 (`motor_cedial/contracte-m10.md:5`), pero el validador de M10 no exige que `revisor` y `justificacio` no estén vacíos ni valida `data_revisio` fuera de los hechos verificados, a diferencia de M09 (`motor_cedial/m10.py:28-29`, `motor_cedial/m09.py:76-80`). Además M10 no comprueba que la huella sea hexadecimal (`motor_cedial/m10.py:24`) como hacen los demás (`motor_cedial/m09.py:60`).
4. **Claves duplicadas.** El contrato de M05 dice que las claves duplicadas se rechazan (`motor_cedial/contracte-entrada.md:15`); eso solo ocurre al cargar el fichero con la CLI (`motor_cedial/__main__.py:80`). Las funciones `validate` y `evaluate` reciben un diccionario ya construido y no pueden detectarlo (`motor_cedial/m05.py:54-56`).
5. **Otras diferencias de forma de datos** (claves de las observaciones de M02, lista `models` de M08, enumeración de estados de M09 y M10, borrador en `localStorage`) se detallan en la sección de discordancias de «modelo_datos.md».

## 8. No verificado

- No se ha ejecutado la batería de tests ni las herramientas HTML en un navegador; los mensajes de §5.8 proceden de la lectura del código.
- Los códigos de salida 2 de `argparse` y 1 de las excepciones no capturadas se han observado ejecutando la CLI en Windows; no se han probado otras versiones de Python ni otros sistemas. No se ha ejecutado `portal/construeix.py`, `revisor/genera-guia.py`, `tests/actualitza_exemples.py` ni los scripts `build_*`: su interfaz se describe a partir del código.
