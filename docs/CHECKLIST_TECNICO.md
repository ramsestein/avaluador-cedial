# CHECKLIST TÉCNICO DEL PROYECTO

> **Diagnóstico inicial, no seguimiento de tareas.** El Avaluador CEDIAL no se creó desde la plantilla Kodex y no ha ejecutado ninguna de sus tareas. Este checklist recoge la foto del repositorio `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`) frente a los 82 controles de Kodex (`ailabclinic/kodex` @ `6b201fb`), hecha por un agente de IA el 2026-12-06. El detalle y el método están en `docs/auditorias/DIAGNOSTICO_KODEX_20261206.md`.
> **Estado** usa solo el vocabulario de Kodex. **Ningún control está en `PASS`**: Kodex exige como evidencia el log o el dictamen de una tarea y la confirmación del responsable técnico, y no existe ninguna de las dos cosas. `FAIL` = hay evidencia verificable de que el control no se cumple hoy y su aplicación no depende de una decisión pendiente. `PENDING` = falta el artefacto, la tarea, una decisión humana o el permiso para comprobarlo.
> **Situación** (primera palabra de la evidencia) dice qué hay de verdad: **Cubierto** (existe y es verificable; solo falta formalizarlo) · **Parcial** (existe una parte, o un equivalente con otra forma) · **Ausente** (no hay nada) · **Incumplido** (hay evidencia de lo contrario) · **N/A propuesto** (no parece aplicable al sistema tal como es hoy; solo vale si lo aprueba el responsable del proyecto).
> **Regla de Kodex:** todos los controles son obligatorios. `N/A` solo con justificación aprobada por el responsable del proyecto. El proyecto solo puede cerrarse sin controles en `FAIL` o `PENDING`.
> **Documentos:** la lista de documentos exigibles y la ruta donde debe quedar cada uno está en `docs/MATRIZ_DOCUMENTAL.md`. Las preguntas `Q-0nn` están en `docs/RESUMEN_PROYECTO.md` §16.

Estados: `PASS` · `FAIL` · `N/A` (justificado) · `PENDING`. El texto de cada control, su base normativa y la tarea que lo cierra son los de Kodex, sin cambios; las tareas `T-…` no existen todavía en este repositorio.

## Repositorio

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-01 | Repositorio git privado en GitHub, creado desde la plantilla, con la rama principal protegida, Pull Request obligatorio con aprobación del responsable técnico y escaneo de secretos | Estándar §3.1, §7.5, §8 | T-F00-01 | FAIL | **Incumplido.** Privado ✔. No se creó desde la plantilla: es un *fork* con historial propio desde el 2026-10-06. `main` no tiene protección ni reglas; el Pull Request no es obligatorio; 5 de los 13 commits de `main` no proceden de ninguna Pull Request (son el historial anterior a la creación del repositorio) y las 2 Pull Requests integradas las fusionó su autor sin revisión. Escaneo de secretos: no verificable con permiso `write`. → `docs/generada/repositorio.md` §2–§6 |
| CT-02 | Cada tarea del proyecto enlaza la petición literal que la originó (`docs/peticiones/`), sin secretos ni datos sensibles | Estándar §4.9 | T-Inn-04, T-F05-03 | PENDING | **Ausente.** No existen `tareas/` ni `docs/peticiones/`: el trabajo no se ha organizado en tareas con su petición literal. Depende de Q-017 |

## Requisitos

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-03 | `RESUMEN_PROYECTO.md` aprobado con la puerta 1 superada (todos los C-nn en PASS o N/A justificado) | Playbook Gate 1 | T-F01-01 | PENDING | **Parcial.** No existía resumen. Se aporta el borrador v0.1 (`docs/RESUMEN_PROYECTO.md`), con los 16 controles C-nn en `PENDING` y 12 preguntas bloqueantes. Puerta 1 no superada |
| CT-04 | OKR con resultados clave medibles y KPI con definición, fuente, línea base, meta y frecuencia | Estándar §1.1, §6.4, §6.7 | T-F01-01 | PENDING | **Ausente.** No hay OKR ni KPI. La hoja de ruta no tiene métricas, metas ni plazos (`MANUAL-CEDIAL.md:601-614`). Q-003 |
| CT-05 | Coherencia interna del resumen: IDs únicos y RF, CA, HU, RN, INT y R enlazados sin huérfanos | Estándar §1.2, §7.1 | T-F01-01 | PENDING | **Ausente.** No evaluable hasta que el resumen esté completo. Los identificadores del borrador (RF, CA, RN, HU, INT, R) están enlazados entre sí, pero son una propuesta sin validar |

