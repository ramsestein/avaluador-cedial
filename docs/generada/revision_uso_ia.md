# Revisión del uso de IA — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 72
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Alcance y método

- Responde a dos preguntas distintas: **(a)** si la aplicación incorpora modelos de IA; **(b)** qué uso de IA ha habido al desarrollarla, y si consta quién lo autoriza y qué datos puede recibir. La norma de referencia es el Estándar de Kodex §4.8 y §7.9, con §4.1, §4.7, §4.9, §4.10 y el anexo A.3 como contexto.
- Método: lectura del árbol versionado (342 ficheros), búsqueda de patrones y `git log` en solo lectura sobre los 16 commits alcanzables desde `4de2ff5`. Del historial se dan recuentos e identificadores cortos de commit, no nombres de personas.
- Las evidencias del historial se identifican por el commit (por ejemplo `e475ceb`); las del árbol, por fichero y línea.
- Dos advertencias sobre el alcance: el historial solo muestra lo que alguien dejó escrito en él (un commit sin marca no prueba que no se usara IA), y nada de lo que ocurre en la plataforma (revisiones de *pull request*, ajustes de la organización) está en el repositorio.

## 2. IA dentro de la aplicación

### 2.1. Qué declara el proyecto

| Declaración (literal) | Dónde |
|---|---|
| El motor funciona con «només la biblioteca estàndard; no necessita xarxa, compte ni model d’IA» | `motor_cedial/README.md:5` |
| El motor «no demana a un model d’IA que decideixi una categoria jurídica» | `MANUAL-CEDIAL.md:35` |
| Punto de la lista de comprobación de cambios: «El codi no consulta xarxa ni model extern durant el càlcul» | `MANUAL-CEDIAL.md:580` |
| «No consulta web, rellotge implícit ni models generatius durant l’avaluació» | `disseny/mapa-general-motor-cedial.md:306` |
| «La xarxa, el rellotge i els models generatius no intervenen en l'avaluació» | `disseny/decisions/P-M05-001-prototip.md:7` |
| M08 «no consulta la xarxa ni models generatius»; M09, «ni cap model generatiu» | `motor_cedial/contracte-m08.md:3`, `motor_cedial/contracte-m09.md:3` |
| El motor debe ejecutar reglas versionadas «sense dependre de consultes web en temps d'execució» | `AGENTS.md:7` |
| La función de evaluación se documenta sin red, reloj implícito ni texto generado | `motor_cedial/m05.py:127-128` |

### 2.2. Qué confirma el código

- **Importaciones.** El motor, la CLI y el constructor del portal importan solo módulos de la biblioteca estándar (`motor_cedial/__main__.py:1-6`, `motor_cedial/m05.py:2-5`, `portal/construeix.py:15-20`). No hay manifiesto de dependencias (requisitos de Python, `pyproject` ni `package.json`): 0 ficheros.
- **Bibliotecas, SDK y servicios de IA.** Búsqueda de nombres de proveedores, de bibliotecas de aprendizaje automático y de términos de API de modelos en los ficheros `.py`, `.js`, `.html` y `.yml` fuera de `referencies/`: 0 líneas, salvo dos que son rutas de disco en programas auxiliares y no llamadas a un servicio (`build_patient_discovery_dictamen.py:18`, `build_veuclin_cat_dictamen.py:13`; ver §3.2).
- **Pesos o artefactos de modelo.** Ninguno: las extensiones del árbol son `md`, `json`, `py`, `pdf`, `js`, `html`, `txt`, `png`, `yml` y `xlsx`.
- **Red.** El motor no abre conexiones: 14 ficheros de test sustituyen el conector de red por un error y comprueban que el cálculo termina igual (por ejemplo `tests/test_m05.py:71-73`). Las páginas no hacen peticiones: un test rechaza enlaces a otra máquina, `fetch(`, `XMLHttpRequest`, `import(`, `@import` y `url(` en el sitio construido (`tests/test_portal.py:77-81`), y el proyecto lo declara (`portal/README.md:13`).
- **Determinismo.** La misma entrada produce el mismo resultado y el mismo informe (`tests/test_m05.py:64-69`), lo que no es compatible con texto generado por un modelo en el cálculo.

### 2.3. Matices

