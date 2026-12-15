# Revisión de seguridad del incremento I01

> **Estado:** propuesto, pendiente de revisión del responsable técnico y, en los cambios sensibles, de otra persona (Estándar §7.6). Nada de lo que sigue está aprobado. Los estados son `PASS`, `FAIL`, `PENDING` o `N/A`.
> **Lo escribe:** `T-I01-07` (petición `P-001`), control `CT-26`.
> **Commit revisado (código congelado):** `5c089f8`; último commit que cambió código o flujos, `44207d0`. Toda cita `ruta:línea` es **@ `5c089f8`**.
> **Método:** lectura del código y de las pruebas, contraste con `docs/specs/incrementos/I01/diseno_tecnico.md` §5 y §6, `docs/specs/seguridad/modelo_amenazas.md`, el dictamen `docs/auditorias/T-I01-04.md` (`CONDITIONAL`) y los logs de las tareas, y con el Estándar §7.2 a §7.4 y §7.6. **No se ha ejecutado ningún análisis de seguridad nuevo, ni se ha atacado el servicio.** Lo que sigue es una revisión de diseño y de código hecha por un agente de IA: no sustituye a una prueba de penetración ni a la revisión de otra persona.
> **Qué no se ha podido verificar:** que CodeQL, el escaneo de secretos, `pip-audit` y la prueba ZAP funcionan en GitHub (ningún flujo se ha ejecutado: la rama no está subida, `Q-044`); el comportamiento detrás del proxy de Sliplane, HTTPS y la dirección de red que ve el servidor (`Q-022`); Python 3.9, Linux y navegadores distintos de Chromium.
> **Alcance:** el módulo que construye I01 (`/metriques`, auditoría, límites y tiempos, copia y restauración, prueba de humo, endurecimiento, cadena de suministro del CI, cola de escucha, credencial en los ficheros del motor) y lo que ya existía y I01 toca: autenticación, lista cerrada, cabeceras, errores. No incluye las reglas del motor (pendientes de aprobación jurídica).

## 1. Resumen

| Concepto | Resultado |
|---|---|
| Hallazgos propuestos como **críticos** | 0 |
| Hallazgos propuestos como **altos** | 0 |
| Hallazgos propuestos como **medios** | 6 (`S-01`, `S-02`, `S-03`, `S-04`, `S-05`, `S-06`) |
| Hallazgos propuestos como **bajos o informativos** | 8 (`S-07` … `S-14`) |
| Tareas de corrección creadas | **Ninguna.** Se proponen en §8; las crea el responsable técnico |
| Análisis automático (SAST, SCA, secretos) ejecutado en CI | **No.** Configurado y ejecutado en local en parte (§6) |
| Prueba de penetración | **No hecha.** Es `T-F07-05`, de un equipo independiente (`Q-091` a `Q-093`) |
| Revisión por otra persona de los cambios sensibles | **No hay** (`Q-018`, `R-010`) |

«Ningún hallazgo alto o crítico» significa solo que **esta lectura** no encontró ninguno. Sin análisis en CI, sin prueba de penetración y sin segunda revisión, **no se puede afirmar que el incremento no los tenga**. Por eso el criterio correspondiente queda `PENDING` (§9).

## 2. Autenticación

Modelo: una credencial compartida opcional, usuario y contraseña de variables de entorno, sin cuentas por persona (`docs/RESUMEN_PROYECTO.md` §3; `ADR-009`).

