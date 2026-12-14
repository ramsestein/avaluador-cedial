# Revisión de seguridad — Avaluador CEDIAL

> **Tarea:** `T-F07-01` · **Controles:** CT-42, CT-43, CT-44, CT-45 · **Documentos de la matriz:** n.º 12, 24, 66 y 67 (`docs/MATRIZ_DOCUMENTAL.md`).
> **Estado:** propuesto, pendiente de aprobación del responsable. Todos los controles quedan en `PENDING`: ninguno está aprobado.
> **Describe:** `ramsestein/avaluador-cedial`, rama `kodex/arranque-y-cierre`, código congelado en `5c089f8` (el último cambio de código es `44207d0`). Sustituye entero al documento del 2026-12-06, que describía otro repositorio (`4de2ff5`).
> **Método:** lectura del código y de las especificaciones, con `git show 5c089f8:<ruta>`. **No se ha enviado ninguna petición a ningún servicio, no se ha arrancado el servidor y no se ha ejecutado ningún escáner.** Lo que dice «medido» viene del agente que coordina (batería y `scripts/qualitat.py` en `44207d0`) y no lo ha repetido esta tarea.
> **Citas:** todas son `ruta:líneas @ 5c089f8` (la columna de evidencia lo repite en su cabecera). Un guion las comprobó contra el commit antes de cerrar; el recuento está en el log de la tarea.
> **Supuesto de partida (S-001, S-002):** el servicio es un entorno de validación con datos ficticios y sin producción (ADR-009). Varias valoraciones dependen de ello: **con datos reales, este documento no vale** y habría que repetirlo.
> **Modelo de amenazas:** `docs/generada/seguridad/modelo_amenazas_actualizado.md` (identificadores `A-nn`, `RS-nn`). **Excepciones y riesgos aceptados o pendientes:** `docs/generada/seguridad/excepciones.md` (`EX-nn`).
> **Lo que no he leído:** `docs/generada/informe_escaneos.md` (lo escribe `T-F07-02`, otra tarea de esta tanda). Nada de aquí depende de él.

## 0. Resumen

**Qué hay.** Un servidor de un solo proceso, solo con la biblioteca estándar (`portal/serveix.py`), con autenticación básica compartida y opcional, lista cerrada de carpetas, tamaño, número y tiempo de petición acotados, auditoría encadenada, registro sin datos sensibles y cabeceras de seguridad en todas las respuestas. El motor se ejecuta en el navegador y el servidor nunca interpreta lo guardado (RN-015). Una sola persona ocupa todos los roles (resumen §1).

**Qué no hay.** Cuentas individuales, MFA, sesiones, recuperación de credenciales, roles (ADR-006): se proponen como `N/A` en §2 con su justificación. Tampoco hay TLS en el proceso (lo termina la plataforma, sin verificar), cifrado en reposo, política de retención ni ninguna ejecución de CI en GitHub: la rama no se ha subido y el responsable dijo «No toques el repo».

**Resultado.** 14 hallazgos abiertos (§7), ninguno crítico con datos ficticios: 0 críticos, 2 altos (gobierno, no de código: HS-05 y HS-06), 4 medios, 6 baja y 2 informativos. Dos se pueden corregir con una tarea pequeña si el responsable quiere reabrir el código: HS-01 y HS-02.

| Control | Estado propuesto | Qué lo mantiene en `PENDING` |
|---|---|---|
| CT-42 Identidad y autorización | `PENDING` | `N/A` propuesto para MFA, sesiones, recuperación, tokens y roles; abiertos HS-07 (contraseña compartida sin comprobar su longitud) y Q-022, Q-023 |
| CT-43 Entradas y ataques web | `PENDING` | HS-02 (`expedient.js` desde otro origen, Q-094), HS-03 (cuerpo antes de autenticar, Q-056), HS-04 (conexiones sin tope) |
| CT-44 Protección de datos | `PENDING` | HS-01 (credencial por `http`, Q-065, Q-073), HS-09, TLS sin verificar (`T-F09-05`), sin cifrado en reposo ni retención (Q-009) |
| CT-45 Permisos, configuración e infraestructura | `PENDING` | HS-05 (repositorio público, `main` sin proteger), HS-06 (sin segunda revisión), HS-12 (cadena de suministro); usuario no root sin verificar |

Una persona distinta de quien escribió el código no ha revisado nada de esto (R-010): esta revisión la hace el agente que escribió una parte del código y no sustituye a la segunda revisión del Estándar §7.6.

## 1. Alcance

- **Dentro:** `portal/serveix.py`, `portal/auditoria.py`, `portal/copia.py`, `portal/fum.py`, `portal/construeix.py`, `portal/obte_pyodide.py`; las páginas y el motor en el navegador (`formulari/`, `revisor/`, `pipeline/`, `demo/`, `motor/`); `.github/workflows/` (cinco flujos), `railpack.json`, `pyproject.toml`, `requirements-dev.txt`, `.env.example`, `.gitignore`.
- **Fuera:** la seguridad interna de GitHub y de Sliplane (proveedores); el contenido jurídico de las reglas; la prueba de penetración (`T-F07-05`, `PENDING`: nadie la ha hecho).
- **Infraestructura:** no hay carpeta de infraestructura ni `Dockerfile` (ADR-003). La imagen la produce Railpack en Sliplane y no se puede inspeccionar desde el repositorio: lo que depende de ella queda «No verificable desde el repositorio» y pasa a `T-F09-05`.

## 2. Identidad, autenticación y autorización (Estándar §7.2) — CT-42