- **La IA es el objeto que se evalúa, no un componente.** Los módulos M08 a M13 clasifican si *el producto evaluado* es un sistema de IA según el reglamento europeo (`disseny/decisions/P-M08-001-sistema-ia.md:5`), y el formulario pregunta si *esa solución* integra modelos (`formulari/index.html:326`). Las menciones a modelos de lenguaje en el diseño son casos de prueba del producto evaluado (`disseny/mapa-general-motor-cedial.md:339`).
- **Previsto y no construido.** El diseño prevé una «skill» que asista la recogida e invoque el motor, y que un modelo pueda proponer extracciones documentales, con la condición de que «només les dades confirmades alimenten decisions finals» (`disseny/mapa-general-motor-cedial.md:310`). El manual la describe como guía de trabajo «per a l’agent o per a la persona revisora» que no debe ser necesaria para calcular (`MANUAL-CEDIAL.md:530`). En el árbol no hay ninguna «skill»: 0 ficheros con ese nombre.
- **Límite del control actual.** El motor exige revisor y justificación en cada hecho verificado (`motor_cedial/m05.py:85`), pero no autentica a quien revisa (`motor_cedial/contracte-entrada.md:32`). Si alguien extrajera los hechos con un modelo fuera del repositorio, el motor no podría distinguirlo: la garantía es la revisión humana declarada, no un control técnico.

### 2.4. Conclusión y propuesta

**La aplicación, tal como está en `4de2ff5`, no incorpora modelos de IA.** Se podría proponer como N/A —la decisión corresponde a una persona responsable— la parte de §7.9 que aplica «si la aplicación usa modelos»:

| Control de §7.9 para aplicaciones con modelos | Propuesta | Motivo |
|---|---|---|
| Proteger instrucciones; inyección de *prompts*; fuga de datos; abuso de herramientas; manipulación de contexto | N/A | No hay modelo ni instrucciones (§2.2) |
| Validar y filtrar las salidas del modelo antes de usarlas | N/A | Las decisiones salen de tablas versionadas (`MANUAL-CEDIAL.md:35`) |
| Autenticación, *rate limiting*, límites de coste, *timeouts*, degradación o *fallback* del modelo | N/A | No hay llamadas a ningún servicio (`motor_cedial/README.md:5`) |
| Evaluación adversarial del modelo | N/A | No hay modelo |

La propuesta deja de valer si se construye la extracción asistida de §2.3.

## 3. IA durante el desarrollo

### 3.1. Evidencias en el historial de git

| Medida | Recuento |
|---|---|
| Commits alcanzables desde `4de2ff5` | 16: 13 de trabajo y 3 de fusión |
| Commits con una línea `Co-Authored-By` que nombra un modelo de IA | 9 de los 13 de trabajo |
| … que nombran «Claude Opus 5.5» | 6: `b702451`, `5ffe580`, `95d8400`, `b350c8d`, `19b09bd`, `9f1aed7` |
| … que nombran «Claude Mythos 5.2» | 3: `5ecd316`, `4855c34`, `4de2ff5` |
| Commits de trabajo sin esa línea | 4: `5f0dbd9`, `e475ceb`, `a09a123`, `94bed4d` |
| Otras marcas de IA en los mensajes (textos de «generado con», nombres de otros asistentes) | 0 |
| Identidades de autor distintas | 4 |

- **Fechas.** Los 9 commits con la línea son del mismo día (5 de diciembre de 2026); los 4 sin ella son de octubre de 2026.
- **Peso.** Los 4 commits sin declaración aportan 59 186 de las 61 830 líneas de texto añadidas (el 96 %): la carga inicial `e475ceb` (328 ficheros) y `94bed4d` (161 ficheros). Los 9 declarados suman 2 644 líneas (el 4 %).
- **Qué tocan los 9 declarados.** 5 modifican `motor_cedial/`, 6 modifican `tests/` y 3 modifican los flujos de CI. Incluyen cambios de seguridad: el escapado de valores en el revisor y el pipeline (`95d8400`), el cambio por el que la aprobación deja de tomarse de la entrada en M14 a M16 (`5ffe580`), la integración continua (`b350c8d`, `19b09bd`) y el portal con su flujo de publicación (`4de2ff5`).
- **Integración.** La rama principal tiene 2 fusiones de *pull request* (`85252f1`, `bba3021`); en ambas, la identidad que fusiona es la misma que la de los commits fusionados. Los 3 commits que nombran «Claude Mythos 5.2» están en la rama `feat/portal-web`, aún sin fusionar.