| Control | Evidencia | Verificación |
|---|---|---|
| O las dos variables o ninguna; el usuario no puede tener `:`; con una sola el servidor no arranca | `portal/serveix.py:690-700` | `tests/test_desplegament.py:589` (`test_one_variable_alone_does_not_leave_the_site_open`) |
| Comparación en tiempo constante | `portal/serveix.py:1006` (`hmac.compare_digest`) | Lectura del código |
| Un `401` incluye `WWW-Authenticate` y el texto no dice qué falló | `portal/serveix.py:991-998` | `tests/test_desplegament.py:247` (`test_with_a_password_nothing_is_served_without_it`) |
| `/metriques` pide la credencial; `/salut` no | `portal/serveix.py:1013-1015`, `:1019-1024`, `:1026-1030` | `tests/test_metriques.py:194` (`test_with_a_password_the_metrics_are_closed_and_failed_attempts_are_counted`) |
| Límite de credenciales no válidas: 10 en 300 s por dirección; después, `429` con `Retry-After`; la correcta entra | `portal/serveix.py:209`, `:983-989` | `tests/test_limits.py:100` (`test_after_too_many_failed_attempts_a_wrong_credential_is_refused`) |
| Cada intento fallido mirado queda en la auditoría; el rechazado sin mirar, no | `portal/serveix.py:984-990` | `tests/test_limits.py:100` (comprueba tres registros `autenticacio_fallida`) |
| La credencial no sale en el log ni en la auditoría ni en la respuesta | `portal/serveix.py:1172` (guarda solo el nombre del usuario); `portal/auditoria.py:44-59` (campos cerrados) | `tests/test_auditoria.py:169` (`test_no_record_holds_what_was_stored_nor_any_credential`), `tests/test_metriques.py:209` |
| Los ficheros del motor se piden con la credencial de la página, no con `omit` | `motor/treballador.mjs:16` y `motor/index.html:381` (T-014, `credentials: 'same-origin'`) | `CredencialTests` en `tests/test_motor_navegador.py` (2); comprobación manual solo en Chromium |
| Las herramientas de operación (`copia.py`, `fum.py`) toman la credencial de variables de entorno, rechazan una dirección con usuario y contraseña dentro y no la imprimen | `portal/copia.py:315-340`, `portal/fum.py:136-153`, `:167-175` | `tests/test_copia.py:726`, `tests/test_fum.py:619` |
| `fum.py` solo envía la credencial después de un `401` y no sigue redirecciones | `portal/fum.py:296-322`, `:205` | `tests/test_fum.py:575` (`test_it_warns_about_an_open_or_plain_http_service`) |

**Limitaciones de la autenticación (no son defectos de este incremento, pero condicionan el resultado):** la credencial es compartida y el «actor» de la auditoría es el usuario de esa credencial, no una persona (`Q-046`, `A-11`); no hay política de longitud de la contraseña (`S-04`); no hay HTTPS en el proceso, lo pone la plataforma (`S-06`).

## 3. Autorización por recurso

La aplicación no tiene roles ni permisos por recurso: o se tiene la credencial o no se tiene (`docs/RESUMEN_PROYECTO.md` §3). La autorización «por recurso» se reduce a **qué rutas existen**:

| Control | Evidencia | Verificación |
|---|---|---|
| Las escrituras solo valen para una lista cerrada de carpetas y ficheros, exactamente dos tramos (`A-05`) | `portal/serveix.py:111-115`, `:592-597` (`Magatzem.fitxer`), `:1120-1124` | `tests/test_desplegament.py:402` (`test_nothing_but_the_files_of_the_circuit_can_be_stored`) |
| La ruta de la petición nunca se convierte en una ruta del disco: se busca en un diccionario de lo que se construyó o en la lista cerrada | `portal/serveix.py:840`, `:1033-1042` | `tests/test_desplegament.py:402` |
| Un fichero que empieza por punto no se sirve (`.auditoria/`, `.prova`) | `portal/serveix.py:255` | `tests/test_auditoria.py:280` (`test_the_audit_folder_is_out_of_reach_of_the_api`) |
| `/salut` y `/metriques` solo admiten lectura; un `PUT` o `DELETE` recibe `405` | `portal/serveix.py:1111-1113` | `tests/test_metriques.py:185` (`test_reading_the_metrics_does_not_fill_the_log_and_is_read_only`) |
| La autorización se comprueba antes de actuar, en cada petición | `portal/serveix.py:1031-1038`, `:1115` | `tests/test_desplegament.py:511` (`test_with_a_password_the_folders_are_closed_too`) |
| Ninguna respuesta habilita otro origen (sin CORS) y las escrituras exigen `PUT`/`DELETE` (`A-16`) | `portal/serveix.py:155-162` (cabeceras: sin `Access-Control-*`) | `tests/test_limits.py:418` (`test_no_answer_opens_the_service_to_pages_of_another_origin`) |
| `copia.py restaura` solo escribe rutas de la lista cerrada, y la escritura rechaza lo demás por sí misma | `portal/copia.py:382-420` | `tests/test_copia.py:382`, `tests/test_copia.py:618` |
| Vaciar el expediente no vacía la auditoría | `portal/serveix.py:1097-1158`, `portal/auditoria.py:163-215` | `tests/test_auditoria.py:280` |

