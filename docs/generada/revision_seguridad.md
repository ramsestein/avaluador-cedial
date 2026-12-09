# Revisión de seguridad — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 12, 24, 66 y 67
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Alcance y método

- Revisión documental del árbol versionado (342 ficheros) y del historial de git, por lectura y búsqueda de patrones. No se ha corregido nada ni se ha ejecutado ningún escáner.
- Sigue los apartados del Estándar de Kodex §7.2 a §7.5 (más secretos y dependencias). En cada uno se separa **qué hay**, **qué podría proponerse como N/A** y **qué falta**. Un «N/A propuesto» es solo eso: la decisión corresponde a una persona responsable.
- El sistema no tiene servidor, base de datos ni autenticación: es un motor Python local y tres páginas HTML que se abren en el navegador (`motor_cedial/README.md:5`, `portal/README.md:13`, `formulari/README.md:9`). Eso condiciona qué controles de la norma tienen objeto.
- Las amenazas a las que responde cada control están en `docs/generada/seguridad/modelo_amenazas_actualizado.md` (identificadores AM-nn).

## 2. Autenticación y autorización (§7.2)

**Qué hay**

- Ninguna autenticación, sesión ni rol en el código. El proyecto lo declara: el programa no autentica personas ni documentos (`disseny/decisions/P-M05-001-prototip.md:12`), y poner el estado «verificat» en el JSON no autentica al revisor (`motor_cedial/contracte-entrada.md:32`).
- El revisor y la fecha son campos de texto obligatorios en un hecho verificado, sin comprobación de identidad (`motor_cedial/m05.py:85-86`). En la decisión institucional, responsable y firma son textos no vacíos (`motor_cedial/m17.py:25`).
- Controles de integridad que no dependen de la identidad: cada resultado se marca como no habilitado para dictámenes (`motor_cedial/m05.py:296`); los antecedentes se recalculan y su huella se compara (`motor_cedial/m06.py:157-158`); la «aprobación» de paquetes, políticas y plantillas solo se toma de tablas fijadas por el lock, nunca de la entrada (`motor_cedial/m14.py:17-19`, `motor_cedial/m16.py:44-45`).
- Autorización en la plataforma de CI: permisos declarados por flujo y por trabajo (§5).

**Qué podría proponerse como N/A**

- MFA, almacenamiento de contraseñas, recuperación de credenciales, cookies y sesiones, caducidad de tokens, cuentas de servicio de la aplicación: no hay servidor ni cuentas (`formulari/README.md:3`, `formulari/README.md:9`).

**Qué falta**

- Identidad verificable de quien revisa y de quien decide. El manual lo deja para un despliegue institucional: autenticación y autorización por rol, separación entre solicitante, revisor, responsable jurídico y órgano decisor (`MANUAL-CEDIAL.md:538-539`), y advierte de que una huella no autentica quién aprobó (`MANUAL-CEDIAL.md:549`).
- Encadenamiento de la decisión con la propuesta: M17 identifica la propuesta con un texto libre (`motor_cedial/m17.py:21`) y M18 recibe la decisión como un objeto de la entrada (`motor_cedial/m18.py:30`); M14 acepta `resultats_parcials` y `rols_revisats` con una comprobación solo de tipo (`motor_cedial/m14.py:27`).
- Autorización sobre el repositorio (quién puede cambiar reglas y fusionar): reglas de rama, revisores obligatorios, `CODEOWNERS` → «No encontrado en el código ni en specs».
- Revisión periódica de permisos y registro de accesos → «No encontrado en el código ni en specs».

## 3. Validación de entradas e inyecciones (§7.3)

### 3.1. Inserción de HTML en las páginas

Búsqueda de `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(` y `new Function` en los 12 ficheros `.html` y `.js` versionados. Resultado: 0 apariciones de `outerHTML`, `document.write`, `eval(` y `new Function`; `innerHTML` e `insertAdjacentHTML` aparecen como sigue.

