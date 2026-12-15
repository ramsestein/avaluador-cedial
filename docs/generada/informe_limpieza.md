# Informe de limpieza global

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Tarea `T-F05-01`; control CT-28 (parte del producto).
> **Describe:** el repositorio en `75224f2` (rama `kodex/arranque-y-cierre`) fuera del incremento I01, y los cambios de esta tarea sobre él: commits `550e07f` (manuales), `bf4b3a3` (pruebas) y `44207d0` (JavaScript sin uso). La limpieza del incremento está en `docs/generada/incrementos/I01/informe_limpieza.md`.
> **Documento de la matriz documental:** n.º 44 (`docs/MATRIZ_DOCUMENTAL.md`).
> **Citas:** `ruta:líneas` @ `75224f2` es el fichero tal como estaba antes de la limpieza; `ruta:líneas` sin commit es el fichero después de ella.

## 1. Alcance

Todo lo que no construyó el incremento I01: `portal/construeix.py`, `portal/obte_pyodide.py`, `portal/expedient_demo.py`, `scripts/`, las páginas (`formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/`), el resto de `tests/`, los documentos de la raíz (`README.md`, `MANUAL-CEDIAL.md`, `GUIA-VALIDACIO.md`), `.env.example`, `pyproject.toml` y la carpeta `assets/`.

Fuera del alcance, por decisión registrada: `motor_cedial/`, `disseny/`, `referencies/`, `exemples/` y `railpack.json` (ADR-003, ADR-004). `formulari/index.html` y `revisor/index.html` los tenía abiertos otra tarea (`T-012`) durante la ejecución; lo encontrado en ellos se quitó después de que esa tarea entrara (§4.3). `tests/test_accessibilitat.py` no se ha tocado.

## 2. Línea base, antes de tocar nada

Medida en una copia limpia de `75224f2` (`git archive`, más el intérprete Pyodide ya verificado). Windows 11, Python 3.12.10, node 24.15.0.

| Comprobación | Resultado |
|---|---|
| `python -m unittest discover -s tests -v` | 534 pruebas, 534 `ok`, 0 saltadas (145,4 s) |
| `python scripts/qualitat.py` (`lint`, `tipus`, `motor`, `duplicacio`) | bien; línea base del motor 57 / 13 / 163 / 12 / 4; 0 bloques repetidos fuera del motor |
| `… js` (en el árbol de trabajo: necesita `git ls-files`) | bien, 18 scripts comprobados |
| `… cobertura` | global 95,0 % (3944 sentencias, 169 sin ejecutar; 1232 ramas, 88 sin tomar) |
| `… dependencies` · `… llicencies` · `… sbom` | sin vulnerabilidades · 43 de 43 · inventario vigente |

Cobertura de los ficheros críticos: `m05` 95,2 % · `m06` 92,4 % · `m07` 97,2 % · `m08` 94,6 % · `m09` 93,9 % · `m10` 97,5 % · `m11` 100 % · `m12` 100 % · `motor_cedial/__main__.py` 97,5 % · `portal/serveix.py` 98,1 %.

## 3. Qué se ha buscado y cómo