### 3.2. Evidencias en el árbol versionado

| Evidencia | Dónde | Desde |
|---|---|---|
| Fichero de instrucciones para agentes, limitado a cómo usar la base documental | `AGENTS.md:1-9` | `e475ceb` |
| Se ignoran carpetas de una herramienta de agente, bajo el rótulo «Local/editor metadata»: `.codex/` y `.agents/` | `.gitignore:17-19` | `e475ceb` |
| Se ignoran carpetas de construcción de esa misma herramienta | `.gitignore:8` | `e475ceb` |
| Dos programas añaden a la ruta de importación una caché de plugins de esa herramienta, situada en un directorio personal, e importan código de ella | `build_patient_discovery_dictamen.py:17-22`, `build_veuclin_cat_dictamen.py:12-14` | `e475ceb` |
| El manual habla de «l’agent» como destinatario de una guía de trabajo | `MANUAL-CEDIAL.md:530` | — |

En el árbol hay 0 menciones a los modelos que nombran los commits y 0 ficheros de configuración de otras herramientas de asistencia (no hay `CLAUDE.md` ni carpetas de configuración de editores con asistente).

### 3.3. Herramientas que aparecen

| Herramienta o modelo | Tipo de evidencia | Alcance |
|---|---|---|
| Modelo «Claude Opus 5.5» | Declaración expresa en 6 commits | Motor, pruebas, CI, documentación |
| Modelo «Claude Mythos 5.2» | Declaración expresa en 3 commits | CLI, herramientas HTML, portal y su flujo |
| Herramienta de agente cuya carpeta local se llama `.codex`, con un plugin de documentos de un entorno cuyo nombre contiene `openai-primary-runtime` | Indicio: entradas de `.gitignore` y rutas en dos programas (`build_patient_discovery_dictamen.py:18`) | Presente desde la carga inicial, que no declara uso de IA |

Producto cliente y versión, proveedor contratado, tipo de cuenta o plan → «No encontrado en el código ni en specs».

## 4. Autorización y datos: control por control

| Control (Estándar §4.1, §4.8, §7.9, A.3) | Qué hay en el repositorio | Resultado |
|---|---|---|
| Lista de herramientas, modelos y extensiones autorizados | Nada | «No encontrado en el código ni en specs» |
| Quién autoriza su uso | Nada. Los roles del manual no incluyen esa función (`MANUAL-CEDIAL.md:551-561`) | «No encontrado en el código ni en specs» |
| Qué datos pueden recibir y cuáles no | Nada. La única regla sobre datos se dirige a quien usa las herramientas, no a los proveedores de IA: no introducir datos identificativos de pacientes (`MANUAL-CEDIAL.md:291`) | «No encontrado en el código ni en specs» |
| Retención, entrenamiento, ubicación y acceso del proveedor | Nada | «No encontrado en el código ni en specs» |
| Mínimo privilegio de los agentes (ficheros, órdenes, datos) | Nada. Hay un indicio en contra: programas que leen código y escriben su salida en rutas absolutas de un directorio personal, fuera del repositorio (`build_patient_discovery_dictamen.py:13-22`) | «No encontrado en el código ni en specs» |
| Revisión independiente del código generado | Batería de pruebas ejecutada en CI en cada cambio (`.github/workflows/tests.yml:36-37`). El manual pide una segunda revisión para cambios con impacto regulador (`MANUAL-CEDIAL.md:563`) | Parcial: la revisión humana no es demostrable desde el repositorio (§3.1) |
| Pruebas no generadas por el mismo contexto que el código | 6 de los 9 commits declarados cambian código y pruebas a la vez (§3.1) | Sin evidencia de diseño o revisión independiente de esas pruebas |
| Licencias y atribución del código o contenido sugerido | No hay fichero de licencia | «No encontrado en el código ni en specs» |
| Protección de instrucciones y resultados | El único fichero de instrucciones es público dentro del repositorio y no contiene información sensible (`AGENTS.md:1-9`). No se conservan conversaciones ni instrucciones de sesión | Sin objeto que proteger en el árbol |
| Registro de incidentes de exposición o de contenido inseguro | Nada | «No encontrado en el código ni en specs» |
| La IA no aprueba excepciones, permisos ni despliegues | Publicar exige que una persona administradora active Pages (`.github/workflows/portal.yml:33-34`, `portal/README.md:42`), y ningún resultado sale habilitado para dictámenes (`motor_cedial/m05.py:296`). No hay una regla escrita sobre la IA | «No encontrado en el código ni en specs» |
| Contenido mínimo del fichero de instrucciones (A.3): arquitectura, tecnologías permitidas, convenciones, reglas de seguridad, pruebas, ejecución, comprobaciones antes de terminar | `AGENTS.md` solo trata la base documental (`AGENTS.md:1-9`) | No cubierto |