## Diseño

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-06 | Arquitectura base: contexto, componentes, despliegue, integraciones, resiliencia, escalabilidad y stack | Estándar §2.2, §9.7; Formal §3.2, §15.3; Playbook F2 | T-F02-01 | PENDING | **Parcial.** La arquitectura está descrita en el manual y en el mapa del motor (`MANUAL-CEDIAL.md:83-127`, `disseny/mapa-general-motor-cedial.md`). Despliegue, resiliencia y escalabilidad figuran solo como opciones futuras (`MANUAL-CEDIAL.md:341-398`). Falta una arquitectura base aprobada. Borrador: `docs/generada/arquitectura.md` |
| CT-07 | Modelo de datos (base y de cada módulo) con inventario de datos personales, restricciones, índices, migraciones y retención | Estándar §2.3, §7.4 | T-F02-01, T-Inn-02 | PENDING | **Parcial.** Hay un contrato de entrada por módulo (`motor_cedial/contracte-m06.md` y otros 18). No hay base de datos (índices y migraciones: `N/A` propuesto). Faltan el inventario de datos personales y la retención, que el manual lista como pendientes (`MANUAL-CEDIAL.md:536-547`). Borrador: `docs/generada/modelo_datos.md` |
| CT-08 | Contratos de API (OpenAPI, base y de cada módulo) con validación, códigos, catálogo de errores, autenticación, autorización y versionado | Estándar §2.4; Formal §3.3, §6 | T-F02-01, T-Inn-02 | PENDING | **Parcial.** No hay API HTTP (OpenAPI: `N/A` propuesto). La interfaz es la línea de órdenes y los contratos JSON (`MANUAL-CEDIAL.md:237-253`). No hay catálogo de errores con códigos. Borrador: `docs/generada/api.md` |
| CT-09 | ADR por cada decisión arquitectónica relevante, de la base y de cada incremento | Estándar §2.5 | T-F02-01, T-Inn-02 | PENDING | **Parcial.** Hay 15 decisiones registradas en `disseny/decisions/` y un procedimiento para corregirlas (`MANUAL-CEDIAL.md:491-494`). Tienen formato propio y no están en `docs/specs/adr/`; no consta una decisión registrada para el portal estático |
| CT-10 | Inventario de activos, requisitos de seguridad medibles y modelo de amenazas, ampliado en cada incremento | Estándar §7.1 | T-F02-01, T-Inn-02 | PENDING | **Parcial.** Antes solo había una lista de lo que falta para un despliegue institucional (`MANUAL-CEDIAL.md:534-549`). Borradores: `docs/generada/seguridad/modelo_amenazas_actualizado.md` y `docs/generada/revision_seguridad.md`. Faltan requisitos de seguridad medibles y aprobados |
| CT-11 | Diseño de observabilidad con SLI por SLO, alertas operativas y de seguridad, auditoría y retención, ampliado en cada incremento | Estándar §6, §7.7; Formal §13 | T-F02-01, T-Inn-02 | PENDING | **N/A propuesto.** No hay servicio en ejecución: línea de órdenes local y páginas estáticas (`MANUAL-CEDIAL.md:343-356`). No hay diseño de observabilidad. `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-12 | Estrategia y plan de testing por incremento y de cierre, incluido el plan de UAT y los umbrales de cobertura (≥ 80 % global, ≥ 90 % lógica crítica) | Estándar §5, §12; Playbook F6 | T-F02-01 | PENDING | **Parcial.** Hay 195 tests automáticos, la regla de ejecutarlos todos antes de aceptar un cambio (`MANUAL-CEDIAL.md:303`) y casos mínimos por regla (`MANUAL-CEDIAL.md:454-464`). No hay umbrales de cobertura ni plan de UAT. Borrador: `docs/generada/testing.md` |
| CT-13 | Diseño base coherente con el resumen y aceptado por el responsable técnico | Playbook Gate 2 | T-F02-02 | PENDING | **Ausente.** No ha habido puerta 2: no hay un diseño base aceptado por un responsable técnico identificado (Q-002) |

## Planificación

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-14 | Mapa de incrementos: cada RF asignado a un incremento, con orden, dependencias y objetivo, auditado | Playbook F3, Gate 3 | T-F03-01, T-F03-02 | PENDING | **Ausente.** No hay mapa de incrementos. Existen un mapa funcional de módulos y una hoja de ruta (`MANUAL-CEDIAL.md:601-614`), sin requisitos asignados |

## Preparación

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-15 | Estructura canónica, dependencias con versiones fijadas y lockfile, `.gitignore` y `.env.example` sin secretos | Estándar §3.2, §3.3, §9.6; Formal §4.3 | T-F04-01 | FAIL | **Incumplido.** La estructura no es la canónica: el código está en `motor_cedial/` (no en `src/`), `tests/` no tiene subcarpetas y no hay `infra/`, `config/`, `scripts/` ni `.env.example` (`MANUAL-CEDIAL.md:66-79`). No hay fichero de dependencias ni *lockfile*: el motor usa solo la biblioteca estándar con Python «3.9 o posterior», sin fijar (`MANUAL-CEDIAL.md:229`), y dos scripts importan una biblioteca no declarada (`build_patient_discovery_dictamen.py:4`). `.gitignore` ✔ (`.gitignore:1-20`). Q-013, Q-014 |
| CT-16 | Linter, formatter, comprobación de tipos, medición de complejidad y duplicación y framework de tests configurados | Estándar §3.4 | T-F04-02 | FAIL | **Incumplido.** Solo hay framework de tests (`unittest`). No hay linter, formatter, comprobación de tipos ni medición de complejidad o duplicación configurados; el CI solo ejecuta los tests (`.github/workflows/tests.yml:36-37`). → `docs/generada/informe_calidad.md` |
| CT-17 | Logging estructurado con `correlation_id`/`trace_id`, gestión de errores con códigos y endpoint de salud | Estándar §6.1; Formal §6 | T-F04-03 | PENDING | **Ausente.** No hay logging estructurado. Los errores se comunican con un mensaje y el código de salida 2, sin códigos de error identificables (`motor_cedial/__main__.py:91-92`). Endpoint de salud: `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-18 | Pipeline de CI con los pasos del Estándar §9.1, que bloquea la integración si falla y publica artefactos versionados | Estándar §5.6, §9.1 | T-F04-04 | FAIL | **Incumplido.** Hay CI: ejecuta los tests en cada Pull Request y en `main`, en cuatro combinaciones (`.github/workflows/tests.yml:3-6`, `.github/workflows/tests.yml:22-37`), y construye el portal (`.github/workflows/portal.yml:31-32`). Pero no bloquea la integración (ninguna comprobación es obligatoria: `docs/generada/repositorio.md` §4) y le faltan linter, análisis estático, escaneo de dependencias y de secretos, SBOM y artefacto versionado |
| CT-19 | Docker: Dockerfiles, compose, health checks, usuario sin privilegios, límites de recursos, imágenes reproducibles y sin secretos | Estándar §7.5, §9.5 | T-F04-05 | PENDING | **N/A propuesto.** No hay Docker. El manual lo contempla como opción futura (`MANUAL-CEDIAL.md:371-383`). `N/A` propuesto mientras el uso sea local más un sitio estático (Q-008) |
| CT-20 | README y `AGENTS.md` del proyecto completados | Estándar §3, §4.2, Anexo A.3 | T-F04-06 | PENDING | **Parcial.** Hay README (`README.md:1-38`) y un `AGENTS.md` propio, con otro contenido (`AGENTS.md:1-9`): no tiene el contexto del proyecto ni la tabla de tecnologías que pide Kodex. Q-017 |
| CT-21 | Reglas de desarrollo del Estándar §3.1 y §3.4, plantilla de PR con la checklist §8 y rama principal protegida | Estándar §3.1, §3.4, §8; Playbook §7 | T-F04-06 | FAIL | **Incumplido.** No hay reglas de desarrollo escritas (ramas, commits, Pull Requests, revisiones) ni plantilla de Pull Request, y la rama principal no está protegida (`docs/generada/repositorio.md` §4). Sí hay un procedimiento para los cambios normativos y de decisiones (`MANUAL-CEDIAL.md:400-402`, `MANUAL-CEDIAL.md:491-494`) |
| CT-22 | El proyecto compila y los tests iniciales pasan en CI | Playbook Gate 4 | T-F04-07 | PENDING | **Cubierto.** Los 195 tests pasan en el CI de la Pull Request #3 en las cuatro combinaciones, y el portal se construye (GitHub, commit `4de2ff5`, consultado el 2026-12-06: 5 comprobaciones superadas y 1 omitida por diseño). Falta la auditoría `T-F04-07` y la confirmación del responsable técnico |