| Qué | Cómo | Resultado |
|---|---|---|
| Nombres de Python que nadie lee | Recorrido del árbol sintáctico fuera del motor y búsqueda de cada nombre en HTML, JavaScript y YAML | Ninguno fuera del incremento |
| Importaciones y variables sin uso; supresiones que sobran | `ruff` con la configuración del proyecto (`F`, `RUF100`, `pyproject.toml:27`) | 0. Las tres del motor están anotadas para su próxima versión (`pyproject.toml:41-43`) |
| Código comentado; `TODO`, `FIXME`, `XXX`, `HACK` | `ruff --select ERA001`; búsqueda de texto en Python, JavaScript, HTML, TOML y YAML | 0 y 0 |
| Funciones y constantes de JavaScript sin uso | Cada `function` y cada `const`, `let` o `var` de las 18 fuentes de las páginas, buscado en todas ellas y en las pruebas | 2, quitados (§4.3) |
| Excepciones de configuración que ya no hagan falta | Cada regla exceptuada de `pyproject.toml:40-46`, medida sin la excepción | Todas siguen haciendo falta: en el motor, 142 `E702`, 63 `E701`, 13 `C901`, 12 `PLR0915`, 6 `E401` y 1 `E731`; en `tests/`, 25 `S603`, 13 `S607`, 2 `PLR0915`, 1 `S101`, 1 `C901` y 1 `S311`. Sin la excepción de tipos de `m06`, `mypy` da 1 error |
| Variables de entorno obsoletas | Las diez de `.env.example` frente al código | Las diez se leen (`portal/serveix.py:91-98` @ `75224f2`, `portal/serveix.py:709` @ `75224f2`, `portal/construeix.py:250` @ `75224f2`, y las pruebas) |
| Opciones obsoletas de la línea de órdenes | Lectura de los `argparse` de `portal/` y `scripts/`, y búsqueda de cada opción | 1: `--amb-motor` (§6) |
| Ficheros versionados sin uso, temporales o generados por error | `git ls-tree -r 75224f2` y búsqueda de cada nombre | Ningún temporal ni generado. 4 imágenes sin uso en `assets/` (§6) |
| Ayudantes repetidos entre ficheros de prueba | Comparación del árbol sintáctico de cada función; `pylint --enable=duplicate-code` sobre `tests/` | 12 parejas de funciones iguales y 4 bloques de 8 líneas o más. Tras las dos limpiezas quedan 6 parejas, de 5 líneas o menos, y 2 bloques (§4 y §5) |
| Frases de los manuales que contradicen el código | Lectura entera de `MANUAL-CEDIAL.md`, `README.md`, `GUIA-VALIDACIO.md` y los `README.md` de `portal/`, `revisor/`, `formulari/` y `motor/`, frente al código | 7 corregidas (§4); 5 incompletas, propuestas (§6) |

## 4. Cambios hechos

### 4.1. Documentos que contradecían el código

| # | Dónde | Qué decía | Qué hace el código | Cómo queda |
|---|---|---|---|---|
| G1 | `MANUAL-CEDIAL.md:232` @ `75224f2` | Una orden `cd` con una ruta local que llevaba un nombre de usuario | La ruta no existe fuera del equipo de quien la escribió, y es un dato personal en un fichero publicado | `MANUAL-CEDIAL.md:232-234`: «la carpeta del projecte» y `cd "CARPETA-DEL-PROJECTE"` |
| G2 | `MANUAL-CEDIAL.md:383` @ `75224f2` «No desplega cap servei: tot s’executa al navegador de qui la visita» | Que la aplicación es solo un sitio estático y que el formulario «passa les respostes al revisor» | Hay un servidor que guarda el expediente: `portal/serveix.py:11-25` @ `75224f2`, `portal/README.md:3` @ `75224f2` «a més de servir-lo en desa l’expedient», y es lo que arranca el despliegue (`railpack.json:19` @ `75224f2`) | `MANUAL-CEDIAL.md:387`: el cálculo se hace en el navegador; el servidor sirve las páginas y guarda el expediente en carpetas, y no ejecuta el motor; servida por otro servidor, el expediente se queda en la pestaña |
| G3 | `MANUAL-CEDIAL.md:381` @ `75224f2` «sense convertir encara el prototip en un servei assistencial» | Llama «prototip» a la aplicación | `AGENTS.md:271` @ `75224f2`: las páginas no se presentan como prototipo | `MANUAL-CEDIAL.md:385`: «l’aplicació» |
| G4 | `MANUAL-CEDIAL.md:301` @ `75224f2` «El motor continua sense executar-se al navegador.» | Que el motor no se ejecuta en el navegador | En la aplicación construida, el revisor evalúa M04, M05 y M06 en el navegador (`motor/pont.js:8-10` @ `75224f2`, `motor/pont.js:188-191` @ `75224f2`); el puente solo falta en las páginas abiertas desde el repositorio (`portal/construeix.py:72-78` @ `75224f2`) | `MANUAL-CEDIAL.md:303`: en ese camino el motor se ejecuta por la línea de órdenes; en la aplicación construida, el revisor evalúa M05 y M06 en el navegador |
| G5 | `MANUAL-CEDIAL.md:316` @ `75224f2` «no envia dades a un servei extern» | Cierto para el formulario abierto desde el repositorio; callaba lo que pasa en la aplicación | «Continua al revisor →» guarda las respuestas en la carpeta `formulari` del servidor (`motor/pont.js:157` @ `75224f2`, `motor/expedient.js:32` @ `75224f2`, `portal/README.md:115` @ `75224f2`) | Un párrafo nuevo, `MANUAL-CEDIAL.md:320`, que lo dice |
| G6 | `formulari/README.md:3` @ `75224f2` «no necessita xarxa ni servidor i no envia informació a cap servei» | Lo mismo que G5 | Lo mismo que G5. `revisor/README.md:13` @ `75224f2` ya tenía la aclaración equivalente | Un párrafo nuevo, `formulari/README.md:5` |
| G7 | `revisor/GUIA-EXTRACCIO.md:25-26` @ `75224f2` «La guia cobreix les 178 preguntes» | 178 preguntas y tres hechos derivados en la guía | El diseño tiene 150 preguntas y la guía generada 150 y dos hechos añadidos (`revisor/genera-guia.py:173-187`); la ayuda de `ruo_conflictiu` es la de la pregunta Q23 (`revisor/identitat-m06.js:29` @ `75224f2`) | `revisor/GUIA-EXTRACCIO.md:25-27` |

