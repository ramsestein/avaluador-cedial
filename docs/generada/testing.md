# Estrategia de testing y pipeline de CI

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 46 y 74
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

Los resultados de comandos se citan como «ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0».

## 1. Resumen

- **Marco único:** `unittest` de la biblioteca estándar, lanzado con `python -m unittest discover -s tests -v` (`MANUAL-CEDIAL.md:299-301`).
- **Resultado de la única ejecución:** `Ran 195 tests in 99.416s`, `OK`; 0 fallos, 0 errores, 0 omitidos, código de salida 0 («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). Son 195 métodos de test repartidos en 30 ficheros `tests/test_*.py`; un método que usa `subTest` cuenta una sola vez.
- **Alcance declarado:** los 19 módulos, los ejemplos publicados, las tres herramientas HTML ejecutadas con `node` y la construcción del portal; antes de aceptar un cambio se ejecutan todas las pruebas (`MANUAL-CEDIAL.md:303`).
- **Datos:** solo sintéticos (`tests/m06_fixtures.py:1`, `tests/casos_m05.json:2`).
- **Documento de estrategia o plan de testing:** «No encontrado en el código ni en specs». Lo que sigue describe la estrategia tal como está implementada. El manual fija el principio: los casos de prueba son una de las cuatro capas del determinismo (`MANUAL-CEDIAL.md:47`), cada regla debe tener caso de prueba (`MANUAL-CEDIAL.md:321-323`) y un cambio normativo exige un conjunto mínimo de casos (`MANUAL-CEDIAL.md:454-464`).

## 2. Tipos de test: criterio de clasificación

El repositorio solo habla de «proves unitàries i de regressió» (`MANUAL-CEDIAL.md:78`). La clasificación siguiente es de este documento, con el criterio aplicado a cada fichero:

| Tipo | Criterio |
|---|---|
| Unitario | Llama en proceso a funciones de un solo módulo del motor (`evaluate`, `validate`, `load_package`) con los ficheros reales de su paquete, sin resultados reales de otros módulos |
| Integración entre módulos | La entrada incorpora la entrada y la huella de uno o más antecedentes, que el módulo probado recalcula de verdad |
| Contrato entre componentes | Comprueba que lo que produce un componente (formulario, revisor, pipeline, diseño versionado) es aceptado o reconocido por otro, cruzando JavaScript y Python |
| Componente JavaScript | Ejecuta con `node` funciones reales de una herramienta HTML sobre un DOM falso, sin llegar al motor |
| E2E de línea de órdenes | Lanza `python -m motor_cedial` como subproceso y comprueba código de salida, salida estándar y ficheros escritos |
| Regresión de salidas | Compara ficheros versionados con lo que el motor calcula ahora |
| Construcción del portal | Construye el sitio en una carpeta temporal y comprueba su contenido |
| Seguridad (escapado) | Inyecta un valor HTML malicioso y comprueba que llega escapado |
| Estático | Lee un fichero como texto y comprueba cadenas, sin ejecutarlo |
| E2E en navegador real | «No encontrado en el código ni en specs» |

## 3. Qué cubre cada fichero de `tests/`

Fuente de la columna «N.º»: recuento por fichero de la salida `-v` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). Suma: 195.

