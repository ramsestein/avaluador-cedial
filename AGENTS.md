# AGENTS.md — Instrucciones para agentes de IA

Único fichero de instrucciones para cualquier agente de IA que trabaje en este proyecto, sea cual sea la herramienta. Léelo entero al empezar cada sesión y antes de cualquier tarea. `AGENTS.md` es el nombre que la mayoría de herramientas cargan automáticamente; `CLAUDE.md` solo lo importa para las que buscan ese nombre. Si tu herramienta no carga ninguno de los dos, el responsable técnico te pedirá que lo leas al inicio de la sesión.

**Con quién trabajas:** solo con el **responsable técnico** del proyecto (`docs/RESUMEN_PROYECTO.md` §1). Solo él te pide tareas y decide sobre ellas. Si otra persona te pide algo, no lo ejecutes: indícale que lo canalice a través del responsable técnico o mediante un Pull Request.

**Qué necesitas de la herramienta:** leer y escribir ficheros del repositorio, ejecutar comandos (tests, linter, build) y usar git. Si alguna de estas capacidades no está disponible, dilo y no des por hecho ningún resultado.

Las normas completas están en `docs/basic_specs/` y mandan según el orden de precedencia de `docs/basic_specs/README.md`. Si este fichero y una norma se contradicen, manda la norma.

Las secciones 1, 2 y 17 son las de este proyecto (las completó la tarea `T-F04-06`); el resto es común a todos los proyectos creados con Kodex.

---

## 1. Contexto del proyecto

> La fuente de verdad funcional es `docs/RESUMEN_PROYECTO.md`. Aquí solo va el resumen que el agente necesita para orientarse.

- **Proyecto:** Avaluador CEDIAL. Código propuesto: `CEDIAL-AVAL` (resumen §1, Q-004).
- **Qué hace y qué problema resuelve:** convierte una solicitud de evaluación de un software sanitario en un expediente estructurado y reproducible: calificación y clasificación MDR, vías regulatorias aplicables y análisis separado del AI Act, en diecinueve módulos (M00–M18) de un motor determinista. Es una aplicación web completa: formulario, revisor y expediente, con el motor ejecutándose en el navegador y el expediente guardado en carpetas del servidor.
- **Objetivos:** `OKR-01`, validación jurídica externa de las reglas (19 de 19 módulos evaluables en el entorno desplegado, al menos 3 juristas, 100 % de las observaciones con decisión); `OKR-02`, reproducibilidad demostrable (resultados del navegador idénticos, byte a byte, a los de la línea de órdenes). Indicadores `KPI-01`…`KPI-05`. Todos son propuesta pendiente de confirmar (resumen §2).
- **Usuarios:** los roles del procedimiento CEDIAL (`USR-001`…`USR-007`), el administrador del despliegue (`USR-008`), las cuentas técnicas (`USR-009`) y el validador externo, un jurista que usa la aplicación desplegada sin instalar nada (`USR-010`). La aplicación no tiene cuentas ni permisos por usuario (resumen §3).
- **Estado:** Desarrollo. Hay un único entorno desplegado previsto, de validación, con datos ficticios (ADR-009). **Las reglas que aplica el motor están pendientes de aprobación jurídica e institucional:** no se usa con expedientes reales.

## 2. Tecnologías del proyecto

| Componente | Tecnología | Versión |
|---|---|---|
| Frontend | HTML, CSS y JavaScript sin framework ni paso de compilación: `formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/` | Navegadores actuales |
| Backend | Python, solo biblioteca estándar. El motor (`motor_cedial/`) se ejecuta en el navegador con Pyodide y por línea de órdenes; el servidor (`portal/serveix.py`) sirve el sitio construido y guarda el expediente | Python 3.9 o posterior (3.12 en el despliegue) · Pyodide 314.0.8 |
| Base de datos | No hay: el expediente son ficheros en una lista cerrada de carpetas (ADR-006) | — |
| ORM | No aplica | — |
| Testing | `unittest`; Node ejecuta el JavaScript de las páginas y el motor dentro de Pyodide | Node 24 |
| Logging | `Registre` en `portal/serveix.py`: una línea JSON por petición, por la salida estándar | — |
| Monitorización | `/salut` y lo que añade el incremento `I01` (métricas, auditoría). Sin plataforma externa (ADR-008) | — |
| Infraestructura | Sliplane, que construye desde GitHub con Railpack (`railpack.json`). Sin Dockerfile (ADR-003) | — |
| CI/CD | GitHub Actions: `Proves`, `Qualitat`, `CodeQL`, `Portal` y `Verifica el desplegament`, que se lanza a mano después de cada despliegue (`.github/workflows/`). El despliegue lo hace Sliplane desde la rama principal | — |
| Calidad (solo desarrollo) | `ruff`, `mypy`, `coverage`, `pylint`, `pip-audit`, fijadas con huellas en `requirements-dev.txt` | Las del fichero |