Los textos nuevos están en catalán, no llaman prototipo, maqueta ni demostración a las páginas y no llevan ninguna ruta de un equipo. Ninguna prueba lee estos documentos.

### 4.2. Ayudantes de prueba repetidos

| # | Qué se ha quitado | Dónde estaba | Por qué es seguro |
|---|---|---|---|
| G8 | `node` y `cli`, repetidos | `tests/test_revisor_objectes_m06.py:240-262` @ `75224f2`, iguales a `tests/test_revisor_antecedents.py:211-233` @ `75224f2` | Son las dos únicas definiciones de `node` y `cli` de `tests/`. El fichero las importa ahora de `tests.test_revisor_antecedents` (`tests/test_revisor_objectes_m06.py:18`), como hacen ya otras pruebas (`tests/test_m12.py:10-11` @ `75224f2`). Sobran tres importaciones (`os`, `subprocess`, `sys`), que se quitan. Las 18 pruebas del fichero dan lo mismo con `discover` y con `python -m unittest tests.test_revisor_objectes_m06` |
| G9 | La lista de los nueve formularios versionados, escrita dos veces | `tests/test_formulari.py:13-24` @ `75224f2` y `tests/test_formulari_revisor.py:16-28` @ `75224f2` | Queda una sola, `question_ids` (`tests/test_formulari.py:11-25`), y `tests/test_formulari_revisor.py:11` la importa. Las 6 y 9 pruebas de los dos ficheros dan lo mismo |

### 4.3. JavaScript sin uso

| # | Qué se ha quitado | Dónde estaba | Por qué es seguro |
|---|---|---|---|
| G10 | La constante `yesNoUnknown` | `formulari/index.html:304` @ `75224f2` «const yesNoUnknown = 'si\|no\|desconegut\|contradictori';» | Una sola aparición, su definición, en las 19 fuentes de las páginas y ninguna en las pruebas (`git grep -n yesNoUnknown`). Commit `44207d0` |
| G11 | La función `renderFacts` | `revisor/index.html:313` @ `75224f2` | Una sola aparición, su definición: la sustituyó `renderStructuredFacts` (`revisor/index.html:315` en `44207d0`). Es la primera parte de `Q-082`; las otras dos (el `onchange` de `revisor/index.html:408` @ `75224f2` y la lectura de matrices de `formulari/index.html:450` @ `75224f2`) no son nombres sin uso y siguen en la pregunta. Commit `44207d0` |

Después de quitarlos, las pruebas que ejecutan el JavaScript de esas páginas siguen en verde: `test_formulari.py` 6, `test_formulari_revisor.py` 9, `test_accessibilitat.py` 23, `test_portal.py` 10, `test_revisor*.py` 54, `test_expedient_navegador.py` 29 y `test_guia_revisor.py` 6; `python scripts/qualitat.py js`: bien, 19 scripts.

