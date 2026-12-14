# Informe de revisión de código

> **Tarea:** `T-F07-06` · **Control:** CT-51 · **Prompt:** 08 de `docs/basic_specs/BIBLIOTECA_PROMPTS.md`.
> **Estado:** propuesta del agente, pendiente de la aprobación del responsable técnico. Reescribe por completo el borrador anterior (`0e73312`), que describía el repositorio de octubre y diciembre de 2026 sin código nuevo.
> **Commit revisado:** `5c089f8` (código congelado; último cambio de código `44207d0`). Las citas son `ruta:líneas @ 5c089f8`.
> **Segunda ejecución (2026-12-15):** corrige los hallazgos AU-08 y AU-10 de `docs/auditorias/T-F07-07.md` (`:127`, `:134`): el registro de excepciones existe y se enlaza (H-05, §4.5, §7); H-09 ya no dice que no haya línea del registro; la función de escapado está copiada seis veces, no cuatro (H-19). No se ha vuelto a leer el código ni a medir nada: el resto de lo escrito sigue como estaba. AU-04 (H-01 fuera de la revisión de seguridad) no se corrige aquí: es de `revision_seguridad.md` y del modelo de amenazas.
> **Qué es:** una revisión humana asistida de lo que hay **fuera del motor** (`portal/`, `scripts/`, `revisor/genera-guia.py`, el JavaScript de las páginas y `.github/workflows/`), comparada con `docs/generada/reglas_desarrollo.md` y `AGENTS.md` §6–§12, más el estado del proceso de revisión (PR, revisores, cambios sensibles). **No se ha arreglado nada:** el código está congelado y lo que hay que corregir se propone como tarea de corrección o como pregunta.

## 1. Lectura de conjunto

**La revisión de personas no existe todavía, y eso es lo principal de este informe.** El responsable técnico es una sola persona (`ramsestein`, siete roles; riesgo R-010, `Q-018`). El Estándar §7.6 pide la revisión de otra persona en los cambios sensibles (autenticación, autorización, datos, secretos, infraestructura y CI). Hay **18 logs** que marcan «cambio sensible» (§6.3) y ninguno tiene esa segunda revisión. Este informe es una revisión hecha por un agente de IA y **no la sustituye**: el Estándar §8 exige que la revisión incluya el código generado por IA y la hace una persona. Por eso CT-51 queda `PENDING`, sin «Propuesto `PASS`».

Sobre el código, el resultado es mejor que el del proceso: no hay hallazgos de severidad alta; hay **3 de severidad media** (un flujo que puede enviar secretos de CI a una dirección arbitraria, un servidor que arranca abierto en una red si faltan dos variables, y una herramienta que envía una credencial por `http://`), y el resto son bajos o informativos. El código del servidor y de las herramientas de operación (`portal/serveix.py`, `portal/copia.py`, `portal/fum.py`, `portal/auditoria.py`) es cuidadoso: entradas validadas con listas cerradas, errores con código del catálogo y sin detalles internos, y comentarios que explican el porqué.

| Severidad propuesta | N.º | Hallazgos |
|---|---|---|
| Alta | 0 | — |
| Media | 3 | H-01, H-02, H-03 |
| Baja | 14 | H-04 … H-17 |
| Informativa | 4 | H-18 … H-21 |

## 2. Alcance, método y límites

**Leído línea a línea:** `portal/serveix.py` (1254 líneas), `portal/auditoria.py`, `portal/copia.py`, `portal/obte_pyodide.py`, `portal/construeix.py`, `scripts/sbom.py` y los cinco flujos de `.github/workflows/`. **Leído en parte:** `portal/fum.py` (líneas 40-370 y 440-606; no 370-440), `scripts/qualitat.py` (todo salvo la cabecera, las líneas 1-59), `revisor/genera-guia.py` (el código; los diccionarios de datos solo por muestreo). **No leído línea a línea:** `portal/expedient_demo.py` (solo medido), `portal/circuit-sense-motor.html` y el JavaScript de las páginas (`formulari/`, `revisor/`, `pipeline/`, `demo/`, `motor/`, 4631 líneas con `index.html`): para el JavaScript se hizo una búsqueda de sumideros (`innerHTML`, `insertAdjacentHTML`, `eval`, `new Function`, `document.write`, `localStorage`, `fetch`), se comprobó el escapado de cada interpolación en una línea con `innerHTML` mediante un guion, y se leyeron `motor/treballador.mjs` y partes de `motor/expedient.js` y `motor/pont.js`. **Fuera de alcance:** `motor_cedial/` (ADR-004) y `tests/`, salvo para contar excepciones.

**Mediciones objetivas** (órdenes literales; `<venv>` es la carpeta de herramientas):

```text
$ <venv>/ruff check --isolated --select E501 --line-length 120 portal scripts revisor/genera-guia.py
... portal\serveix.py:1187:121 (121 > 120) y 61 líneas de revisor\genera-guia.py       Found 62 errors.
$ <venv>/ruff check --isolated --select ANN --target-version py39 portal scripts revisor/genera-guia.py --statistics
193 ANN001 · 104 ANN201 · 7 ANN204 · 5 ANN401 · 4 ANN202 · 2 ANN205 · 2 ANN002 · 2 ANN003    Found 319 errors.
   (ANN001+ANN201+ANN204 por fichero: serveix.py 191 · auditoria.py 36 · obte_pyodide.py 25 · construeix.py 24 ·
    genera-guia.py 17 · expedient_demo.py 11 · copia.py 0 · fum.py 0 · scripts/ 0)
$ <venv>/ruff check --isolated --select C901 --config 'lint.mccabe.max-complexity = 10' portal scripts revisor/genera-guia.py
portal\serveix.py:1026 respon (12) · portal\serveix.py:1097 canvia (12)                      Found 2 errors.
$ <venv>/ruff check --isolated --select PLR0915 --config 'lint.pylint.max-statements = 35' portal scripts revisor/genera-guia.py
portal\expedient_demo.py:151 (44) · portal\serveix.py:1097 (37)                              Found 2 errors.
$ <venv>/ruff check --isolated --select BLE,ERA,T20 portal scripts revisor/genera-guia.py
BLE001: portal\serveix.py:807 (comentado) · T201: 33 `print` en herramientas de línea de órdenes   Found 35 errors.
```