**Comandos del proyecto** (desde la raíz):

- instalar: la aplicación no instala nada · herramientas `python -m pip install --require-hashes -r requirements-dev.txt` · intérprete del navegador `python portal/obte_pyodide.py`
- ejecutar: `python portal/construeix.py` y después `python portal/serveix.py` (http://127.0.0.1:8080/)
- tests: `python -m unittest discover -s tests`
- linter: `python scripts/qualitat.py lint` · tipos: `python scripts/qualitat.py tipus` · todo: `python scripts/qualitat.py`

No introducir nuevas tecnologías sin justificación técnica y aprobación (ADR en `docs/specs/adr/`).

---

## 3. Qué es cada cosa

| Fichero o carpeta | Qué es | Puedes modificarlo |
|---|---|---|
| `docs/RESUMEN_PROYECTO.md` | Especificación funcional y contrato del proyecto | No |
| `docs/basic_specs/` | Normas generales de Kodex | No |
| `docs/CHECKLIST_TECNICO.md` | Controles técnicos del proyecto y su estado | Solo estado y evidencia de los controles que cierra tu tarea |
| `docs/PREGUNTAS.md` | Registro único de preguntas `Q-xxx` | Añadir preguntas y anotar respuestas literales, dentro de una tarea; nunca borrar filas |
| `docs/MATRIZ_DOCUMENTAL.md` | Documentos exigibles y la ruta exacta donde debe quedar cada uno | No (escribe tus salidas en esas rutas) |
| `docs/specs/` | Diseño aprobado: la base y, en `incrementos/Inn/`, el de cada incremento | Solo en tareas de diseño |
| `docs/generada/` | Documentación generada desde el código | Solo en tareas de documentación |
| `docs/auditorias/` | Dictámenes de auditoría | Solo en tareas de auditoría |
| `docs/logs/` | Un log por ejecución de tarea | Crear el tuyo; nunca editar uno anterior |
| `docs/peticiones/` | Cada petición del responsable técnico que crea tareas, con su texto literal | Crear la de cada petición; nunca editar una anterior |
| `docs/prompts/` | Plantillas de tarea, de petición, de log y del ciclo de incremento (`incremento/`) | No |
| `tareas/` | Tablero: `pendientes/`, `revision/`, `terminadas/` | Ver §4 |

---

## 4. Flujo de trabajo

**El proyecto se construye por incrementos**

No se diseña ni se construye toda la aplicación de una vez. El proyecto tiene tres bloques (detalle en `tareas/README.md`):

- **Arranque (una vez):** repositorio git privado (`T-F00-01`), auditoría del resumen (`T-F01-01`), diseño base (`T-F02-*`), mapa de incrementos (`T-F03-*`) y preparación del repositorio (`T-F04-*`).
- **Incrementos (uno por módulo):** cada uno se planifica (alcance y resultado esperado, diseño del módulo, tareas `T-xxx` y su auditoría), se construye (tareas `T-xxx` con test primero y limpieza), se comprueba (tests, seguridad y documentación del incremento, con su auditoría) y se cierra con una revisión en la que el responsable técnico decide qué hacer con lo aprendido. Un incremento abierto a la vez.
- **Cierre de producto (una vez):** consolidación y congelación del código, testing de sistema, seguridad, documentación final, despliegue, operación, revisión final con un README claro (`T-F11-02`) y cierre (`T-F05-*` … `T-F11-*`).

**Toda petición se convierte en tareas**

Solo se escribe código, documentación o configuración dentro de una tarea. Cuando el responsable técnico te pida algo que modifique el repositorio:

1. Guarda la petición en `docs/peticiones/P-nnn_<AAAAMMDD-HHMM>.md` desde `docs/prompts/PETICION.md`, con su **texto literal** (sustituye por `[REDACTADO]` cualquier secreto o dato personal o clínico).
2. Si no hay ya una tarea que lo cubra, crea las necesarias en `tareas/pendientes/`, cada una con `peticion: P-nnn` y su enlace, y lista en la petición las tareas creadas:
   - **Abrir un incremento:** copia las diez plantillas de `docs/prompts/incremento/` sustituyendo `nn` por el número del incremento en el ID, el nombre del fichero y las rutas (`T-I02-01` … `T-I02-10`). En la copia de `T-Inn-01`, sustituye el marcador `T-I<nn-1>-10` de `depende_de` por la revisión del incremento anterior (en I01, elimínalo). El marcador `T-xxx` de `T-Inn-05` lo sustituye `T-Inn-03`, y el marcador `T-Inn-10` de `T-F05-01`, la revisión del último incremento.
   - **Cualquier otra petición:** usa `docs/prompts/TAREA.md` (`T-nnn`): tareas pequeñas, con sus requisitos, alcance, comportamientos a implementar, dependencias y la petición que las origina. Las de código dependen de la auditoría de diseño y plan del incremento abierto (`T-Inn-04`), que se repite cada vez que se añaden tareas. Si añades tareas a un incremento abierto, añádelas también al `depende_de` de su limpieza (`T-Inn-05`).
3. Presenta el plan: lista de tareas creadas, orden y dependencias, y regístralo en la petición. Cuando el responsable técnico decida qué se ejecuta y cuándo, anota su decisión en la petición (apartado 6).
4. **Para.** No ejecutes nada hasta que el responsable técnico te indique qué tarea ejecutar.

Responder preguntas o explicar algo sin modificar el repositorio no necesita tarea.

**Antes de empezar una tarea**

1. Comprueba que trabajas en un repositorio git. Si no lo es, no hagas nada más que `T-F00-01` y avisa al responsable técnico. Si aún no tiene remoto en GitHub privado (por ejemplo, porque no hay conexión), puedes trabajar en local con ramas y commits, pero no subas nada a otro remoto; `T-F00-01` no se da por terminada hasta que el repositorio esté en GitHub como privado y comprobado, y los Pull Requests se abren cuando haya conexión. Usa solo comandos `git`; otras herramientas (como `gh`) son opcionales.
2. Trabaja en la rama del grupo al que pertenece la tarea (ver "Ramas y Pull Requests"). Si es la primera tarea del grupo, crea la rama desde la rama principal actualizada.
3. Lee `docs/RESUMEN_PROYECTO.md`. Si su puerta 1 (§17) no está superada, solo puedes ejecutar `T-F00-01` y `T-F01-01`.
4. Ejecuta solo la tarea de `tareas/pendientes/` que te hayan indicado.
5. Comprueba que las tareas de `depende_de` están en `tareas/terminadas/` y que se cumple su apartado "Cuándo se ejecuta". Si no, no la ejecutes y dilo. Un marcador sin sustituir nunca está terminado: la tarea no se ejecuta hasta que se sustituye por el ID real.

   | Tarea | Marcador en `depende_de` | Quién lo sustituye |
   |---|---|---|
   | `T-Inn-01` | `T-I<nn-1>-10` (revisión del incremento anterior) | El agente, al abrir el incremento (en I01 se elimina) |
   | `T-Inn-05` | `T-xxx` (tareas de implementación del incremento) | `T-Inn-03`, y cada petición que añade tareas al incremento |
   | `T-F05-01` | `T-Inn-10` (revisión del último incremento) | La revisión del último incremento, al decidir pasar al cierre |

   Tampoco se ejecuta si una pregunta `ABIERTA` de `docs/PREGUNTAS.md` la bloquea.
6. Lee las fuentes que indica la tarea, analiza la arquitectura y los componentes afectados, y respeta su alcance.
7. Si el cambio tiene impacto técnico relevante, explica el enfoque antes de modificar código.

**Durante la tarea**

- Haz cambios acotados a la tarea; no refactorices ni modifiques componentes no relacionados.
- Cita los identificadores del resumen (`RF-001`, `CA-003`…) en código, tests y commits. Los commits siguen la convención del Playbook §7 (`feat:`, `fix:`, `test:`…) e indican la tarea; los movimientos en el tablero usan `tarea(ID): origen → destino`.
- No inventes requisitos, APIs, versiones ni resultados. Lo que no puedas verificar, decláralo como no verificado.
- Si encuentras una discordancia con el resumen o las specs, no la resuelvas tú: propón una pregunta `Q-xxx` y menciónala en el log. **Toda pregunta `Q-xxx`, la proponga la tarea que la proponga, se registra en `docs/PREGUNTAS.md`** con el siguiente ID libre (sus reglas están en la cabecera del registro). Cuando el responsable técnico u otro responsable responda, anota su respuesta literal en el registro dentro de la tarea en curso.
- Desde `T-F05-03` el código está congelado: solo cambia con tareas de corrección.
- En un incremento, sigue las convenciones de la base. Si necesitas cambiar una decisión base, no lo hagas sin más: propón el ADR en el diseño del incremento y aplica la invalidación.

**Invalidación: lo que un cambio deja sin validez**

Si tu tarea modifica algo que es fuente de una tarea ya terminada (lo que esa tarea lee en "Fuentes que debe leer"), esa tarea deja de ser válida. En la misma rama de tu tarea:

1. Identifica las tareas de `tareas/terminadas/` cuyas fuentes has modificado.
2. Muévelas a `tareas/pendientes/` con `git mv` y un commit `tarea(ID): terminadas → pendientes (invalidada por <tu tarea>)`.
3. Pon en `PENDING` los controles que cerraban en `docs/CHECKLIST_TECNICO.md`.
4. Lístalas en tu log, con la fuente modificada. Sus logs y dictámenes anteriores no se tocan.

Cuando se repite una tarea invalidada, si su salida cambia, se invalidan a su vez las tareas que leen esa salida; si no cambia, se registra en el log y no se invalida nada más. Los logs y dictámenes anteriores se conservan como histórico.

- **Añadir un módulo no invalida la base.** Los incrementos escriben su diseño en `docs/specs/incrementos/Inn/` y su código en módulos nuevos. Solo invalida las tareas base el cambio de una decisión base: arquitectura base, modelo de datos base, convenciones de API, un ADR vigente, el modelo de amenazas base, la observabilidad base, la estrategia de testing o la configuración base del repositorio.
- **Los incrementos cerrados no se invalidan.** Sus informes son la foto de ese incremento; cada incremento ejecuta la regresión completa y el cierre de producto verifica el conjunto.
- **Desde la congelación del código** (`T-F05-03`), cualquier cambio de código invalida las tareas del cierre que lo leen.

Ejemplos de invalidación en `tareas/README.md`.

**Al terminar**

1. Ejecuta las validaciones de la tarea y las comprobaciones del proyecto (tests, linter, tipos).
2. Crea el log en `docs/logs/<ID>_<AAAAMMDD-HHMM>.md` desde `docs/prompts/LOG.md`, con resultados reales, la petición de la tarea (`P-nnn`) y la instrucción literal con la que se lanzó la ejecución. Empieza por el apartado **"Qué tienes que revisar"** (10 líneas como máximo): las 3–5 decisiones con más riesgo, los supuestos sin verificar, dónde está cada cosa (`ruta:líneas`) y las preguntas `ABIERTA` de `docs/PREGUNTAS.md` que esperan respuesta del responsable técnico.
3. Actualiza el estado propuesto y la evidencia de los controles que cierra en `docs/CHECKLIST_TECNICO.md`.
4. Enlaza el log en la tabla "Registro de ejecuciones" de la tarea.
5. Mueve la tarea a `tareas/revision/` con `git mv` y un commit `tarea(ID): pendientes → revision`.
6. Sube la rama del grupo si la herramienta lo permite y avisa al responsable técnico de que la tarea está en revisión, con su apartado "Qué tienes que revisar". Si el cambio es sensible (autenticación, autorización, datos personales o clínicos, secretos, infraestructura), dilo: necesitará además la revisión de otra persona (Estándar §7.6).

**Aceptación:** cuando el responsable técnico apruebe expresamente la tarea, en la rama del grupo mueve la tarea a `tareas/terminadas/` con `git mv` y un commit `tarea(ID): revision → terminadas (aprobada por el responsable técnico)`, y anota la fecha y su decisión en "Revisión del responsable técnico". Si la devuelve, muévela a `tareas/pendientes/` con su comentario.

**Ramas y Pull Requests: uno por grupo de tareas**

- **El grupo es la fase o el incremento.** Cada fase del arranque y del cierre de producto tiene su rama, `fase/Fnn` (de `fase/F00` a `fase/F11`), y cada incremento la suya, `incremento/Inn`, con sus diez tareas y todas sus `T-xxx`. Las tareas del grupo se hacen una tras otra en esa rama, cada una con sus commits. Una tarea `T-nnn` que no pertenece a un incremento va a la rama del grupo en curso que la origina.
- **El Pull Request del grupo es el único obligatorio.** Cuando todas las tareas del grupo están en `tareas/terminadas/`, sube la rama y abre un Pull Request hacia la rama principal (si la herramienta no lo permite, indica la rama al responsable técnico). Su descripción reúne el apartado "Qué tienes que revisar" de cada tarea, enlaza sus logs y señala las tareas con cambios sensibles, que necesitan además la revisión de otra persona. El responsable técnico puede pedir Pull Requests intermedios (por ejemplo, para una tarea sensible o muy grande), pero no son obligatorios.
- **Integrar es cosa del responsable técnico.** Aprueba el Pull Request del grupo y lo integra; tú nunca integras en la rama principal. Si al revisarlo devuelve alguna tarea, vuelve a `tareas/pendientes/` en la misma rama con su comentario, se repite y el Pull Request se actualiza.
- **Las dependencias de otro grupo tienen que estar integradas.** Una tarea solo cuenta como terminada para otro grupo cuando su Pull Request está integrado en la rama principal; dentro del mismo grupo basta con que esté en `tareas/terminadas/` en la rama del grupo.

Si no puedes completarla, déjala en `tareas/pendientes/` y explica el motivo en el log. **Nunca muevas una tarea a `tareas/terminadas/` sin la aprobación expresa del responsable técnico.**

**Fin del proyecto:** el proyecto puede finalizar cuando todas las tareas están en `tareas/terminadas/`, no queda ninguna pregunta `ABIERTA` en `docs/PREGUNTAS.md`, `docs/CHECKLIST_TECNICO.md` no tiene controles en `FAIL` ni `PENDING` y existe cada documento de `docs/MATRIZ_DOCUMENTAL.md`. Lo verifica `T-F11-03`.

---

## 5. Tareas de documentación y de auditoría

- **Documentación:** usa solo el código, `docs/specs/` y `docs/RESUMEN_PROYECTO.md`. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen). Lo que no encuentres se escribe como "No encontrado en el código ni en specs".
- **Auditoría:** no ejecutes código ni modifiques nada salvo el dictamen y el estado propuesto en el checklist. Cada criterio necesita evidencia `ruta:líneas @ commit` con el fragmento literal. Sin evidencia, el criterio es `PENDING`, nunca `PASS`. Dictamen `APPROVED` / `REJECTED` / `CONDITIONAL`.