**Qué falta:** la prueba de que otro origen no puede *leer* `GET /dades/expedient.js` incluyéndolo como script (`S-05`, `Q-094`).

## 4. Validación de entradas

| Entrada | Control | Evidencia | Verificación |
|---|---|---|---|
| Método HTTP | Solo `GET`, `HEAD`, `PUT`, `DELETE`; el resto, `501` `MET-501`; recortado a 16 caracteres en el log | `portal/serveix.py:230`, `:876-915` | `tests/test_observabilitat.py` (códigos de error) |
| Longitud declarada | Formato `MIDA` (hasta 10 cifras); mal formada, con cualquier método, `400` `PET-400` y cierre; más de 1 MiB, `413` | `portal/serveix.py:221`, `:834-845`, `:1104-1110` | Pruebas de `T-009` en `tests/test_observabilitat.py`; sin rojo (guarda) |
| Cuerpo | Cierto largo, completo, UTF-8; si no, `411`, `413`, `400` | `portal/serveix.py:1082-1096` (`rebuig`) | `tests/test_desplegament.py:449` (`test_a_file_is_text_of_limited_size`), `tests/test_observabilitat.py:256` |
| Ruta | Decodificada una vez; una ruta mal formada, `PET-400`; lista cerrada | `portal/serveix.py:840-844` | `tests/test_desplegament.py:402` |
| Tiempo | 30 s totales para recibir una petición, `408` `PET-408`; cola de escucha de 128; trozos de 64 KiB al enviar | `portal/serveix.py:214-218`, `:737-764`, `:1165` | `tests/test_limits.py:219`, `:272`, `:281`, `:314`, `:341` |
| Límite de escrituras | 300 por minuto y dirección, configurable de 1 a 100000; otra cosa impide arrancar | `portal/serveix.py:208`, `:717-724` | `tests/test_limits.py:60`, `:357`, `:385` |
| Variable `PORT` | Cifras ASCII; `PORT=²` ya no acaba en traza | `portal/serveix.py:223`, `:708-714` | `tests/test_limits.py:411` |
| Cabeceras de la petición (`X-Correlation-ID`, `traceparent`) | Solo se acepta el formato; si no, se sustituye por uno nuevo | `portal/serveix.py` (identificadores de la petición) | `tests/test_observabilitat.py:137` |
| Copia (`zip`) | No se extrae a disco; lectura en memoria con tope de 1 MiB por entrada; sin nombres repetidos; manifiesto exacto; solo compresión de la copia | `portal/copia.py:82`, `:103`, `:382-420` | `tests/test_copia.py:333`, `:362`, `:382` |
| Dirección de la copia y de la prueba de humo | Solo servidor y puerto; sin ruta, consulta ni usuario dentro | `portal/copia.py:307-340`, `portal/fum.py:136-155` | `tests/test_copia.py:808` |

La lectura del cuerpo antes de comprobar la credencial es deliberada (`portal/serveix.py:1100-1110`): `S-02`.

## 5. Tratamiento de datos y errores

| Control | Evidencia | Verificación |
|---|---|---|
| El log no lleva el contenido del expediente, la consulta de la dirección, la credencial ni la dirección de quien se conecta | `portal/serveix.py:876-915`; `AGENTS.md` §17 | `tests/test_auditoria.py:169`, `tests/test_metriques.py:142` |
| Una línea de log es JSON en ASCII: ningún texto de fuera la parte en dos | `portal/serveix.py:320-321` | `tests/test_observabilitat.py:186` |
| Recortes: método 16, `detail` 400, `path` 200 | `portal/serveix.py:230`, `:275`, `:897-899` | Pruebas de `T-009` en `tests/test_observabilitat.py` |
| Los errores no llevan trazas ni rutas del disco: el motivo va al log, no a la respuesta | `portal/serveix.py:1146-1156`, catálogo `ERRORS` `:175-196` | `tests/test_observabilitat.py:213` |
| El estado viaja como JSON en ASCII para que un texto guardado no cierre el script (`A-06`) | `portal/serveix.py:686-687` | Lectura del código; `tests/test_escapament_html.py:104` para el revisor |
| Cabeceras en todas las respuestas, también las de error: CSP, `nosniff`, `no-referrer`, `X-Frame-Options`, `no-cache`, `X-Robots-Tag` | `portal/serveix.py:140-162` | `tests/test_fum.py:355` (la prueba de humo las compara con el valor del servidor) |
| La auditoría registra quién, qué, cuándo y sobre qué, no el contenido; cadena de huellas; verificación completa con una orden | `portal/auditoria.py:44-59`, `:68-133`, `:163-232` | `tests/test_auditoria.py:67`, `:116`, `:128`, `:155` |
| La auditoría va antes de la acción: lo que no se puede registrar no se hace (`AUD-500`) | `portal/serveix.py:1097-1158` (en particular `:1144-1145`) | `tests/test_auditoria.py:213`, `:237` |
| La auditoría contiene la dirección de red (`origen`), un dato que puede ser personal | `portal/auditoria.py:44-59` | `Q-022` abierta (`S-07`) |
| La copia del expediente no está cifrada: contiene los mismos textos que las carpetas | `portal/copia.py:1-45` | `S-12` |