| Fichero | N.º | Qué comprueba | Tipo |
|---|---|---|---|
| `test_cli.py` | 2 | La CLI escribe los tres ficheros, imprime la huella que debe declarar M06 y rechaza una carpeta existente o un JSON con clave duplicada (`tests/test_cli.py:21-50`) | E2E de línea de órdenes |
| `test_escapament_html.py` | 2 | Revisor y pipeline escapan los valores de JSON de terceros antes de `innerHTML` (`tests/test_escapament_html.py:1`, `tests/test_escapament_html.py:52-60`) | Seguridad (con `node`) |
| `test_exemples.py` | 4 | Todos los ejemplos del motor se ejecutan; cada salida publicada está mapeada y coincide con el motor; ninguna contiene rutas de máquina (`tests/test_exemples.py:11-36`) | Regresión de salidas |
| `test_formulari.py` | 6 | El HTML del formulario contiene una vez cada pregunta versionada en `disseny/`, no tiene rutas IVDR, se declara no ejecutable y no depende de red (`tests/test_formulari.py:12-70`) | Estático |
| `test_formulari_respostes.py` | 5 | No exporta preguntas sin respuesta; las condicionales ocultas quedan solo en el borrador; importar sustituye y rechaza ficheros ajenos (`tests/test_formulari_respostes.py:95-121`) | Componente JavaScript |
| `test_formulari_revisor.py` | 9 | Formulario y revisor cubren todas las preguntas canónicas; las declaraciones sobreviven a la carga; el cribado del revisor coincide con `m06.SCREEN` y su exportación la acepta `m06.validate` (`tests/test_formulari_revisor.py:124-135`, `tests/test_formulari_revisor.py:152-156`, `tests/test_formulari_revisor.py:193-197`) | Contrato |
| `test_guia_revisor.py` | 6 | `revisor/guia-extraccio.js` es igual a lo que genera `revisor/genera-guia.py`; cada pregunta de `disseny/` tiene guía completa (`tests/test_guia_revisor.py:14-28`) | Contrato |
| `test_m00.py` | 2 | Instantánea determinista con los paquetes M05–M13; entrada inválida rechazada (`tests/test_m00.py:13-26`) | Unitario |
| `test_m01.py` | 3 | Delimita un expediente completo; sin declaración de conflictos queda pendiente; determinismo (`tests/test_m01.py:12-23`) | Unitario |
| `test_m02.py` | 3 | Separa hechos validados, carencias y contradicciones; rechaza evidencias y fechas inválidas (`tests/test_m02.py:24-44`) | Unitario |
| `test_m03.py` | 3 | Solo reutiliza la dimensión coincidente; ausencias y unidad distinta no cierran el caso (`tests/test_m03.py:21-36`) | Unitario |
| `test_m04.py` | 7 | Inventario de actores y roles: pendientes, conflictos, regímenes, traspasos a M07 y M09, entradas inválidas (`tests/test_m04.py:14-61`) | Unitario |
| `test_m05.py` | 22 | Los casos de `tests/casos_m05.json`; cada regla de la tabla de decisión se activa; un hecho ausente nunca se toma por negativo; integridad del lock (`tests/test_m05.py:16-37`, `tests/test_m05.py:142-153`) | Unitario |
| `test_m06.py` | 23 | Casos de diseño y cobertura de reglas; huella de M05 falsificada rechazada; lock; un test lanza la CLI (`tests/test_m06.py:19-30`, `tests/test_m06.py:68-72`, `tests/test_m06.py:180-207`) | Integración M05→M06 (y un E2E de CLI) |
| `test_m07.py` | 14 | Cadena real M05→M06→M07 para las cuatro clases; antecedentes falsificados; un test lanza la CLI (`tests/test_m07.py:34-41`, `tests/test_m07.py:106-110`, `tests/test_m07.py:159-167`) | Integración (y un E2E de CLI) |
| `test_m08.py` | 11 | Sistema de IA: casos positivos, negativos y de frontera; un hecho desconocido nunca da «no IA»; lock (`tests/test_m08.py:41-77`, `tests/test_m08.py:140-148`) | Unitario |
| `test_m09.py` | 6 | Ámbito y exclusiones sobre un M08 recalculado; huella alterada y lock (`tests/test_m09.py:33-49`, `tests/test_m09.py:82-103`) | Integración M08→M09 |
| `test_m10.py` | 4 | Un indicio nunca confirma una infracción; se verifica la cadena con M09 (`tests/test_m10.py:12-32`) | Integración |
| `test_m11.py` | 3 | Condiciones de alto riesgo por producto con las cadenas M07, M09 y M10 reales (`tests/test_m11.py:43-56`, `tests/test_m11.py:60-87`) | Integración |
| `test_m12.py` | 3 | Anexo III, filtro y perfilado resueltos de forma conservadora; cadena verificada (`tests/test_m12.py:25-47`) | Integración |
| `test_m13.py` | 3 | Disparadores de transparencia y GPAI; cadena verificada (`tests/test_m13.py:31-55`) | Integración |
| `test_m14.py` | 6 | Bloquea sin paquete aprobado y no acepta un paquete autodeclarado; el registro aprobado se simula (`tests/test_m14.py:19-57`) | Unitario (con doble de prueba) |
| `test_m15.py` | 9 | Recalcula M14 y su huella; la rama «conforme» usa un M14 resuelto simulado (`tests/test_m15.py:22-24`, `tests/test_m15.py:27-74`) | Integración M14→M15 (con doble) |
| `test_m16.py` | 5 | No acepta un M15 escrito a mano ni política y plantilla autodeclaradas; prepara la propuesta sin decidir (`tests/test_m16.py:30-58`) | Integración M15→M16 (con doble) |
| `test_m17.py` | 2 | Pendiente hasta que hay decisión; registra la decisión adoptada (`tests/test_m17.py:8-15`) | Unitario |
| `test_m18.py` | 2 | Sin cambios no hay reevaluación; una fuente nueva abre una tarea (`tests/test_m18.py:8-18`) | Unitario |
| `test_pipeline.py` | 7 | El pipeline reconoce entradas y resultados de los 19 módulos del expediente sintético, sigue los pasos que declara el motor y no se rompe con ficheros inesperados (`tests/test_pipeline.py:68-120`) | Contrato |
| `test_portal.py` | 7 | Lista cerrada de ficheros, copias byte a byte, enlaces internos y sin red, demostración igual al motor, construcción reproducible, no escribe sobre el repo, el visor escapa valores (`tests/test_portal.py:62-135`) | Construcción del portal y seguridad |
| `test_revisor_actors.py` | 6 | El revisor exporta una entrada M04 que el motor resuelve; los criterios del navegador coinciden con el JSON canónico; el pipeline la reconoce (`tests/test_revisor_actors.py:45-70`) | Contrato |
| `test_revisor_exportacions.py` | 10 | Las exportaciones del revisor para M04, M05 y M06 pasan los validadores del motor; una revisión no pierde ni inventa datos (`tests/test_revisor_exportacions.py:1-5`, `tests/test_revisor_exportacions.py:125-195`) | Contrato |