---

## 6. Reglas de arquitectura

1. Respetar la arquitectura aprobada en `docs/specs/`.
2. Mantener la separación de responsabilidades y evitar acoplamientos innecesarios.
3. Mantener la lógica de negocio independiente de la infraestructura cuando corresponda.
4. Reutilizar servicios y componentes existentes; evitar duplicidades.
5. No introducir patrones ni abstracciones sin una justificación clara.
6. No modificar la arquitectura sin explicar antes el impacto y sin ADR aprobado.

## 7. Estándares de programación

- Nombres descriptivos y convenciones del proyecto (`docs/generada/reglas_desarrollo.md`).
- Funciones pequeñas con una responsabilidad clara; sin código duplicado ni código muerto.
- Tipado explícito cuando la tecnología lo permita.
- Validar todas las entradas externas y gestionar las excepciones explícitamente.
- Sin configuración codificada en el código ni dependencias innecesarias.
- Aplicar SOLID cuando aporte valor; priorizar código legible y mantenible.
- Lo más simple que cumpla el requisito: respetar los umbrales de complejidad, tamaño de funciones y duplicación de `reglas_desarrollo.md`. Lo que sobre se elimina en las tareas de limpieza, nunca se deja "por si acaso".

## 8. Estructura del proyecto

Respetar la estructura canónica del Estándar §3.2 y la existente del repositorio. La organización interna de `src/` la fija la arquitectura aprobada; para una arquitectura por capas, un ejemplo es `src/api/`, `src/application/`, `src/domain/`, `src/infrastructure/`, `src/shared/`. No crear carpetas innecesarias ni mover archivos sin justificación.