Todos los datos son ficticios (`ADR-009`). El servicio no puede usarse con datos personales ni clínicos reales mientras las reglas estén pendientes de aprobación; ninguna de las pruebas de este incremento lo comprueba, porque es una norma de uso (`docs/RESUMEN_PROYECTO.md`, `GUIA-VALIDACIO.md`).

## 6. Análisis automático: qué existe y qué se ha ejecutado

| Herramienta | Qué cubre | Dónde está configurada | Resultado ejecutado |
|---|---|---|---|
| `ruff` con reglas `S` (bandit) | SAST de Python | `pyproject.toml:23`, `:27`; `scripts/qualitat.py` (`lint`) | `bé` en local, `44207d0`. Una única supresión de seguridad: `scripts/qualitat.py:79` (`# noqa: S603`, subproceso de herramientas propias). **No ejecutado en CI** |
| CodeQL (`python`, `javascript-typescript`, consultas `security-extended`, cada lunes) | SAST, incluye el JavaScript de las páginas | `.github/workflows/codeql.yml` | **Nunca ejecutado.** Sin resultado: `PENDING` |
| `pip-audit` con `--require-hashes` | SCA de las herramientas de desarrollo (la aplicación no tiene dependencias) | `scripts/qualitat.py:289-290`; flujo `qualitat` de `.github/workflows/qualitat.yml` | `bé` en local: «No known vulnerabilities found». **No ejecutado en CI** |
| Licencias e inventario (`sbom`) | 43 de 43 componentes con licencia admitida; inventario vigente | `scripts/qualitat.py`, `scripts/sbom.py` | `bé` en local |
| `gitleaks` | Secretos en el historial completo (`fetch-depth: 0`) | `.github/workflows/qualitat.yml`, trabajo `secrets` | **Nunca ejecutado.** Comprobación manual limitada: búsqueda de patrones de claves (`AKIA…`, `ghp_…`, bloques `BEGIN … PRIVATE`, `xox…`) fuera de `docs/` en `5c089f8`: sin coincidencias; `.env.example` no lleva valores. **No es un escaneo del historial** |
| ZAP baseline contra el servicio construido | Pasivo, sobre `http://127.0.0.1:8080` | `.github/workflows/qualitat.yml:97-104` con `fail_action: false` | **Nunca ejecutado**, y **no bloquea** aunque dé alertas (`S-13`) |
| Prueba de humo `portal/fum.py` en el CI | Cabeceras, salud, ciclo guardar-leer-quitar | `.github/workflows/qualitat.yml:91-92` | Probada en local contra servidores locales; nunca en el CI ni en Sliplane |
| Acciones fijadas por huella de commit e imagen de ZAP por resumen | Cadena de suministro del CI (`A-08`) | `.github/workflows/*.yml` (cinco) | Fijadas en el código (`T-010`); no hay quien las actualice (`Q-078`); las huellas se leyeron con `gh api`, sin ejecutar |
| Procedencia firmada de la construcción | Atestación del artefacto | `.github/workflows/portal.yml` (solo `push` a `main`; `id-token: write`, `attestations: write`) | No ejecutada; cubre el artefacto de Actions, no lo que Sliplane sirve (`Q-047`) |

## 7. Amenazas y control verificado

Leyenda de verificación: **Prueba** = hay una prueba nombrada que la comprueba; **Lectura** = solo leído en el código; **Sin control** = hallazgo.