## Incrementos

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-23 | Cada incremento tiene alcance cerrado, resultado esperado y criterio de éxito medible | Playbook F5; Estándar §4.4 | T-Inn-01 | PENDING | **Ausente.** El producto no se construyó por incrementos de Kodex: ningún incremento tiene alcance cerrado ni criterio de éxito. Cómo se regulariza lo ya construido es la pregunta Q-001 |
| CT-24 | Diseño funcional y técnico de cada módulo: flujos, pantallas, estados, validaciones, mensajes de error, roles, entidades y endpoints | Estándar §2.1 | T-Inn-02 | PENDING | **Parcial.** Los módulos M05, M06 y M07 tienen README, formulario, tablas de decisión y casos de validación en `disseny/` (por ejemplo `disseny/M06-classificacio-mdr-ivdr/taules-decisio.md`); el resto, un README. No está organizado por incremento ni cubre pantallas y roles. Borrador: `docs/generada/diseno_funcional.md` |
| CT-25 | Diseño y plan de cada incremento auditados: cada RF y CA del alcance tiene diseño y tarea, sin ciclos de dependencias | Playbook F3, Gate 3 | T-Inn-03, T-Inn-04 | PENDING | **Ausente.** No hay diseño ni plan de incremento auditados (Q-001) |
| CT-26 | Cada incremento verificado: trazabilidad a tests, regresión completa, seguridad del módulo y documentación desde el código | Estándar §5, §7.6; Playbook F6 | T-Inn-06, T-Inn-07, T-Inn-08 | PENDING | **Ausente.** No hay verificación por incremento. La regresión completa sí se ejecuta en cada Pull Request (`.github/workflows/tests.yml:36-37`) |
| CT-27 | Cada incremento auditado, con revisión del incremento y decisión del responsable técnico registrada | Playbook Gate 5; Estándar §4.3 | T-Inn-09, T-Inn-10 | PENDING | **Ausente.** No hay auditoría ni revisión de incremento con decisión de un responsable técnico (Q-001, Q-002) |