## 9. Observabilidad y despliegue

- Logs estructurados en JSON con los campos del Estándar §6.1: `timestamp` (UTC), `level`, `service`, `environment`, `version`, `message`, `correlation_id`, `trace_id`, `operation` y, cuando apliquen, `user_id` (solo si es necesario y permitido), `duration_ms` y `error_code`.
- Registrar errores, fallos de integraciones, autenticaciones, cambios de estado y operaciones críticas, sin secretos ni datos sensibles.
- Métricas de tráfico, latencia, errores, disponibilidad y recursos; trazabilidad entre componentes, APIs, jobs y procesos asíncronos.
- Alertas y dashboards con umbrales y responsables.
- Despliegue en contenedores reproducibles: Dockerfile por servicio, docker-compose o equivalente, configuración por entorno con variables externas, health checks, usuario sin privilegios, sin secretos en el repositorio.
- Documentar arranque, despliegue, actualización y rollback; verificar que el servicio queda operativo y monitorizado tras desplegar.
- Una funcionalidad que no se puede monitorizar ni diagnosticar no está terminada; un servicio no está listo para producción solo porque compila.

## 10. Testing: siempre test primero

Cada función o comportamiento nuevo sigue este ciclo, sin excepciones:

1. **Rojo:** escribe el test (unitario, de integración o E2E según el comportamiento) y ejecútalo. Debe **fallar por el motivo esperado**. Registra la salida en el log y haz commit del test antes de escribir el código (`test: … (rojo)`).
2. **Verde:** escribe el código mínimo para que pase y vuelve a ejecutarlo. Registra la salida y haz commit del código en un commit posterior (`feat:` o `fix:`).
3. **Refactorizar:** simplifica con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