### 7.1. Amenazas nuevas de I01 (`diseno_tecnico.md` §6)

| ID | Control de I01 | Evidencia | Verificación | Resultado |
|---|---|---|---|---|
| A-24 `/metriques` revela datos | Misma credencial; ninguna etiqueta con datos de quien pide | `portal/serveix.py:1013-1015`, `:402-531` | Prueba: `tests/test_metriques.py:142`, `:194` | `PENDING` · Propuesto `PASS`. Abierto si el servicio no tiene credencial (el diseño lo asume: lo avisa la prueba de humo, `S-03`) |
| A-25 zip preparado | No se extrae a disco; 1 MiB por entrada; sin repetidos; lista cerrada | `portal/copia.py:382-420` | Prueba: `tests/test_copia.py:333`, `:362`, `:382` | `PENDING` · Propuesto `PASS` |
| A-26 credencial expuesta en terminal o por la red | Solo por variables; rechaza usuario en la dirección; `fum` solo envía tras `401` | `portal/copia.py:315-340`, `portal/fum.py:296-322` | Prueba: `tests/test_copia.py:726`, `tests/test_fum.py:619`. **`http` sin cifrar a una dirección no local**: la copia lo envía sin avisar y la prueba de humo avisa pero lo envía | `FAIL` parcial → hallazgo `S-01` |
| A-27 tablas y auditoría crecen sin fin | Tabla de 10 000 direcciones; lo limitado no se audita; 10 registros de fallo por dirección y 5 min | `portal/serveix.py:211`, `:357-399`, `:983-990` | Prueba: `tests/test_limits.py:167`, `:175`; sin rotación ni retención de la auditoría (`S-09`) | `PENDING` |
| A-28 restaurar una copia antigua borra trabajo | `--substitueix` obligatorio si el destino no está vacío; la restauración queda auditada | `portal/copia.py:554-557` | Prueba: `tests/test_copia.py:453` | `PENDING` · Propuesto `PASS`. La copia previa es de `T-F09-04` |
| A-29 `/salut` escribe en el volumen | Visto vale 5 s; fichero vacío que se borra; `503` si falla | `portal/serveix.py:226-228`, `:569-590` | Prueba: `tests/test_observabilitat.py:551`; no se ha probado con disco lleno ni en Sliplane | `PENDING` (`S-11`) |
| A-30 una línea de log crece sin fin | Método a 16, `detail` a 400, `path` a 200 | `portal/serveix.py:230`, `:897-899` | Prueba de `T-009` | `PENDING` · Propuesto `PASS` |
| A-31 límite de escrituras mal configurado | Valor por defecto intacto; solo 1 a 100 000; si no, no arranca; descrito en `.env.example:20-23` | `portal/serveix.py:717-724` | Prueba: `tests/test_limits.py:357`, `:366`, `:385`. La línea de arranque no dice qué límite está en vigor (`Q-086`) | `PENDING` · Propuesto `PASS` |
| A-32 conexiones esperan o se rechazan sin que se vea | Cola de 128 | `portal/serveix.py:1165` | Prueba: `tests/test_limits.py:341` (60 conexiones); sin medida de las no aceptadas ni repetición de la medida de `T-007` | `PENDING` |

### 7.2. Amenazas base que I01 trata (`diseno_tecnico.md` §6 y `modelo_amenazas.md`)