Ficheros de apoyo: `tests/m06_fixtures.py` construye entradas M06 sintéticas a partir de los casos de diseño (`tests/m06_fixtures.py:8`, `tests/m06_fixtures.py:22-25`); `tests/actualitza_exemples.py` es a la vez utilidad de mantenimiento y biblioteca del test de ejemplos (`tests/test_exemples.py:5`); `tests/casos_m05.json` contiene los casos de M05 (`tests/test_m05.py:10`).

## 4. Técnicas usadas

| Técnica | Cómo está hecha | Fuente |
|---|---|---|
| DOM falso en `node` | El test lleva un programa JavaScript en una cadena, define objetos `document` y `window` mínimos, extrae con una expresión regular el bloque `<script>` del HTML real, lo evalúa con `vm.runInThisContext`, lanza `node -e` y lee un JSON de la salida estándar | `tests/test_escapament_html.py:10-27`, `tests/test_escapament_html.py:49-50` |
| API de prueba en `window` | Las herramientas exponen objetos que los tests usan, como `CEDIAL_REVISOR_CONTRACT` y `CEDIAL_PIPELINE` | `tests/test_escapament_html.py:29`, `tests/test_pipeline.py:22` |
| Límite reconocido del DOM falso | No tiene filas de hechos: las ediciones se hacen sobre el estado | `tests/test_revisor_exportacions.py:3-4` |
| Ejemplos como casos | Se recorren todas las entradas `exemples/MXX/*.json` y se exige que haya más de 15 | `tests/actualitza_exemples.py:46-51`, `tests/test_exemples.py:11-19` |
| Reproducibilidad de salidas | Se recalcula lo que escribiría la CLI y se compara el texto exacto con `sortides/`; si difiere, se regenera con `python tests/actualitza_exemples.py` y se revisa el diff | `tests/actualitza_exemples.py:79-84`, `tests/test_exemples.py:25-30`, `motor_cedial/README.md:70` |
| Casos dirigidos por datos | Un bucle con `subTest` sobre un JSON de casos con resultado esperado | `tests/test_m05.py:16-23`, `tests/test_m06.py:19-28` |
| Cobertura de reglas | El conjunto de reglas activadas por los casos debe ser igual al de la tabla de decisión | `tests/test_m05.py:25-28`, `tests/test_m06.py:29-30` |
| Determinismo y no mutación | Dos evaluaciones dan el mismo resultado e informe y la entrada no cambia | `tests/test_m05.py:64-69` |
| Guardia de red | `socket.socket` se sustituye por un fallo durante la evaluación, en los tests de M00 a M13; en HTML se prohíben `fetch(` y URL absolutas | `tests/test_m00.py:15`, `tests/test_m05.py:71-73`, `tests/test_m13.py:50`, `tests/test_formulari.py:66-70`, `tests/test_portal.py:77-81` |
| Integridad de paquetes | Se copia el paquete a una carpeta temporal, se altera un byte y se espera `PackageError`; el lock no se repara solo | `tests/test_m06.py:180-193`, `tests/test_m07.py:147-157` |
| Cadena de huellas | Una huella de antecedente falsificada o desfasada se rechaza | `tests/test_m06.py:68-72` |
| Dobles de prueba | `patch.object` simula un registro aprobado o un antecedente resuelto que la versión actual no puede producir | `tests/test_m14.py:37`, `tests/test_m15.py:22-24`, `tests/test_m15.py:50` |
| Subproceso real | La CLI se lanza con el mismo intérprete y `PYTHONUTF8=1` | `tests/test_cli.py:15-17` |
| Construcción reproducible | El sitio se construye dos veces y se comparan los bytes; la demostración no contiene rutas de máquina | `tests/test_portal.py:100-109` |
| Estado esperado fijado | El estado y la conclusión de los 19 módulos de la demostración están escritos en el test | `tests/test_portal.py:13-23`, `tests/test_portal.py:87-90` |
| Valor malicioso | Una cadena con `<img onerror>` debe aparecer escapada | `tests/test_escapament_html.py:8`, `tests/test_portal.py:123-132` |
| Carpetas temporales | Los tests escriben en `tempfile.TemporaryDirectory`, no en el repositorio | `tests/test_cli.py:22`, `tests/test_portal.py:53-55` |