Un defecto se corrige igual: primero un test que lo reproduce (rojo), luego la corrección. Código sin su test previo en rojo registrado no se acepta. El log indica, por comportamiento, el hash del commit del test en rojo y el del código, para que cualquiera pueda reproducir el rojo con `git checkout <hash>`.

Cubre escenarios positivos, negativos y límite; E2E para los flujos de los RF críticos.

- Tests independientes, deterministas y sin datos de producción.
- Mocks solo cuando estén justificados; no simular el comportamiento que se pretende validar.
- Tus tests no bastan por sí solos (Estándar §14.7): el responsable técnico los revisa al aprobar cada tarea y en el Pull Request de su grupo, las auditorías señalan los que replican la implementación y la UAT la hacen usuarios reales.
- No eliminar tests para que el pipeline pase ni cambiar la lógica de negocio para satisfacer un test incorrecto.
- Cobertura: ≥ 80 % global y ≥ 90 % en lógica crítica, evaluada junto con la calidad real de los tests.

## 11. Gestión de errores

- Nunca ignorar excepciones silenciosamente.
- Clasificar errores técnicos y funcionales con códigos identificables (`error_code`).
- No mostrar detalles internos al usuario: ni trazas, ni consultas, ni rutas, ni configuración.
- Registrar las excepciones con contexto suficiente para diagnosticar, sin datos sensibles.
- Gestionar timeouts y fallos de servicios externos; reintentos sin duplicar operaciones (idempotencia, circuit breakers y colas de errores en operaciones críticas).

