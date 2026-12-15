# Informe de accesibilidad y compatibilidad

Documento propuesto, pendiente de aprobación del responsable técnico (`ramsestein`). Tarea `T-F06-05`, control `CT-39`. Código descrito: commit `5c089f8` (último cambio de código `44207d0`). Requisitos: RNF-006 (accesibilidad) y RNF-007 (compatibilidad), `docs/RESUMEN_PROYECTO.md:205-206`.

## 1. Resumen

- Las pruebas automáticas de accesibilidad (`tests/test_accessibilitat.py`, con `tests/dom_minim.js`) se han ejecutado solas: **23 pruebas, todas bien** (§3). Comprueban un subconjunto de WCAG 2.1 AA leyendo el HTML publicado y lo que el JavaScript de dos páginas escribe; no usan navegador.
- **Lo que RNF-006 pide y la prueba no cubre sigue sin hacerse:** el circuito completo solo con teclado, el lector de pantalla, el contraste del contorno del foco (1,75:1 sobre blanco, `Q-061`), lo que escribe el motor en marcha, y cualquier navegador que no sea Chromium (§4).
- **Compatibilidad: el circuito solo se ha visto funcionar en el navegador integrado de la aplicación de escritorio** (Chromium), en `T-014`, con la corrección de la credencial. No hay prueba automática con un navegador real, ni medida en Chrome y Edge «últimas dos versiones», ni en Firefox ni Safari (§5). La compatibilidad de Python y sistema operativo la cubre el diseño del CI, que no se ha ejecutado (la rama no se ha subido).
- **Estado propuesto de `CT-39`: `PENDING`.** Lo automático está hecho; la revisión manual y los navegadores dependen de personas (§6, §7).

## 2. Qué comprueban las pruebas automáticas

Fuente: docstring de `tests/test_accessibilitat.py:1-28` @ `5c089f8`. Tareas: `T-006` (la prueba de las páginas publicadas, `docs/logs/T-006_20261214-2315.md`) y `T-012` (lo que escribe el JavaScript, `docs/logs/T-012_20261214-2359.md`).

### 2.1. Páginas publicadas (`AccessibilitatTests`, `tests/test_accessibilitat.py:1095-1226` @ `5c089f8`)

Las páginas salen del constructor del sitio (`portal/construeix.py:44-95`: listas `PUBLICAT`, `MOTOR_PAGINA`, `AFEGITS`), tal como se publican; una página nueva queda cubierta sin tocar la prueba (`tests/test_accessibilitat.py:601-620`). Son siete: `index.html` (con motor y la forma sin motor), `demo/`, `formulari/`, `revisor/`, `pipeline/` y `motor/`.

| Prueba | Criterio WCAG 2.1 | Qué exige |
|---|---|---|
| `test_every_page_says_its_language` | 3.1.1 | `lang="ca"` en cada página |
| `test_every_page_has_a_title` | 2.4.2 | Título no vacío |
| `test_every_image_has_a_text_alternative` | 1.1.1 | Texto alternativo en `img` y `svg` |
| `test_every_form_control_has_an_accessible_name` | 1.3.1, 4.1.2 | Nombre accesible en cada campo (también `progress`, `meter`, roles ARIA de campo, `contenteditable`) |
| `test_every_button_and_link_has_a_name` | 4.1.2, 2.4.4 | Nombre en botones y enlaces (`summary` cuenta como botón) |
| `test_the_text_colours_of_the_palette_have_enough_contrast` | 1.4.3 | ≥ 4,5:1 para cada texto de cada página sobre su fondo, en reposo, con el ratón encima, con el foco y al pulsar; cálculo con un intérprete de CSS propio (`tests/test_accessibilitat.py:127-573`). Exige 4,5:1 también al texto grande |
| `test_no_low_contrast_colour_is_used_for_text` | 1.4.3 | Cada color que una hoja de estilo declara para texto |
| `test_the_pages_checked_are_the_ones_the_site_publishes` | — | Que las páginas comprobadas son las que el constructor publica, con el mismo texto |

### 2.2. Lo que escribe el JavaScript (`EscritAmbJavaScriptTests`, `:1016-1093`)

Node ejecuta los scripts del formulario y del revisor con un DOM mínimo escrito a mano (`tests/dom_minim.js`, 935 líneas) y una persona simulada (`US`, `:918-960`: responder, guardar, cargar el formulario sintético, exportar, imprimir, añadir evidencias, actores y roles). La página resultante pasa por las comprobaciones de nombre (campos, botones y enlaces, imágenes) y, en el formulario, por la de **nombre de grupo** de las opciones (`fieldset`/`legend` o `role="group"`). Lo que el DOM mínimo no sabe hacer queda anotado y la prueba falla si hay algo anotado (`:1024-1040`, casos en `:1073-1092`).