Y, con el proyecto: `python scripts/qualitat.py lint` pasa (`== lint: bé`, 320 ficheros con formato correcto); complejidad máxima de una función fuera del motor: 12 (límite 15); sentencias máximas: 44 (límite 50). Cumplen los umbrales de `reglas_desarrollo.md` §7. La batería (545 pruebas) y `qualitat.py` completo los ejecutó quien coordina (`44207d0`); no se repiten aquí.

## 3. Marco de comparación

`docs/generada/reglas_desarrollo.md` §3 (test primero), §4 (PR y revisión), §5 (idioma), §6 (formato, linter, tipos), §7 (complejidad), §8 (excepciones), §9 (registro), §10 (pruebas), §11 (dependencias), §12 (seguridad) y `AGENTS.md` §6 (arquitectura), §7 (programación), §8 (estructura), §9 (observabilidad), §11 (errores), §12 (seguridad), más §17 (reglas del proyecto). Las reglas 6 y 12 del Estándar §8 (checklist) se aplican en §7 de este informe.

## 4. Hallazgos

Severidad propuesta: **Media** = puede dañar a quien usa el servicio o expone un secreto si se da una condición realista; **Baja** = incumple una regla o debilita el mantenimiento sin daño directo; **Informativa** = a conocer. «Propuesta» es una tarea de corrección o una pregunta, nunca un arreglo hecho aquí. Las columnas «Q» citan preguntas que ya existen en `docs/PREGUNTAS.md`.

### 4.1. Seguridad y operación