## 12. Seguridad

- Validar todas las entradas externas, incluidas las de otros servicios internos.
- Mínimo privilegio; autorización comprobada en el servidor, en cada operación y para cada recurso.
- Nunca incluir secretos, credenciales, tokens ni datos personales o clínicos reales en código, configuración versionada, imágenes, docs, tareas o logs.
- Consultas parametrizadas y codificación contextual frente a inyecciones.
- Seguir OWASP Top 10, OWASP ASVS y el Estándar §7.
- No enviar a herramientas de IA datos que no estén autorizados en `docs/RESUMEN_PROYECTO.md` §11.

## 13. Base de datos

- Migraciones versionadas y revisables; integridad referencial y restricciones del modelo.
- Mantener la compatibilidad con la versión anterior cuando el despliegue lo requiera.
- No asumir que revertir el código revierte un cambio de base de datos.

## 14. Documentación

- Actualizar la documentación afectada con cada cambio relevante; debe reflejar el código real.
- Registrar las decisiones arquitectónicas relevantes como ADR en `docs/specs/adr/`.

---

## 15. Prohibido sin autorización expresa del responsable técnico

- Acceder o modificar producción.
- Borrar datos o ejecutar migraciones destructivas.
- Añadir dependencias o cambiar la arquitectura aprobada.
- Editar `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/` o logs de ejecuciones anteriores.
- Aprobar resultados propios, dar por superada una puerta de control o mover tareas a `tareas/terminadas/` sin su aprobación expresa.
- Integrar en la rama principal.