## Implementación

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-28 | Sin código muerto, ficheros o dependencias sin uso, configuración obsoleta ni código comentado, en cada incremento y en el producto; suite de regresión en verde | Estándar §4.6; Formal §4.1, §4.3 | T-Inn-05, T-F05-01 | PENDING | **Parcial.** No hay informe de limpieza. La suite de regresión está en verde. Indicios de ficheros sin uso: dos scripts de la raíz (`build_patient_discovery_dictamen.py`, `build_veuclin_cat_dictamen.py`) y la carpeta `assets/` (4 imágenes, 7,7 MB), que nada referencia ni prueba (Q-013) |
| CT-29 | Complejidad, tamaño de funciones y duplicación bajo los umbrales; abstracciones justificadas; refactorización sin cambios de comportamiento | Estándar §4.6; Formal §4.1; AGENTS.md §6 | T-F05-02 | PENDING | **Ausente.** No hay umbrales definidos ni informe de simplificación. Medición hecha para este diagnóstico: 141 funciones en `motor_cedial/` y `portal/`, 15 de más de 50 líneas y 7 de más de 100; la mayor, `evaluate` de M06, tiene 222 (`motor_cedial/m06.py:153`). Las herramientas HTML son ficheros únicos con líneas de hasta 4.809 caracteres (`revisor/index.html`) |
| CT-30 | Cada tarea de implementación se desarrolló con test primero (rojo → verde) y cumple su requisito y la Definition of Done, con log y aprobación del responsable técnico | Estándar §4.4, §5, §13; Playbook Gate 5 | T-Inn-09, T-F05-03 | FAIL | **Incumplido.** No hay evidencia de test primero (rojo → verde), ni logs de tarea, ni aprobación de un responsable técnico para el código existente. No se puede reconstruir hacia atrás: necesita una decisión (Q-001) |