Ficheros modificados por esta tarea: `MANUAL-CEDIAL.md`, `formulari/README.md`, `revisor/GUIA-EXTRACCIO.md`, `tests/test_revisor_objectes_m06.py`, `tests/test_formulari.py`, `tests/test_formulari_revisor.py`, `formulari/index.html` y `revisor/index.html`. No se ha borrado ningún fichero ni ninguna prueba, y no cambia ningún contrato público.

## 5. Lo que se ha revisado y se conserva

- **`README.md`, `GUIA-VALIDACIO.md` y `portal/README.md`** no contradicen el código. Los 23 botones y rótulos que cita `GUIA-VALIDACIO.md` existen con ese texto en las páginas (búsqueda literal de cada uno en `75224f2`). «Prototip no aprovat» se conserva donde habla de los resultados: es el modo literal con que el motor marca cada resultado, no una descripción de las páginas.
- **Dependencias.** La aplicación no tiene. Las cinco herramientas de `requirements-dev.in` se usan y los 42 paquetes de `requirements-dev.txt` son ellas o dependencias suyas (detalle en el informe del incremento, §5). No hay nada que quitar del fichero de huellas. Que `pip-tools` no esté fijado es `Q-079`.
- **Ficheros de datos de prueba de M08 y M09** (`tests/test_m08.py:21-38` @ `75224f2`, `tests/test_m09.py:21-38` @ `75224f2`). El bloque coincide, pero cada fichero construye su propia entrada, con otro expediente y otra fecha, y son la red que protege las huellas publicadas del motor: se dejan independientes.
- **`sortides/`** (33 ficheros) no es un resto: la batería comprueba que coincide con lo que el motor calcula hoy.
- **Los seis ayudantes iguales que quedan** tienen entre 2 y 5 líneas (`obre_per_a_la_classe`, un `setUpClass`, `write`, `sha`, `files`, `sha256`), por debajo del umbral.

## 6. Propuestas que no se han hecho

| Propuesta | Evidencia | Por qué no se ha hecho |
|---|---|---|
| Decidir qué se hace con `assets/` | Cuatro imágenes, 7,7 MB: `assets/presentacio-cedial/diorama-arquitectura.png` (1 894 400 bytes), `diorama-controls.png` (2 018 411), `diorama-desplegament.png` (2 162 969) y `assets/trayectoria-profesional/fondo-ecografia-datos.png` (1 650 268). Llegaron en el primer commit (`e475ceb`). `git grep -F` de cada nombre de fichero en `75224f2`: 0 resultados. Las carpetas solo se nombran en `docs/generada/instalacion_y_ejecucion.md:35` @ `75224f2`. No están en la lista de lo que se publica (`portal/construeix.py:44-61` @ `75224f2`). El nombre de la segunda carpeta apunta a material ajeno al producto | El encargo dice que no se borren. Es la parte abierta de `Q-013` (`docs/RESUMEN_PROYECTO.md:473` @ `75224f2`). Borrarlas del árbol no las quita del historial, que es público (R-013) |
| Retirar `--amb-motor` | `portal/construeix.py:259` @ `75224f2` «Ja és el comportament per defecte; es conserva per compatibilitat»; solo se lee para rechazar la combinación con `--sense-motor` (`portal/construeix.py:269-270` @ `75224f2`). `git grep amb-motor` en `75224f2`: solo ese fichero | Cambia la línea de órdenes. `Q-100
` |
| Dejar de llamar «prototip» a la aplicación en la página del expediente sintético | `portal/expedient_demo.py:46-49` @ `75224f2`, usada en `portal/expedient_demo.py:76-78` @ `75224f2` y mostrada por `demo/index.html:142` @ `75224f2` | Es un texto del producto. `Q-101
` |
| Unir dos pruebas que comprueban lo mismo | `tests/test_formulari.py:25-27` @ `75224f2` y `tests/test_formulari_revisor.py:125-128` @ `75224f2` comparan las preguntas de `formulari/index.html` con las del diseño | No se borran pruebas en una limpieza |
| Usar los ayudantes de `tests/servidor_de_prova.py` en `tests/test_desplegament.py` | `tests/test_desplegament.py:121-128` @ `75224f2`, `tests/test_desplegament.py:299-316` @ `75224f2` frente a `tests/servidor_de_prova.py:31-48` @ `75224f2` | Las firmas difieren (puerto frente a servidor) y haría que el fichero solo se pudiera ejecutar con `discover`. Va con la propuesta del informe del incremento, §6 |
| Completar el manual | La tabla de carpetas de `MANUAL-CEDIAL.md:66` @ `75224f2` (§4) no lista `portal/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/`, `scripts/` ni `docs/`; `MANUAL-CEDIAL.md:330` @ `75224f2` habla de «les tres eines HTML»; `MANUAL-CEDIAL.md:571` @ `75224f2` pide copias de seguridad como algo por hacer, y `portal/copia.py` ya existe. `revisor/GUIA-EXTRACCIO.md` no está enlazado desde ningún otro documento del producto | No contradicen el código: están incompletas. Es trabajo de documentación (`T-F11-02`) |