| Fichero | Inserciones | Origen de lo insertado | ¿Escapado? |
|---|---|---|---|
| `index.html` | 0 | La página no tiene código | — |
| `demo/index.html` | 3 (`demo/index.html:151`, `demo/index.html:160-162`, `demo/index.html:165-168`) | `window.CEDIAL_DEMO`, generado al construir el portal (`portal/construeix.py:63-67`, `demo/index.html:144`) | Sí: `html`, `text` e `inline` (`demo/index.html:86-91`). El código de módulo solo se usa sin escapar en enlaces y botones si cumple `^M\d\d$` (`demo/index.html:129`, `demo/index.html:132-135`). Test: `tests/test_portal.py:123-135` |
| `formulari/index.html` | 3 (`formulari/index.html:305`, `formulari/index.html:399`, `formulari/index.html:453`) | Tablas fijas del propio fichero y catálogo del revisor (`formulari/index.html:179-185`, `formulari/index.html:378`); contadores (`formulari/index.html:449-452`) | Parcial, sobre datos fijos: `escape` cubre `&`, `<`, `>` y `"`, no `'` (`formulari/index.html:301`); identificador y campo van sin escapar (`formulari/index.html:399`). Los valores de un JSON importado **no** pasan por `innerHTML`: se asignan como valor de los controles (`formulari/index.html:443-445`) |
| `revisor/index.html` | 9, en 5 líneas (`revisor/index.html:279`, `revisor/index.html:281`, `revisor/index.html:284`, `revisor/index.html:343`, `revisor/index.html:396`) | JSON cargado (unidad, evidencias, hechos, declaraciones) y tablas fijas | Sí para lo cargado: `html` (`revisor/index.html:237`) en evidencias (`revisor/index.html:279`), hechos y declaraciones (`revisor/index.html:284`), matriz de cribado (`revisor/index.html:259-271`), identidad (`revisor/index.html:274`), guía (`revisor/index.html:253`), lista de carencias (`revisor/index.html:343`) y referencias declaradas (`revisor/index.html:396`). Sin escapar van solo textos de tablas fijas: opciones de desplegable (`revisor/index.html:275`) y ayuda (`revisor/index.html:284`). La función de `revisor/index.html:281` está definida pero no se invoca |
| `revisor/actors-rols.js` | 4, en 3 líneas (`revisor/actors-rols.js:23`, `revisor/actors-rols.js:24`, `revisor/actors-rols.js:26`) | Actores y roles del JSON cargado o escritos en pantalla | Sí: `escape` (`revisor/actors-rols.js:4`) en opciones, campos y áreas de texto (`revisor/actors-rols.js:6-8`, `revisor/actors-rols.js:13-14`) |
| `pipeline/index.html` | 11, en 8 líneas (`pipeline/index.html:70`, `pipeline/index.html:76-77`, `pipeline/index.html:79`, `pipeline/index.html:81`, `pipeline/index.html:86-89`, `pipeline/index.html:91`) | JSON cargado (módulo, estado, expediente, módulos siguientes) y nombre del fichero | Sí: `html` (`pipeline/index.html:34-35`) en todos los valores del fichero. Las pistas de entrada salen de una tabla fija (`pipeline/index.html:40`, `pipeline/index.html:66`) |
| Otros cinco `.js` de `revisor/` | 0 | Solo datos y funciones de carga | — |
| `referencies/02_eines/classificador/index_ca.html` | 14 | No se publica (`portal/construeix.py:29-43`) y está pendiente de auditoría (`AGENTS.md:9`) | No revisado en detalle |

El test que el encargo señala carga en el revisor una unidad, una evidencia y un hecho con valores hostiles, y en el pipeline un resultado con módulo, estado, expediente y módulo siguiente hostiles (`tests/test_escapament_html.py:29-33`, `tests/test_escapament_html.py:40`), y exige que el marcado no contenga `<img` (`tests/test_escapament_html.py:52-60`). No cubre el formulario, ni el editor de actores, ni la matriz de cribado.

### 3.2. Peticiones de red y recursos externos