| Control del Estándar | Qué hay | Evidencia (`ruta:líneas @ 5c089f8`) | Valoración |
|---|---|---|---|
| Autenticación estándar, en el servidor | HTTP Basic con un usuario y una contraseña únicos, de variables de entorno. Se comprueba en cada ruta salvo `/salut`; la ruta que no existe también da `401` sin credencial | `portal/serveix.py:690-700`, `portal/serveix.py:1000-1011`, `portal/serveix.py:1036-1037`, `portal/serveix.py:1115-1116`; prueba `tests/test_desplegament.py:247-270` | Propuesto `PASS` para lo que hay (el esquema es opcional, ver HS-08 y EX-04) |
| Comparación de la credencial | `hmac.compare_digest` sobre los octetos de la credencial codificada; el esquema se compara sin mayúsculas; no hay comparación con `==` | `portal/serveix.py:1006` | Propuesto `PASS` |
| La configuración no deja el sitio abierto por error | Con solo una de las dos variables, o con `:` en el usuario, el servidor no arranca | `portal/serveix.py:693-699`; prueba `tests/test_desplegament.py:589-599` | Propuesto `PASS` |
| Abierto si no hay variables | Es una opción del diseño (A-01). La línea de arranque dice «obert» o «amb contrasenya» | `portal/serveix.py:693-694`, `portal/serveix.py:1232-1239`; `.env.example:11-14` | Riesgo aceptable solo bajo S-001: `EX-04` |
| Fuerza bruta / bloqueo | 10 intentos con una credencial que no es la esperada cada 5 minutos por dirección; el siguiente recibe `429` con `Retry-After`, no se mira ni se audita. **La credencial correcta pasa también durante el bloqueo** (A-10; Q-023). Una petición sin cabecera `Authorization` no cuenta como intento | `portal/serveix.py:208-209`, `portal/serveix.py:983-998`, `portal/serveix.py:1010`; prueba `tests/test_limits.py:100-118` | Parcial: lo frena, no lo impide. HS-07 |
| Dirección del cliente | El límite y la auditoría usan `client_address[0]`; no se lee `X-Forwarded-For`. Detrás del proxy de Sliplane todas las personas podrían compartir dirección (Q-022) | `portal/serveix.py:985`, `portal/serveix.py:1117`, `portal/serveix.py:960`; `portal/serveix.py:360-362` | `PENDING` (HS-07). No se ha verificado qué dirección ve el proceso: `T-F09-05` |
| Fortaleza de la credencial (RS-03: 20 caracteres) | **El código no la comprueba**: acepta cualquier contraseña no vacía | `portal/serveix.py:690-700` | HS-07 |
| Almacenamiento de contraseñas con función adaptativa | La contraseña no se guarda: está en una variable de entorno y el proceso conserva en memoria la credencial codificada (reversible) para compararla | `portal/serveix.py:700`, `portal/serveix.py:1172` | `N/A` propuesto: es un secreto de configuración, no una base de cuentas. Aprueba el responsable del proyecto |
| MFA, sesiones, cookies, tokens, recuperación de credenciales | No hay cuentas, cookies ni tokens; la plataforma guarda la credencial en sus variables | No encontrado en el código ni en specs (ADR-006) | `N/A` propuesto: no hay objeto. La rotación al salir un validador es un procedimiento (RS-03), no una función |
| Autorización por recurso y roles | Hay un solo nivel: quien entra lee, cambia y vacía todo el expediente. La lista cerrada impide llegar a nada más | `portal/serveix.py:111-115`, `portal/serveix.py:592-597` | `N/A` propuesto para RBAC por usuario (ADR-006); riesgo A-04, A-11 aceptado en validación (`EX-03`) |
| Cuentas de servicio | Las herramientas de operación toman la misma credencial del entorno, nunca de la línea de órdenes; rechazan una dirección con `usuario@` | `portal/copia.py:325-329`, `portal/copia.py:333`; `portal/fum.py:145-149`; pruebas `tests/test_copia.py:726`, `tests/test_fum.py:619` | Propuesto `PASS`. Una cuenta técnica con identidad propia no existe: la auditoría las anota con el actor de la credencial compartida |
| Revisión periódica de permisos y accesos privilegiados | No encontrado en el código ni en specs | — | `PENDING`. Es un procedimiento, no código: `T-F10-02` |
| Registro de autenticaciones | Cada intento fallido queda en la auditoría (hasta el límite) y en las métricas; no se registran los correctos (las lecturas no se auditan) | `portal/serveix.py:990-991`, `portal/serveix.py:489-494`, `portal/auditoria.py:4-5`; pruebas `tests/test_metriques.py:194-221`, `tests/test_auditoria.py:67-115` | Propuesto `PASS` para los fallos; los correctos no se registran por diseño |

**Resultado CT-42:** `PENDING`. Lo que hay está bien construido para una credencial compartida; lo que falta (identidad individual, MFA, roles) se propone `N/A` porque el diseño lo excluye (ADR-006) y el responsable lo decide. El manual lo exige antes de un uso institucional (`MANUAL-CEDIAL.md:538-539`, `MANUAL-CEDIAL.md:549`).

## 3. Entradas, APIs y ataques web (Estándar §7.3) — CT-43

### 3.1. Validación de lo que entra por HTTP