| ID | Control | Evidencia | Verificación | Resultado |
|---|---|---|---|---|
| A-01 servicio abierto | O las dos variables o ninguna | `portal/serveix.py:690-700` | Prueba: `tests/test_desplegament.py:589` | `PENDING` · Propuesto `PASS` para el código; que el entorno desplegado tenga las variables no se ha verificado (`S-03`) |
| A-02 fuerza bruta | Comparación en tiempo constante; límite de 10 fallos en 5 min; auditoría; métrica | `portal/serveix.py:983-989`, `:1006` | Prueba: `tests/test_limits.py:100` | Frena el ruido, no a quien acabe acertando (`Q-023`, `R-016`; `S-04`) |
| A-03 credencial expuesta | Variables fuera del repo; escaneo de secretos en CI | `.env.example:11-14`; `qualitat.yml` | Lectura; el escaneo no se ha ejecutado | `PENDING` |
| A-04 cambios sin constancia | Auditoría encadenada | `portal/auditoria.py:163-215` | Prueba: `tests/test_auditoria.py:67`, `:128` | `PENDING` · Propuesto `PASS` |
| A-05 recorrido de directorios | Lista cerrada de dos tramos | `portal/serveix.py:592-597` | Prueba: `tests/test_desplegament.py:402` | `PENDING` · Propuesto `PASS` |
| A-06 XSS almacenado | JSON en ASCII; CSP | `portal/serveix.py:686-687`; `:140-153` | Prueba del escape en el revisor: `tests/test_escapament_html.py:104`; el JSON de las carpetas, solo por lectura; la CSP permite `'unsafe-inline'` (`S-07`) | `PENDING` |
| A-08 artefacto alterado | Acciones por huella; ZAP por resumen; Pyodide con huella | `.github/workflows/*.yml` | Lectura; nunca ejecutado (`Q-049`, `Q-078`) | `PENDING` |
| A-09 agotamiento de recursos | 1 MiB; límite de escrituras; 30 s totales para recibir; cola de 128 | `portal/serveix.py:208-221`, `:737-764`, `:1165` | Prueba: `tests/test_limits.py:219`, `:272`, `:281`. **No cubre** la lectura del cuerpo antes de autenticar (`S-02`) ni la descarga lenta (cada trozo tiene sus 30 s) | `PENDING`. Hallazgos `S-02`, `S-08` |
| A-10 bloqueo deja fuera a legítimos | La credencial correcta pasa durante el bloqueo | `portal/serveix.py:1000-1011` | Prueba: `tests/test_limits.py:100`. Detrás del proxy todos comparten dirección y el límite de escrituras cuenta a todos juntos (`Q-022`, `S-07`) | `PENDING` |
| A-11 sin identidades individuales | Auditoría con actor (cuenta compartida) y `origen` | `portal/auditoria.py:44-59` | Lectura | Aceptado por diseño; `Q-046` |
| A-12 auditoría alterada | Cadena de huellas; verificación completa; copia de cada registro en el log | `portal/auditoria.py:68-133` | Prueba: `tests/test_auditoria.py:128`, `:290` | Detecta cambios, no que alguien con acceso al disco rehaga toda la cadena (`S-09`) |
| A-13 error con detalles internos | El motivo va al log, no a la respuesta | `portal/serveix.py:1146-1156` | Prueba: `tests/test_observabilitat.py:213` | `PENDING` · Propuesto `PASS` |
| A-16 petición desde otro sitio | Sin CORS; solo `PUT`/`DELETE` cambian; `X-Frame-Options` | `portal/serveix.py:155-162` | Prueba: `tests/test_limits.py:418` | `PENDING`. No cubre la inclusión de `expedient.js` como script (`S-05`) |
| A-17 cambio a la rama desplegada sin revisión | CI en cada Pull Request; atestación solo en `main` | `.github/workflows/tests.yml:42-45` | Sin segunda persona; la rama principal no está protegida (`R-003`, `R-010`, `Q-018`) | `FAIL` en cuanto a revisión por otra persona; `PENDING` en lo demás |
| A-19 copia alterada | Comprobación completa antes de escribir | `portal/copia.py:382-420`, `:540-572` | Prueba: `tests/test_copia.py:306`, `:333` | `PENDING` · Propuesto `PASS` |
| A-20 la prueba de humo destruye trabajo | Solo escribe con `--escriu`, un fichero, si no existe | `portal/fum.py:435-505` | Prueba: `tests/test_fum.py:444`, `:459`, `:491`, `:556`. Usa el aviso de «formulario nuevo» del producto (`Q-057`, `Q-066`) | `PENDING` |
| A-21 inyección en el log | JSON en ASCII; ruta sin consulta, recortada | `portal/serveix.py:320-321`, `:897-899` | Prueba: `tests/test_observabilitat.py:186` | `PENDING` · Propuesto `PASS` |
| A-23 volumen perdido | Copia y restauración; `/salut` lo detecta | `portal/copia.py`, `portal/serveix.py:588-590` | Prueba: `tests/test_copia.py:276`, `tests/test_observabilitat.py:551`; el procedimiento de restauración es de `T-F09-04` | `PENDING` |
| A-07, A-14, A-15, A-18, A-22 | No las toca I01 | — | — | `N/A` propuesto: no son del módulo (la `Q-063` ya señala amenazas sin riesgo asociado) |