| ID | Sev. | Dónde | Hallazgo | Regla | Propuesta |
|---|---|---|---|---|---|
| H-01 | Media | `.github/workflows/desplegament.yml:13-16,43-52` @ 5c089f8; `portal/fum.py:296-322` @ 5c089f8 | El flujo manual pasa la dirección que escribe quien lo lanza (`inputs.adreca`) a la prueba de humo **junto con los secretos del repositorio** `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`. La prueba envía la credencial cuando el servicio responde `401` a la portada. Un servicio que no es el del proyecto y responde `401` recibe la credencial (también por `http://`, con solo un aviso en la salida, `portal/fum.py:320-322`). Lo puede lanzar cualquiera con permiso de escritura en el repositorio. Hoy solo hay una persona, pero es un cambio de infraestructura y secretos | Estándar §7.5 (proteger credenciales de CI/CD); `AGENTS.md` §12 | Tarea de corrección: acotar la dirección a la del servicio (variable del repositorio o entorno de GitHub con aprobación), o exigir `https://` y una lista de nombres admitidos, antes de pasar secretos. **Cambio sensible** (§6.3). Pregunta `Q-148` |
| H-02 | Media | `portal/serveix.py:1229-1236` @ 5c089f8; `railpack.json:18-20` @ 5c089f8; `portal/serveix.py:690-700` @ 5c089f8 | El servicio arranca **abierto** (`acces = 'obert'`) si faltan las dos variables de credencial, y la orden de arranque de Sliplane es `python portal/serveix.py --adreca 0.0.0.0`. Quien despliegue sin las variables deja el expediente que cualquiera con la dirección lee, cambia y vacía. Está aceptado como riesgo (A-01 de `docs/specs/seguridad/modelo_amenazas.md:90`, «sitio abierto si no se configuran las variables», línea 155) y hay prueba de humo que lo avisa (`portal/fum.py:325-332`), pero el fallo por omisión es el abierto | Estándar §7.5 («configuración segura por defecto»); `AGENTS.md` §12 | Pregunta `Q-149`: ¿debe negarse a escuchar en una dirección que no es de bucle local sin credencial, salvo una opción expresa? Si sí, tarea de corrección con su prueba |
| H-03 | Media | `portal/copia.py:225-229,313-339` @ 5c089f8 | `copia.py` envía la credencial a la dirección que se le da también por `http://` y sin avisar; la prueba de humo, que hace lo mismo, sí avisa (`portal/fum.py:301,320-322`). Es `Q-073` | `AGENTS.md` §12 | Q-073 (y `Q-065`, la misma decisión para `fum.py`) |
| H-04 | Baja | `.github/workflows/codeql.yml:29` · `.github/workflows/desplegament.yml:35` · `.github/workflows/portal.yml:27` · `.github/workflows/qualitat.yml:26,59,72` · `.github/workflows/tests.yml:29` @ 5c089f8 | Las siete llamadas a `actions/checkout` dejan el token en la configuración de git (`persist-credentials` por omisión), y los pasos posteriores ejecutan código del repositorio (`python …`). El token es de solo lectura (`permissions: contents: read`) | Estándar §7.5 (runners y credenciales) | Tarea de corrección: `persist-credentials: false` en cada `checkout`. Cambio sensible (CI) |
| H-05 | Baja | `.github/workflows/qualitat.yml:93-104` @ 5c089f8 | El análisis dinámico (ZAP) no bloquea (`fail_action: false`, `allow_issue_writing: false`): el Estándar §7.6 pide bloquear ante críticas o altas salvo excepción formal. La excepción está propuesta en el registro: EX-T05 (`docs/generada/seguridad/excepciones.md:44` @ `b1ab940`), en `PENDING`. El comentario del flujo (`.github/workflows/qualitat.yml:94-95` @ 5c089f8 → «que encara no existeix») dice que el registro no existe, y ya existe (HS-14 de `docs/generada/revision_seguridad.md:175`) | Estándar §7.6 | Decisión del responsable de seguridad sobre EX-T05. Ver `docs/generada/informe_escaneos.md` §10 |
| H-06 | Baja | `.github/` (no hay `dependabot.yml`) @ 5c089f8 | Las acciones y la imagen de ZAP están fijadas por huella, pero nadie avisa de versiones ni de avisos de seguridad (`Q-078`, `Q-049`). Pasa lo mismo con `requirements-dev.txt` | Estándar §7.5 («gestionar parches») | Q-078 |
| H-07 | Baja | `portal/serveix.py:1161-1165,214` @ 5c089f8 | El servidor crea un hilo por conexión (`ThreadingHTTPServer`, `daemon_threads`) sin tope de conexiones simultáneas. La espera de 30 s por petición limita cuánto vive cada hilo, no cuántos hay. Está reconocido en la amenaza A-09 (`docs/specs/seguridad/modelo_amenazas.md:98`) y la cola de escucha es de 128 | `AGENTS.md` §11 («gestionar timeouts»), Estándar §7.5 («límites de CPU, memoria, conexiones») | Pregunta al responsable de seguridad dentro de `T-F07-01`: ¿se acepta con el tope de la plataforma, o se limita el número de hilos? |
| H-08 | Baja | `portal/serveix.py:1085,1108` @ 5c089f8 frente a `portal/serveix.py:219-221,836-838` @ 5c089f8 | Dos criterios para «qué es una mida»: `rebuig` y `canvia` usan `str.isdigit()` y la propia constante `MIDA` dice que `isdigit` no es de fiar (acepta «²», que `int` no sabe leer). Hoy es inocuo porque `parse_request` rechaza antes toda mida que no sea `[0-9]{1,10}` (`portal/serveix.py:821-824`), pero la defensa depende de un orden de llamadas | `AGENTS.md` §7 («validar todas las entradas externas»); regla de una sola verdad | Tarea de corrección con su prueba: usar `MIDA.fullmatch` en ambos sitios |
| H-09 | Baja | `portal/serveix.py:599-604,609-612,665-670` @ 5c089f8 | Tres `except OSError` que no relanzan y **no dicen por qué** (regla de `reglas_desarrollo.md` §8). El más importante: `Magatzem.llegeix` convierte cualquier fallo de disco (permiso, disco ilegible) en «no existe» (`portal/serveix.py:599-604` @ 5c089f8) → respuesta `DAD-404` (`portal/serveix.py:1071-1074` @ 5c089f8). La petición sí deja su línea en el registro, con `error_code` `DAD-404` (`portal/serveix.py:899-914` @ 5c089f8), pero **sin el motivo**: `error()` se llama sin `detall` (`portal/serveix.py:1074`), de modo que el fallo del volumen se parece, también en el registro, a un fichero que falta. `tot()` lo hace con `continue` | `reglas_desarrollo.md` §8; `AGENTS.md` §11 («registrar las excepciones con contexto») | Tarea de corrección con prueba: distinguir `FileNotFoundError` (404) de los demás `OSError` (`DAD-500` y registro con `detail`), o comentar el motivo |
| H-10 | Baja | `portal/auditoria.py:200-215` @ 5c089f8; `portal/auditoria.py:7-9` @ 5c089f8 | El registro de auditoría solo crece: no hay rotación, retención ni límite de tamaño, y vive en el volumen del expediente. Además guarda la dirección de red de quien se conecta (`origen`, `portal/auditoria.py:44-48,177-180`), que puede ser un dato personal y que `AGENTS.md` §17 prohíbe en el registro del servicio (es el contraste de `Q-022`; en el fichero sí se guarda a propósito, `portal/serveix.py:201-202`) | `AGENTS.md` §17; Estándar §7.7 («definir retención») | Q-022 y pregunta `Q-150` (retención y rotación) |
| H-11 | Baja | `portal/serveix.py:143-144` @ 5c089f8 | La CSP admite `'unsafe-inline'` en `script-src`, de modo que un fallo de escapado en una página se ejecutaría; la CSP impide el envío fuera, no la ejecución. Aceptado en A-06 (`docs/specs/seguridad/modelo_amenazas.md:95`). Las páginas llevan sus scripts dentro | Estándar §7.6 | Aceptado; para reducirlo, mover los scripts de las páginas a ficheros y usar huella o `nonce`. Lo valora `T-F07-01` |
| H-12 | Baja | `portal/obte_pyodide.py:82-83` @ 5c089f8 | `urlopen` sin tiempo máximo: si GitHub no contesta, la construcción (Railpack en Sliplane y los flujos) se queda esperando hasta el límite de la plataforma. Es lo que `ruff` no detecta (`informe_escaneos.md` §3.4) | `AGENTS.md` §11 («gestionar timeouts y fallos de servicios externos») | Tarea de corrección: pasar un `timeout` a la apertura, con prueba |

### 4.2. Calidad, mantenimiento y reglas del proyecto