`docs/RESUMEN_PROYECTO.md` §11 y la carpeta `docs/logs/`, donde Kodex espera esta información, no existen en `4de2ff5`. El borrador de resumen que se redacta en paralelo deja la autorización como pendiente (pregunta Q-010 de `docs/PREGUNTAS.md`).

## 5. Trazabilidad del uso de IA (§4.9)

| Dato que pide la norma | Qué hay | Resultado |
|---|---|---|
| Identificador de tarea, requisito o incidencia | Solo el número de *pull request* en las 2 fusiones (`85252f1`, `bba3021`) | «No encontrado en el código ni en specs» |
| Fecha, herramienta, modelo y versión | Fecha y nombre de modelo en 9 de 13 commits; el producto cliente y su versión no constan | Parcial |
| Resumen del contexto y de las instrucciones | Nada | «No encontrado en el código ni en specs» |
| Ficheros modificados y dependencias | Los da el propio historial; no se añadieron dependencias al motor (§2.2) | Cubierto por git |
| Decisiones humanas, supuestos y aprobaciones | Nada en el repositorio | «No encontrado en el código ni en specs» |
| Órdenes ejecutadas, resultados reales y controles omitidos | Los resultados de CI viven en la plataforma, no en el repositorio | «No encontrado en el código ni en specs» |
| Hallazgos, riesgos y acciones pendientes | Lista de pendientes del manual, no ligada al uso de IA (`MANUAL-CEDIAL.md:536-547`) | Parcial |
| Relación entre requisito, commit, *pull request* y despliegue | Nada | «No encontrado en el código ni en specs» |

## 6. Datos que han podido llegar a herramientas de IA

Un agente que trabaja sobre el repositorio puede leer todo el árbol. Lo que el árbol contiene, a estos efectos:

- **Sin secretos.** 0 credenciales en el árbol y en el historial; el detalle está en `docs/generada/revision_seguridad.md` §6.
- **Ejemplos sintéticos.** Los datos de prueba se declaran sintéticos (`README.md:38`).
- **Excepciones.** Rutas absolutas con un nombre de cuenta local en 3 ficheros (por ejemplo `MANUAL-CEDIAL.md:232`); el nombre de un hospital real en un ejemplo (`portal/README.md:22`); y, sobre todo, el texto de dos borradores de dictamen sobre proyectos con nombre, sin indicación de que sean sintéticos, uno de los cuales nombra a dos personas como promotoras (`build_veuclin_cat_dictamen.py:211-215`, `build_patient_discovery_dictamen.py:366-371`).
- **Lo que no se puede saber desde el repositorio.** Si esos borradores proceden de documentación real de proyectos, y si esa documentación se entregó a un proveedor de IA. Los dos programas dependen de código de un plugin de una herramienta de agente (`build_patient_discovery_dictamen.py:17-22`, `build_veuclin_cat_dictamen.py:12-14`), lo que es un indicio de que se elaboraron con ella, no una prueba. Uno de los borradores dice que su referencia interna no figura «en la documentació aportada» (`build_veuclin_cat_dictamen.py:214`).

## 7. Hallazgos

No hay hallazgos sobre IA dentro de la aplicación, porque no la incorpora. Todos se refieren al desarrollo.

