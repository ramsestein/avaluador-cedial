# Diagnóstico: el Avaluador CEDIAL frente a Kodex

> **Qué es:** una foto del repositorio frente a los 82 controles y los 95 documentos de Kodex. **No es** el dictamen de ninguna puerta de Kodex: esas auditorías (`T-F01-01`, `T-F02-02`…) no se han ejecutado.
> **Qué se ha comparado:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`, Pull Request #3) con `ailabclinic/kodex` @ `6b201fb` (rama `plantilla-estructura`).
> **Quién y cuándo:** un agente de IA, el 2026-12-06, a petición de un miembro del equipo. La decisión sobre cada punto es de los responsables del proyecto.
> **Actualización (2026-12-06):** con el diagnóstico ya cerrado, la Pull Request #6 propone correcciones para los puntos 6 y 9 de §4.3 y para parte del 8 y del 10. Está sin fusionar. Se anotan en §4.4; salvo las remisiones a ese apartado, el documento no se ha modificado y sigue describiendo `4de2ff5`.
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Respuesta

**No cumple.** El proyecto no se creó desde la plantilla Kodex ni ha seguido su flujo, así que no ha superado ninguna puerta y no tiene tareas, logs ni aprobaciones que sirvan de evidencia.

| | Controles | |
|---|---:|---|
| Superados (`PASS`) | 0 | Kodex exige el log o el dictamen de una tarea y la confirmación del responsable técnico. No existe ninguna de las dos cosas |
| Incumplidos (`FAIL`) | 8 | Hay evidencia verificable de que no se cumplen hoy |
| Pendientes (`PENDING`) | 74 | Falta el artefacto, la tarea, una decisión humana o el permiso para comprobarlo |

Lo que hay de verdad detrás de esos 82 controles (detalle en `docs/CHECKLIST_TECNICO.md`):

| Situación real | Controles | Qué significa |
|---|---:|---|
| Cubierto | 1 | Existe y es verificable; solo falta formalizarlo |
| Parcial | 31 | Existe una parte, o un equivalente con otra forma |
| Ausente | 31 | No hay nada |
| Incumplido | 8 | Hay evidencia de lo contrario |
| N/A propuesto | 11 | No parece aplicable al sistema tal como es hoy; solo vale si lo aprueba el responsable del proyecto |

De los 95 documentos de la matriz documental, 38 tienen ahora un borrador en su ruta y ninguno es la salida aprobada de una tarea (§5).

Como dictamen de cierre sería `REJECTED`. Eso no dice que el proyecto esté mal hecho: dice que le falta casi todo el **proceso** que Kodex exige alrededor del código. El código en sí está bastante mejor de lo que esas cifras sugieren (§3).

## 2. Método y límites

- Se han leído las normas operativas de Kodex: `README.md`, `AGENTS.md`, `docs/CHECKLIST_TECNICO.md`, `docs/MATRIZ_DOCUMENTAL.md`, `docs/RESUMEN_PROYECTO.md`, `docs/PREGUNTAS.md`, las tareas `T-F00-01` y `T-F01-01`, y del Estándar los apartados §3, §5.5, §5.6, §8, §9.1 y §12.
- Cada control se ha contrastado con el árbol del repositorio en ese commit, con la configuración de GitHub leída por API y con ejecuciones reales (tests, medición de cobertura, construcción del portal).
- **Estados.** `FAIL` solo cuando hay evidencia verificable de incumplimiento y la aplicación del control no depende de una decisión pendiente. Todo lo demás es `PENDING`, incluidas las propuestas de «no aplica», porque en Kodex un `N/A` solo vale con la aprobación del responsable del proyecto.
- **Límites.**
  - La cuenta usada tiene permiso de escritura, no de administración: no puede ver si el escaneo de secretos y las alertas de dependencias están activados.
  - No se ha ejecutado ningún escáner de seguridad ni se ha instalado ninguna herramienta.
  - Las tres herramientas HTML no se han probado en un navegador real para este diagnóstico.
  - Los documentos de `docs/generada/` los han redactado agentes de IA. Sus citas `ruta:líneas` se han comprobado con un script (más de 2.900 citas en 21 documentos: todas apuntan a un fichero y a unas líneas que existen) y una muestra se ha leído a mano; no todas una por una.
  - No se ha evaluado la corrección jurídica de las reglas del motor: queda fuera de Kodex y el propio proyecto la declara pendiente (`MANUAL-CEDIAL.md:53`).

## 3. Lo que el proyecto ya tiene

Son puntos donde el control de Kodex está cubierto en lo sustancial o tiene un equivalente sólido. Cuentan como `PENDING` solo porque falta la tarea y la aprobación.

| Qué | Evidencia | Controles a los que ayuda |
|---|---|---|
| 195 tests automáticos que pasan en Linux y Windows, con Python 3.9 y 3.12, en cada Pull Request | `.github/workflows/tests.yml:22-37`; Pull Request #3: 5 comprobaciones superadas | CT-22, CT-31, CT-32, CT-33 |
| Casos de prueba negativos, desconocidos y contradictorios como norma, no como excepción | `MANUAL-CEDIAL.md:454-464`, `tests/test_m05.py:30`, `tests/test_m06.py:51` | CT-31 |
| Integridad verificable: paquetes de reglas con huellas, antecedentes recalculados, salidas reproducibles | `MANUAL-CEDIAL.md:49`, `MANUAL-CEDIAL.md:278`, `tests/test_exemples.py:25`, `tests/test_portal.py:100` | CT-07, CT-58 |
| Un contrato de entrada escrito por cada módulo | `motor_cedial/contracte-m06.md` y otros 18 | CT-07, CT-08 |
| Decisiones de diseño registradas, con procedimiento para corregirlas | `disseny/decisions/` (15), `MANUAL-CEDIAL.md:491-494` | CT-09 |
| Un manual que cubre arquitectura, uso, controles del proceso y cambios normativos | `MANUAL-CEDIAL.md:83-127`, `MANUAL-CEDIAL.md:225-303`, `MANUAL-CEDIAL.md:400-402` | CT-06, CT-60, CT-71 |
| Sin dependencias de terceros en ejecución, sin red, sin modelos | `MANUAL-CEDIAL.md:229`, `MANUAL-CEDIAL.md:34-35` | CT-47, CT-49 |
| Controles de seguridad con test: escapado de valores cargados, páginas sin red, portal con lista cerrada | `tests/test_escapament_html.py:52-57`, `tests/test_portal.py:62`, `tests/test_portal.py:77` | CT-43, CT-45 |
| Permisos mínimos en los workflows | `.github/workflows/tests.yml:8-9`, `.github/workflows/portal.yml:9-10` | CT-45 |
| Revisión periódica de las fuentes normativas, con fecha | `referencies/README.md:3` | CT-73 |

## 4. Lo que impide cumplir

### 4.1. Los ocho controles incumplidos

| Control | Qué falla | Quién puede resolverlo |
|---|---|---|
| CT-01 | La rama principal no está protegida, el Pull Request no es obligatorio y el repositorio no nació de la plantilla (`docs/generada/repositorio.md` §4) | Una persona administradora del repositorio; el origen fuera de la plantilla necesita una decisión (Q-001) |
| CT-51 | 5 de los 13 commits de `main` no proceden de ninguna Pull Request (son el historial anterior a la creación del repositorio) y las dos Pull Requests integradas las fusionó su autor sin revisión, una antes de que terminara el CI (`docs/generada/revision_codigo.md`) | Se resuelve hacia delante protegiendo la rama; lo ya integrado necesita una decisión (Q-001) |
| CT-21 | No hay reglas de desarrollo escritas ni plantilla de Pull Request | Responsable técnico |
| CT-18 | El CI existe pero no bloquea la integración, y le faltan linter, análisis estático, escaneos, SBOM y artefacto | Administración (comprobaciones obligatorias) y responsable técnico |
| CT-16, CT-36 | No hay linter, formatter, comprobación de tipos ni análisis estático | Responsable técnico |
| CT-15 | La estructura del repositorio no es la canónica y no hay fichero de dependencias | Decisión (Q-014): reestructurar cambia las huellas de los paquetes |
| CT-30 | No hay evidencia de test primero ni logs para el código existente; no se puede reconstruir | Decisión (Q-001) |

### 4.2. Lo que bloquea todo lo demás

1. **No hay resumen del proyecto aprobado.** En Kodex, sin la puerta 1 no se puede ejecutar ninguna tarea salvo las dos primeras. El borrador (`docs/RESUMEN_PROYECTO.md`) tiene los 16 controles en `PENDING` y 12 preguntas bloqueantes. Las más determinantes:
   - **Q-002** — no consta quién es el responsable del proyecto, el funcional ni el técnico. Sin responsable técnico no hay quien apruebe nada.
   - **Q-008** — si el prototipo va a ser un servicio. De ello dependen 11 propuestas de «no aplica» (§8) y casi todos los controles de despliegue y operación.
   - **Q-017** — si se adopta el flujo de trabajo de Kodex. Sin tareas, peticiones y logs, ningún control puede pasar a `PASS`.
   - **Q-001** — cómo se regulariza un proyecto que ya existía.
2. **No hay requisitos aprobados.** Los RF, las reglas y los criterios del borrador se han derivado de lo ya construido; faltan su validación, su prioridad y su criticidad (Q-006). Sin eso no hay trazabilidad requisito → test (CT-34, CT-77).
3. **No hay objetivos medibles** (Q-003): ni OKR ni KPI.

### 4.3. Hallazgos concretos que conviene atender ya

Salen de los borradores de `docs/generada/`, que dan el detalle y la evidencia. Van de más a menos urgente. Ninguno se ha corregido aquí; los que tienen después una corrección propuesta remiten a §4.4.

| # | Hallazgo | Dónde está el detalle |
|---:|---|---|
| 1 | **Un defecto crítico sigue en `main`.** El formulario exportaba la primera opción de cada pregunta cerrada sin responder: un formulario en blanco declaraba 62 respuestas. Está corregido en la Pull Request #3, sin fusionar. Los borradores y los JSON generados antes pueden contener respuestas que nadie marcó | `docs/generada/registro_defectos.md` §6, DEF-014 |
| 2 | **Ningún cambio de `main` tiene una aprobación registrada.** 5 de los 13 commits entraron sin Pull Request y aportan casi todo el código; las dos Pull Requests integradas las fusionó su autor, y la segunda antes de que terminara el CI | `docs/generada/revision_codigo.md` §3 y §4 |
| 3 | **Nombres de dos personas y dos borradores de dictamen en el repositorio**, sin marca de sintético, dentro de dos scripts que nada usa ni prueba (`build_veuclin_cat_dictamen.py:211-215`). Los scripts cargan código de la caché de una herramienta de agente y no consta qué documentación recibió su proveedor. Si las personas y los proyectos son reales solo puede confirmarlo alguien del proyecto | `docs/generada/revision_seguridad.md` H-05 y H-10; `docs/generada/revision_uso_ia.md` IA-02; Q-013 |
| 4 | **Uso de IA en el desarrollo sin autorización documentada.** 9 de los 13 commits de trabajo declaran coautoría de un modelo, y los 4 restantes, que aportan el 96 % de las líneas, tienen indicios de herramienta de agente. No hay lista de herramientas permitidas, ni política de datos, ni evidencia de revisión humana independiente de esos cambios, que incluyen controles de seguridad | `docs/generada/revision_uso_ia.md` IA-01, IA-03 e IA-04; Q-010 |
| 5 | **Dos decisiones regulatorias abiertas que afectan al resultado.** Un mismo hecho (`mateixa_unitat`) alimenta las entradas de seis módulos con un único valor, y la política de cribado deriva como no aplicables las reglas 9 y 10 de clasificación, que el mismo documento marca pendientes de validación experta (`disseny/decisions/P-M06-003-cribratge-derivat.md:29-31`) | `docs/generada/registro_defectos.md` §4, DEF-031 y DEF-037; Q-016 |
| 6 | **El pipeline propone un comando de terminal con valores del fichero cargado sin validar** (`pipeline/index.html:68-69`). El escapado HTML es correcto, pero un `resultat.json` manipulado puede hacer que la página muestre un comando peligroso para copiar | `docs/generada/revision_seguridad.md` H-01. Corrección propuesta: §4.4 |
| 7 | **Las revisiones y decisiones no llevan autenticación ni firma, y M14, M17 y M18 no recalculan sus antecedentes.** El resto de la cadena sí lo hace por huella | `docs/generada/revision_seguridad.md` H-02; D-04 |
| 8 | **El contrato de entrada de M07 contradice a su validador, el código cita tres políticas que no existen y una entrada mal formada termina con una traza** en lugar de un rechazo limpio | D-09, D-08 y D-15 (§6). Corrección propuesta para D-09 y D-15: §4.4 |
| 9 | **Seguir los comandos de ejemplo del README hace fallar la batería**, porque escriben en `sortides/` | D-21 (§6). Corrección propuesta: §4.4 |
| 10 | **El portal puede publicarse sin que pasen los tests**, y un sitio de GitHub Pages es público aunque el repositorio sea privado. El formulario de ejemplo sitúa su caso ficticio en un hospital real (`portal/README.md:21-22`) | `docs/generada/revision_seguridad.md` H-06 y H-13; `docs/generada/despliegue.md`; Q-012. Corrección propuesta para H-06: §4.4 |
| 11 | **El borrador del formulario queda en el navegador sin cifrar y sin caducidad** (`formulari/index.html:455-456`), con nombres y texto libre. Frente a datos de pacientes solo hay un aviso | `docs/generada/revision_seguridad.md` H-04; Q-009 |
| 12 | **Lo que más ha fallado es lo que menos se mide.** 21 de los 37 defectos registrados están en las tres herramientas web, cuyo JavaScript se prueba con un DOM simulado: no hay medición de cobertura ni prueba automática en un navegador real. Los registros de verificación del propio repositorio están desfasados (D-07) | `docs/generada/informe_calidad.md` §3.3; `docs/generada/testing.md` |

La revisión de seguridad no encuentra hallazgos críticos ni altos para el uso actual —un prototipo local, sin servidor y con ejemplos declarados sintéticos—: cinco de severidad media, cinco baja y cinco informativos. No se ha ejecutado ningún escáner, así que esa lista es una lectura del código, no el resultado de un análisis.

### 4.4. Correcciones propuestas después del diagnóstico

Apartado añadido el 2026-12-06, con el diagnóstico ya cerrado. La Pull Request #6 (rama `fix/troballes-diagnostic` @ `54b21f0`) propone correcciones para cinco de los hallazgos de código. Está **abierta y sin fusionar**, y se apoya en las Pull Requests #3 y #4, que tampoco lo están. Hasta que se integre, lo que este documento dice de `4de2ff5` sigue siendo cierto en `main` y en la rama comparada.

| Punto de §4.3 | Referencia | Qué cambia la corrección | Commit | Qué queda abierto |
|---:|---|---|---|---|
| 6 | H-01 | Al comando propuesto solo llegan módulos de M00 a M18 y nombres de fichero hechos de caracteres que una terminal trata como texto literal. Con cualquier otro nombre, la página muestra una ruta de ejemplo y un aviso. Los módulos que no reconoce se nombran en un aviso y no generan ningún comando | `0937700` | Nada conocido |
| 8 | D-09 | El contrato de M07 declara `M07-2.0`, con una nota de corrección fechada. El contrato forma parte de un paquete con huella: cambia la del paquete M07 y, por inclusión, las de M11 y M00, sin cambio de versión del módulo | `aa5571b` | La huella de paquete de un resultado de M07, M11 o M00 calculado antes deja de coincidir. Que ese sea el camino debe confirmarlo quien responde de los paquetes |
| 8 | D-15 y parte de H-12 | La línea de órdenes rechaza la entrada mal formada con un mensaje de una línea y código de salida 2, sin escribir ningún fichero. Cubre también los números no finitos, los enteros desmesurados y el anidamiento excesivo. La opción nueva `--depura` conserva la traza | `bf54e7f` | Los validadores siguen sin comprobar el tipo de algunos campos (al menos diez puntos en ocho módulos): el rechazo se hace en la línea de órdenes para no cambiar la huella de ningún resultado. De H-12 siguen abiertos los límites de tamaño de la entrada y la consulta de tablas del revisor |
| 9 | D-21 | El test solo cuenta como salidas publicadas las que Git sigue: una ejecución local en `sortides/` ya no hace fallar la batería | `d3f24fa` | Los comandos de ejemplo siguen escribiendo en `sortides/`, donde esas carpetas quedan como ficheros sin seguimiento |
| 10 | H-06 y D-27 | El workflow del portal pasa la batería antes de construir el sitio en todos los casos en que puede publicar (`main` y ejecución manual). Si la batería falla, no se publica | `c67f7c8` | `main` sigue sin proteger (CT-01) |

- **Sin corrección.** Del punto 8, D-08 (las tres políticas citadas que no existen). Del punto 10, H-13 y Q-012 (el caso ficticio situado en un hospital real).
- **Además.** La misma Pull Request añade un test (`54b21f0`) que comprueba que los 19 contratos de entrada nombran la `schema_version` que acepta su validador, para que una discordancia como D-09 no vuelva a pasar inadvertida.
- **Verificado.** La batería pasa de 215 a 230 tests, y cada test nuevo falla con el código anterior. Las comprobaciones automáticas de la Pull Request pasaron en `54b21f0`: la batería en Python 3.9 y 3.12, en Linux y en Windows, y la construcción del sitio. El pipeline se probó además en un navegador real cargando ficheros con nombres y contenidos hostiles.
- **No verificado.** El paso nuevo del workflow del portal solo se ejecuta cuando el sitio puede publicarse, así que no se ha ejercitado desde la Pull Request. La búsqueda de entradas mal formadas llegó hasta tres niveles de profundidad de cada entrada.
- **Efecto en las cifras de este diagnóstico: ninguno.** Los ocho controles incumplidos son de proceso y de configuración (§4.1), y ningún control puede pasar a `PASS` sin la evidencia de una tarea de Kodex y la confirmación del responsable técnico. Los borradores de `docs/generada/` y la fila CT-43 del checklist siguen describiendo `4de2ff5`: conviene regenerarlos cuando la Pull Request #6 se integre.

## 5. Los 95 documentos de la matriz

«Borrador» significa que existe un fichero en la ruta que fija la matriz, escrito para este diagnóstico y sin aprobar. «No existe» significa que no hay nada en esa ruta; la última columna dice si hay algo equivalente en otro sitio. Ningún dictamen de puerta (`docs/auditorias/T-…`) existe.

Resumen: **38 de los 95** documentos tienen un borrador en su ruta y 57 no tienen nada. La matriz reparte esos documentos en 46 ficheros distintos de `docs/generada/`, de los que existen 15; de los 14 dictámenes de puerta no existe ninguno. Un borrador puede limitarse a constatar una ausencia: los de contenedores, migraciones, escalabilidad o códigos de error dicen sobre todo que eso no existe en el repositorio.

| # | Documento o evidencia | Situación | Dónde está o qué hay en su lugar |
|---:|---|---|---|
| 1 | Repositorio privado y protección de la rama principal | Borrador | `docs/generada/repositorio.md` |
| 2 | Registro de peticiones al agente | No existe | No hay `docs/peticiones/` |
| 3 | README final del proyecto | No existe | Hay README y manual (`README.md`, `MANUAL-CEDIAL.md`), sin revisión final |
| 4 | Requisitos funcionales | No existe | Propuesta en el borrador del resumen §4 |
| 5 | OKR y KPI del proyecto | No existe | Sin definir (resumen §2; Q-003) |
| 6 | Requisitos no funcionales | No existe | Propuesta en el borrador del resumen §5 |
| 7 | Reglas de negocio | No existe | Propuesta en el borrador del resumen §6 |
| 8 | Historias de usuario | No existe | Propuesta en el borrador del resumen §7 |
| 9 | Criterios de aceptación | No existe | Propuesta en el borrador del resumen §8 |
| 10 | Riesgos y dependencias (registro de riesgos) | Borrador | `docs/generada/seguridad/modelo_amenazas_actualizado.md`. Propuesta en el borrador del resumen §15 |
| 11 | Preguntas abiertas y supuestos | No existe | Borrador del resumen §16 (17 preguntas, 2 supuestos) |
| 12 | Clasificación de la información y requisitos de privacidad | Borrador | `docs/generada/revision_seguridad.md`. Sin definir (resumen §10; Q-009) |
| 13 | Diseño funcional y prototipos | Borrador | `docs/generada/diseno_funcional.md` |
| 14 | Mapa de incrementos | No existe | No hay mapa de incrementos |
| 15 | Diagrama de arquitectura / contexto | Borrador | `docs/generada/arquitectura.md` |
| 16 | Diagrama de componentes | Borrador | `docs/generada/arquitectura.md` |
| 17 | Diagrama de despliegue | Borrador | `docs/generada/arquitectura.md` |
| 18 | Integraciones externas | Borrador | `docs/generada/arquitectura.md` |
| 19 | Flujos críticos | Borrador | `docs/generada/arquitectura.md` |
| 20 | Stack tecnológico | Borrador | `docs/generada/arquitectura.md` |
| 21 | Estrategia de escalabilidad y capacidad | Borrador | `docs/generada/arquitectura.md` |
| 22 | Resiliencia: timeouts, reintentos, circuit breakers, degradación, dependencias críticas | Borrador | `docs/generada/arquitectura.md` |
| 23 | Modelo de datos | Borrador | `docs/generada/modelo_datos.md` |
| 24 | Inventario de datos personales con propietario y retención | Borrador | `docs/generada/modelo_datos.md`, `docs/generada/revision_seguridad.md` |
| 25 | Contratos de API | Borrador | `docs/generada/api.md` |
| 26 | Catálogo de códigos de error | Borrador | `docs/generada/api.md` |
| 27 | ADRs | Borrador | `docs/generada/arquitectura.md`. Decisiones en `disseny/decisions/` (15), con formato propio |
| 28 | Repositorio preparado (ramas, commits, PR, revisiones, rama protegida) | No existe | No hay reglas de desarrollo escritas |
| 29 | Estructura inicial del repositorio | Borrador | `docs/generada/instalacion_y_ejecucion.md` |
| 30 | Configuración de entornos | Borrador | `docs/generada/configuracion_entornos.md` |
| 31 | Reglas de desarrollo (estándares de código) | No existe | No hay reglas de desarrollo escritas |
| 32 | README | Borrador | `docs/generada/instalacion_y_ejecucion.md` |
| 33 | AGENTS.md (instrucciones permanentes para la IA) | No existe | Hay un `AGENTS.md` propio, con otro contenido |
| 34 | Plan de implementación, backlog y dependencias | No existe | No hay tablero de tareas |
| 35 | Alcance, resultado esperado y criterio de éxito de cada incremento | No existe |  |
| 36 | Informe de tests y calidad de cada incremento | No existe |  |
| 37 | Revisión de seguridad de cada incremento | No existe |  |
| 38 | Documentación de cada incremento | No existe |  |
| 39 | Revisión del incremento con la decisión del responsable técnico | No existe |  |
| 40 | Trazabilidad del uso de IA por tarea | No existe | No hay `docs/logs/` |
| 41 | Evidencia de revisión humana, riesgos y limitaciones | No existe |  |
| 42 | Definition of Done de cada tarea | No existe |  |
| 43 | Evidencia de test primero (rojo → verde) por tarea de implementación | No existe |  |
| 44 | Informe de limpieza de código (por incremento y global) | No existe |  |
| 45 | Informe de simplificación con métricas de complejidad antes y después | No existe | No hay métricas de complejidad antes y después |
| 46 | Estrategia y plan de testing | Borrador | `docs/generada/testing.md` |
| 47 | Tests unitarios, de integración, de contrato y E2E (trazados a requisitos) | No existe |  |
| 48 | Build reproducible y artefacto versionado | Borrador | `docs/generada/informe_calidad.md` |
| 49 | Resultados de tests | Borrador | `docs/generada/informe_calidad.md` |
| 50 | Informe de cobertura | Borrador | `docs/generada/informe_calidad.md` |
| 51 | Resultados de linter, tipos y análisis estático | Borrador | `docs/generada/informe_calidad.md` |
| 52 | Evidencias de validación | Borrador | `docs/generada/informe_calidad.md` |
| 53 | Registro de defectos e informe de regresión | Borrador | `docs/generada/registro_defectos.md` |
| 54 | Informe de rendimiento, carga y estrés | No existe | No hay pruebas de rendimiento |
| 55 | Informe de accesibilidad y compatibilidad | No existe | No hay pruebas de accesibilidad ni de compatibilidad de navegadores |
| 56 | Resultados de UAT y evidencia de aceptación | No existe | No hay UAT |
| 57 | Estándar de logging | No existe |  |
| 58 | Instrumentación de trazas | No existe |  |
| 59 | Catálogo de métricas y SLI | No existe |  |
| 60 | Dashboards | No existe |  |
| 61 | Alertas (operativas, de negocio y de seguridad) | No existe |  |
| 62 | Política de auditoría | No existe |  |
| 63 | Evidencias de observabilidad (log de prueba, dashboard, traza, alertas, auditoría) | No existe |  |
| 64 | Procedimiento operativo de monitorización y respuesta | No existe |  |
| 65 | Inventario de activos y modelo de amenazas actualizado | Borrador | `docs/generada/seguridad/modelo_amenazas_actualizado.md` |
| 66 | Revisión de autenticación, autorización, APIs, configuración y permisos | Borrador | `docs/generada/revision_seguridad.md` |
| 67 | Seguridad documentada | Borrador | `docs/generada/revision_seguridad.md` |
| 68 | Resultados de SAST, DAST, SCA, secretos, contenedores e IaC | No existe |  |
| 69 | SBOM, licencias y procedencia | No existe | No hay SBOM ni fichero de licencia |
| 70 | Informe de vulnerabilidades, tratamiento y excepciones aprobadas | No existe |  |
| 71 | Informe de prueba de penetración o revisión especializada | No existe | No hay prueba de penetración |
| 72 | Evidencia de autorización y protección del uso de IA | Borrador | `docs/generada/revision_uso_ia.md` |
| 73 | Informe de revisión de código y Pull Requests | Borrador | `docs/generada/revision_codigo.md` |
| 74 | Pipeline de CI documentado | Borrador | `docs/generada/testing.md` |
| 75 | Pipeline de CD documentado | Borrador | `docs/generada/despliegue.md` |
| 76 | Procedimiento de despliegue | Borrador | `docs/generada/despliegue.md` |
| 77 | Plan de despliegue (secuencia de ejecución) | Borrador | `docs/generada/despliegue.md` |
| 78 | Documentación de contenedores: arranque, actualización, parada, puertos, volúmenes | Borrador | `docs/generada/despliegue.md` |
| 79 | Validación de salud y disponibilidad tras el despliegue | No existe |  |
| 80 | Verificación de infraestructura (recursos, límites, DNS, certificados, accesos) | No existe |  |
| 81 | Migraciones revisadas | Borrador | `docs/generada/modelo_datos.md` |
| 82 | Procedimiento y prueba de rollback | No existe |  |
| 83 | Backups y prueba de restauración | No existe |  |
| 84 | Checklist de preparación para producción cumplimentada | No existe | El manual tiene una lista propia (`MANUAL-CEDIAL.md` §15), sin cumplimentar |
| 85 | Manual de operación | No existe |  |
| 86 | Runbooks | No existe |  |
| 87 | Gestión de incidencias y análisis de causa raíz | No existe |  |
| 88 | Respuesta a incidentes, contactos, escalado y simulacro | No existe |  |
| 89 | Evaluación de recuperación ante fallos (simulacro y restauración) | No existe |  |
| 90 | RTO y RPO verificados | No existe |  |
| 91 | Plan de mantenimiento, parches, revisión de accesos y deuda técnica | No existe |  |
| 92 | Control de costes y consumo | No existe |  |
| 93 | Trazabilidad requisito → tarea → commit → PR → despliegue | No existe |  |
| 94 | Evidencia de entrega | No existe |  |
| 95 | Dictámenes de cada puerta de control | No existe |  |

## 6. Discordancias detectadas

Diferencias entre lo que dice la documentación del repositorio y lo que hace el código, encontradas al redactar los borradores. No se ha corregido ninguna: en Kodex son preguntas para los responsables. Cuatro (D-09, D-15, D-21 y D-27) tienen después una corrección propuesta en otra Pull Request, sin fusionar (§4.4).

Son 27. Cada documento de `docs/generada/` termina con las suyas, con más detalle. Las señaladas con † se han deducido leyendo el código, sin ejecutarlo.

### 6.1. Estado y alcance de los módulos

| # | La documentación dice | El código hace |
|---|---|---|
| D-01 | M03 «continua sent disseny de revisió» (`disseny/README.md:12`) | M03 es ejecutable (`motor_cedial/m03.py:59-76`) y la línea de órdenes lo ofrece (`motor_cedial/__main__.py:8`) |
| D-02 | Los roles son una dependencia manual «mentre M04 no existeixi» (`disseny/decisions/P-M07-001-via.md:9`, `disseny/mapa-general-motor-cedial.md:349`) | M04 existe y es ejecutable (`motor_cedial/m04.py:69-88`). M07 sigue sin leer su resultado, y lo declara (`motor_cedial/m07.py:187`) |
| D-03 | M15 y M16 serán ejecutables «només després de» tener aprobados sus antecedentes (`disseny/decisions/P-M15-001-evidencies.md:10`, `disseny/decisions/P-M16-001-proposta.md:8`) | Ya son ejecutables; devuelven un estado pendiente (`motor_cedial/m15.py:92-102`, `motor_cedial/m16.py:38-56`) |
| D-04 | El mapa y el manual declaran varias dependencias por módulo; por ejemplo, M07 depende de M04, M05 y M06 (`disseny/mapa-general-motor-cedial.md:119`, `disseny/mapa-general-motor-cedial.md:135`, `MANUAL-CEDIAL.md:98`) | Cada módulo recalcula por huella solo su antecedente directo (`motor_cedial/m07.py:6`, `motor_cedial/m09.py:7`, `motor_cedial/m13.py:7`, `motor_cedial/m16.py:5`). M14 no recalcula ninguno: solo comprueba el tipo de `resultats_parcials` (`motor_cedial/m14.py:27`) † |
| D-05 | Cada módulo devuelve uno de cinco estados (`disseny/mapa-general-motor-cedial.md:251`) | El código usa además otros (`motor_cedial/m05.py:206`, `motor_cedial/m08.py:128-136`, `motor_cedial/m16.py:56`, `motor_cedial/m17.py:29`, `motor_cedial/m18.py:48`) |
| D-06 | «Prototips executables M05–M18», versión 0.1.0 (`disseny/README.md:7`, `motor_cedial/README.md:1`, `motor_cedial/__init__.py:2`) | La línea de órdenes ofrece M00–M18 (`motor_cedial/__main__.py:8`) y cada módulo declara su propia versión, de 0.1.0 a 0.3.0 (`motor_cedial/m04.py:8`, `motor_cedial/m05.py:10`). Nada lee la versión del paquete |
| D-07 | «140 proves correctes» en toda la batería y 21 de M06 (`disseny/M05-qualificacio-mdr-ivdr/verificacio-tecnica.md:7`, `disseny/M06-classificacio-mdr-ivdr/verificacio-tecnica.md:7`, `disseny/M07-via-reguladora/verificacio-tecnica.md:5`) | Hoy son 195 tests, 23 de M06 (`docs/generada/informe_calidad.md` §2) |
| D-08 | Los resultados de M10, M11 y M12 citan las políticas P-M10-001, P-M11-001 y P-M12-001 (`motor_cedial/m10.py:57`, `motor_cedial/m11.py:176`, `motor_cedial/m12.py:171`) | Esos documentos no existen en `disseny/decisions/` |

### 6.2. Contratos de entrada frente a validadores

| # | El contrato dice | El validador hace |
|---|---|---|
| D-09 | `schema_version` de M07 es `M07-1.0` (`motor_cedial/contracte-m07.md:5`) | Exige `M07-2.0` (`motor_cedial/m07.py:44`): una entrada escrita según el contrato se rechaza. Comprobado por ejecución. Corrección propuesta: §4.4 |
| D-10 | Con `models_integrats` falso, la lista `models` «ha de ser buida» (`motor_cedial/contracte-m08.md:11`) | No la rechaza: anota una contradicción y el resultado pasa a revisión experta (`motor_cedial/m08.py:110`, `motor_cedial/m08.py:121-122`) |
| D-11 | Cada hecho de M02 tiene `valor`, `estat` y `evidencies` (`motor_cedial/contracte-m02.md:3`) | Solo exige `estat` (`motor_cedial/m02.py:48-56`). Comprobado por ejecución |
| D-12 | Las observaciones de M10 siguen el contrato de M09 (`motor_cedial/contracte-m10.md:5`) | M10 no exige revisor ni justificación, ni comprueba que la huella sea hexadecimal (`motor_cedial/m10.py:24`, `motor_cedial/m10.py:28-29`), cosa que M09 sí hace (`motor_cedial/m09.py:60`, `motor_cedial/m09.py:76-80`) |
| D-13 | Los contratos de M09 y M10 listan juntos estados y conclusiones, y no mencionan `resolt` (`motor_cedial/contracte-m09.md:11`, `motor_cedial/contracte-m10.md:7`) | El código separa estado y conclusión, y devuelve `resolt` (`motor_cedial/m09.py:169-182`, `motor_cedial/m10.py:50-53`) |
| D-14 | Las claves duplicadas se rechazan (`motor_cedial/contracte-entrada.md:15`) | Solo las rechaza el cargador de la línea de órdenes (`motor_cedial/__main__.py:80`), no la validación del módulo (`motor_cedial/m05.py:54-56`) |
| D-15 | Una entrada inválida termina con un mensaje y código de salida 2 (`motor_cedial/__main__.py:90-92`) | En M01 y M02, una lista donde se espera un texto provoca un error que la línea de órdenes no captura: traza y código 1 (`motor_cedial/m01.py:35`, `motor_cedial/m02.py:51`). Comprobado por ejecución en esos dos módulos. Corrección propuesta: §4.4 |

### 6.3. Manual y README frente al repositorio

| # | La documentación dice | El repositorio tiene |
|---|---|---|
| D-16 | Requisitos: Python 3.9 o posterior y la biblioteca estándar (`MANUAL-CEDIAL.md:227-229`) | La batería necesita además `node`, que el CI instala (`.github/workflows/tests.yml:32-35`); el manual solo lo nombra más adelante (`MANUAL-CEDIAL.md:303`) |
| D-17 | El único comando de «Requisits» es un `cd` a una ruta de la máquina de quien lo escribió (`MANUAL-CEDIAL.md:231-233`) | No sirve en otro equipo y deja en el repositorio un nombre de usuario del sistema |
| D-18 | La tabla de carpetas lista ocho (`MANUAL-CEDIAL.md:70-79`) | Faltan `revisor/`, `pipeline/`, `portal/`, `demo/`, `assets/` y `.github/` |
| D-19 | El prototipo funciona con «la biblioteca estàndard» (`MANUAL-CEDIAL.md:229`) | Dos scripts de la raíz importan `docx` y uno carga un módulo de fuera del repositorio (`build_patient_discovery_dictamen.py:4`, `build_veuclin_cat_dictamen.py:4`, `build_patient_discovery_dictamen.py:13-22`). Ningún documento ni test los menciona |
| D-20 | La batería «executa tots els exemples de `exemples/`» (`motor_cedial/README.md:70`) | Recorre solo `exemples/MXX/*.json` y excluye uno (`tests/actualitza_exemples.py:25-28`, `tests/actualitza_exemples.py:46-51`). Dos ejemplos de la raíz de `exemples/` no aparecen en ningún test |
| D-21 | Los comandos de ejemplo escriben en `sortides/MXX/…` (`motor_cedial/README.md:12`, `motor_cedial/README.md:46`, `pipeline/index.html:69`) | Un test exige que `sortides/` contenga exactamente las salidas publicadas (`tests/test_exemples.py:21-23`): seguir el README hace fallar la batería †. Corrección propuesta: §4.4 |

### 6.4. Herramientas web y portal

| # | La documentación dice | El código hace |
|---|---|---|
| D-22 | El formulario es un único fichero (`formulari/README.md:3`) | Carga dos scripts de `../revisor/` (`formulari/index.html:175-176`) |
| D-23 | «Les eines desen l’esborrany» en el navegador (`portal/README.md:23`) | Solo el formulario guarda un borrador (`formulari/index.html:455-456`); el revisor solo descarga ficheros (`revisor/index.html:385`) |
| D-24 | Pie del formulario: «M05–M10» (`formulari/index.html:173`) | Hay bloques de preguntas hasta M13 (`formulari/index.html:152-156`, `formulari/README.md:5`) |
| D-25 | «Cada pas produeix un fitxer JSON que és l’entrada del pas següent» (`index.html:57`) | El revisor solo exporta las entradas de M04, M05 y M06 (`revisor/index.html:22-24`); las demás se montan a mano. La Pull Request #4, abierta, añade el montaje de M06 |
| D-26 | «Una pregunta sense resposta no s’exporta» (`MANUAL-CEDIAL.md:293`) | También se exporta si solo tiene texto de evidencias, y M06-Q03 y M06-Q39 siempre que estén visibles (`formulari/index.html:431-432`) |
| D-27 | Un test garantiza que solo se publica la lista cerrada (`portal/README.md:17`) | El workflow que publica no ejecuta la batería ni espera al de tests (`.github/workflows/portal.yml:25-52`). Con `main` sin proteger, un cambio con tests en rojo podría publicarse †. Corrección propuesta: §4.4 |

## 7. Plan propuesto para llegar a cumplir

Sigue el orden de Kodex. Los pasos 1 a 3 son decisiones y configuración; ninguno necesita escribir código.

| Paso | Qué | Quién | Cierra o desbloquea |
|---:|---|---|---|
| 1 | Nombrar a los responsables del proyecto, funcional y técnico (Q-002) y decidir si se adopta el flujo de Kodex y cómo se regulariza lo existente (Q-017, Q-001) | Responsable del proyecto | Todo |
| 2 | Proteger `main` (Pull Request y aprobación obligatorios, comprobaciones de CI obligatorias), activar el escaneo de secretos y confirmar quién tiene acceso | Administración del repositorio | CT-01, parte de CT-18, CT-21 y CT-51 |
| 3 | Completar y corregir el resumen: objetivos y KPI, usuarios y volumen, validar requisitos y criterios, datos y marco legal, uso de IA, si habrá servicio (Q-003 … Q-011) | Los tres responsables | Puerta 1: CT-03, CT-04, CT-05 |
| 4 | Si se adopta el flujo: traer de Kodex normas, plantillas, tareas y su `AGENTS.md` (fusionándolo con el actual), y ejecutar `T-F00-01` y `T-F01-01` | Responsable técnico con el agente | CT-02, CT-20 |
| 5 | Diseño base: convertir los borradores de arquitectura, datos, interfaz, amenazas y pruebas en specs aprobadas; registrar las decisiones que faltan | Responsable técnico | CT-06 … CT-13 |
| 6 | Preparación: reglas de desarrollo y plantilla de Pull Request; linter, formatter y tipos; ampliar el CI; decidir sobre la estructura y los scripts sueltos (Q-013, Q-014) | Responsable técnico | CT-15, CT-16, CT-18, CT-21, CT-36 |
| 7 | Calidad: fijar umbrales, medir la cobertura con una herramienta estándar, pruebas en navegador real de las tres herramientas, accesibilidad, matriz requisito → test | Responsable técnico y QA | CT-31 … CT-39 |
| 8 | Seguridad: aprobar el modelo de amenazas, ejecutar escáneres, SBOM y licencia, autorizar formalmente el uso de IA | Responsable de seguridad | CT-43 … CT-52 |
| 9 | Según Q-008: aprobar los «no aplica» de observabilidad, contenedores, copias y operación, o planificar esos controles si va a haber servicio | Responsable del proyecto | CT-11, CT-17, CT-19, CT-42, CT-53 … CT-76 |
| 10 | UAT con usuarios reales (la prueba piloto que ya prevé el manual) y cierre | Responsable funcional | CT-40, CT-77 … CT-82 |

## 8. Propuestas de «no aplica»

Once controles piden cosas que el sistema, tal como es hoy —una línea de órdenes local y páginas estáticas, sin servidor ni base de datos—, no tiene donde aplicar. Se proponen como `N/A` **solo mientras eso siga siendo así**; si el prototipo pasa a ser un servicio interno (opción que el manual describe en `MANUAL-CEDIAL.md:358-369`), todos vuelven a aplicar. La decisión es del responsable del proyecto (Q-008).

| Control | Qué pide | Por qué podría no aplicar |
|---|---|---|
| CT-11 | Diseño de observabilidad con SLI y SLO | No hay servicio en ejecución |
| CT-19 | Docker | Se ejecuta en local y se publica como sitio estático (`MANUAL-CEDIAL.md:343-356`) |
| CT-42 | Autenticación y autorización | No hay servidor ni cuentas; el manual las exige antes de un despliegue real (`MANUAL-CEDIAL.md:291`) |
| CT-53 … CT-57 | Logging, trazas, métricas, dashboards y alertas | No hay servicio que registrar ni vigilar |
| CT-65 | Migraciones | No hay base de datos |
| CT-67 | Copias de seguridad y restauración | No hay datos en servidor |
| CT-68 | Infraestructura verificada | No hay infraestructura propia |

Dentro de otros controles hay partes que tampoco tienen dónde aplicar (OpenAPI en CT-08, endpoint de salud en CT-17, CSRF y CORS en CT-43, pruebas de carga en CT-38); están señaladas en el checklist.

Dos controles **no** se proponen como «no aplica» aunque a primera vista lo parezcan: CT-44 (protección de datos), porque los expedientes pueden llevar datos personales y los borradores quedan sin cifrar en el navegador; y CT-58 (auditoría de acciones sensibles), porque el propio manual pide un registro de accesos y exportaciones (`MANUAL-CEDIAL.md:541`).