| ID | Sev. | Dónde | Hallazgo | Regla | Propuesta |
|---|---|---|---|---|---|
| H-13 | Baja | `portal/serveix.py` (191 funciones o parámetros sin anotar), `portal/auditoria.py` (36), `portal/obte_pyodide.py` (25), `portal/construeix.py` (24), `revisor/genera-guia.py` (17), `portal/expedient_demo.py` (11) @ 5c089f8 | 304 hallazgos `ANN001/201/204` en el código fuera del motor. `portal/copia.py`, `portal/fum.py` y `scripts/` están anotados al 100 %. `auditoria.py` es **código nuevo** de `T-002` y no lo está; `reglas_desarrollo.md` §6 dice que las funciones públicas del código nuevo de `portal/` llevan anotaciones y que «ninguna herramienta lo exige» | `AGENTS.md` §7 («tipado explícito»); norma de los agentes, regla 6; `reglas_desarrollo.md` §6 | Q-077 (¿se exige `disallow_untyped_defs` en `portal/`?). Si sí: tarea de corrección por módulo, con `mypy` |
| H-14 | Baja | `portal/serveix.py:1187` @ 5c089f8; `revisor/genera-guia.py:13-142,150-183,219-235` (61 líneas de entre 128 y 644 caracteres) @ 5c089f8 | 62 líneas por encima de 120 columnas fuera del motor. Ninguna herramienta lo comprueba (`E501` no está en `select`, `pyproject.toml:27`) | Norma de los agentes, regla 6 («líneas ≤ 120»); `reglas_desarrollo.md` §6 | Q-077 |
| H-15 | Baja | `portal/construeix.py:258-259,270` @ 5c089f8; `portal/auditoria.py:43` @ 5c089f8; `revisor/index.html:313` @ 5c089f8 | Código que no hace nada: la opción `--amb-motor` (`Q-100`), la constante `ACCIONS` (`Q-099`) y `renderFacts` con su `onchange` (`Q-082`) | `AGENTS.md` §7 («sin código muerto») | Q-099, Q-100, Q-082 |
| H-16 | Baja | `revisor/genera-guia.py:1,215,239,294,311-317` @ 5c089f8 | El generador está en inglés (docstring, `rules`, `associated`, `result`, comentarios) mientras el producto va en catalán; sus parámetros `id` y `type` ocultan funciones del lenguaje; la lógica de salida está en el `if __name__` y no en una función `main`; los imports no están ordenados | `AGENTS.md` §17 (idioma); `reglas_desarrollo.md` §5 | Tarea de corrección menor, con la prueba de la guía que ya existe (`tests/test_guia_revisor.py`) |
| H-17 | Baja | `scripts/qualitat.py:233,333,384` @ 5c089f8; `scripts/sbom.py:51,57-74` @ 5c089f8 | (a) `js()` separa la lista de ficheros con `split()` y se rompería con un nombre con espacios (hoy no hay); (b) `llicencies()` lee la licencia de lo **instalado** y la versión de lo **fijado**; (c) `choices=[*COMPROVACIONS, []]` sin comentario; (d) el SBOM no lleva las licencias ni las relaciones de dependencia de las 42 herramientas. Nada de esto falla hoy | `AGENTS.md` §7; Estándar §7.5 | Tarea de corrección menor; (d) está en `informe_escaneos.md` §5.2 con la pregunta `Q-147` |

### 4.3. JavaScript de las páginas

| ID | Sev. | Dónde | Hallazgo | Regla | Propuesta |
|---|---|---|---|---|---|
| H-18 | Informativa | `revisor/index.html:324` (5377 caracteres), `formulari/index.html:449` (1281), `revisor/actors-rols.js:14` (1137), `pipeline/index.html:8` (1528) @ 5c089f8 | Líneas de JavaScript de miles de caracteres: `revisor/index.html` tiene 151 líneas de más de 120 y 26 de más de 500; `formulari/index.html`, 207 y 7. Una revisión de código (Estándar §8) de una línea así no es viable. JavaScript no tiene linter ni formateador (ADR-010) | Estándar §8; `AGENTS.md` §7 («legible y mantenible») | Pregunta `Q-151`: ¿se admite un formateador para el JavaScript de las páginas? Cambia las líneas, no el comportamiento |
| H-19 | Informativa | `formulari/index.html:305`, `revisor/index.html:269`, `pipeline/index.html:42`, `demo/index.html:91`, `revisor/actors-rols.js:4`, `revisor/objectes-m06.js:25` @ 5c089f8 | La función de escapado está copiada **seis veces** —`demo/index.html:91`, `formulari/index.html:305`, `pipeline/index.html:42`, `revisor/index.html:269`, `revisor/actors-rols.js:4` y `revisor/objectes-m06.js:25` @ 5c089f8; la primera versión de este informe decía cuatro— y la del formulario **no escapa la comilla simple** (las otras cinco sí, `replace(/[&<>"']/g`). Hoy no se usa en un atributo con comilla simple (se revisó con un guion cada interpolación de las líneas con `innerHTML`, `insertAdjacentHTML` u `outerHTML` de las páginas y de `revisor/*.js` y `motor/*.js`: las que quedaban sin `html()` ni `escape()` se leyeron a mano y son datos estáticos de la página o valores ya escapados), pero un uso futuro lo abriría. `reglas_desarrollo.md` §12 pide una inserción nueva con `innerHTML` revisada en la PR | `AGENTS.md` §6.4 (evitar duplicidades), §12 | Tarea de corrección: una sola función compartida, con la comilla simple |
| H-20 | Informativa | `formulari/index.html:461,469` @ 5c089f8 | El borrador del formulario se guarda en `localStorage` sin caducidad y se recupera al abrir; un navegador compartido lo muestra a la siguiente persona. El texto avisa para borrarlo (`:467`). En el entorno de validación con datos ficticios, sin riesgo directo | Estándar §7 (datos); resumen §10 | A conocer: si algún día hay datos reales, volver a valorarlo |
| H-21 | Informativa | `motor_cedial/` (fuera de alcance), `portal/expedient_demo.py:47` @ 5c089f8 | El texto «Prototip no aprovat» sale del motor en cada resultado (por ejemplo `motor_cedial/m02.py:85`) y las páginas muestran lo que el motor escribe; `portal/expedient_demo.py:47` dice «versió del prototip». `AGENTS.md` §17: las páginas no se presentan como prototipo. El motor no se puede tocar sin versión nueva (ADR-004) | `AGENTS.md` §17 | `Q-101` (la parte del generador). Lo del motor lo decide la versión nueva del motor: pregunta `Q-152` |