## 5. Qué no se prueba

- **Navegador real** (pintado, eventos, CSS, `localStorage` real, descargas): «No encontrado en el código ni en specs». Las herramientas HTML solo se ejercitan sobre un DOM mínimo o falso (`tests/test_formulari_respostes.py:3-4`, `tests/test_revisor_exportacions.py:3-4`).
- **Validez jurídica de los resultados esperados:** las pruebas no autentican documentos ni revisores, no aprueban las reglas ni validan jurídicamente los resultados (`disseny/M05-qualificacio-mdr-ivdr/verificacio-tecnica.md:17`).
- **Ramas resueltas de M14 a M16 con datos reales:** solo con resultados simulados (`tests/test_m15.py:22-24`, `tests/test_m16.py:25-27`).
- **Sitio publicado** (pruebas de humo tras el despliegue) y los propios workflows: «No encontrado en el código ni en specs».
- **Scripts `build_*.py` de la raíz:** ningún test los referencia («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0», búsqueda de texto).
- **macOS:** no está en la matriz de CI (`.github/workflows/tests.yml:22-26`).
- **Rendimiento, carga, mutación o pruebas basadas en propiedades:** «No encontrado en el código ni en specs».
- **Ejecución sin `node`:** los tests lo invocan con `check=True` y sin condición de omisión (`tests/test_escapament_html.py:49`). No verificado qué ocurre si falta.
- **Python 3.9:** no verificado localmente; solo consta en la matriz de CI (`.github/workflows/tests.yml:25-26`).

## 6. Cobertura, linter, formatter y tipos

| Elemento | Situación |
|---|---|
| Medición de cobertura de líneas o ramas | «No encontrado en el código ni en specs» |
| Umbral de cobertura | «No encontrado en el código ni en specs» |
| Linter | «No encontrado en el código ni en specs» (hay comentarios `# noqa: E402`, por ejemplo en `portal/construeix.py:26-27`, pero ningún fichero de configuración ni paso de CI) |
| Formatter | «No encontrado en el código ni en specs» |
| Comprobación de tipos | «No encontrado en el código ni en specs» |
| Análisis estático de seguridad o de dependencias | «No encontrado en el código ni en specs» |

Lo que sí existe es una cobertura de reglas de negocio comprobada por test (apartado 4): para M05 y M06 todas las reglas de la tabla de decisión deben activarse (`tests/test_m05.py:25-28`, `tests/test_m06.py:29-30`).

## 7. Pipeline de CI paso a paso

Workflow «Proves» (`.github/workflows/tests.yml:1`).

| Paso | Qué hace | Fuente |
|---|---|---|
| 1. Disparo | `push` a `main` o cualquier `pull_request` | `.github/workflows/tests.yml:3-6` |
| 2. Permisos | Token con lectura de contenidos | `.github/workflows/tests.yml:8-9` |
| 3. Matriz | Cuatro jobs; `fail-fast: false` hace que los demás continúen aunque uno falle | `.github/workflows/tests.yml:15-17` |
| 4. Checkout | `actions/checkout@v7` | `.github/workflows/tests.yml:28` |
| 5. Python | `actions/setup-python@v7` con la versión de la matriz | `.github/workflows/tests.yml:29-31` |
| 6. Node | `actions/setup-node@v7` con node 24, porque los tests del revisor y del pipeline ejecutan JavaScript | `.github/workflows/tests.yml:32-35` |
| 7. Tests | `python -m unittest discover -s tests -v` | `.github/workflows/tests.yml:36-37` |