## Testing

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-31 | Tests unitarios de la lógica de negocio con casos positivos, negativos y límite | Estándar §5.1 | T-F06-01 | PENDING | **Parcial.** Hay tests de la lógica de los 19 módulos con casos positivos, negativos, desconocidos y contradictorios (`tests/test_m05.py:16-155`, `tests/test_m06.py:19-195` y el resto de `tests/test_m*.py`). No están trazados a requisitos aprobados |
| CT-32 | Tests de integración y de contrato de persistencia, transacciones, integraciones, APIs y errores | Estándar §5.2; Formal §5.4 | T-F06-01 | PENDING | **Parcial.** Hay tests que encadenan módulos y comprueban contratos: los ejemplos frente al motor (`tests/test_exemples.py:11-32`), las exportaciones del revisor aceptadas por el motor (`tests/test_revisor_exportacions.py:125-192`) y la línea de órdenes (`tests/test_cli.py:21-50`). Persistencia y transacciones: `N/A` propuesto (no hay base de datos) |
| CT-33 | Tests E2E automatizados de todos los flujos de RF marcados como críticos | Estándar §5.3; Formal §5.3 | T-F06-01 | PENDING | **Parcial.** Un test recorre los 19 módulos de un expediente y construye el portal (`tests/test_portal.py:87`). Las herramientas HTML se prueban con un DOM simulado en `node`, no en un navegador real. No hay requisitos marcados como críticos (Q-006) |
| CT-34 | Matriz RF/CA/INT → test sin huecos | Playbook F6 | T-F06-01 | PENDING | **Parcial.** No existía matriz. El borrador del resumen enlaza cada RF con un criterio y con sus tests (`docs/RESUMEN_PROYECTO.md` §4 y §8), sin validar |
| CT-35 | Resultados de tests por tipo; cobertura ≥ 80 % global y ≥ 90 % en lógica crítica, sin exclusiones injustificadas | Estándar §4.11, §5.5; Checklist §5.1, §5.4 | T-F06-02 | PENDING | **Parcial.** 195 tests, todos pasan en local y en el CI. Cobertura de líneas medida con el módulo `trace` de la biblioteca estándar: 94,24 % en `motor_cedial/` más `portal/`, y entre 91,7 % y 98,4 % en cada módulo del motor. Faltan la cobertura de ramas, la del JavaScript de las tres herramientas, la clasificación de los tests por tipo, la definición de «lógica crítica» y la medición en el CI. → `docs/generada/informe_calidad.md` §2 y §3 |
| CT-36 | Linter, tipos y análisis estático sin errores críticos | Estándar §5.6; Checklist §4 | T-F06-02 | FAIL | **Incumplido.** No hay linter, comprobación de tipos ni análisis estático configurados ni ejecutados en el CI (`.github/workflows/tests.yml:27-37`). → `docs/generada/informe_calidad.md` |
| CT-37 | Registro de defectos sin defectos críticos abiertos; regresión ejecutada | Checklist §3, §5.3 | T-F06-03 | PENDING | **Parcial.** No existía registro. Borrador con 37 defectos tomados de las Pull Requests y los commits: 7 abiertos (ninguno crítico, 2 altos) y 17 corregidos solo en la Pull Request #3, sin fusionar, entre ellos uno crítico que sigue en `main`. La escala de severidad es de quien redacta; ninguna persona la ha aprobado. Regresión ejecutada: 195 de 195. → `docs/generada/registro_defectos.md` |
| CT-38 | Pruebas de rendimiento, carga, estrés y concurrencia contra los RNF; timeouts y consultas críticas verificados | Estándar §5.4; Checklist §5.5; Formal §13 | T-F06-04 | PENDING | **Ausente.** No hay pruebas de rendimiento ni requisitos de rendimiento (Q-007). Carga, estrés y concurrencia: `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-39 | Pruebas de accesibilidad y compatibilidad contra los RNF | Estándar §5.4; Formal §5.4 | T-F06-05 | PENDING | **Ausente.** No hay pruebas de accesibilidad ni de compatibilidad de navegadores para las tres herramientas HTML y el portal. La compatibilidad de Python y sistema operativo sí la cubre el CI (`.github/workflows/tests.yml:22-26`) |
| CT-40 | UAT ejecutada con conformidad del responsable funcional | Estándar §5.4; Checklist §3 | T-F06-06 | PENDING | **Ausente.** No hay UAT. La hoja de ruta prevé una prueba piloto y comparar el motor con decisiones humanas (`MANUAL-CEDIAL.md:611-612`) |
| CT-41 | Testing auditado sin controles obligatorios fallidos | Playbook Gate 6 | T-F06-07 | PENDING | **Ausente.** No hay auditoría de testing |

## Seguridad

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-42 | Autenticación estándar, MFA en accesos privilegiados, autorización en servidor por recurso, sesiones, tokens y recuperación de credenciales protegidos | Estándar §7.2; Checklist §6.2 | T-F07-01 | PENDING | **N/A propuesto.** La aplicación no tiene autenticación ni autorización: no hay servidor. El manual las exige antes de un despliegue institucional (`MANUAL-CEDIAL.md:291`, `MANUAL-CEDIAL.md:536-539`). `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-43 | Validación de entradas; protección frente a inyecciones, XSS, CSRF, SSRF y traversal; CORS restrictivo; rate limiting; errores sin información interna | Estándar §7.3; Checklist §6.2 | T-F07-01 | PENDING | **Parcial.** El motor valida la entrada y las herramientas escapan los valores cargados, con tests (`tests/test_m05.py:52`, `tests/test_m05.py:155`, `tests/test_escapament_html.py:52-57`). CSRF, SSRF, CORS y límite de peticiones: `N/A` propuesto (no hay servidor). Hallazgo abierto: el pipeline propone un comando de terminal con valores del fichero cargado sin validar (`pipeline/index.html:68-69`; H-01). → `docs/generada/revision_seguridad.md` |
| CT-44 | Protección de datos: TLS, cifrado en reposo, claves por entorno, minimización, enmascarado en logs y datos de prueba según el resumen §10 | Estándar §7.4; Checklist §6.3 | T-F07-01 | PENDING | **Parcial.** Los ejemplos se declaran sintéticos (`README.md:38`) y las herramientas no envían datos (`MANUAL-CEDIAL.md:289`). Pero un script de la raíz contiene los nombres de dos personas y hay dos borradores de dictamen sin marca de sintético (`build_veuclin_cat_dictamen.py:211-215`), y el borrador del formulario queda sin cifrar ni caducidad en el navegador (`formulari/index.html:455-456`). Clasificación de la información, retención y cifrado: sin definir (resumen §10; Q-009). → `docs/generada/revision_seguridad.md` §4 |
| CT-45 | Permisos, configuración e infraestructura revisados con mínimo privilegio; modelo de amenazas actualizado | Estándar §7.1, §7.5; Checklist §6.1 | T-F07-01 | PENDING | **Parcial.** Los workflows declaran permisos mínimos (`.github/workflows/tests.yml:8-9`, `.github/workflows/portal.yml:9-10`, `.github/workflows/portal.yml:59-61`). El acceso al repositorio no está confirmado por escrito (`docs/generada/repositorio.md` §7). El modelo de amenazas es un borrador |
| CT-46 | SAST, DAST, SCA, secret scanning, escaneo de imágenes e IaC ejecutados; vulnerabilidades tratadas; sin críticas o altas sin excepción vigente | Estándar §7.6; Checklist §6.4 | T-F07-02 | PENDING | **Ausente.** No se ejecuta ningún escáner (SAST, DAST, SCA, secretos, imágenes, IaC). Para este diagnóstico se hizo una búsqueda por patrones de credenciales en el historial, sin coincidencias (`docs/generada/repositorio.md` §8), que no sustituye a un escáner |
| CT-47 | SBOM, licencias y procedencia del artefacto revisados | Estándar §7.5; Checklist §6.3 | T-F07-02 | PENDING | **Ausente.** No hay SBOM ni fichero de licencia. El motor no tiene dependencias de terceros en ejecución (`MANUAL-CEDIAL.md:229`); sí las acciones del CI (`.github/workflows/tests.yml:28-33`) y una biblioteca no declarada en dos scripts (Q-013) |
| CT-48 | Registro de excepciones de seguridad con riesgo, controles compensatorios, responsable, caducidad y aprobación | Estándar §7.1; Checklist §6.1, §14 | T-F07-03 | PENDING | **Ausente.** No hay registro de excepciones de seguridad |
| CT-49 | Uso de IA conforme al resumen §11: herramientas autorizadas y, si la aplicación usa modelos, inyección de prompts, fuga de datos, permisos, salidas, límites y fallback revisados | Estándar §4.8, §7.9; Checklist §6.5 | T-F07-04 | PENDING | **Parcial.** La aplicación no usa modelos (`MANUAL-CEDIAL.md:34-35`). Sí se han usado agentes de IA para desarrollar, sin que conste la autorización ni qué datos pueden recibir (resumen §11; Q-010). → `docs/generada/revision_uso_ia.md` |
| CT-50 | Prueba de penetración o revisión especializada realizada y hallazgos tratados | Estándar §7.6; Checklist §6.4 | T-F07-05 | PENDING | **Ausente.** No se ha hecho prueba de penetración ni revisión especializada. El manual la lista como pendiente (`MANUAL-CEDIAL.md:547`) |
| CT-51 | Todo cambio integrado procede de un PR aprobado por el responsable técnico, con revisión de otra persona en los cambios sensibles; sin cambios no autorizados ni dependencias innecesarias | Estándar §7.6 y §8; Checklist §4 | T-F07-06 | FAIL | **Incumplido.** 5 de los 13 commits de `main` no proceden de ninguna Pull Request: son el historial de octubre, anterior a la creación de este repositorio y al CI. Las 2 Pull Requests integradas las fusionó su autor sin revisión de otra persona, una antes de que terminara el CI (`docs/generada/repositorio.md` §5; `docs/generada/revision_codigo.md`) |
| CT-52 | Seguridad y revisión técnica auditadas con hallazgos bloqueantes resueltos | Playbook Gate 7 | T-F07-07 | PENDING | **Ausente.** No hay auditoría de seguridad |