### 4.4. Flujos de CI (`.github/workflows/`), lectura de los cinco

**Cumple:** todas las acciones fijadas por huella de 40 cifras con la versión al lado (`reglas_desarrollo.md` §11; lo comprueba `tests/test_workflows.py`); `permissions: contents: read` a nivel de flujo y permisos de escritura solo donde hacen falta (`.github/workflows/portal.yml:91-93,114-117`, `.github/workflows/codeql.yml:21-23`); `concurrency` y `timeout-minutes` en todos los trabajos; las entradas del flujo manual llegan por `env`, no dentro de la orden (`.github/workflows/desplegament.yml:39-52`); el despliegue no lo hace ningún flujo (lo hace Sliplane, ADR-003). **Hallazgos:** H-01, H-04, H-05, H-06. **Sin ejecutar:** no hay ningún linter de flujos instalado (`actionlint`, `zizmor`); el análisis es manual.

### 4.5. Hallazgos y registro de excepciones

El registro de excepciones existe: `docs/generada/seguridad/excepciones.md` (`T-F07-03`; `docs/MATRIZ_DOCUMENTAL.md:80`). Esta revisión se escribió sin leerlo y lo daba por inexistente; la primera versión de este informe decía «el registro de excepciones no existe» (H-05, §7). Ninguna excepción está aprobada (`excepciones.md:4` @ `b1ab940`), así que «tiene excepción» significa «tiene una propuesta de excepción, `PENDING`». Citas del registro @ `b1ab940`; la segunda ejecución de `T-F07-03` puede cambiar los números de línea, no los identificadores.

| Hallazgo | Fila del registro | Cita | Qué hay |
|---|---|---|---|
| H-01 (flujo «Verifica el desplegament» envía los secretos a la dirección que escribe quien lo lanza) | EX-16 (propuesta, `PENDING`) | `docs/generada/seguridad/excepciones.md:36 @ f90107a` | Excepción propuesta con corrección propuesta CP-05 (acotar la dirección antes de pasar los secretos); `Q-148` pregunta cómo corregirlo. Ya está en la revisión de seguridad (HS-15) y en el modelo de amenazas (A-36), como pedía `docs/auditorias/T-F07-07.md:93` (AU-04). Añadido en la tercera ejecución: la segunda decía «ninguna» porque se escribió antes que EX-16 |
| H-02 (arranca abierto si faltan las dos variables) | EX-04 | `excepciones.md:23` | Propuesta, `PENDING` |
| H-03 (`copia.py` envía la credencial por `http://` sin avisar) | EX-05, con la propuesta de corrección CP-01 | `excepciones.md:24` | Propuesta, `PENDING`; recomienda corregir |
| H-05 (ZAP no bloquea) | EX-T05 | `excepciones.md:44` | Propuesta, `PENDING`; `Q-144` |
| H-06 (nadie avisa de versiones ni de avisos de las acciones y la imagen de ZAP) | Relacionada con EX-T06, que trata las versiones no exactas y el escaneo de componentes (HS-12); no nombra `dependabot` (`Q-078`) | `excepciones.md:45` | Sin fila propia |
| H-07 (hilo por conexión sin tope) | EX-07 | `excepciones.md:26` | Propuesta, `PENDING` |
| H-10 (el registro de auditoría solo crece y guarda la dirección de red) | EX-17 (propuesta, `PENDING`) | `docs/generada/seguridad/excepciones.md:37 @ f90107a` | Excepción propuesta; la corrección propuesta es aprobar la retención de `Q-122`. Siguen `Q-022` y `Q-150`. EX-15 y EX-13 tratan la dirección del proxy y el borrado de la auditoría, no la retención |
| H-11 (CSP con `'unsafe-inline'`) | EX-09 | `excepciones.md:28` | Propuesta, `PENDING` |
| H-20 (borrador del formulario en `localStorage`) | EX-10 | `excepciones.md:29` | Propuesta, `PENDING` |
| H-04 | Ninguna: propone corrección (`persist-credentials: false`) | — | Tarea de corrección, a decidir por el responsable |
| H-12 | EX-T09 (propuesta, `PENDING`) | `docs/generada/seguridad/excepciones.md:53 @ f90107a` | Excepción propuesta con su corrección propuesta (un `timeout` en `urlopen`, con prueba en rojo primero); a decidir por el responsable |
| H-08, H-09, H-13 a H-18, H-19, H-21 | Ninguna: son de calidad o de mantenimiento, sin riesgo de seguridad directo | — | Propuestas de corrección o preguntas de §9 |

## 5. Lo que sí cumple (comprobado en la lectura)