Matriz de sistemas y versiones (`.github/workflows/tests.yml:22-26`):

| Sistema | Python | Motivo que consta |
|---|---|---|
| `ubuntu-latest` | 3.12 | — |
| `windows-latest` | 3.12 | Comprueba que las huellas no dependen de los finales de línea (`.github/workflows/tests.yml:18-19`) |
| `ubuntu-24.04` | 3.9 | 3.9 es la mínima documentada y `ubuntu-latest` ya no la proporciona (`.github/workflows/tests.yml:20-21`) |
| `windows-latest` | 3.9 | Igual que las dos anteriores |

Qué bloquea y qué no:

| Elemento | ¿Bloquea? | Fuente |
|---|---|---|
| Un test que falla | Hace fallar el job de esa combinación: el paso no tiene `continue-on-error` | `.github/workflows/tests.yml:27-37` |
| Que ese fallo impida fusionar en `main` (check obligatorio, protección de rama) | «No encontrado en el código ni en specs»: no se define en ficheros del repositorio | — |
| Cobertura mínima, linter, formatter, tipos | No bloquean: no existen (apartado 6) | — |
| Construcción del portal | Un workflow aparte construye el sitio en cada *pull request* para comprobar que se puede construir; el constructor devuelve 2 si falla | `portal/README.md:40`, `portal/construeix.py:113-117` |
| Publicación del portal respecto a los tests | El workflow «Portal» no ejecuta la batería ni declara dependencia del workflow «Proves» | `.github/workflows/portal.yml:16-68` |

Artefactos:

- «Proves» no sube ningún artefacto; el único rastro es el log de `-v` (`.github/workflows/tests.yml:27-37`). Informe de tests en formato de máquina e informe de cobertura: «No encontrado en el código ni en specs».
- «Portal» sube el artefacto de Pages con el contenido de `_site` solo cuando va a publicar (`.github/workflows/portal.yml:48-52`).

Equivalencia con la ejecución local: el comando es el mismo (`.github/workflows/tests.yml:37`); la sesión local corresponde a la combinación Windows + Python 3.12 + node 24. No verificado: el resultado de las ejecuciones de CI en GitHub (no se ha consultado).

## 8. Discordancias detectadas

No se resuelven aquí; solo se anotan.

1. **Número de pruebas registrado.** Los registros de verificación técnica dicen que la suite completa tiene 140 pruebas (`disseny/M05-qualificacio-mdr-ivdr/verificacio-tecnica.md:7`, `disseny/M06-classificacio-mdr-ivdr/verificacio-tecnica.md:7`, `disseny/M07-via-reguladora/verificacio-tecnica.md:5`); la ejecución dio 195. El de M06 dice que 21 son de M06; `test_m06.py` ejecutó 23. Los recuentos de M05 (22) y M07 (14) sí coinciden («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).
2. **«Todos los ejemplos».** `motor_cedial/README.md:70` dice que la batería ejecuta todos los ejemplos de `exemples/`; el código recorre solo `exemples/MXX/*.json` y excluye uno (`tests/actualitza_exemples.py:25-28`, `tests/actualitza_exemples.py:46-51`). `exemples/formulari-m05-complet.json` y `exemples/prova-revisor-identitat.json` no aparecen en ningún test («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0», búsqueda de texto).
3. **Carpeta de salida de la documentación frente a un test.** Los comandos de ejemplo escriben en `sortides/MXX/` (`motor_cedial/README.md:46`, `pipeline/index.html:69`); `tests/test_exemples.py:21-23` exige que las carpetas de `sortides/M*/*/` con `resultat.json` sean exactamente las de `SORTIDES`. Deducido de la lectura; no verificado por ejecución.
4. **`node` no figura entre los requisitos** del manual (`MANUAL-CEDIAL.md:227-229`), aunque ocho ficheros de test lo invocan (por ejemplo `tests/test_pipeline.py:38`) y el mismo manual lo menciona al hablar de la suite (`MANUAL-CEDIAL.md:303`).