### 2.3. Que las comprobaciones detectan el fallo (`DeteccioTests`, `:1229-1424`)

Once pruebas con páginas mínimas: una página correcta no da fallos; cada comprobación detecta su incumplimiento; la fórmula del contraste da los valores de referencia; el estilo que recibe cada texto es el que aplicaría un navegador (tabla `ESTILS_ESPERATS`); el CSS que la prueba no sabe evaluar se da por incumplimiento, no se salta (`:1403`). Las 19 pruebas de las dos primeras clases son de `T-006`; las 4 de `EscritAmbJavaScriptTests`, de `T-012`.

### 2.4. Qué se corrigió

`T-006`: dos `aria-label` (`motor/index.html:96`, `revisor/index.html:73`), único incumplimiento que las ocho comprobaciones encontraron. `T-012`: seis líneas de `formulari/index.html` (`:103`, `:107`, `:399-401`, `:405`) para el `textarea` sin etiqueta que crea el JavaScript (`Q-059`), los grupos de opciones sin nombre y un identificador repetido que dejaba sin nombre al campo «Identificador d’expedient»; el ancla del primer enlace del índice pasó de `#expedient` a `#identificacio` (`Q-080`, abierta). Ningún color, disposición ni texto cambió.

## 3. Resultado de la ejecución

Ejecutado el 2026-12-15 solo este fichero, con `COVERAGE_FILE` fuera del repositorio (Windows 11, CPython 3.12.10, node v24.15.0):

```text
$ python -m unittest discover -s tests -p 'test_accessibilitat.py' -v
… (23 pruebas, todas «ok»: 8 de AccessibilitatTests, 11 de DeteccioTests, 4 de EscritAmbJavaScriptTests)
Ran 23 tests in 7.037s
OK
```

Los 0 incumplimientos son del subconjunto que la prueba sabe comprobar, no de WCAG 2.1 AA entero. La batería completa (545 pruebas, todas bien en `44207d0`) la ejecutó el agente que coordina; no se repite aquí.

## 4. Lo que las pruebas automáticas no cubren

| Qué | Por qué no está cubierto | Fuente |
|---|---|---|
| Lector de pantalla | No hay navegador ni tecnología de apoyo en la prueba; «nombre accesible» se calcula con reglas propias (label, `aria-label`, `aria-labelledby`, `title`), no con el árbol de accesibilidad real | `tests/test_accessibilitat.py:1-28` |
| Navegación real con teclado (orden de tabulación, trampas de foco, activar con Enter y Espacio, el circuito completo de RNF-006) | El DOM mínimo no calcula estilos ni disposición ni foco; RNF-006 pide «circuito completo recorrido solo con teclado» | `tests/dom_minim.js:1-26`; `docs/RESUMEN_PROYECTO.md:205` |
| Contraste del contorno del foco | No es texto: fuera del subconjunto. `--indigo-soft` da 1,75:1 sobre blanco; WCAG 1.4.11 pide 3:1. Decide `Q-061` (abierta) | `marca/clinic.css:52`, `:97` (según `docs/PREGUNTAS.md`, `Q-061`; sin verificar en este informe) |
| Color del texto de ejemplo (`placeholder`) y los estilos que inyecta `motor/pont.js` | Lo pone el navegador / queda fuera de la hoja de estilo; los segundos se calcularon a mano en `T-006` (de 5,43 a 8,34:1), fuera de la batería | `docs/logs/T-006_20261214-2315.md` |
| Lo que escribe el motor en marcha (resultado de una evaluación, tablas del expediente) | El motor no se ejecuta con el DOM mínimo (el `Worker` no responde) | `tests/dom_minim.js:1-26`; `docs/PREGUNTAS.md` `Q-081` |
| Lo que escriben los scripts de `motor/`, `demo/` y `pipeline/` | El DOM mínimo solo ejecuta `formulari/` y `revisor/` (`US`, `:918`); de las otras tres hay solo las comprobaciones estáticas. Medidas de apoyo de `T-012`: 0 incumplimientos (`Q-081`) | `tests/test_accessibilitat.py:918-960` |
| Contraste del texto que escribe el JavaScript | El contraste solo se calcula sobre el HTML publicado | `tests/test_accessibilitat.py:1-28` |
| Criterios WCAG fuera del subconjunto (tamaño y espaciado del objetivo, reflujo y zoom al 200-400 %, orden y significado de lo dinámico, mensajes de error, avisos al lector, `prefers-reduced-motion`…) | No hay prueba ni medida | No encontrado en el código ni en specs |
| Navegadores distintos de Chromium | Ninguna prueba abre un navegador | `motor/README.md:86` |
| Móvil y pantallas pequeñas | No hay prueba ni medida en dispositivos ni emulación; «dispositivos» no aparece como requisito en RNF-006/RNF-007 | `docs/RESUMEN_PROYECTO.md:205-206` |
| Herramienta automática de accesibilidad de terceros (la tarea la pide en «Validaciones obligatorias») | No se ha ejecutado ninguna (axe, Lighthouse, etc.): no hay ninguna aprobada en `docs/specs/` y añadirla sería una dependencia | `tareas/pendientes/T-F06-05_*.md`; no encontrado en specs |