## Observabilidad

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-53 | Logging conforme al estándar, con retención y acceso controlado y sin secretos ni datos sensibles | Estándar §6.1; Checklist §7.1 | T-F08-03 | PENDING | **N/A propuesto.** No hay servicio que registre nada (`MANUAL-CEDIAL.md:343-356`). `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-54 | Trazas distribuidas con propagación de contexto entre componentes y procesos asíncronos | Estándar §6.2, §6.3; Checklist §7.2 | T-F08-03 | PENDING | **N/A propuesto.** No hay componentes distribuidos ni procesos asíncronos. `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-55 | Métricas de tráfico, errores, latencia, recursos, disponibilidad y negocio, con los SLI definidos | Estándar §6.4, §6.7; Checklist §7.3 | T-F08-03 | PENDING | **N/A propuesto.** No hay servicio que medir. `N/A` propuesto mientras no haya servicio (Q-008). Las métricas de negocio dependen de los KPI, que no existen (Q-003) |
| CT-56 | Dashboards de infraestructura, rendimiento y negocio | Estándar §6.7; Checklist §7.4 | T-F08-03 | PENDING | **N/A propuesto.** No hay dashboards. `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-57 | Alertas operativas, de negocio y de seguridad con umbral, responsable y procedimiento, probadas | Estándar §6.5, §7.7; Checklist §7.4 | T-F08-03 | PENDING | **N/A propuesto.** No hay alertas. `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-58 | Auditoría de acciones sensibles con actor, integridad, retención y acceso controlado, probada | Estándar §6.6; Checklist §7.5 | T-F08-03 | PENDING | **Parcial.** No hay registro de accesos ni de exportaciones; el manual lo lista como pendiente (`MANUAL-CEDIAL.md:541`). Sí hay trazabilidad del cálculo: cada hecho revisado lleva revisor, fecha y justificación (`MANUAL-CEDIAL.md:152-159`) y el resultado conserva la traza de entrada, paquete y código (`MANUAL-CEDIAL.md:40`); el manual advierte de que una huella no es una firma (`MANUAL-CEDIAL.md:549`) |