## 7. Después de los cambios

Medido en otra copia limpia: `75224f2` más los ficheros modificados por las tres tareas de limpieza (`T-I01-05`, `T-F05-01` y `T-F05-02`), que se hicieron juntas.

| Comprobación | Antes | Después |
|---|---|---|
| Batería | 534 pruebas, 534 `ok` (145,4 s) | 534 pruebas, 534 `ok` (146,2 s); las mismas 534, una a una, con el mismo resultado |
| `lint` · `tipus` · `motor` · `duplicacio` | bien | bien, con las mismas cifras |
| Cobertura global | 95,0 % (169 sentencias y 88 ramas sin ejecutar) | 95,0 % en la copia limpia (3944 sentencias, 169 sin ejecutar); 95,0 % en el árbol de la rama en `44207d0`, con las catorce tareas (3944 sentencias, 170 sin ejecutar) |
| Cobertura de los diez ficheros críticos | la de §2 | la misma en los diez, con todos los decimales |
| `dependencies` · `llicencies` · `sbom` | bien · 43 de 43 · vigente | bien · 43 de 43 · vigente |
| Parejas de funciones iguales entre ficheros de `tests/` | 12 | 6 |
| Bloques repetidos de 8 líneas o más en `tests/` (`pylint`; no es un umbral) | 4 | 2 |

**Cobertura de `portal/serveix.py`:** da 98,1 % o 98,2 % según la ejecución (98,1 % en la primera medida de la línea base y en `44207d0`; 98,2 % en la segunda medida de la línea base y en la medida después). Una sentencia se ejecuta o no según la ejecución; no se ha investigado cuál. La cobertura global y la de los demás ficheros críticos no cambian.

**En el árbol completo de la rama, en `44207d0` (código congelado):** `python scripts/qualitat.py` completo, todo «bé»: `lint`, `tipus`, `motor`, `duplicacio`, `js` (19 scripts), `cobertura` (545 pruebas, todas bien, 166,0 s; global 95,0 %), `dependencies` (sin vulnerabilidades conocidas), `llicencies` (43 de 43) y `sbom` (vigente).

## 8. Resultado frente a los criterios de aceptación (propuesto)

| Criterio | Estado | Evidencia |
|---|---|---|
| Línea base antes de tocar nada, en verde, con resultados y cobertura | `PENDING` | Propuesto `PASS`. §2 |
| Cada eliminación tiene evidencia de no uso y su justificación | `PENDING` | Propuesto `PASS`. §4 |
| Las dependencias sin uso se eliminan también del lockfile | `PENDING` | `N/A` propuesto: no hay ninguna sin uso (§5) |
| Después, mismo resultado que la línea base y la cobertura no baja | `PENDING` | Propuesto `PASS`. §7 |
| Solo se eliminan tests que probaban código eliminado | `PENDING` | Propuesto `PASS`: no se ha eliminado ninguno (§4) |
| No cambia ningún contrato público sin tarea y aprobación propias | `PENDING` | Propuesto `PASS`: lo que lo cambiaría se ha dejado como propuesta (§6) |

CT-28 queda en `PENDING`: en el producto siguen cuatro ficheros sin uso (`Q-013`), una opción obsoleta (`Q-100
`) y la constante del incremento (`Q-099
`).