## 5. Compatibilidad

### 5.1. Requisito

RNF-007: Python 3.9 o posterior en Linux y Windows (suite en verde en las cuatro combinaciones del CI: Python 3.9 y 3.12 en Linux y Windows, `.github/workflows/tests.yml:22-26`); navegadores: las dos últimas versiones de Chrome y de Edge, Firefox y Safari admitidos por diseño (`GUIA-VALIDACIO.md:13`); propuesto: circuito completo sin errores en Chrome y Edge (`docs/RESUMEN_PROYECTO.md:206`).

### 5.2. Dónde se ha visto funcionar

| Entorno | Qué se vio | Evidencia |
|---|---|---|
| Navegador integrado de la aplicación de escritorio (Chromium), contra el servicio local con usuario y contraseña de prueba | Se confirmó el fallo de `T-014` (el motor no cargaba con contraseña: 401) y, tras la corrección, el motor carga | `docs/logs/T-014_20261215-0023.md` §3 |
| Chromium, a mano, antes de la contraseña | Circuito completo con las carpetas del servidor | `motor/README.md:86` @ `5c089f8` |
| Node (no es un navegador) con el intérprete real de Pyodide | 19 de 19 módulos, resultados idénticos a los publicados | `tests/test_motor_navegador.py`, `tests/test_expedient_navegador.py`; `docs/logs/T-007_20261214-2332.md` |

**No se ha visto funcionar en Chrome ni en Edge por separado, ni en Firefox, ni en Safari, ni en ningún móvil.** `motor/README.md:86` lo dice: «No hi ha cap prova automàtica amb un navegador real». Tampoco en el entorno desplegado. La compatibilidad de Python y sistema operativo de las cuatro combinaciones del CI no se ha ejecutado: la rama no se ha subido a GitHub. En local, la batería se ejecuta en Windows con CPython 3.12.10; Python 3.9 y Linux no están verificados en esta máquina.

### 5.3. Requisitos del navegador por Pyodide 314.0.8

Pyodide 314.0.8 (Python 3.14.2, MPL-2.0: `portal/pyodide.lock.json:1-7` @ `5c089f8`) se sirve desde el propio sitio. Lo que el código exige al navegador:

- **WebAssembly:** el intérprete es `pyodide.asm.wasm` (9.597.892 octetos, `portal/pyodide.lock.json:13`); el servidor lo sirve como `application/wasm` (`portal/serveix.py:131`) y la política de contenido lleva `script-src … 'wasm-unsafe-eval'` (`:139-143`). Un navegador sin WebAssembly, o una política que lo bloquee, no puede cargar el motor.
- **Módulos ES, también en un hilo de trabajo:** `motor/treballador.mjs:3-4` usa `import`; el hilo se crea con `new Worker(url, { type: 'module' })` (`motor/expedient.js:414`). Requiere un navegador que soporte `Worker` de tipo módulo.
- **`fetch` con `credentials: 'same-origin'`** hacia el propio sitio (`motor/treballador.mjs:15`; `T-014`).
- Descarga y arranque del intérprete: unos 6,4 MB (`motor/README.md:45`) y «pot trigar uns segons» (`GUIA-VALIDACIO.md:16`).
- **Versión mínima de cada navegador:** No encontrada en el código ni en specs. Las «dos últimas versiones de Chrome y Edge» del requisito no están traducidas a números ni comprobadas. Si Pyodide 314.0.8 declara un mínimo propio, no está recogido en el repositorio.
- La página sin motor (`portal/circuit-sense-motor.html`, `portal/construeix.py:95`) no necesita WebAssembly.

## 6. Plan de revisión manual (estado `PENDING`)

Cierra lo que §4 y §5 dejan sin cubrir. Lo ejecutan personas, no un agente; no hay resultados.

**Qué se prueba, y en qué:**