## 16. Definition of Done

Una tarea no está terminada si no cumple el requisito y sus criterios de aceptación; si el código no tiene su evidencia de test en rojo antes y en verde después; si faltan tests o no se han ejecutado los controles obligatorios; si hay errores críticos, vulnerabilidades introducidas, incumplimientos de arquitectura o cambios no justificados; si la documentación no está actualizada o no se han comunicado las limitaciones; o si el responsable técnico no la ha aprobado expresamente. Ningún grupo se integra sin la aprobación de su Pull Request por el responsable técnico (y, en cambios sensibles, la revisión de otra persona).

## 17. Reglas propias de este proyecto

### Lo que un agente debe saber antes de tocar nada

- **El texto del motor no se toca.** Cada resultado lleva la huella del fichero fuente del módulo que lo calculó (`motor_sha256`): cambiar un espacio en `motor_cedial/*.py` cambia la huella de todos los resultados y ejemplos publicados. Ni formato, ni tipos, ni refactorización sin una tarea que saque una versión nueva del motor (ADR-004). Su complejidad se vigila con una línea base que no puede empeorar.
- **No se añade un Dockerfile ni un docker-compose.** Sliplane lo usaría en lugar de `railpack.json` y dejaría de ejecutar la batería antes de desplegar (ADR-003). No se prueba Docker en local.
- **Las pruebas solo usan la biblioteca estándar.** El despliegue ejecuta la batería sin instalar nada; una prueba que importe una herramienta rompe el despliegue.
- **Idiomas:** el producto (páginas, mensajes, manuales, comentarios, nombres del código y commits del producto) está en catalán; la capa de Kodex (`docs/`, `tareas/`, este fichero) en español.
- **Las páginas no se presentan como prototipo, maqueta ni demostración**, y llevan la identidad del Clínic. Las reglas sí se marcan como pendientes de aprobación, y el motor marca cada resultado como no aprobado. En la documentación de Kodex el despliegue se llama «entorno de validación con datos ficticios».
- **Registro y errores del servidor:** todo pasa por `Registre.escriu` y por el catálogo `ERRORS` de `portal/serveix.py`. Nunca se registra el contenido del expediente, la consulta de una dirección, una credencial ni la dirección de quien se conecta.
- **Estructura:** no es la canónica de Kodex y se conserva (ADR-002). Mover ficheros de `motor_cedial/` o de `disseny/` cambia huellas publicadas.
- **Antes de dar una tarea por terminada:** `python -m unittest discover -s tests` y `python scripts/qualitat.py`, los dos en verde. Detalle en `docs/generada/reglas_desarrollo.md`.

### Reglas anteriores a Kodex

Son anteriores a la adopción de Kodex y siguen vigentes. Están en catalán, como el resto del producto.

### Base documental del projecte

Per a treballs de classificació reguladora, extracció de regles o dictàmens CEDIAL, consultar primer `referencies/README.md` i les fitxes pertinents.

El portal oficial AI Act Service Desk — Guideline Explorer està registrat a `referencies/04_notes/ai-act-guideline-explorer.md`. Consultar-lo quan sigui pertinent per interpretar la classificació d'alt risc, verificant el contingut, la versió i l'estat de la guia abans d'utilitzar-la.

Distingir normativa, guies interpretatives i criteris interns. Les fonts web són material per a revisió; el motor determinista ha d'executar regles versionades i aprovades, sense dependre de consultes web en temps d'execució.

L’inventari canònic és `referencies/cataleg-fonts.json`; les fitxes individuals són a `referencies/fitxes/`. Utilitzar la taula de preguntes de l’índex per seleccionar fonts i consultar `referencies/04_notes/pendents-verificacio.md` abans d’extreure regles. Les eines de `referencies/02_eines/` estan pendents d’auditoria i no són criteris aprovats.