- **Validación de entradas:** lista cerrada de carpetas y ficheros (`portal/serveix.py:111-115,592-597`: una ruta con `..` o `%2F` da más de dos partes y no coincide), tamaño máximo (`:108,1085-1090`), texto UTF-8 (`:1091-1094`), cabeceras y mida con expresión regular (`:219-223,834-843`), credencial comparada en tiempo constante (`hmac.compare_digest`, `:1006`).
- **Errores sin detalles internos:** catálogo `ERRORS` de 20 códigos (`portal/serveix.py:175-196`), `detall` solo al registro (`:934-937`), `INT-500` sin texto del sistema (`:939-951`).
- **Registro sin credenciales ni direcciones de quien se conecta:** `Registre.escriu` (`:323-341`), copia de la auditoría sin `origen` (`:201-202,885-896`).
- **Escrituras atómicas** con fichero provisional y `os.replace` (`:632-644`), la auditoría con `fsync` y deshacer si queda a medias (`portal/auditoria.py:200-215`).
- **Descarga de Pyodide:** solo de una dirección fija, tamaño y huella antes de abrir el archivo, y fichero a fichero (`portal/obte_pyodide.py:30,80-92,102-110`).
- **Copia y restauración:** no extrae nunca al disco, rutas de la lista cerrada, límites de tamaño, repuestos si falla a mitad (`portal/copia.py:29-31,381-394,454-478,503-524`).
- **Cobertura de las pruebas y calidad automática** pasan (datos de quien coordina); el motor **no se tocó** en los 90 commits de la rama (`git log origin/main..HEAD -- motor_cedial` vacío, ADR-004).
- **Complejidad y tamaño** dentro de los umbrales; ningún bloque duplicado de 8 líneas (`python scripts/qualitat.py duplicacio`, según quien coordina).

## 6. Proceso de revisión (CT-51)

### 6.1. Qué pide el control

«Todo cambio integrado procede de un PR aprobado por el responsable técnico, con revisión de otra persona en los cambios sensibles; sin cambios no autorizados ni dependencias innecesarias» (`docs/CHECKLIST_TECNICO.md`, fila CT-51; Estándar §7.6 y §8). La tarea `T-F07-06` añade: cada PR cita su tarea y sus requisitos, y los hallazgos de la revisión están cerrados o tienen tarea.

### 6.2. Qué hay (ejecutado el 2026-12-15, solo lectura)

```text
$ git rev-list --count origin/main          → 37          $ git rev-list --merges --count origin/main → 8
$ git log --merges --format='%h %ad %s' --date=short origin/main
de2bf1c 2026-12-09 Fusiona els camps dels objectes opcionals de M06 (PR 7)
0243e05 2026-12-09 Fusiona les correccions del diagnòstic i el motor al navegador (PR 6)
c53dd55 2026-12-09 Fusiona el muntatge de l'entrada M06 al revisor (PR 4)
0a85791 2026-12-09 Fusiona la documentació Kodex (PR 5)
ec2f333 2026-12-09 Fusiona el portal web i la identitat del Clínic (PR 3)
bba3021 2026-12-05 Merge pull request #2 from ailabclinic/fix/etiquetes-cli-m07
85252f1 2026-12-05 Merge pull request #1 from ailabclinic/fix/revisio-portabilitat-governanca
a9e62ef 2026-10-06 Merge GitHub initial commit
$ git log --first-parent --no-merges --format='%h %ad %s' --date=short origin/main | head -4
12c2ff5 2026-12-14 Les proves del servidor també passen amb Python 3.9
646882d 2026-12-14 Expedient en carpetes del servidor, desplegament amb Railpack i correccions de la revisió
0e73312 2026-12-09 Kodex: l’abast passa a ser una aplicació web completa i autocontinguda
dd0452a 2026-12-09 Aplicació completa per defecte i identitat Clínic a totes les pàgines
$ gh api repos/<repositorio>/branches/main/protection         → «Branch not protected» (HTTP 404)
$ gh pr list -R <repositorio> --state all                       → []
$ gh api repos/<repositorio>/actions/runs   (lectura)
Proves  12c2ff5 push success · Portal 12c2ff5 push success · Proves 646882d push failure · Portal 646882d push success
$ git rev-list --count origin/main..HEAD                        → 90 (la rama kodex/arranque-y-cierre, sin subir)
```

**Lo que dicen:**