## Documentación

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-59 | API (con catálogo de errores) y modelo de datos (con migraciones) reales generados desde el código | Estándar §12; Formal §6 | T-F08-01 | PENDING | **Parcial.** Borradores escritos desde el código, no generados automáticamente: `docs/generada/api.md` y `docs/generada/modelo_datos.md` |
| CT-60 | Estructura, configuración de entornos, instalación, ejecución local, testing y CI documentados | Estándar §12; Formal §14 | T-F08-02 | PENDING | **Parcial.** Instalación, ejecución y tests ya estaban en el manual (`MANUAL-CEDIAL.md:225-303`), y el portal en `portal/README.md:25-42`. Borradores: `docs/generada/instalacion_y_ejecucion.md`, `docs/generada/configuracion_entornos.md` y `docs/generada/testing.md` |
| CT-61 | Arquitectura real y diseño funcional implementado documentados, con ADR vigentes | Estándar §12; Checklist §4, §12 | T-F08-04 | PENDING | **Parcial.** Borradores `docs/generada/arquitectura.md` y `docs/generada/diseno_funcional.md`; decisiones vigentes en `disseny/decisions/` |
| CT-62 | Documentación coherente con código, specs y resumen; discordancias registradas como preguntas `Q-xxx` | Playbook Gate 8; Checklist §4, §12 | T-F08-05 | PENDING | **Parcial.** No hay auditoría de coherencia. Las discordancias encontradas al redactar los borradores están en `docs/auditorias/DIAGNOSTICO_KODEX_20261206.md` §6 y, como preguntas, en el resumen §16 |

## Despliegue

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-63 | Pipeline de CD con staging, smoke tests, aprobación manual a producción y migraciones controladas | Estándar §9.2; Checklist §10 | T-F09-01 | PENDING | **Parcial.** El único despliegue automatizado es el del portal a GitHub Pages: se construye en cada Pull Request y se publica desde `main` solo si Pages está activado (`.github/workflows/portal.yml:33-47`, `.github/workflows/portal.yml:54-68`). No hay *staging*, *smoke tests* ni aprobación manual. → `docs/generada/despliegue.md` |
| CT-64 | Plan y procedimiento de despliegue y de operación de contenedores | Estándar §9.2–§9.5; Checklist §13; Formal §11.1 | T-F09-02 | PENDING | **Parcial.** El procedimiento de publicación del portal está documentado (`portal/README.md:38-42`). No hay contenedores |
| CT-65 | Migraciones versionadas, revisadas y compatibles con la versión anterior | Estándar §2.3; Formal §10; Checklist §8 | T-F09-03 | PENDING | **N/A propuesto.** No hay base de datos ni migraciones; los contratos de entrada llevan `schema_version` por módulo. `N/A` propuesto |
| CT-66 | Rollback documentado y probado, incluido el impacto de las migraciones | Estándar §9.4; Checklist §10, §13 | T-F09-03 | PENDING | **Ausente.** No hay procedimiento de *rollback* documentado ni probado |
| CT-67 | Backups cifrados y aislados, con restauración probada | Estándar §7.8; Checklist §6.3, §8 | T-F09-04 | PENDING | **N/A propuesto.** No hay datos en servidor: los expedientes son ficheros de quien los genera. El manual pide copias y prueba de restauración antes de un despliegue institucional (`MANUAL-CEDIAL.md:544`). `N/A` propuesto mientras no haya servicio (Q-008) |
| CT-68 | Infraestructura verificada (recursos, límites, DNS, certificados, conectividad, accesos) | Checklist §9 | T-F09-05 | PENDING | **N/A propuesto.** No hay infraestructura propia. `N/A` propuesto (Q-008) |
| CT-69 | Despliegue en staging con health checks, smoke tests e integraciones verificadas | Estándar §9.2, §9.5; Checklist §10 | T-F09-05 | PENDING | **Ausente.** No hay entorno de *staging*. El portal se construye en cada Pull Request, pero no se despliega en ningún sitio previo |
| CT-70 | Checklist de preparación para producción cumplimentada con dictamen y aprobaciones | Checklist §14, §15 | T-F09-06 | PENDING | **Ausente.** No hay checklist de preparación para producción. El manual tiene una lista propia antes de considerar apta una versión (`MANUAL-CEDIAL.md:565-599`), sin cumplimentar |