- En los 11 ficheros `.html` y `.js` que se publican (`portal/construeix.py:30-41`): 0 apariciones de `fetch(`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`, `import(` dinámico o *service worker*; 0 URL `http://` o `https://`; 0 etiquetas `link`, `img`, `iframe`; 0 `@import` y 0 `url(`.
- Los únicos `script` externos son ficheros locales con ruta relativa (`formulari/index.html:175-176`, `revisor/index.html:53-57`, `revisor/index.html:404`, `demo/index.html:82`). Las páginas usan fuentes del sistema (`pipeline/index.html:8`, `index.html:11`): no hay CDN ni fuentes remotas.
- Un test lo fija para las páginas del sitio construido: sin `src`, `href` o `action` hacia otra máquina y sin `fetch(`, `XMLHttpRequest`, `import(`, `@import` ni `url(` (`tests/test_portal.py:77-81`). Ese test recorre solo los `.html` (`tests/test_portal.py:78`); los seis `.js` publicados no entran en su comprobación, aunque la búsqueda de esta revisión tampoco encuentra nada en ellos.
- Conclusión: **no hay ninguna petición de red** desde las páginas, coherente con lo que declara el proyecto (`portal/README.md:13`, `index.html:57`).

### 3.3. Validación de la entrada JSON del motor

| Comprobación | Dónde | Prueba |
|---|---|---|
| Claves duplicadas | La CLI lee con un gancho que rechaza la clave repetida, a cualquier profundidad (`motor_cedial/__main__.py:10-16`, `motor_cedial/__main__.py:80`) | `tests/test_cli.py:45-50`, `tests/test_m05.py:155-156` |
| Claves desconocidas | Conjunto de claves raíz cerrado en cada módulo (`motor_cedial/m05.py:56`, `motor_cedial/m01.py:30-31`, `motor_cedial/m06.py:71-74`, `motor_cedial/m17.py:19-20`); también en hechos y observaciones (`motor_cedial/m05.py:71-74`) | `tests/test_m14.py:51` |
| Tipos | Booleano estricto o valor de una lista cerrada (`motor_cedial/m05.py:79`); textos no vacíos (`motor_cedial/m05.py:62`, `motor_cedial/m05.py:67-68`); estados de una lista cerrada (`motor_cedial/m05.py:76`) | — |
| Fechas | Formato ISO exacto (`motor_cedial/m05.py:48-52`, `motor_cedial/m05.py:58`); revisión no posterior a la evaluación (`motor_cedial/m05.py:86`); un módulo no puede preceder a su antecedente (`motor_cedial/m06.py:78`) | — |
| Referencias | Cada evidencia citada debe existir en la entrada (`motor_cedial/m05.py:82`) | — |
| Sin efectos antes de validar | La carpeta de salida se crea después de evaluar (`motor_cedial/__main__.py:81-82`) | `tests/test_cli.py:50` |

El contrato lo resume: las claves desconocidas, duplicadas o los tipos erróneos se rechazan (`motor_cedial/contracte-entrada.md:15`). Límite: la detección de duplicados vive en la CLI; las herramientas HTML leen con `JSON.parse` (`pipeline/index.html:94`, `revisor/index.html:334`, `formulari/index.html:461`), que no las detecta.

### 3.4. Python: ejecución dinámica, deserialización, órdenes y rutas

- **`eval`, `exec`, `compile`, `pickle`, `marshal`, `subprocess`, `os.system`, `os.popen`:** 0 apariciones en `motor_cedial/`, `portal/` y `revisor/genera-guia.py`. `subprocess` aparece solo en 11 ficheros de test, con lista de argumentos y sin `shell=True` (por ejemplo `tests/test_cli.py:16`, `tests/test_escapament_html.py:49`).
- **Importación dinámica:** una, con el nombre del módulo limitado a una lista cerrada por el analizador de argumentos (`motor_cedial/__main__.py:8`, `motor_cedial/__main__.py:20`, `motor_cedial/__main__.py:76`).
- **Deserialización:** solo `json` (`motor_cedial/__main__.py:80`).
- **Rutas tomadas de la entrada:** ninguna. Las únicas rutas externas son los dos argumentos de la CLI, que elige quien la ejecuta (`motor_cedial/__main__.py:75-77`). Ningún campo del JSON se abre como fichero: las evidencias son textos (`motor_cedial/m05.py:67-68`). Las rutas de los locks proceden del repositorio y se comprueba que queden dentro de él y que su huella coincida (`motor_cedial/m05.py:119-123`).
- **Escritura de la salida:** la CLI crea la carpeta con `exist_ok=False` y escribe tres ficheros (`motor_cedial/__main__.py:82-85`); si la carpeta existe, termina con código 2 sin tocarla (`tests/test_cli.py:39-44`). **No puede sobrescribir** una salida anterior (`MANUAL-CEDIAL.md:247`).
- **Constructor del portal:** se niega a escribir sobre el repositorio o una carpeta que lo contenga (`portal/construeix.py:91-93`) y solo vacía una carpeta que lleve su marca (`portal/construeix.py:71-80`); calcula la demostración antes de tocar la salida (`portal/construeix.py:94`). Test: `tests/test_portal.py:111-121`.
- **Programas que sí sobrescriben, a propósito o sin aviso:** `tests/actualitza_exemples.py` reescribe ejemplos y salidas versionados (`tests/actualitza_exemples.py:104-109`) y pide revisar el diff (`tests/actualitza_exemples.py:9`); los dos generadores de dictamen guardan en una ruta absoluta fuera del repositorio sin comprobar si existe (`build_patient_discovery_dictamen.py:779-780`, `build_veuclin_cat_dictamen.py:366-367`).

### 3.5. Qué podría proponerse como N/A

- Inyección SQL y NoSQL: no hay base de datos. CSRF, CORS, cabeceras de sesión y *rate limiting*: no hay servidor ni estado de sesión (`formulari/README.md:3`). SSRF: ni el motor ni las páginas hacen peticiones (§3.2; `motor_cedial/m05.py:127-128`). XXE: no se analiza XML. Subida de ficheros: los ficheros se leen en el navegador y no se envían (`pipeline/index.html:94`).

### 3.6. Qué falta

- **Comando propuesto por el pipeline.** El pipeline genera un comando para pegar en una terminal (`pipeline/index.html:27`). Los módulos siguientes que declara el fichero cargado se aceptan con solo ser cadenas (`pipeline/index.html:61`) y entran sin comillas en el comando (`pipeline/index.html:69`, `pipeline/index.html:91`); el nombre del fichero se entrecomilla con comillas dobles (`pipeline/index.html:68`), que no impiden la sustitución de órdenes en un intérprete POSIX. El escapado para HTML es correcto; lo que falta es validar contra la lista de módulos, que el mismo fichero ya tiene (`pipeline/index.html:37`) y que sí aplica a `derivacions` (`pipeline/index.html:63`).
- **Importación en el formulario.** Las claves de `identitat` se usan para localizar cualquier control por su `name`, sin lista permitida ni escapado del selector (`formulari/index.html:443`); lo mismo con los identificadores de respuesta (`formulari/index.html:444`), aunque estos sí se avisan cuando no corresponden (`formulari/index.html:461`).
- **Informes Markdown.** Solo M05 a M09 neutralizan el texto de la entrada (`motor_cedial/m05.py:315-316`, `motor_cedial/m09.py:196`); otros insertan `expedient` tal cual (`motor_cedial/m00.py:57`, `motor_cedial/m14.py:46`, `motor_cedial/m17.py:33`).
- **Política de seguridad de contenido (CSP)** u otra defensa en profundidad frente a una inserción sin escapar → «No encontrado en el código ni en specs».
- **Límites de tamaño, profundidad o tiempo** de la entrada → «No encontrado en el código ni en specs». Un valor no finito en un objeto libre provoca un error de canonicalización (`motor_cedial/m05.py:35-36`) que la CLI no captura (`motor_cedial/__main__.py:90`).
- **Consulta de tablas con claves del fichero** sin comprobar que sean propias, en el revisor (`revisor/index.html:293`); el pipeline sí lo comprueba (`pipeline/index.html:45-46`).

## 4. Protección de datos (§7.4)

### 4.1. Qué datos maneja (borrador de inventario)

| Dato | Dónde aparece | ¿Personal? | Evidencia |
|---|---|---|---|
| Identificador del revisor y fecha de revisión de cada hecho | Entradas, resultados, registro de supervisión | Sí, de profesionales | `motor_cedial/m05.py:85-86`, `revisor/index.html:33` |
| Solicitante, organización y responsables | Formulario; entrada de M01 | Sí, si se escribe un nombre | `formulari/index.html:184`, `motor_cedial/m01.py:35-36` |
| Actores: nombre, entidad jurídica, país, actividades | Revisor; entrada de M04 | Normalmente organizaciones | `revisor/actors-rols.js:13` |
| Participantes, abstenciones, responsable y firma de la decisión | Entrada de M17 | Sí | `motor_cedial/m17.py:19-25` |
| Texto libre: finalidad, contexto, declaraciones, notas, justificaciones | Todas las herramientas | Puede contener cualquier dato | `formulari/index.html:162`, `motor_cedial/m05.py:96-97` |
| Marca de tiempo de creación | JSON del formulario | No por sí sola | `formulari/index.html:435` |
| Datos de pacientes | No previstos | Solo los excluye un aviso | `formulari/index.html:88`, `MANUAL-CEDIAL.md:291` |
| Nombres de dos personas, como promotoras de un proyecto, en el texto de un borrador de dictamen | Un programa auxiliar de la raíz del repositorio | Sí | `build_veuclin_cat_dictamen.py:211` |

Propietario de cada dato, base jurídica y política de retención → «No encontrado en el código ni en specs».

### 4.2. Qué se guarda en `localStorage`

- **Solo lo usa el formulario**, en tres puntos: guardar, borrar y recuperar (`formulari/index.html:456`, `formulari/index.html:462`, `formulari/index.html:464`). En el revisor, el pipeline, la demostración y la portada hay 0 apariciones de `localStorage`, `sessionStorage`, `indexedDB` y `document.cookie`; el revisor conserva su trabajo descargando un fichero (`revisor/index.html:336`, `revisor/index.html:385`). La documentación del portal lo dice en plural, «Les eines desen l’esborrany només al navegador» (`portal/README.md:23`); el código solo lo hace en el formulario.
- **Clave:** una sola, `cedial-formulari-preparacio` (`formulari/index.html:455`).
- **Contenido:** el expediente completo en JSON (`formulari/index.html:456`): formato, marca de tiempo, los diez campos de identificación (`formulari/index.html:179-185`), todas las respuestas —incluidas las de preguntas ocultas, que no se exportan (`formulari/index.html:427-430`)—, notas, revisor y fecha (`formulari/index.html:434-435`).
- **Cuándo:** 250 ms después de cada cambio (`formulari/index.html:457-458`), al pulsar «Desa» (`formulari/index.html:459`) y tras importar (`formulari/index.html:461`).
- **Borrado:** solo con el botón de vaciar, previa confirmación (`formulari/index.html:462`). Sin caducidad y sin cifrado.
- **Lectura:** al abrir la página se aplica con la misma función que una importación (`formulari/index.html:464`).

### 4.3. Cifrado y transporte

- El código no cifra nada. SHA-256 se usa como huella de integridad, no como protección de confidencialidad (`motor_cedial/m05.py:38-39`, `motor_cedial/README.md:62`). Las salidas son ficheros de texto UTF-8 (`motor_cedial/__main__.py:69-71`).
- Las páginas no transmiten datos (§3.2). La configuración de TLS del sitio publicado corresponde a la plataforma → «No encontrado en el código ni en specs».
- El manual lista el cifrado en tránsito y en reposo entre lo pendiente para un despliegue institucional (`MANUAL-CEDIAL.md:540`). Si se acepta que hoy solo se manejan datos sintéticos, el cifrado en reposo podría proponerse como N/A para el prototipo.

### 4.4. Minimización y datos de prueba

- El formulario no exporta preguntas sin respuesta ni respuestas de preguntas ocultas (`formulari/index.html:430-432`, `MANUAL-CEDIAL.md:293`). La exportación para M05 incluye solo los hechos de su contrato (`revisor/index.html:300`).
- Los datos de prueba se declaran sintéticos (`README.md:38`, `portal/expedient_demo.py:1-3`), el manual exige que ejemplos y pruebas no lleven datos identificativos de pacientes (`MANUAL-CEDIAL.md:352`) y la demostración lo avisa (`demo/index.html:66`). Excepción ya señalada por el proyecto: el formulario de ejemplo que se publica sitúa su caso ficticio en un hospital real (`portal/README.md:22`, `exemples/formulari-peticionari-complet-sintetic.json:13`); el nombre de ese hospital aparece en 6 líneas de 3 ficheros versionados.
- **Búsqueda de datos personales en el árbol versionado** (ficheros de texto): correos electrónicos, 0; patrón de DNI o NIE, 0; teléfonos, 0; IBAN, 0. **Nombres de persona precedidos de tratamiento profesional: 1 línea, en 1 fichero**, con dos nombres presentados como promotores de un proyecto y, en la línea siguiente, un centro real (`build_veuclin_cat_dictamen.py:211-212`). Rutas absolutas con un nombre de cuenta local: 5, en 3 ficheros (`MANUAL-CEDIAL.md:232`, `build_patient_discovery_dictamen.py:13-19`, `build_veuclin_cat_dictamen.py:13-16`). Los valores de «revisor» de ejemplos y salidas son etiquetas ficticias (`portal/expedient_demo.py:73`).
- Dos programas contienen el texto de borradores de dictamen sobre proyectos con nombre, sin indicación de que sean sintéticos: en ellos hay 0 apariciones de «sintètic», «fictici» o «exemple» (`build_patient_discovery_dictamen.py:366-371`, `build_veuclin_cat_dictamen.py:214-215`). Uno de los dos es el que contiene los nombres de persona. Su clasificación y la base para conservarlos en el repositorio → «No encontrado en el código ni en specs».

### 4.5. Qué falta

- Decidir sobre los nombres de persona y los borradores de dictamen que ya están en el árbol versionado (y, por tanto, en el historial): no hay clasificación ni un control que los detecte → «No encontrado en el código ni en specs».
- Clasificación de la información, inventario con propietario y retención, procedimientos de acceso, rectificación y eliminación, y revisión de transferencias a terceros → «No encontrado en el código ni en specs». El manual enumera parte como pendiente (`MANUAL-CEDIAL.md:541-546`).
- Un control técnico frente a la introducción de datos de pacientes: hoy solo hay avisos (`formulari/index.html:88`, `index.html:54`).

## 5. Configuración, permisos e infraestructura (§7.5)

No hay servidores, contenedores ni infraestructura como código. La única infraestructura es el CI y, si se activa, el sitio estático.

| Aspecto | Pruebas | Portal |
|---|---|---|
| Disparadores | *Push* a `main` y *pull request* (`.github/workflows/tests.yml:3-6`) | *Push* a `main`, *pull request* y manual (`.github/workflows/portal.yml:3-7`) |
| Permisos | `contents: read` (`.github/workflows/tests.yml:8-9`) | Por defecto `contents: read` (`.github/workflows/portal.yml:9-10`); construcción, además `pages: read` (`.github/workflows/portal.yml:20-22`); publicación, `pages: write` e `id-token: write` (`.github/workflows/portal.yml:59-61`) |
| Acciones de terceros | `actions/checkout@v7`, `actions/setup-python@v7`, `actions/setup-node@v7` (`.github/workflows/tests.yml:28-33`) | `actions/checkout@v7`, `actions/setup-python@v7` (`.github/workflows/portal.yml:26-27`), `actions/upload-pages-artifact@v5` (`.github/workflows/portal.yml:50`), `actions/deploy-pages@v5` (`.github/workflows/portal.yml:68`) |
| Cómo están fijadas | Por etiqueta de versión mayor, no por SHA | Igual |
| Secretos | Ninguno | Solo el token de la ejecución, para leer si Pages está activado (`.github/workflows/portal.yml:38-41`) |
| Ejecutores | Dos etiquetas flotantes y una versión fija (`.github/workflows/tests.yml:23-26`) | Etiqueta flotante (`.github/workflows/portal.yml:19`, `.github/workflows/portal.yml:58`) |
| Órdenes | La batería de pruebas (`.github/workflows/tests.yml:36-37`) | El constructor del portal (`.github/workflows/portal.yml:31-32`) y una consulta a la API (`.github/workflows/portal.yml:40-47`) |
| Datos no confiables en órdenes | Ninguno | Ninguno: el repositorio se toma de una variable de entorno (`.github/workflows/portal.yml:41`) |
| Condición para publicar | — | No ser *pull request*, ser `main` (`.github/workflows/portal.yml:37`) y que Pages tenga origen «GitHub Actions» (`.github/workflows/portal.yml:41-43`, `.github/workflows/portal.yml:57`) |

**Valoración del mínimo privilegio.** Los permisos están acotados: lectura por defecto y escritura en Pages solo en el trabajo que publica. El disparador es `pull_request`, no `pull_request_target` (`.github/workflows/portal.yml:6`), y la publicación exige una acción previa de una persona administradora (`portal/README.md:42`). Otros ajustes de configuración segura: finales de línea fijados para que las huellas no dependan del sistema (`.gitattributes:1-3`) y carpetas locales de salida y de credenciales ignoradas (`.gitignore:11-12`, `.gitignore:20`).

**Qué podría proponerse como N/A.** Contenedores, redes, cortafuegos, límites de recursos y parcheo de servidores: no existen.

**Qué falta**

- Fijar las acciones por SHA y actualizar sus versiones de forma automatizada → «No encontrado en el código ni en specs».
- Condicionar la publicación a las pruebas: el flujo del portal no las ejecuta ni depende del otro flujo (`.github/workflows/portal.yml:25-52`).
- Protección de la rama principal, revisores obligatorios, `CODEOWNERS`, reglas del entorno `github-pages` (`.github/workflows/portal.yml:62-64`) → «No encontrado en el código ni en specs» (son configuración de la plataforma; ver §10).

## 6. Secretos

- **Patrones de credenciales** (claves de AWS, tokens de GitHub, de Slack, de Google y de proveedores de IA, claves privadas PEM, JWT) en el árbol versionado: 1 línea coincidente, en 1 fichero, que es un falso positivo (un fragmento de una URL pública, `disseny/M11-alt-risc-producte/README.md:12`).
- **Palabras clave** (contraseña, secreto, token, clave de API, credencial): coincidencias en 2 ficheros. En el flujo del portal son el token de la ejecución y el permiso `id-token` (`.github/workflows/portal.yml:39`, `.github/workflows/portal.yml:61`); en el clasificador de `referencies/02_eines/` es texto jurídico sobre secretos comerciales.
- **Historial:** 0 líneas añadidas con esos patrones en todas las ramas (excluidos los PDF normativos) y 0 ficheros con nombre típico de secretos (`.env`, `.pem`, claves) en todo el historial.
- **Uso en el código:** no hay lectura de credenciales. La única variable de entorno que lee el código es el identificador del commit (`portal/construeix.py:110`).
- **Qué falta:** escaneo de secretos automatizado en el CI → «No encontrado en el código ni en specs». El estado del escaneo de la plataforma no es verificable desde el repositorio.

## 7. Dependencias

- **Motor, portal y generador de la guía:** solo biblioteca estándar de Python (`motor_cedial/README.md:5`; por ejemplo `motor_cedial/m05.py:2-5`, `portal/construeix.py:15-20`). Versión mínima documentada 3.9 (`MANUAL-CEDIAL.md:229`) y probada en CI junto con 3.12 (`.github/workflows/tests.yml:23-26`).
- **Páginas:** sin bibliotecas, empaquetador ni CDN (§3.2).
- **Pruebas:** `node`, con sus módulos integrados `fs` y `vm` (`tests/test_escapament_html.py:11`), instalado en el CI por versión mayor (`.github/workflows/tests.yml:33-35`).
- **Excepción:** los dos generadores de dictamen importan una biblioteca externa (`build_patient_discovery_dictamen.py:4`) y un módulo auxiliar desde una caché de plugins de una herramienta de agente, fuera del repositorio (`build_patient_discovery_dictamen.py:17-22`, `build_veuclin_cat_dictamen.py:12-14`). No los ejecuta el CI (`.github/workflows/tests.yml:36-37`).
- **Qué podría proponerse como N/A:** análisis de dependencias vulnerables (SCA) del motor y de las páginas, por no tener dependencias de terceros en ejecución.
- **Qué falta:** manifiesto de dependencias, SBOM, fichero de licencia y revisión de licencias de los documentos de terceros de `referencies/` → «No encontrado en el código ni en specs».

## 8. Otros apartados de la norma (resumen)

- **Controles automatizados (§7.6).** Hay pruebas con valor de seguridad: escapado (`tests/test_escapament_html.py:52-60`), integridad de locks (`tests/test_m05.py:142-153`), lista cerrada del portal (`tests/test_portal.py:62-70`), ausencia de red (`tests/test_m05.py:71-73`). SAST, DAST, SCA y escaneo de secretos en el CI → «No encontrado en el código ni en specs».
- **Registro y auditoría (§7.7).** No hay registro de eventos. La traza es el propio resultado, con las huellas de entrada, paquete y motor (`motor_cedial/m05.py:307-309`). El registro de accesos y exportaciones figura como pendiente (`MANUAL-CEDIAL.md:541`).
- **Incidentes, copias y recuperación (§7.8)** → «No encontrado en el código ni en specs»; el manual los lista como pendientes (`MANUAL-CEDIAL.md:544`, `MANUAL-CEDIAL.md:547`).

## 9. Hallazgos

Severidad razonada para el sistema **tal como es hoy** (prototipo local, sin servidor, con datos sintéticos). No se han identificado hallazgos críticos ni altos en ese estado. H-02 y H-04 subirían a alta si se tramitaran expedientes reales; H-05 depende de una comprobación que solo puede hacer una persona (si los nombres y los borradores son reales).

| ID | Severidad | Hallazgo | Evidencia | Por qué esa severidad | Tratamiento propuesto |
|---|---|---|---|---|---|
| H-01 | Media | El pipeline propone un comando de terminal con valores del fichero cargado sin validar ni entrecomillar de forma segura (AM-03) | `pipeline/index.html:61`, `pipeline/index.html:68-69`, `pipeline/index.html:91` | Efecto potencial alto (órdenes en el equipo de quien revisa), pero exige cargar un fichero hostil y pegar un comando que está a la vista | Aceptar solo módulos de la lista cerrada; no interpolar el nombre del fichero |
| H-02 | Media | Sin autenticación ni firma de revisiones y decisiones; antecedentes sin encadenar en M14, M17 y M18 (AM-05, AM-07) | `motor_cedial/contracte-entrada.md:32`, `motor_cedial/m17.py:21-25`, `motor_cedial/m18.py:30`, `motor_cedial/m14.py:27` | Límite conocido y documentado; hoy lo acota que todo resultado va marcado como no habilitado (`motor_cedial/m05.py:296`) | Decidir el mecanismo de identidad y firma antes de cualquier uso institucional |
| H-03 | Media | Cambios en `main` sin control de revisión demostrable; el lock no está firmado y quien escribe puede cambiar regla y huella (AM-04, AM-12) | `MANUAL-CEDIAL.md:526`, `MANUAL-CEDIAL.md:563`, `.github/workflows/portal.yml:4-5` | La integridad de las reglas es la propiedad central del proyecto y hoy descansa en una norma de proceso | Protección de rama con revisión obligatoria y pruebas requeridas; propietarios del código |
| H-04 | Media | Borrador en `localStorage` sin cifrar ni caducidad, con nombres y texto libre; frente a datos de pacientes solo hay un aviso; sin clasificación ni retención (AM-11) | `formulari/index.html:455-456`, `formulari/index.html:434-435`, `formulari/index.html:88` | Los datos no salen del equipo, pero persisten en navegadores que pueden ser compartidos y en un origen que puede compartirse con otros sitios | Clasificar los datos; decidir caducidad o guardado solo explícito |
| H-05 | Media | El árbol versionado contiene los nombres de dos personas y el texto de dos borradores de dictamen sobre proyectos con nombre, sin clasificación ni indicación de que sean sintéticos (AM-13) | `build_veuclin_cat_dictamen.py:211-212`, `build_veuclin_cat_dictamen.py:214-215`, `build_patient_discovery_dictamen.py:366-371` | Identifica a personas y recoge una valoración en borrador; no se publica (`portal/construeix.py:29-43`) y el repositorio es privado según el encargo, pero queda en el historial y retirarlo exige reescribirlo | Que una persona confirme si son reales; clasificar, y decidir si se retiran también del historial |
| H-06 | Baja | La publicación no depende de las pruebas (AM-08) | `.github/workflows/portal.yml:25-52` | La lista cerrada se aplica por construcción; el riesgo es publicar una regresión que las pruebas habrían detectado | Hacer que publicar requiera las pruebas |
| H-07 | Baja | Acciones fijadas por etiqueta y ejecutores flotantes; sin actualización automatizada (AM-10) | `.github/workflows/portal.yml:26-27`, `.github/workflows/tests.yml:28-33`, `.github/workflows/tests.yml:23-24` | Son acciones del proveedor de la plataforma y los permisos son mínimos | Fijar por SHA y automatizar la actualización |
| H-08 | Baja | El formulario usa claves del fichero importado como selectores, sin lista permitida (AM-02) | `formulari/index.html:443-444` | No hay ejecución de código; el efecto es alterar valores de controles | Limitar a los campos de identificación |
| H-09 | Baja | Informes Markdown que insertan `expedient` sin neutralizar en parte de los módulos (AM-15) | `motor_cedial/m00.py:57`, `motor_cedial/m14.py:46`, `motor_cedial/m17.py:33` | Solo afecta si un visor externo interpreta el HTML; el visor del portal lo escapa (`demo/index.html:86-91`) | Usar la misma neutralización en todos los informes |
| H-10 | Baja | Dos programas auxiliares cargan código de fuera del repositorio, usan una dependencia no declarada y contienen rutas con un nombre de cuenta local (AM-13, AM-14) | `build_patient_discovery_dictamen.py:13-22`, `build_veuclin_cat_dictamen.py:12-16`, `build_patient_discovery_dictamen.py:4` | Fuera del motor, del CI y de lo publicado | Decidir si deben estar versionados; si se quedan, declarar la dependencia y quitar las rutas |
| H-11 | Informativa | Escapado manual en cada inserción, test con cobertura parcial y ninguna defensa en profundidad (AM-01) | `tests/test_escapament_html.py:29-33`, `revisor/index.html:237` | El control actual funciona; es una fragilidad de mantenimiento | Ampliar el test; valorar una política de contenido |
| H-12 | Informativa | Robustez: sin límites de entrada, un error no capturado por la CLI y consulta de tablas con claves heredadas en el revisor (AM-16) | `motor_cedial/__main__.py:90`, `motor_cedial/m05.py:35-36`, `revisor/index.html:293` | Herramienta local; el efecto es un fallo o una fila con nombre incorrecto | Capturar el error; comprobar clave propia |
| H-13 | Informativa | El ejemplo que se publicaría nombra un hospital real y el sitio muestra el identificador del commit (AM-08) | `portal/README.md:22`, `portal/construeix.py:110` | Ya advertido por el proyecto; sin datos personales | Decidir antes de activar la publicación |
| H-14 | Informativa | Faltan los documentos de gobierno de seguridad: clasificación, registro de riesgos, respuesta a incidentes, canal de vulnerabilidades, licencia | `MANUAL-CEDIAL.md:536-547` | Carencia documental, no un defecto del código | Elaborarlos con sus responsables |
| H-15 | Informativa | La documentación del portal atribuye el borrador en `localStorage` a todas las herramientas; solo lo hace el formulario | `portal/README.md:23`, `formulari/index.html:455` | Imprecisión documental | Corregir el texto |

## 10. Lo que no se ha podido verificar

- **Configuración de la plataforma:** protección de ramas, revisiones de *pull request*, colaboradores, reglas del entorno de publicación, estado de Pages y del escaneo de secretos. No está en el árbol versionado; que el repositorio es privado y que `main` no está protegida son datos del encargo.
- **Ficheros binarios** (10 PDF, 4 PNG, 1 XLSX): las búsquedas de secretos y de datos personales cubren solo ficheros de texto.
- **Ejecución:** no se ha ejecutado la batería de pruebas, ni un escáner, ni un navegador real. H-01 y H-12 se han comprobado ejecutando en solo lectura el código de las páginas y del motor con el método de `tests/test_escapament_html.py:10-43`; con ese mismo método, una carga hostil en el editor de actores y en la matriz de cribado no produjo marcado sin escapar. Esas comprobaciones no quedan en el repositorio. H-08 procede solo de la lectura del código.
- **El clasificador de `referencies/02_eines/`** no se ha revisado en detalle.
- **Búsquedas por patrones:** reducen el riesgo de secretos o datos personales no detectados, no lo eliminan. Un nombre de persona sin tratamiento delante no lo encuentra ningún patrón; los dos de H-05 aparecieron por ir precedidos de uno.
- **Si las personas, el centro y los proyectos de H-05 son reales** y si los borradores proceden de documentación real: no es verificable desde el repositorio.