- **`main` (origen, 37 commits):** 8 fusiones (de ellas 7 son PR #1 a #7 de la organización anterior y una es la fusión del commit inicial), y 15 commits en la línea principal. Desde la fusión de la PR n.º 7 (2026-12-09), **cuatro commits entraron directamente en `main` sin PR**: `dd0452a`, `0e73312`, `646882d` y `12c2ff5`. El de `646882d` (`Expedient en carpetes del servidor, desplegament amb Railpack…`, un cambio de servidor e infraestructura, es decir, sensible) tuvo el CI de «Proves» en `failure` y el siguiente commit lo arregló.
- **Las PR #1 a #7:** no es posible ver sus revisiones ahora: el repositorio de la organización anterior ya no responde (`ailabclinic/avaluador-cedial`, 404) y el repositorio actual no tiene ninguna PR (`[]`). El registro que dejó la revisión del 2026-12-06 sobre las PR #1, #2 y #3 (`git show 0e73312:docs/generada/revision_codigo.md` §4) decía: abiertas y fusionadas por la misma persona, **0 revisiones**, la PR #2 fusionada 15 segundos después de abrirse y antes de terminar el CI, ninguna cita una tarea ni un requisito. Es un dato del 2026-12-06, no verificable hoy. Las PR #4 a #7 no se revisaron entonces.
- **`main` no está protegida** y no hay `CODEOWNERS`, ni reglas de rama (`gh api` 404 y `git ls-files .github`): nada impide fusionar sin revisión, ni subir directamente a `main`, ni fusionar con el CI en rojo. Está recogido como `Q-019` y como excepción de CT-01 en el resumen.
- **La rama `kodex/arranque-y-cierre` (90 commits) no está en `main` ni tiene PR.** Es el trabajo de esta regularización: el responsable decidió «Todo seguido, apruebo al final» (`P-001`) y «No toques el repo». Mientras no se suba y se apruebe, **ningún cambio de la rama está «integrado»** en el sentido de CT-51.
- **Tablero:** 42 ficheros en `tareas/revision/` y 0 en `tareas/terminadas/` (`ls tareas/revision | wc -l` y `ls tareas/terminadas | wc -l`, 2026-12-15; el número cambia mientras otros agentes mueven tareas): **ninguna tarea está aprobada**, ni por el responsable ni por nadie.

### 6.3. Cambios sensibles de la rama

18 logs declaran un cambio sensible y piden la segunda revisión (`grep -il "cambio sensible" docs/logs/*.md`):

| Log | Qué cambia | Por qué es sensible | Revisión de otra persona |
|---|---|---|---|
| `T-F04-03` | Registro, errores y salud (`portal/serveix.py`) | Autenticación y registro de accesos | **No consta** |
| `T-F04-04` | Flujos de CI y procedencia | Infraestructura | No consta |
| `T-001`, `T-002`, `T-003`, `T-009`, `T-011`, `T-013` | Métricas, auditoría, límites de peticiones, entradas mal formadas, tiempo máximo y cola de escucha | Autenticación, datos del expediente | No consta |
| `T-004`, `T-005` | Copia y restauración; prueba de humo | Credencial y datos | No consta |
| `T-006`, `T-012` | Accesibilidad del formulario y de lo que crea el JavaScript | Marcado por la tarea | No consta |
| `T-010` | Herramientas de calidad, SBOM y huellas del CI | Infraestructura y CI | No consta |
| `T-F09-01` | Flujo «Verifica el desplegament» | Infraestructura y secretos (H-01) | No consta |
| `T-I01-02`, `T-I01-03` | Diseño y plan del incremento | Marcado por la tarea | No consta |
| `T-F07-05` | Plan de la prueba de penetración | Marcado por la tarea | No consta |

La persona que debería hacer esa segunda revisión no existe todavía: riesgo R-010, `Q-018`. **Este informe es la lectura de un agente y no cuenta como esa revisión.**

### 6.4. Comprobaciones sobre los 90 commits

| Comprobación | Cómo | Resultado |
|---|---|---|
| Cada commit cita su tarea o petición | `git log origin/main..HEAD --format='%s' | grep -vE '\((T-…|P-…)'` | 84 de 90 citan una tarea o la petición; los otros 6 son `chore(kodex)` de apertura y de lista de tareas (`f2ad4d4`, `1885475`, `ba74abb`, `e4744fd`, `aa306fe`, `f98c7c1`) |
| Test primero | Orden de los commits de cada tarea con `feat`/`fix`: ¿hay un `test(ID)` antes? | **14 de 14** tareas con `feat` o `fix` tienen un `test(ID)` anterior (`T-F04-03`, `T-001`, `T-002`, `T-003`, `T-004`, `T-005`, `T-006`, `T-007`, `T-009`, `T-010`, `T-011`, `T-012`, `T-013`, `T-014`). `T-F09-01` tiene `test` y después `ci`; `T-008` solo añade pruebas; `T-I01-05`, `T-F05-01` y `T-F05-02` son `refactor`. Que la prueba falle de verdad en el commit del rojo no se ha reejecutado aquí: está en cada log |
| Los commits dicen que los hizo un agente | `git log origin/main..HEAD --format=%B | grep -c Co-Authored-By` | 90 de 90 |
| El motor no se tocó | `git log origin/main..HEAD -- motor_cedial` | Vacío |
| Dependencias | `git log origin/main..HEAD -- requirements-dev.in requirements-dev.txt railpack.json portal/pyodide.lock.json` | Un solo commit (`57715e2`, `T-F04-01`: las herramientas de desarrollo) |
| Dockerfile o docker-compose | `git log --all --diff-filter=A -- Dockerfile docker-compose.yml` | Ninguno |
| Pruebas borradas | `git diff --diff-filter=D --name-only origin/main..HEAD -- tests` | Ninguna |
| Cambios fuera del alcance de una tarea | Los 90 commits son de tareas del tablero; los ficheros fuera de la tarea están en `Q-087` | Sin ejecutar un cotejo fichero a fichero; `Q-087` |
| Tipos de commit | `git log origin/main..HEAD` por tipo | `tarea` 41, `test` 19, `feat` 8, `fix` 7, `chore` 6, `refactor` 4, `docs` 3, `ci` 2. **`ci` no está en la lista de `reglas_desarrollo.md` §2** (`feat`, `fix`, `test`, `docs`, `refactor`, `chore`) |

### 6.5. Dependencias

La aplicación no añade ninguna (`reglas_desarrollo.md` §11; `docs/generada/informe_escaneos.md` §4). El único cambio de dependencias de la rama son las herramientas de desarrollo de `T-F04-01`, fijadas con huellas y justificadas en su log. Q-079 (la excepción de `pip-tools`) está abierta.

## 7. Checklist de revisión del Estándar §8 sobre este código

| Pregunta del §8 | Respuesta de esta lectura |
|---|---|
| ¿Cumple los requisitos? | No evaluado aquí: lo hacen las auditorías de cada tarea (`docs/auditorias/`) |
| ¿Respeta la arquitectura? | Sí en lo leído; las dos copias de la conexión HTTP son `Q-102` |
| ¿La lógica está correctamente implementada? | Sin defectos de lógica hallados en lo leído línea a línea; H-08 y H-09 son de robustez |
| ¿Se gestionan las excepciones? | En general sí; H-09 (tres sin motivo escrito) |
| ¿Se validan las entradas? | Sí (§5); H-08 |
| ¿Se han añadido los tests necesarios? | Test primero comprobado en el historial (§6.4); la calidad de cada prueba no se ha revisado aquí |
| ¿Pasan todos los tests? | 545 en `44207d0` (quien coordina) |
| ¿Se han generado logs adecuados? | Sí (`Registre`); H-09 (un fallo de disco sale como `DAD-404` sin su motivo) |
| ¿Se mantiene la trazabilidad? | Commits con tarea (§6.4); PR sin citar tarea en el pasado (§6.2) |
| ¿Se ha revisado el modelo de amenazas? | Existe (`docs/specs/seguridad/modelo_amenazas.md`); los hallazgos H-01, H-02, H-07 no estaban en él como tales |
| ¿Autenticación, autorización, sesiones, permisos? | Una credencial compartida, sin permisos por usuario (ADR-006); H-02 |
| ¿Se han ejecutado los análisis de código, dependencias, secretos y configuración? | Parcialmente: `docs/generada/informe_escaneos.md` |
| ¿Hallazgos de seguridad y excepciones formales? | Hay registro, con excepciones propuestas y ninguna aprobada (`docs/generada/seguridad/excepciones.md:4` @ `b1ab940`); qué hallazgo tiene cuál, en §4.5. H-01 y H-10 tienen excepción propuesta (EX-16, EX-17), sin aprobar ni corrección decidida; H-04 no tiene ninguna |
| ¿Riesgos de seguridad? | §4.1 |
| ¿Dependencias innecesarias? | No (§6.5) |
| ¿Documentación actualizada? | Tareas `T-F05-01` y `T-F08-*` |
| ¿Compatibilidad? | La batería pasa en 3.9 y 3.12 en el CI de `main` (`12c2ff5`); lo de la rama, sin ejecutar en CI |

## 8. Estado propuesto de CT-51 y qué lo cierra

**`PENDING`.** No se propone `PASS`: los criterios que dependen de personas y de GitHub no se cumplen hoy.

| Criterio de la tarea | Estado | Evidencia o lo que falta |
|---|---|---|
| Cada cambio integrado en la rama principal procede de un PR aprobado por el responsable técnico; los sensibles, además, con la revisión de otra persona | `PENDING` (incumplido hasta hoy en `main`) | §6.2: cuatro commits sin PR; PR del pasado sin revisión; 18 cambios sensibles de la rama sin segunda persona. Cierra: subir la rama, abrir la PR del grupo, que el responsable la apruebe y que otra persona revise los cambios sensibles (`Q-018`) |
| Cada PR cita su tarea y sus requisitos | `PENDING` | La plantilla existe (`.github/pull_request_template.md`); no hay ninguna PR de esta rama |
| Los hallazgos de revisión están cerrados o tienen tarea | `PENDING` | Los 21 hallazgos de §4 son propuestas: el responsable decide cuáles se convierten en tareas de corrección |
| No hay dependencias sin justificación ni cambios fuera del alcance de una tarea | Propuesto `PASS` para dependencias; `PENDING` para el alcance | §6.4 y §6.5 |

**Qué tiene que hacer quién:**

| Quién | Qué |
|---|---|
| Responsable técnico | Decidir qué hallazgos de §4 pasan a tarea de corrección; subir la rama y abrir la PR del grupo; proteger `main` o aceptar la excepción (`Q-019`) |
| Responsable del proyecto | Nombrar a la segunda persona que revisa los cambios sensibles o aceptar R-010 (`Q-018`) |
| Segunda persona | Revisar los cambios de §6.3, empezando por `portal/serveix.py`, `portal/auditoria.py`, `portal/copia.py`, `portal/fum.py` y `.github/workflows/` |
| Responsable de seguridad | H-01, H-02, H-05, H-07, H-11 (dentro de `T-F07-01` y `T-F07-03`) |

## 9. Preguntas propuestas

| Clave | Pregunta |
|---|---|
| `Q-148` | **Dirección del flujo «Verifica el desplegament».** El flujo pasa los secretos del repositorio a la dirección que escribe quien lo lanza (H-01). ¿Se limita a la dirección del servicio (variable del repositorio o entorno protegido) o se exige `https://`? |
| `Q-149` | **Arranque sin credencial.** ¿Debe el servidor negarse a escuchar fuera de la máquina local si no hay `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, salvo una opción expresa (H-02)? |
| `Q-150` | **Retención del registro de auditoría.** El fichero solo crece y guarda la dirección de red (H-10). ¿Qué retención y qué rotación se quiere, y se conserva la dirección? Completa `Q-022` |
| `Q-151` | **JavaScript ilegible.** Líneas de hasta 5377 caracteres en las páginas (H-18). ¿Se admite un formateador para el JavaScript de las páginas, a pesar de ADR-010 (sin herramientas de JavaScript)? |
| `Q-152` | **«Prototip no aprovat» en el motor.** El motor lo escribe en sus resultados y las páginas lo muestran (H-21). ¿Se cambia el texto en la próxima versión del motor? |

Preguntas ya abiertas que este informe cita: `Q-018`, `Q-019`, `Q-022`, `Q-049`, `Q-065`, `Q-073`, `Q-077`, `Q-078`, `Q-079`, `Q-082`, `Q-087`, `Q-099`, `Q-100`, `Q-101`, `Q-102`.

## 10. Verificación de las citas

Las citas `ruta:líneas @ 5c089f8` de este informe se comprobaron con un guion que lee cada fichero con `git show 5c089f8:<ruta>` y verifica que el rango de líneas existe; las citas de documentos `@ b1ab940`, igual con `git show b1ab940:<ruta>`. El recuento de cada ejecución está en el log de la tarea (el de la segunda ejecución, en su log `T-F07-06`).