| ID | Severidad | Hallazgo | Evidencia | Por qué esa severidad | Tratamiento propuesto |
|---|---|---|---|---|---|
| IA-01 | Media | Se han usado herramientas de IA para desarrollar sin que conste autorización, lista de herramientas permitidas ni política de datos | 9 commits con declaración (§3.1); `.gitignore:17-19`, `AGENTS.md:1-9` | La carencia frente a §4.8 y §7.9 es completa; la exposición práctica la limitan los ejemplos sintéticos (`README.md:38`) y la ausencia de secretos | Que la persona responsable documente herramientas, proveedor, condiciones de retención y entrenamiento, y datos permitidos |
| IA-02 | Media | Dos borradores de dictamen sobre proyectos con nombre —uno con nombres de persona— dependen de código de una herramienta de agente; no consta qué documentación recibió el proveedor | `build_veuclin_cat_dictamen.py:211-215`, `build_patient_discovery_dictamen.py:17-22` | Si proceden de documentación real, sería información no pública y datos personales tratados por un tercero sin autorización documentada; no es verificable desde el repositorio. Mismo contenido que H-05 de la revisión de seguridad | Que una persona confirme el origen y decida con quien responda de los datos |
| IA-03 | Media | Sin evidencia de revisión humana independiente de los cambios declarados como coescritos con IA, que incluyen controles de seguridad y el CI | `95d8400`, `5ffe580`, `b350c8d`; `MANUAL-CEDIAL.md:563` | Hay pruebas automáticas (`.github/workflows/tests.yml:36-37`), pero §4.10 exige aprobación humana para integrar y no es demostrable. Misma causa que H-03 de la revisión de seguridad | Revisión humana obligatoria y registrada antes de fusionar |
| IA-04 | Baja | Trazabilidad parcial: el 96 % de las líneas entró en commits sin declaración, con indicios de herramienta de agente; no hay identificador de tarea, registro de instrucciones ni de decisiones | `e475ceb`, `94bed4d`; `.gitignore:8` | No afecta al funcionamiento; impide reconstruir qué se pidió y qué se aceptó | Adoptar el registro por tarea que pide §4.9 |
| IA-05 | Baja | El fichero de instrucciones para agentes no contiene reglas de seguridad ni de datos, ni el resto del mínimo de A.3 | `AGENTS.md:1-9` | Los agentes trabajan sin límites escritos sobre qué pueden tocar o enviar | Completarlo cuando exista la política |
| IA-06 | Baja | Programas versionados que importan código desde la caché de plugins de una herramienta de agente (H-10 de la revisión de seguridad) | `build_patient_discovery_dictamen.py:17-22`, `build_veuclin_cat_dictamen.py:12-14` | Fuera del motor, del CI y de lo publicado | Decidir si deben estar versionados |
| IA-07 | Informativa | El diseño prevé extracción asistida por un modelo; hoy el motor no distingue un hecho extraído por un modelo de uno extraído por una persona | `disseny/mapa-general-motor-cedial.md:310`, `motor_cedial/contracte-entrada.md:32` | No construido; si se construye, aplican los controles de §7.9 para aplicaciones | Decidirlo antes de implementarlo |
| IA-08 | Informativa | Los borradores de `docs/`, incluido este, también se han redactado con un agente de IA | Nota del redactor (§8) | Es otro uso de IA pendiente de la misma autorización | Incluirlo en la decisión de IA-01 |

## 8. Nota del redactor y lo que no se ha podido verificar

- **Nota del redactor (no procede del repositorio).** Este documento lo ha redactado un agente de IA (un modelo Claude) por encargo, sin tarea ni registro de Kodex. Para hacerlo ha leído el árbol versionado completo, incluidos los ficheros de IA-02, de modo que ese contenido lo ha procesado el proveedor del modelo. No ha usado otros servicios externos ni ha modificado ficheros fuera de sus tres borradores.
- **Uso de IA no declarado.** Los 4 commits sin línea de coautoría pueden haberse hecho con o sin IA: el historial no permite afirmarlo. Los indicios de §3.2 apuntan a que la carga inicial se preparó en un entorno con una herramienta de agente.
- **Veracidad de las declaraciones.** Que un commit nombre un modelo indica que alguien lo declaró, no qué parte del cambio escribió el modelo ni qué revisó una persona.
- **Revisiones en la plataforma.** Si las 2 fusiones tuvieron revisión, comentarios o aprobación de otra persona no consta en git.
- **Condiciones del proveedor.** Cuenta, plan, retención, uso para entrenamiento y ubicación del procesamiento no son verificables desde el repositorio.
- **Origen de los borradores de dictamen.** Si las personas, el centro y los proyectos son reales, y qué documentación se usó, solo puede confirmarlo una persona del proyecto.
- **Ficheros binarios.** Los 10 PDF, 4 PNG y 1 XLSX no se han analizado; sus metadatos podrían indicar con qué herramienta se generaron.