## Operación

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-71 | Manual de operación y runbooks: arranque, parada, actualización, diagnóstico, recuperación, escalado y capacidad | Estándar §12; Formal §15.2; Checklist §11 | T-F10-01 | PENDING | **Parcial.** El manual cubre el uso y el gobierno de los cambios (`MANUAL-CEDIAL.md:225-303`, `MANUAL-CEDIAL.md:400-402`). No hay *runbooks* de arranque, parada, diagnóstico ni recuperación |
| CT-72 | Respuesta a incidentes, escalado y contactos; RTO y RPO definidos y probados; simulacro registrado | Estándar §7.8, §11; Checklist §6.5, §11 | T-F10-02 | PENDING | **Ausente.** No hay respuesta a incidentes, RTO ni RPO. El manual lista la gestión de incidentes como pendiente (`MANUAL-CEDIAL.md:547`) |
| CT-73 | Procedimiento operativo de monitorización, mantenimiento, revisión de accesos y gestión de parches | Estándar §6.8, §11; Formal §15.2 | T-F10-03 | PENDING | **Parcial.** Hay revisión periódica de las fuentes normativas: cada seis meses, la próxima el 08/04/2027 (`referencies/README.md:3`). No hay procedimiento de monitorización, parches ni revisión de accesos |
| CT-74 | Costes y consumo monitorizados frente a los límites del resumen §14 | Checklist §11 | T-F10-03 | PENDING | **Ausente.** No hay límites ni seguimiento de costes (resumen §14; Q-011) |
| CT-75 | KPI del resumen medidos en producción, con dashboard, frecuencia y responsable de seguimiento | Estándar §6.4, §6.7 | T-F02-01, T-F10-03 | PENDING | **Ausente.** No hay KPI definidos (Q-003) |
| CT-76 | Operación auditada: responsables, procedimientos y riesgos residuales comunicados | Estándar §4.3 (fase 10) | T-F10-04 | PENDING | **Ausente.** No hay auditoría de operación |

## Cierre

| ID | Control | Base normativa | Tarea(s) | Estado | Evidencia |
|---|---|---|---|---|---|
| CT-77 | Matriz de trazabilidad requisito → tarea → commit/PR → test → despliegue completa | Estándar §4.9; Playbook §7 | T-F11-01 | PENDING | **Ausente.** No hay matriz requisito → tarea → commit → test → despliegue |
| CT-78 | README final que permite instalar, configurar, ejecutar, probar y operar el proyecto desde cero, revisado contra el código y la documentación | Estándar §3, §12; Anexo A.3 | T-F11-02 | PENDING | **Parcial.** El README y el manual permiten instalar, ejecutar y probar (`README.md:1-38`, `MANUAL-CEDIAL.md:225-303`). No están revisados como README final ni cubren la operación |
| CT-79 | Cada tarea ejecutada tiene su log en `docs/logs/` con los campos de trazabilidad del uso de IA | Estándar §4.9 | T-F11-03 | PENDING | **Ausente.** No hay `docs/logs/`: ninguna tarea tiene log |
| CT-80 | Existe cada documento de `docs/MATRIZ_DOCUMENTAL.md` | Estándar §12; Formal §14; Checklist §12 | T-F11-03 | PENDING | **Parcial.** De los 95 documentos de la matriz existen en borrador los que lista `docs/auditorias/DIAGNOSTICO_KODEX_20261206.md` §5; ninguno es la salida aprobada de una tarea |
| CT-81 | Evidencia de entrega con cada afirmación enlazada a su evidencia | Estándar §4.9; Formal §17 | T-F11-03 | PENDING | **Ausente.** No hay evidencia de entrega |
| CT-82 | Todas las tareas en `tareas/terminadas/` y ningún control de este checklist en FAIL o PENDING | Estándar §13; Checklist §16 | T-F11-03 | PENDING | **Ausente.** No se cumple: no hay tareas y este checklist tiene controles en `FAIL` y `PENDING` |

## Resumen

| Estado | Número |
|---|---:|
| PASS | 0 |
| FAIL | 8 |
| N/A | 0 |
| PENDING | 74 |

| Situación real | Número | Controles |
|---|---:|---|
| Cubierto | 1 | CT-22 |
| Parcial | 31 | CT-03, CT-06, CT-07, CT-08, CT-09, CT-10, CT-12, CT-20, CT-24, CT-28, CT-31, CT-32, CT-33, CT-34, CT-35, CT-37, CT-43, CT-44, CT-45, CT-49, CT-58, CT-59, CT-60, CT-61, CT-62, CT-63, CT-64, CT-71, CT-73, CT-78, CT-80 |
| Ausente | 31 | CT-02, CT-04, CT-05, CT-13, CT-14, CT-17, CT-23, CT-25, CT-26, CT-27, CT-29, CT-38, CT-39, CT-40, CT-41, CT-46, CT-47, CT-48, CT-50, CT-52, CT-66, CT-69, CT-70, CT-72, CT-74, CT-75, CT-76, CT-77, CT-79, CT-81, CT-82 |
| Incumplido | 8 | CT-01, CT-15, CT-16, CT-18, CT-21, CT-30, CT-36, CT-51 |
| N/A propuesto | 11 | CT-11, CT-19, CT-42, CT-53, CT-54, CT-55, CT-56, CT-57, CT-65, CT-67, CT-68 |