### 7.3. Cambios sensibles que necesitan la revisión de otra persona

Por lo que dicen sus logs (apartado «Qué tienes que revisar») y el Estándar §7.6: **`T-001`, `T-002`, `T-003`, `T-004`, `T-005`, `T-009`, `T-010`, `T-011`, `T-013` y `T-014`**. Hoy no existe esa persona (`Q-018`; `R-010`). Tampoco la rama `main` tiene protección (`R-003`). Estado propuesto: `FAIL` para el requisito de segunda revisión (no se ha hecho), con la excepción propuesta ya recogida en el resumen (aceptar `R-010` mientras dure la validación, con datos ficticios). `T-006`, `T-007`, `T-008` y `T-012` no se declaran sensibles; `T-012` y `T-014` tocan las páginas.

## 8. Hallazgos

Criticidad propuesta: **Media** = debilidad real con prerrequisito razonable o condición del despliegue; **Baja** = debilidad acotada o aceptada por diseño; **Informativa** = a conocer. Ninguna tarea de corrección existe: la columna dice la que se propone.

| ID | Hallazgo | Evidencia | Criticidad | Tarea propuesta (sin crear) |
|---|---|---|---|---|
| S-01 | **La credencial viaja sin cifrar por `http://` a una dirección no local.** `copia.py` la envía sin avisar; `fum.py` avisa y la envía. El diseño solo pedía avisar (`A-26`) | `portal/copia.py:211-229`, `portal/fum.py:296-322` | Media | Corrección: negar la credencial a `http` no local (o exigir una opción). `Q-065`, `Q-073` |
| S-02 | **El servidor lee hasta 1 MiB del cuerpo antes de comprobar la credencial.** Un cliente sin credencial puede obligar a leer 1 MiB por petición, dentro de los 30 s y del límite de escrituras (que se aplica después de autenticar) | `portal/serveix.py:1100-1117` | Media | Tarea de corrección o aceptación formal. `Q-056` (abierta, sin tarea) |
| S-03 | **Un servicio sin credencial deja abiertos el expediente y `/metriques`.** El código lo permite y lo avisa la prueba de humo; no hay nada que impida desplegar así. Que el entorno de validación tenga las variables no se ha comprobado | `portal/serveix.py:690-700`, `portal/fum.py:296-322` | Media | Verificación en el despliegue (`T-F09-05`); `AL-14` solo existe como diseño |
| S-04 | **No hay política de contraseña y el bloqueo es permisivo:** el código no exige longitud mínima; con la credencial correcta se entra incluso bloqueado, y no hay retardo creciente. La defensa es una contraseña larga (`RS-03`) que el código no impone | `portal/serveix.py:690-700`, `:983-989`; `Q-023`; `R-016` | Media | Decisión del responsable de seguridad (`Q-023`); longitud mínima de la contraseña: `Q-156` |
| S-05 | **`GET /dades/expedient.js` devuelve el expediente como un script** y ninguna cabecera limita qué origen puede incluirlo; un navegador reenvía la credencial `Basic` ya guardada a ese mismo sitio. Leído en el código, **no probado** | `portal/serveix.py:105`, `:686-687`, `:1065-1074`; `Q-094` | Media | Valoración en `T-F07-01` y prueba del equipo de `T-F07-05`; posible corrección con `Cross-Origin-Resource-Policy` |
| S-06 | **No hay HTTPS en el proceso ni `Strict-Transport-Security`:** lo pone la plataforma. Sin verificar que Sliplane lo imponga | `portal/serveix.py:155-162` (sin HSTS) | Media | Verificación en `T-F09-05`: `Q-157` |
| S-07 | **La dirección de red que ve el servidor detrás del proxy no se ha comprobado:** si todos comparten dirección, el límite cuenta a todos juntos y la auditoría guarda la del proxy; `origen` puede ser dato personal contra `AGENTS.md` §17. La CSP permite `'unsafe-inline'` en scripts y estilos, lo que debilita la defensa en profundidad frente a XSS | `portal/serveix.py:140-153`, `:974-981`, `portal/auditoria.py:44-59`; `Q-022` | Baja | Decisión en `Q-022` y verificación en el despliegue |
| S-08 | **Una respuesta lenta puede retener un hilo:** cada trozo de 64 KiB tiene sus 30 s, pero el total no tiene tope (se declara en `diseno_tecnico.md` §5.11) | `portal/serveix.py:218`, `:917-933` | Baja | Aceptado por diseño; a valorar si crece el uso |
| S-09 | **La auditoría no tiene rotación ni retención y vive en el mismo volumen que el expediente:** la cadena detecta cambios y borrados, no que quien tenga el disco rehaga toda; al arrancar solo se comprueba el último registro. Si quien lee el log se queda parado, la escritura del log se bloquea (visto en una prueba manual de `T-002`) | `portal/auditoria.py:133-156`, `:200-215`; `docs/specs/observabilidad.md` §7.5 | Baja | `T-F07-01`, `T-F10-01`; guardar la última huella fuera del volumen |
| S-10 | **Los intentos de credencial rechazados sin mirar durante el bloqueo no se auditan** (solo se cuentan): el diseño lo acepta para que la auditoría no crezca (`A-27`) | `portal/serveix.py:984-990` | Informativa | Ninguna |
| S-11 | **`/salut` no pide credencial y escribe `.prova`** (como mucho una vez cada 5 s): si la plataforma lo usa como comprobación y falla la escritura, reiniciará el servicio. Sin verificar con un volumen de solo lectura ni en Sliplane | `portal/serveix.py:226-228`, `:569-590`, `:1019-1024` | Baja | Verificación en `T-F09-05` |
| S-12 | **Las copias no van cifradas** (contienen el expediente tal cual) | `portal/copia.py:1-45`, `:356-357` | Baja | `T-F07-03` o `T-F09-04`, según el responsable (datos ficticios) |
| S-13 | **La prueba ZAP del CI no bloquea** (`fail_action: false`) y nunca se ha ejecutado | `.github/workflows/qualitat.yml:97-104` | Informativa | Decidir si pasa a bloquear tras el primer resultado |
| S-14 | **Cadena de suministro con excepciones por formalizar:** acciones fijadas pero sin quien las actualice (`Q-078`); `pip-tools` sin fijar y versiones no exactas en `railpack.json` (H-23, `Q-079`); excepciones propuestas, no aprobadas | `.github/workflows/*.yml`, `railpack.json` | Baja | `T-F07-03` (ruta del registro de excepciones: `Q-025`) |