| Control | Qué hay | Evidencia (`ruta:líneas @ 5c089f8`) | Valoración |
|---|---|---|---|
| Lista cerrada de rutas | Una ruta de datos solo vale con exactamente dos tramos y los dos en `CARPETES`; el resto da `404`. El sitio se sirve desde memoria: nunca se abre un fichero por la ruta pedida | `portal/serveix.py:111-115`, `portal/serveix.py:592-597`, `portal/serveix.py:246-264`, `portal/serveix.py:1040-1048`; pruebas `tests/test_desplegament.py:156-172`, `tests/test_desplegament.py:402-448` | Propuesto `PASS` (recorrido de directorios cerrado por construcción) |
| Tamaño, formato, codificación | 1 MiB por fichero; la longitud solo con 1 a 10 cifras ASCII; `411` sin longitud, `413` por encima, `400` si llega menos o si no es UTF-8 | `portal/serveix.py:108`, `portal/serveix.py:221`, `portal/serveix.py:834-843`, `portal/serveix.py:1082-1095`; pruebas `tests/test_desplegament.py:449-486`, `tests/test_observabilitat.py:482-496` | Propuesto `PASS` |
| Mal formadas | Longitud no numérica, dirección ilegible, cabeceras o dirección demasiado largas: `400`, `414`, `431`, `505`, nunca `500` | `portal/serveix.py:814-843`, `portal/serveix.py:862-874`; pruebas `tests/test_observabilitat.py:477-538` | Propuesto `PASS` |
| Métodos | Solo `GET`, `HEAD`, `PUT`, `DELETE`; el resto (`POST`, `PATCH`, `OPTIONS`) da `501` | `portal/serveix.py:772-782`, `portal/serveix.py:868-869`; prueba `tests/test_limits.py:417-438` | Propuesto `PASS` |
| Escritura atómica | Se escribe a un fichero provisional y se reemplaza; si no se puede anotar en la auditoría, no se escribe | `portal/serveix.py:632-644`, `portal/serveix.py:1097-1145`; prueba `tests/test_auditoria.py:213-236` | Propuesto `PASS` |
| Inyección de comandos y SQL | El servidor no ejecuta nada ni lanza procesos ni consulta una base de datos (docstring del módulo); la biblioteca estándar solo | `portal/serveix.py:25`, `portal/serveix.py:55-77` | `N/A` propuesto para SQL/NoSQL (no hay base de datos, ADR-006); sin objeto para comandos |
| SSRF | `serveix.py` no importa ningún cliente HTTP ni abre conexiones salientes. `copia.py` y `fum.py` son herramientas del operador que se conectan a la dirección que él da | `portal/serveix.py:55-77`; `portal/copia.py:222-233`; `portal/fum.py:226-231` | `N/A` propuesto para el servidor; las herramientas rechazan direcciones con ruta, consulta, fragmento o `usuario@` (`portal/copia.py:317-331`, `portal/fum.py:136-153`) |
| Redirección | Solo un `301` a la misma ruta con barra final, y solo si existe esa carpeta en el sitio; la ruta se vuelve a codificar | `portal/serveix.py:1044-1047`; prueba `tests/test_desplegament.py:227-241` | Propuesto `PASS` (no hay redirección abierta) |
| Inyección en el registro | Una línea JSON en ASCII; la ruta se corta a 200 caracteres y el método a 16; el identificador de correlación solo se acepta si cumple el patrón | `portal/serveix.py:170`, `portal/serveix.py:305-321`, `portal/serveix.py:826-831`, `portal/serveix.py:897-899`; pruebas `tests/test_observabilitat.py:137-153`, `tests/test_observabilitat.py:369-377`, `tests/test_observabilitat.py:591-600` | Propuesto `PASS` |
| Entradas de la copia | El zip se lee a memoria, con tope de 1 MiB por entrada; sin nombres repetidos; el manifiesto debe describir exactamente cada fichero, de la lista cerrada; todo se valida antes de escribir | `portal/copia.py:382-440`; pruebas `tests/test_copia.py:306-332`, `tests/test_copia.py:362-381`, `tests/test_copia.py:382-452` | Propuesto `PASS` |
| Entradas del motor en el navegador | Claves repetidas, números no finitos y más de 100 niveles se rechazan; 5 MiB como máximo; 120 s de tiempo máximo; el motor corre en un hilo aparte | `motor_cedial/__main__.py:10-14`, `motor_cedial/__main__.py:58-70`; `motor/executor.mjs:10`, `motor/executor.mjs:103-108`; `motor/expedient.js:25`; prueba `tests/test_motor_navegador.py:585` | Propuesto `PASS` |

### 3.2. XSS, CSRF, CORS, cabeceras