| # | Prueba | Páginas | Navegador / equipo | Criterio de paso | Estado |
|---|---|---|---|---|---|
| M-01 | Circuito completo solo con teclado (sin ratón): abrir, rellenar el formulario, guardar, pasar al revisor, evaluar un módulo, ver resultado, exportar | `formulari/`, `revisor/`, `motor/` (con y sin contraseña) | Chrome y Edge, últimas dos versiones; Windows | Se completa sin ratón; el foco siempre es visible y nunca queda atrapado | `PENDING` |
| M-02 | Orden de tabulación y foco visible | Todas | Chromium | Orden lógico; contorno visible (ver M-04) | `PENDING` |
| M-03 | Lector de pantalla: leer la página, los campos con su nombre, los grupos de opciones y los avisos de resultado | `formulari/`, `revisor/`, `motor/` | NVDA con Chrome o Firefox (Windows); VoiceOver con Safari | Cada control se anuncia con nombre y rol; los resultados dinámicos se anuncian | `PENDING` |
| M-04 | Contraste del contorno del foco y de los iconos (1.4.11, 3:1) | Todas | Chromium | ≥ 3:1; si no, `Q-061` | `PENDING` |
| M-05 | Zoom al 200 % y 400 % y ventana estrecha | Todas | Chrome, Firefox | Sin pérdida de contenido ni de función; sin desplazamiento en dos dimensiones | `PENDING` |
| M-06 | Circuito completo (evaluar los 19 módulos) | `motor/` | Chrome, Edge, Firefox y Safari | 19 de 19 resultados sin errores en la consola | `PENDING` |
| M-07 | Móvil | `formulari/`, `revisor/`, `motor/` | Un teléfono Android y un iPhone, o emulación | Se puede completar el circuito o se anota la limitación | `PENDING` |
| M-08 | Texto de ejemplo (`placeholder`) y estilos inyectados por `motor/pont.js` | Páginas con motor | Chromium | ≥ 4,5:1 | `PENDING` |
| M-09 | Una herramienta de accesibilidad aprobada (si el responsable decide permitirla) sobre las siete páginas | Todas | — | 0 incumplimientos críticos o serios | `PENDING` |

**Quién:** el responsable funcional o de la UAT (`T-F06-06`) para M-01, M-03, M-06 y M-07; el responsable técnico para M-04, M-05, M-08 y M-09. Los resultados se anotan en la plantilla de abajo y los incumplimientos en `docs/generada/registro_defectos.md` (tarea `T-F06-03`, no se edita aquí). Una persona que use una tecnología de apoyo de verdad es preferible a quien la simula.

### 6.1. Plantilla de evidencia (una por prueba y por navegador)

```text
Prueba (M-nn):                       Fecha:
Persona (rol; sin nombre en el repositorio):
Equipo y sistema operativo:
Navegador y versión:                 Tecnología de apoyo y versión (si aplica):
Entorno (local / entorno de validación con datos ficticios) y versión del sitio (commit o etiqueta):
Pasos seguidos:
Resultado (PASS / FAIL / N/A propuesto):
Incidencias (ID en registro_defectos.md, descripción, página, elemento):
Captura o grabación (ruta o enlace; sin datos reales):
Observaciones:
Revisado por el responsable técnico (fecha, decisión):
Estado: PENDING
```

## 7. Criterios de aceptación de `T-F06-05`

| Criterio | Estado propuesto | Evidencia |
|---|---|---|
| Cada RNF de accesibilidad y compatibilidad tiene prueba y resultado | `PENDING` | RNF-006: 23 pruebas bien (§3) para el subconjunto automático; la revisión manual (§6) sin hacer. RNF-007: ningún navegador distinto del integrado ha visto el circuito (§5.2); el CI de Python y sistema operativo no se ha ejecutado |
| Las incidencias detectadas se registran en el registro de defectos | `PENDING` | Incidencias conocidas para anotar en `docs/generada/registro_defectos.md` (lo escribe `T-F06-03`): contorno del foco a 1,75:1 (`Q-061`, abierta), ancla `#expedient` → `#identificacio` (`Q-080`), cobertura de `motor/`, `demo/` y `pipeline/` (`Q-081`). Las de `T-006` y `T-012` (`Q-059`, `Q-060`) se corrigieron en `T-012` |

Validaciones obligatorias de la tarea: «herramienta de accesibilidad automatizada» (la prueba propia de `T-006` y `T-012`, ejecutada: §3) y «E2E en los entornos de compatibilidad declarados» (no ejecutado: no hay navegador distinto del integrado; §5.2).

## 8. Lo que depende de personas

- **Responsable técnico:** decidir `Q-061` (color del foco), `Q-080`, `Q-081`, y `Q-112` (si se admite una herramienta de accesibilidad de terceros o una prueba con navegador real, y cuántas versiones de Chrome y Edge cuentan como «las dos últimas»).
- **Responsable funcional / UAT:** ejecutar M-01, M-03, M-06 y M-07 con la plantilla de §6.1 y anotar el navegador.
- **Responsable de operación:** repetir M-06 en el entorno de validación desplegado con contraseña (el entorno no se ha probado: ningún resultado de Sliplane).