**Excepciones propuestas** (no aprobadas): `S-14` (H-23); aceptar `R-010` (revisión por una sola persona) mientras dure la validación con datos ficticios; `S-08`.

## 9. Resultado frente a los criterios de `T-I01-07`

Estados propuestos; los confirma el responsable técnico y, en cambios sensibles, otra persona.

| Criterio | Estado | Evidencia |
|---|---|---|
| Autenticación, autorización por recurso, validación de entradas, tratamiento de datos y errores del módulo revisados | `PENDING`. Propuesto `PASS` | §2 a §5, con evidencia `ruta:línea @ 5c089f8` |
| Cada amenaza del módulo tiene control verificado `ruta:líneas` o un hallazgo | `PENDING`. Propuesto `PASS` | §7: las nueve amenazas nuevas y las base tratadas; verificación por prueba o por lectura, indicada |
| Resultados de SAST, SCA y secretos en CI | `PENDING` | §6: ninguno ejecutado en GitHub; los locales, solo los de `ruff` y `pip-audit` |
| Sin críticos ni altos sin corrección o excepción propuesta | `PENDING` | §1 y §8: ninguno encontrado, sin análisis en CI, sin prueba de penetración y sin segunda revisión |
| Los hallazgos tienen criticidad y tarea de corrección | `PENDING` | §8: criticidad sí; tareas propuestas, no creadas |
| Los cambios sensibles tienen la revisión de otra persona | `FAIL` | §7.3, `Q-018`, `R-010` |

**Qué depende de quién:** el responsable técnico (crear las tareas, decidir `Q-056`, `Q-065`, `Q-073`, `Q-023`, `Q-022`); una persona con acceso a GitHub (subir la rama y ejecutar los cinco flujos, `Q-044`); el responsable de operación (HTTPS, dirección de red, `/salut` y volumen en Sliplane); un equipo independiente (prueba de penetración, `T-F07-05`); y una segunda persona para los cambios sensibles.