| Control | Qué hay | Evidencia (`ruta:líneas @ 5c089f8`) | Valoración |
|---|---|---|---|
| Cabeceras de seguridad (`CAPCALERES`) | En todas las respuestas, también error, `301` y `304`: `Cache-Control: no-cache`, `Content-Security-Policy`, `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-Robots-Tag: noindex, nofollow`. Se añaden en `end_headers`. La cabecera `Server` no dice versión | `portal/serveix.py:155-162`, `portal/serveix.py:849-853`, `portal/serveix.py:769-770`; pruebas `tests/test_desplegament.py:173-197`, `tests/test_fum.py:355-376` | Propuesto `PASS` para las seis; ausencias y debilidades en HS-08 |
| CSP | `default-src 'self'`, `connect-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `form-action 'none'`, `frame-ancestors 'none'`. **Los scripts y estilos admiten `'unsafe-inline'`** (las páginas los llevan dentro) y el motor `'wasm-unsafe-eval'` | `portal/serveix.py:140-153` | Parcial: impide enviar datos fuera, no impide la ejecución de un script inyectado. HS-08 |
| Tipos de contenido | Tipo exacto por extensión; los ficheros del expediente son `application/json` o `text/plain`, nunca HTML; `nosniff` | `portal/serveix.py:120-134`, `portal/serveix.py:1075`, `portal/serveix.py:159`; prueba `tests/test_desplegament.py:82-95` | Propuesto `PASS` |
| XSS almacenado por el estado | El estado viaja como JSON en ASCII dentro de un script: el texto no puede cerrar el script | `portal/serveix.py:683-687`; prueba `tests/test_desplegament.py:487-510` | Propuesto `PASS` |
| XSS en las páginas | Búsqueda por patrón en las páginas y el motor: 0 apariciones de `eval(`, `new Function`, `document.write`. `innerHTML`/`insertAdjacentHTML`: demo 3, formulario 3, pipeline 8, revisor 4 y `actors-rols.js` 3 líneas. El revisor, el pipeline y el editor de actores escapan `& < > " '` (`html` o `escape`); el formulario inserta tablas fijas y asigna los valores cargados como valor de los controles. Pruebas con un valor hostil en el revisor y el pipeline | `revisor/index.html:269`; `pipeline/index.html:42`; `revisor/actors-rols.js:4`; `formulari/index.html:305`; pruebas `tests/test_escapament_html.py:104-133` | Propuesto `PASS` con reserva: **no he revisado una a una las 21 líneas de inserción** y el formulario y la demo no tienen una prueba de valor hostil propia. Con `'unsafe-inline'`, un fallo de escapado se ejecutaría (A-06) |
| Dependencias del navegador | Ninguna petición a otros orígenes: las páginas solo piden ficheros del sitio y `/dades/…` con `credentials: 'same-origin'` | `motor/treballador.mjs:9-17`; `motor/expedient.js:181-182`; `motor/pont.js:149` | Propuesto `PASS` |
| Comandos propuestos en el pipeline | El nombre del fichero cargado solo entra en la orden de terminal si es de caracteres seguros; si no, se usa una ruta de ejemplo | `pipeline/index.html:82-88`, `pipeline/index.html:91-94`; pruebas `tests/test_pipeline.py:205-215` | Propuesto `PASS`: **cierra el hallazgo H-01 del documento anterior** |
| CSRF | El estado solo cambia con `PUT` y `DELETE`; desde otro origen exigen una comprobación previa que el servidor no autoriza (`OPTIONS` → `501`, ninguna cabecera `Access-Control-*`) | `portal/serveix.py:155-162`, `portal/serveix.py:868-869`; prueba `tests/test_limits.py:417-438` | Propuesto `PASS` |
| CORS | No hay CORS: ninguna respuesta lleva `Access-Control-Allow-Origin` | prueba `tests/test_limits.py:417-438` | Propuesto `PASS` (restrictivo por ausencia) |
| Lectura de `GET /dades/expedient.js` desde otro origen | El script devuelve todo el expediente; **ninguna cabecera limita qué origen puede incluirlo con una etiqueta `script`**. Depende de si el navegador envía la credencial recordada en esa petición. Leído en el código, no probado | `portal/serveix.py:105`, `portal/serveix.py:683-687`, `portal/serveix.py:1068-1069`, `portal/serveix.py:155-162` | Hallazgo HS-02 (Q-094, PP-14 de `docs/generada/informe_pentest.md`) |
| Enmarcado | `frame-ancestors 'none'` y `X-Frame-Options: DENY` | `portal/serveix.py:151`, `portal/serveix.py:160` | Propuesto `PASS` |

### 3.3. Límites de tamaño, de peticiones y de tiempo

| Control | Qué hay | Evidencia (`ruta:líneas @ 5c089f8`) | Valoración |
|---|---|---|---|
| Tamaño | 1 MiB por fichero; un cuerpo mayor no se lee; 79 ficheros como máximo en el expediente (lista cerrada) | `portal/serveix.py:108`, `portal/serveix.py:1106-1108`, `portal/serveix.py:111-115` | Propuesto `PASS` |
| Peticiones | 300 escrituras por minuto y dirección (configurable de 1 a 100 000 con `CEDIAL_ESCRIPTURES_PER_MINUT`); 10 credenciales no válidas cada 5 minutos; lecturas sin límite; tabla de 10 000 direcciones como máximo. El límite de escrituras se aplica **después** de autenticar: quien no tiene credencial no lo agota | `portal/serveix.py:98-99`, `portal/serveix.py:208-211`, `portal/serveix.py:357-399`, `portal/serveix.py:717-724`, `portal/serveix.py:1115-1119`; pruebas `tests/test_limits.py:60-69`, `tests/test_limits.py:167-187`, `tests/test_limits.py:357-410` | Propuesto `PASS`. La dirección es la del proxy (Q-022): el límite cuenta a todos juntos |
| Tiempo | 30 s para recibir una petición entera (cabeceras y cuerpo), por despacio que lleguen los octetos; `408` y cierre. Una respuesta se envía en trozos de 64 KiB, cada uno con sus 30 s | `portal/serveix.py:214`, `portal/serveix.py:218`, `portal/serveix.py:737-764`, `portal/serveix.py:784-790`, `portal/serveix.py:927-929`; pruebas `tests/test_limits.py:219-294` | Propuesto `PASS` para la recepción. **La descarga no tiene tope total** (HS-04) |
| Concurrencia | Un hilo por conexión (`ThreadingHTTPServer`, `daemon_threads`), cola de escucha de 128. **No hay tope de conexiones simultáneas** | `portal/serveix.py:1161-1165`; prueba `tests/test_limits.py:341-352` | HS-04 |
| Cuerpo antes de autenticar | `canvia` lee hasta 1 MiB de cuerpo antes de comprobar la credencial, a propósito (para que quien envía vea la respuesta y no un corte) | `portal/serveix.py:1104-1116` | HS-03 (Q-056) |
| Errores sin información interna | Todo error lleva un código del catálogo; el texto es fijo; el motivo interno va solo al registro (`DAD-500` no dice la ruta de la carpeta) | `portal/serveix.py:175-196`, `portal/serveix.py:934-951`, `portal/serveix.py:1150-1156`; pruebas `tests/test_observabilitat.py:186-255` | Propuesto `PASS`: **cierra el defecto A-13 de la base**. Una fallada del arranque sí imprime la ruta, por la salida de errores (`portal/serveix.py:564-567`, `portal/serveix.py:1226`), no por HTTP |

**Resultado CT-43:** `PENDING`. Propuesto `PASS` en validación de entradas, inyecciones, CSRF y CORS, errores y límites de petición. Lo mantienen abierto HS-02, HS-03 y HS-04 y la reserva sobre las inserciones de HTML.

## 4. Protección de datos y privacidad (Estándar §7.4) — CT-44

| Control | Qué hay | Evidencia (`ruta:líneas @ 5c089f8`) | Valoración |
|---|---|---|---|
| Clasificación e inventario | Solo datos ficticios en validación (decisión del 2026-12-14); el repositorio es público. Datos personales posibles: quien revisa y los actores (con datos reales); la dirección de red en la auditoría | `docs/RESUMEN_PROYECTO.md` §10; Q-009 | `PENDING`: la clasificación del resumen es una propuesta sin confirmar |
| Minimización | El servidor guarda solo los ficheros de la lista; la auditoría guarda huellas, nunca contenido; el origen guarda la dirección que ve el proceso (puede ser un dato personal; Q-022) | `portal/auditoria.py:11-14`, `portal/auditoria.py:44-59`, `portal/serveix.py:202` | Propuesto `PASS` salvo el origen: `PENDING` (Q-022) |
| TLS en tránsito | El proceso habla solo HTTP: el HTTPS lo termina la plataforma. La documentación lo afirma; no se ha verificado, ni que `http://` no sirva el sitio. La aplicación no añade `Strict-Transport-Security` | `portal/serveix.py:1231`; `railpack.json:19`; `portal/README.md:97` | `PENDING`: `T-F09-05`. HS-01 |
| Credencial en tránsito desde las herramientas | `copia.py` envía la credencial a cualquier dirección `http` sin avisar; `fum.py` avisa y la envía igual. Ambas la envían solo después de que el servicio la haya pedido (`fum.py`) o siempre (`copia.py`) | `portal/copia.py:215-229`; `portal/fum.py:233-242`, `portal/fum.py:296-322` | HS-01 (Q-065, Q-073) |
| Cifrado en reposo | El expediente, las copias (zip sin cifrar) y la auditoría están en claro | `portal/serveix.py:632-644`; `portal/copia.py:345-358` | `N/A` propuesto mientras haya datos ficticios (S-001); `EX-08`. Con datos reales, incumple |
| Claves y secretos por entorno | La credencial viene de variables de la plataforma; `.env` y `.env.*` están en `.gitignore` salvo el ejemplo; el ejemplo no lleva valores | `portal/serveix.py:91`, `portal/serveix.py:690-700`; `.gitignore:25-28`; `.env.example:1-40` | Propuesto `PASS` |
| Secretos fuera del repositorio | Una búsqueda de claves privadas, testigos de GitHub, de AWS, de Slack y de Google, y de asignaciones de contraseñas, en el árbol de `5c089f8` fuera de `docs/`, `tests/` y `referencies/`: sin resultados. La única coincidencia es el nombre de la variable `CEDIAL_CONTRASENYA`. Sin correos en el código. El flujo `Qualitat` busca secretos en todo el historial | `portal/serveix.py:91`; `.github/workflows/qualitat.yml:54-65` | Propuesto `PASS` por patrones; **no es una garantía** y el flujo no se ha ejecutado. El historial público conserva nombres de personas en dos scripts antiguos (R-013) |
| Enmascarado en logs | Ni cuerpo, ni consulta, ni credencial, ni dirección del cliente llegan al log; la copia de la auditoría al log omite el origen | `portal/serveix.py:290-291`, `portal/serveix.py:202`, `portal/serveix.py:876-915`; pruebas `tests/test_observabilitat.py:279-299`, `tests/test_auditoria.py:169-186` | Propuesto `PASS` |
| Datos de prueba | Sintéticos; el formulario de ejemplo sitúa un caso ficticio en un hospital real (R-008, Q-012) | `docs/RESUMEN_PROYECTO.md` §10 | `PENDING` (Q-012) |
| Borrador local | El formulario guarda el borrador en `localStorage`, sin cifrar ni caducidad, y la caché del navegador guarda las respuestas (`no-cache` revalida, no impide guardar) | `formulari/index.html:460-469`; `portal/serveix.py:156` | HS-09 |
| Retención y eliminación | No hay política. «Vaciar» borra para todos; sin volumen, cada despliegue vacía el expediente | `portal/serveix.py:652-658`; `portal/README.md:120`; `MANUAL-CEDIAL.md:569` | `PENDING` (Q-009) |
| Copias de seguridad | Copia y restauración construidas; sin cifrar, la integridad depende de la custodia (A-19); no se ha probado una restauración en el servicio desplegado | `portal/copia.py:345-358`, `portal/copia.py:382-440`; pruebas `tests/test_copia.py:276-305` | Propuesto `PASS` para el código; la prueba de restauración real, `T-F09-04` |
| Terceros | GitHub (público) y Sliplane (el sitio y el expediente ficticio); las páginas no envían nada a otros orígenes. La región de alojamiento no consta | `portal/serveix.py:146`; `docs/RESUMEN_PROYECTO.md` §10 | `PENDING` (región) |

**Resultado CT-44:** `PENDING`. Cumple lo que es código; falta la verificación del TLS y de la plataforma (`T-F09-05`), la decisión sobre HS-01 y la definición de retención (Q-009).

## 5. Permisos, configuración, infraestructura y cadena de suministro (Estándar §7.1, §7.5) — CT-45

| Control | Qué hay | Evidencia (`ruta:líneas @ 5c089f8`) | Valoración |
|---|---|---|---|
| CI de solo lectura | Cada flujo declara `permissions: contents: read` en la cabecera; solo escriben los trabajos que lo necesitan, y solo `attestations`, `id-token`, `pages` y `security-events` | `.github/workflows/tests.yml:8-9`, `.github/workflows/qualitat.yml:13-14`, `.github/workflows/codeql.yml:13-14`, `.github/workflows/codeql.yml:21-23`, `.github/workflows/portal.yml:9-10`, `.github/workflows/portal.yml:91-93`, `.github/workflows/portal.yml:114-117`, `.github/workflows/desplegament.yml:26-27`; prueba `tests/test_workflows.py:238-244` | Propuesto `PASS` |
| Acciones fijadas por huella | Las 20 apariciones de `uses:` llevan un commit de 40 caracteres y la versión en un comentario; la imagen de ZAP se fija por su resumen. **Cierra R-018 y la amenaza A-08 en esa parte** | `.github/workflows/tests.yml:29-35`, `.github/workflows/qualitat.yml:26-30`, `.github/workflows/qualitat.yml:98-101`, `.github/workflows/portal.yml:119-125`; prueba `tests/test_workflows.py:246-266` | Propuesto `PASS` |
| Entradas del usuario en el CI | `desplegament.yml` pasa la dirección y las opciones por variables de entorno, no dentro de la orden; los secretos de la credencial se leen de `secrets.*`; ningún flujo usa `pull_request_target` ni `workflow_run` ni un ejecutor propio | `.github/workflows/desplegament.yml:39-52`; prueba `tests/test_workflows.py:151-165` | Propuesto `PASS` |
| Tiempos máximos | Todo trabajo tiene `timeout-minutes` | `.github/workflows/tests.yml:15`, `.github/workflows/qualitat.yml:24`, `.github/workflows/portal.yml:20`; prueba `tests/test_workflows.py:267-275` | Propuesto `PASS` |
| La batería manda antes de publicar | La construcción de Sliplane ejecuta toda la batería antes de construir el sitio; el flujo del portal también, salvo en Pull Requests, donde no publica | `railpack.json:9-16`; `.github/workflows/portal.yml:44-48`; pruebas `tests/test_desplegament.py:43-56`, `tests/test_workflows.py:53-95` | Propuesto `PASS` |
| SAST, secretos, DAST | Reglas `S` de `ruff` (bandit) en `lint`; CodeQL `security-extended` en Python y JavaScript; gitleaks en todo el historial; ZAP en exploración pasiva, **que no bloquea** (`fail_action: false`) | `pyproject.toml:19-27`; `scripts/qualitat.py:115`; `.github/workflows/codeql.yml:27-36`; `.github/workflows/qualitat.yml:54-65`, `.github/workflows/qualitat.yml:93-104` | `PENDING`: ningún flujo se ha ejecutado en GitHub. Solo `ruff` se ha medido (verde en `44207d0`, dato del agente que coordina). `EX-T05` |
| Dependencias | El servidor no tiene dependencias en ejecución (ADR-007). Las herramientas se instalan con `--require-hashes` desde `requirements-dev.txt` (42 paquetes fijados con huellas). `pip-audit` sin vulnerabilidades conocidas y 43 componentes con licencia admitida, SBOM vigente (medidos por el agente que coordina en `44207d0`) | `.github/workflows/qualitat.yml:33-34`; `scripts/qualitat.py:289-290`; `requirements-dev.in:4-9`; `docs/generada/sbom.json` | Propuesto `PASS`. **`pip-audit` solo cubre las herramientas de desarrollo**: ni Pyodide, ni el Python y el Node de la plataforma, ni la imagen se escanean (HS-12) |
| Procedencia del intérprete | Pyodide solo se descarga de las publicaciones de su repositorio, con tamaño y SHA-256 del archivo y de cada fichero; los nombres del `lock` son planos | `portal/obte_pyodide.py:30`, `portal/obte_pyodide.py:45-47`, `portal/obte_pyodide.py:77-111`; `portal/pyodide.lock.json:1-12` | Propuesto `PASS` |
| Lo que se publica | Lista cerrada de ficheros; los del motor se enumeran desde los paquetes y se comprueba que cada ruta cae dentro del repositorio | `portal/construeix.py:43-61`, `portal/construeix.py:102-118`; pruebas `tests/test_portal.py:81`, `tests/test_motor_navegador.py:248` | Propuesto `PASS` |
| Integridad del motor en el navegador | El navegador verifica la huella de cada fichero contra el manifiesto antes de montarlo y rechaza rutas con `..` o `\`; solo pide ficheros de su origen. **No protege frente a un servidor comprometido**, que serviría manifiesto y ficheros coherentes (A-07) | `motor/executor.mjs:63-67`, `motor/executor.mjs:77-99`; `motor/treballador.mjs:9-18`; prueba `tests/test_motor_navegador.py:578` | Propuesto `PASS` frente a corrupción; `EX-14` |
| Usuario sin privilegios, imagen mínima, sistema de ficheros de solo lectura | Sin `Dockerfile` (ADR-003): lo decide la plataforma | No encontrado en el código ni en specs | `PENDING`: no verificable desde el repositorio; `T-F09-05` (R-014) |
| Versiones fijadas | `railpack.json` fija `3.12` y `24`, no versiones exactas; la versión de Railpack no se fija; `pip-tools` (que genera `requirements-dev.txt`) no se fija | `railpack.json:4-7`; `requirements-dev.in:1-3` | HS-12 (Q-079) |
| Valores por defecto seguros | Por defecto escucha solo en `127.0.0.1`; el despliegue lo cambia a `0.0.0.0` en su orden de arranque. Sin variables arranca abierto (ver §2) | `portal/serveix.py:1205-1209`; `railpack.json:19` | Propuesto `PASS` |
| Parada y salud | `SIGTERM` para el proceso; `/salut` responde `503` si no se puede escribir; la prueba escribe un fichero vacío en la carpeta de datos, como mucho cada 5 s | `portal/serveix.py:1229-1230`, `portal/serveix.py:224-228`, `portal/serveix.py:569-590`, `portal/serveix.py:1019-1024`; prueba `tests/test_observabilitat.py:539-590` | Propuesto `PASS` (A-29) |
| Protección del repositorio y revisión por otra persona | **`main` sin protección, repositorio público, sin Pull Request obligatorio, sin segunda persona**, alertas de dependencias desactivadas. Medido en `45703f0` (`docs/generada/repositorio.md` §5, §6), no vuelto a consultar. El responsable dijo «No toques el repo» | `docs/generada/repositorio.md` §5 y §6; `.github/pull_request_template.md:19-26` | `FAIL` en CT-01 y CT-21 (no son de esta tarea); HS-05, HS-06 |
| Separación de entornos | Un solo entorno desplegado, de validación (ADR-009) | `docs/specs/adr/ADR-009_un_unico_entorno_desplegado_validacion.md` | `N/A` propuesto: no hay entornos que separar |

**Resultado CT-45:** `PENDING`. Los permisos del CI están al mínimo y las acciones fijadas; lo que no depende del código (repositorio, segunda revisión, imagen) está en HS-05, HS-06 y HS-12 y en el registro de excepciones.

## 6. Registro, detección y auditoría (Estándar §7.7)

No es parte de los cuatro controles de esta tarea pero la revisión de seguridad lo pide.

| Control | Qué hay | Evidencia (`ruta:líneas @ 5c089f8`) | Valoración |
|---|---|---|---|
| Campos del registro | Una línea JSON por petición con `timestamp` (UTC), `level`, `service`, `environment`, `version`, `message`, `correlation_id`, `trace_id`, `operation`, y `user_id`, `method`, `path`, `status`, `duration_ms`, `bytes`, `error_code`, `detail` | `portal/serveix.py:305-321`, `portal/serveix.py:901-915`; prueba `tests/test_observabilitat.py:97-119` | Propuesto `PASS` |
| Auditoría | Desa, treu, vacía y autenticación fallida dejan un registro encadenado por SHA-256 con actor, origen, momento, estado antes y después, mida y correlación; sin contenido. Lo que no se puede anotar no se hace. La verificación termina con código 1 si se altera, quita o reordena un registro | `portal/auditoria.py:16-27`, `portal/auditoria.py:114-130`, `portal/auditoria.py:173-198`, `portal/auditoria.py:218-232`; `portal/serveix.py:953-972`, `portal/serveix.py:1097-1145`; pruebas `tests/test_auditoria.py:116-168`, `tests/test_auditoria.py:213-236` | Propuesto `PASS` (A-12 residual en §7: HS-11) |
| Protección del log y de la auditoría | La auditoría no se sirve por HTTP ni la toca «vaciar»; el log va a la salida estándar de la plataforma, cuya retención y acceso no se han verificado | `portal/auditoria.py:7-9`, `portal/serveix.py:111-115`; prueba `tests/test_auditoria.py:280-289` | `PENDING` para el log (`T-F09-05`) |
| Alertas | Definidas en `docs/specs/observabilidad.md`; ningún sistema las evalúa (ADR-008, Q-024) | No encontrado en el código ni en specs | `PENDING` (R-015) |

## 7. Hallazgos, criticidad y correcciones propuestas

Criticidad **con datos ficticios** (S-001): Crítica, Alta, Media, Baja, Informativa. «Con datos reales» indica cómo cambiaría. El código está congelado: cada corrección es una tarea nueva que invalida las tareas del cierre que leen ese código (`AGENTS.md` §4). Los números `CP-nn` son de este documento; los `T-nnn` los asigna quien abra la tarea.

| ID | Hallazgo | Evidencia (`ruta:líneas @ 5c089f8`) | Criticidad (con datos reales) | Corrección propuesta |
|---|---|---|---|---|
| HS-05 | Repositorio público y `main` sin protección: un cambio puede llegar a la rama que despliega Sliplane sin Pull Request ni CI en verde. El responsable dijo «No toques el repo» (CT-01, CT-21; R-003; Q-019) | `docs/generada/repositorio.md` §5; `railpack.json:9-16` | **Alta** (Alta) | Decisión del responsable: proteger `main` con las comprobaciones `Proves`, `Qualitat`, `CodeQL` y `Portal` obligatorias, o aceptarlo en `EX-01`. El agente no cambia el repositorio |
| HS-06 | Una sola persona ocupa todos los roles: nadie revisa los cambios sensibles (autenticación, límites, auditoría, copia, CI) como pide el Estándar §7.6 (CT-51; R-010; Q-018). La revisión de esta tarea la hace quien escribió parte del código | `docs/RESUMEN_PROYECTO.md` §1 | **Alta** (Alta) | Nombrar una segunda persona revisora antes de integrar los cambios sensibles de `I01`, o aceptar `EX-02` con fecha |
| HS-01 | La credencial viaja sin cifrar si la dirección es `http://` y no es local: `copia.py` la envía sin avisar y `fum.py` avisa y la envía igual (Q-065, Q-073) | `portal/copia.py:225-229`, `portal/copia.py:321-339`; `portal/fum.py:296-322`, `portal/fum.py:241-242` | **Media** (Alta) | CP-01: que ambas órdenes se nieguen a enviar la credencial por `http` a una dirección no local salvo opción expresa, con su prueba en rojo primero |
| HS-02 | `GET /dades/expedient.js` devuelve todo el expediente como script y ninguna cabecera limita quién lo incluye desde otro origen. Si el navegador envía la credencial recordada, una página ajena podría leer `window.CEDIAL_DADES`. Leído, no probado (Q-094, PP-14) | `portal/serveix.py:683-687`, `portal/serveix.py:1068-1069`, `portal/serveix.py:155-162` | **Media** (Alta) | CP-02: añadir `Cross-Origin-Resource-Policy: same-origin` a `CAPCALERES` y, si se quiere, rechazar `Sec-Fetch-Site: cross-site` en `/dades/`; prueba en rojo primero. El efecto en los navegadores no está probado. Con el sitio abierto, el riesgo es el mismo que acceder directamente |
| HS-03 | El cuerpo (hasta 1 MiB) se lee antes de autenticar, y un cliente sin cabecera `Authorization` no cuenta contra ningún límite; no hay tope de hilos. 1 000 conexiones lentas de 1 MiB, durante 30 s, ocuparían hasta 1 GiB (cálculo, no medido) (Q-056) | `portal/serveix.py:1104-1116`, `portal/serveix.py:1010`, `portal/serveix.py:1161-1165` | **Media** (Media) | Aceptar con `EX-07`, o CP-03: autenticar antes de leer (el cliente vería un corte en lugar de `401`) |
| HS-07 | La contraseña compartida no se valida: RS-03 pide 20 caracteres aleatorios y el código acepta una de un carácter. El bloqueo no impide acertar, y todas las personas pueden contar como una sola dirección (Q-022, Q-023). Sin rotación automática | `portal/serveix.py:690-700`, `portal/serveix.py:983-998` | **Media** (Alta) | CP-04: un aviso en la línea de arranque si la contraseña tiene menos de 20 caracteres (no impedir arrancar); procedimiento de rotación en `T-F10-02` |
| HS-04 | No hay tope de conexiones simultáneas ni de duración de una descarga lenta (cada trozo de 64 KiB tiene sus 30 s) | `portal/serveix.py:217-218`, `portal/serveix.py:927-929`, `portal/serveix.py:1161-1165`; `docs/specs/incrementos/I01/diseno_tecnico.md` §5.11 | **Baja** (Media) | Aceptar con `EX-07`; la plataforma puede limitar conexiones: comprobar en `T-F09-05` |
| HS-08 | Cabeceras: CSP con `'unsafe-inline'` en scripts y estilos; sin `Strict-Transport-Security` ni `Permissions-Policy`; `no-cache` en lugar de `no-store` en respuestas que llevan el expediente (PP-21); la autenticación básica no se puede cerrar | `portal/serveix.py:140-153`, `portal/serveix.py:155-162` | **Baja** (Media) | Aceptar con `EX-09`. HSTS corresponde a la plataforma (`T-F09-05`). Sacar los scripts de las páginas es un cambio grande sin beneficio mientras no haya datos reales |
| HS-09 | El borrador del formulario queda en `localStorage` sin cifrar ni caducidad | `formulari/index.html:460-469` | **Baja** (Media) | Aceptar con `EX-10`; el aviso de uso ya lo dice (`formulari/index.html:93`) |
| HS-10 | La verificación de huellas del motor protege contra corrupción, no contra un servidor comprometido (manifiesto del mismo origen) | `motor/executor.mjs:77-99` | **Baja** (Media) | Aceptar con `EX-14`; el contraste es la línea de órdenes desde el repositorio |
| HS-11 | La auditoría puede perder todo el fichero sin rastro si la última huella no se guarda fuera (A-12; R-017), y el origen que anota es el del proxy (Q-022) | `portal/auditoria.py:16-19`, `portal/auditoria.py:229-231`, `portal/serveix.py:960` | **Baja** (Media) | Procedimiento: guardar la última huella tras cada verificación (`T-F09-04`); `EX-13` |
| HS-12 | Cadena de suministro: versiones de Python y Node no exactas y Railpack sin fijar; `pip-tools` sin fijar (Q-079); Pyodide, el Python y el Node de la plataforma y la imagen no se escanean; alertas de dependencias del repositorio desactivadas (medido en `45703f0`) | `railpack.json:4-7`; `requirements-dev.in:1-3`; `scripts/qualitat.py:289-290`; `docs/generada/repositorio.md` §6 | **Baja** (Media) | Fijar las versiones exactas es un cambio de `railpack.json` (no lo toco); o `EX-T06`. Escáner de Pyodide: propuesta para `T-F07-02` |
| HS-13 | Ningún flujo se ha ejecutado en GitHub: CodeQL, gitleaks y ZAP no tienen resultados; el flujo `Qualitat` puede nacer en rojo por motivos que aquí se desconocen | `.github/workflows/qualitat.yml:54-65`, `.github/workflows/codeql.yml:27-36` | **Informativa** (Media) | Subir la rama y abrir la Pull Request es decisión del responsable (`T-F04-07` H-01) |
| HS-14 | El comentario del flujo dice que el registro de excepciones «encara no existeix» y que su ruta espera a Q-025; el registro ya existe en `docs/generada/seguridad/excepciones.md` (matriz, fila 70) | `.github/workflows/qualitat.yml:93-96` | **Informativa** | Cuando el responsable resuelva Q-025, corregir el comentario (cambio de un comentario: no invalida pruebas) |

Resumen por criticidad: 0 críticas · 2 altas (HS-05, HS-06) · 4 medias (HS-01, HS-02, HS-03, HS-07) · 6 bajas (HS-04, HS-08, HS-09, HS-10, HS-11, HS-12) · 2 informativas (HS-13, HS-14).

**Tareas de corrección propuestas** (todas con prueba en rojo primero; ninguna es de esta tarea): CP-01 (HS-01), CP-02 (HS-02), CP-03 (HS-03, opcional), CP-04 (HS-07, aviso). CP-01 y CP-02 son las que recomiendo: cierran el riesgo de mayor impacto con un cambio pequeño. Cada una invalida las tareas del cierre que leen `portal/serveix.py`, `portal/copia.py` o `portal/fum.py`.

## 8. Riesgos conocidos y abiertos

| Riesgo | Hallazgo | Preguntas | Estado | Propuesta |
|---|---|---|---|---|
| Credencial por `http` sin TLS fuera de local | HS-01 | Q-065, Q-073 | Abierto; sin decisión | CP-01 o `EX-05` |
| `GET /dades/expedient.js` incluible desde otro origen | HS-02 | Q-094 | Abierto; leído, no probado; es PP-14 de la prueba de penetración | CP-02 o `EX-06` |
| El cuerpo se lee antes de autenticar | HS-03 | Q-056 | Abierto; declarado a propósito en el código | `EX-07` o CP-03 |
| Repositorio público y rama sin proteger | HS-05 | Q-019 | Abierto; el responsable dijo «No toques el repo» | `EX-01` |
| Un solo responsable, sin segunda revisión | HS-06 | Q-018 | Abierto | `EX-02` |
| La dirección que ve el proceso es la del proxy | HS-07, HS-11 | Q-022, Q-023 | Abierto; no verificado en la plataforma | `EX-15`; `T-F09-05` |
| Sitio abierto si no se configuran las variables | A-01 | — | Aceptable solo en validación | `EX-04` |
| Datos reales introducidos por error | A-14, R-005 | Q-009 | Sin control técnico | Avisos de uso; `EX-08` |

## 9. Hallazgos del documento anterior: qué ha pasado

El documento del 2026-12-06 describía un repositorio sin servidor. Casi todo está superado. Lo que sigue importando:

| Hallazgo anterior | Estado en `5c089f8` |
|---|---|
| H-01: el pipeline propone una orden de terminal con el nombre del fichero cargado sin validar | **Cerrado**: `pipeline/index.html:82-88`; pruebas `tests/test_pipeline.py:205-215` |
| Borrador del formulario sin cifrar ni caducidad | **Abierto**: HS-09 |
| Un script de la raíz contiene los nombres de dos personas y dos borradores de dictamen | Eliminados del árbol; **siguen en el historial público** (R-013, Q-013; `docs/generada/repositorio.md` §8). `build_veuclin_cat_dictamen.py` no existe en `5c089f8` |
| Sin autenticación ni autorización | Superado: hay autenticación básica opcional (§2) |
| El pipeline y el formulario no tenían prueba de escapado | El pipeline y el revisor la tienen (`tests/test_escapament_html.py:104-133`); el formulario y la demo, no (reserva de §3.2) |

## 10. Lo que no se ha verificado y de quién depende

| Qué | Por qué | Quién lo cierra |
|---|---|---|
| Que la plataforma termina HTTPS y no sirve `http://`; qué dirección de cliente ve el proceso; el tiempo máximo del proxy; el usuario con el que corre el proceso; la retención y el acceso a los logs; la región | El entorno no está desplegado | Responsable de operación: `T-F09-05` |
| Cualquier ejecución de CodeQL, gitleaks y ZAP en GitHub | La rama no se ha subido; «No toques el repo» | Responsable del proyecto: subir la rama y abrir la Pull Request |
| Prueba de penetración o revisión especializada independiente | La hace una persona o un equipo ajeno; hoy nadie | Responsable del proyecto (`Q-091`, `Q-092`); `T-F07-05`, CT-50 |
| HS-02 en un navegador real (si la credencial recordada se envía a un `script` de otro origen) | No se ha probado nada | La prueba del punto anterior (PP-14) |
| Segunda revisión de esta revisión y de los cambios sensibles | No hay segunda persona | Responsable del proyecto: Q-018 |
| Qué muestra cada una de las 21 líneas de inserción de HTML con un valor hostil | He revisado el patrón, el escapado y las pruebas existentes, no cada línea | Auditoría `T-F07-07` o la prueba de penetración |
| Rendimiento y límites en el entorno desplegado | Medido solo en local (`T-007`) | `T-F09-05` |
| Alertas: que alguien las evalúe | No hay sistema (Q-024) | Responsable de operación |

## 11. Estado propuesto de los controles

| Control | Estado | Evidencia que se propone para `docs/CHECKLIST_TECNICO.md` |
|---|---|---|
| CT-42 | `PENDING` | §2 de este documento; `N/A` propuesto para MFA, sesiones, recuperación, tokens y roles (ADR-006); abiertos HS-07, Q-022, Q-023 |
| CT-43 | `PENDING` | §3; abiertos HS-02, HS-03, HS-04 y la reserva de §3.2 |
| CT-44 | `PENDING` | §4; abiertos HS-01, HS-09, TLS sin verificar, retención sin definir |
| CT-45 | `PENDING` | §5; abiertos HS-05, HS-06, HS-12; modelo de amenazas actualizado en `docs/generada/seguridad/modelo_amenazas_actualizado.md` |
