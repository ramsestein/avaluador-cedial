# API — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (tarea `T-F08-01`, control `CT-59`). Nada de lo que sigue está aprobado.
> **Qué describe:** el código congelado, commit **`5c089f8`** (último cambio de código: `44207d0`). Describe lo que hace el código, no lo que dice el contrato. El contrato es `docs/specs/api/openapi.yaml`; las diferencias que siguen, leído con `git show 1e9e8da:docs/specs/api/openapi.yaml`, están en el §9.
> **Cambios de esta ejecución (nueva ejecución de `T-F08-01`, TP-1 de `docs/auditorias/T-F08-05.md`):** solo el §9, que se rehace contra las specs del commit `1e9e8da`, y esta nota. El resto del documento no se ha tocado y sigue siendo `@ 5c089f8`; el código citado es idéntico en `1e9e8da` (§9).
> **Convención de citas:** toda cita `ruta:líneas` de este documento es `@ 5c089f8`, salvo que lleve otro commit. Las citas de `tests/` indican qué prueba cubre el comportamiento, no que se haya ejecutado de nuevo.
> **Qué se ha comprobado de verdad:** se arrancó `portal/serveix.py` (código idéntico al de `5c089f8`: `git diff 5c089f8 -- portal motor motor_cedial railpack.json` vacío) sobre un sitio y una carpeta de datos temporales, en el puerto que asigna el sistema, y se le hicieron 70 peticiones, con y sin credencial. Lo que se vio así lleva «**sonda**» en la columna de evidencia. Lo que no se pudo provocar (fallo de disco, fallo de auditoría, fallo interno, petición lenta de 30 s) se dice como «no provocado» y se apoya en el código y en la prueba que lo cubre.
> **Lo que no existe:** una API de negocio (no hay `/api/…`), versionado en la ruta, paginación, CORS, sesiones ni tokens. Cada punto se marca «No encontrado en el código ni en specs».
> **Idioma:** los nombres de rutas, cabeceras, códigos y mensajes se dejan como en el código (catalán).

## 1. Qué API es

Un único proceso HTTP, `portal/serveix.py` (`ThreadingHTTPServer`, un hilo por conexión: `portal/serveix.py:1161-1165`), con dos funciones y nada más (`portal/serveix.py:11-25`):

1. Servir el sitio construido por `portal/construeix.py`, leído a memoria al arrancar (`portal/serveix.py:246-264`).
2. Guardar el expediente en una lista cerrada de ficheros de texto, bajo `/dades/` (`portal/serveix.py:100-115`, `:548-687`).

No calcula nada y no llama a ningún otro servicio: el motor se ejecuta en el navegador (RN-015; ADR-005). `portal/serveix.py` no importa `motor_cedial` (0 coincidencias de `motor_cedial` en el fichero).

Hechos de transporte, comprobados en la sonda:

- Las respuestas llevan la línea de estado `HTTP/1.0` y el servidor cierra la conexión tras cada petición: `Peticio` no fija `protocol_version` (`portal/serveix.py:767-770`) y, en `PUT` y `DELETE`, además se fuerza el cierre (`portal/serveix.py:1102`). Cabecera `Server: CEDIAL` (`portal/serveix.py:769-770`).
- Cola de escucha de 128 conexiones (`portal/serveix.py:1165`).
- Ninguna cabecera `Access-Control-*`: no se emite CORS (no aparece en `portal/serveix.py`). Las páginas solo llaman a su propio origen (`connect-src 'self'`, `portal/serveix.py:146`).
- La consulta de la dirección (`?…`) se ignora: la ruta es `unquote(urlsplit(self.path).path)` (`portal/serveix.py:840`). Una dirección o un `Content-Length` que no se pueden leer dan `PET-400` (`portal/serveix.py:834-843`, `:821-824`).

## 2. Convenciones comunes a todas las rutas

### 2.1. Autenticación

| Aspecto | Comportamiento | Evidencia |
|---|---|---|
| Configuración | `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`: las dos o ninguna. Con solo una, o con `:` en el usuario, el servidor no arranca (código 2) | `portal/serveix.py:690-700`; sonda: «solo usuario» y «usuario con dos puntos» terminan con 2 |
| Sin variables | El sitio y las carpetas son abiertos a quien tenga la dirección | `portal/serveix.py:693-694`; sonda |
| Con variables | Autenticación `Basic`, una sola credencial compartida. La comparación es en tiempo constante (`hmac.compare_digest`) | `portal/serveix.py:1000-1011` |
| Qué protege | Todo salvo `/salut`: el sitio, `/dades/…` (leer, guardar, quitar, vaciar) y `/metriques` | `portal/serveix.py:1026-1037`, `:1013-1017`, `:1115-1116`; sonda |
| Sin credencial o con una errónea | `401`, `AUT-401`, `WWW-Authenticate: Basic realm="Avaluador CEDIAL", charset="UTF-8"`. El cuerpo no distingue usuario de contraseña | `portal/serveix.py:983-998`; sonda |
| Intentos con credencial errónea | Una petición **sin** cabecera `Authorization` no cuenta (es lo que hace un navegador antes de preguntar). Una **con** una credencial que no es la esperada cuenta: 10 cada 300 s por dirección; del undécimo en adelante, `429` `LIM-429` con `Retry-After`, y ya no se mira ni se anota. Quien envía la credencial buena entra igualmente | `portal/serveix.py:1009-1011`, `:208-209`, `:984-990`; sonda: el 429 llegó con `Retry-After: 300`, y la credencial buena respondió 200 después |
| Perfiles y permisos | No hay: quien entra puede leer, cambiar y vaciar el expediente | `portal/serveix.py:21-23`; ADR-006 |
| Sesiones, cookies, tokens | No encontrado en el código ni en specs | — |

### 2.2. Cabeceras de todas las respuestas, también las de error

`Cache-Control: no-cache`, `Content-Security-Policy` (`default-src 'self'`; `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'`; `style-src 'self' 'unsafe-inline'`; `img-src 'self' data: blob:`; `connect-src 'self'`; `worker-src 'self' blob:`; `object-src 'none'`; `base-uri 'self'`; `form-action 'none'`; `frame-ancestors 'none'`), `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-Robots-Tag: noindex, nofollow` (`portal/serveix.py:140-162`, `:849-853`) y `X-Correlation-ID` (`portal/serveix.py:852`). Sonda: presentes en la respuesta a `GET /`.

### 2.3. Correlación

- `traceparent` (W3C) de entrada: si cumple el patrón (`portal/serveix.py:172`), su identificador de traza (32 hex) es el `trace_id` y también el `correlation_id` (`portal/serveix.py:826-828`).
- `X-Correlation-ID` de entrada: se acepta si cumple `[A-Za-z0-9._-]{8,64}` (`portal/serveix.py:170`, `:829-831`); si no, se sustituye por uno nuevo (`secrets.token_hex(16)`, `portal/serveix.py:800`).
- `X-Correlation-ID` de salida: siempre, también en los errores (`portal/serveix.py:852`).

### 2.4. Formato de error

Estado HTTP del catálogo `ERRORS` (§6), cabecera `X-Error-Code` con el código, y cuerpo `text/plain; charset=utf-8` con una frase en catalán acabada en salto de línea (`portal/serveix.py:931-937`). El cuerpo nunca dice nada de dentro del servidor: el detalle de una fallada va solo al registro, en el campo `detail` (`portal/serveix.py:175-176`, `:934-937`). Una respuesta correcta no lleva `X-Error-Code` (sonda).

### 2.5. Límites

| Límite | Valor | Respuesta si se pasa | Evidencia |
|---|---|---|---|
| Tamaño de un fichero del expediente | 1 048 576 octetos (`LIMIT`) | `413` `DAD-413`; el cuerpo no se lee | `portal/serveix.py:108`, `:1086-1088`, `:1108`; sonda: 1 MiB exacto se guarda, 1 MiB + 1 da 413; con `Content-Length: 2097152` también 413 |
| Escrituras por dirección | 300 por minuto, ventana deslizante. Cuenta cada `PUT` y `DELETE` que pasa la credencial, aunque luego se rechace. Configurable con `CEDIAL_ESCRIPTURES_PER_MINUT` (entero de 1 a 100 000; otro valor, el servidor no arranca) | `429` `LIM-429` con `Retry-After` (segundos, mínimo 1); no se hace ni se audita. Las lecturas no se limitan | `portal/serveix.py:98-99`, `:208`, `:357-399`, `:717-724`, `:1117-1119`; sonda con el límite en 3: la cuarta escritura dio 429 con `Retry-After: 60` y la lectura siguiente 200 |
| Intentos con credencial errónea por dirección | 10 cada 300 s | `429` `LIM-429` | `portal/serveix.py:209` |
| Direcciones recordadas | 10 000; se olvidan primero las vencidas y luego las más antiguas | — | `portal/serveix.py:211`, `:388-399` |
| Tiempo para recibir una petición | 30 s para la petición entera (no por lectura). Una respuesta se envía a trozos de 64 KiB, y el máximo de 30 s es por trozo | `408` `PET-408` | `portal/serveix.py:214`, `:218`, `:737-764`, `:814-820`, `:1109-1110`. **No provocado** en la sonda (30 s); lo cubre `tests/test_limits.py` |
| `Content-Length` | De 1 a 10 cifras ASCII; otra cosa, `400` `PET-400` | `400` | `portal/serveix.py:221`, `:836-838`; sonda |
| Dirección de la petición | La capa HTTP rechaza más de 65 536 caracteres de línea (`414`) y de cabeceras (`431`) | `414` `PET-414`, `431` `PET-431` | `portal/serveix.py:192-193`; sonda (70 000 caracteres: 414; una cabecera de 70 000: 431) |

El estado de los límites está en la memoria del proceso: se pierde al reiniciar y no se comparte (una sola instancia, RNF-003). La dirección es la del extremo de la conexión que ve el proceso; `X-Forwarded-For` no se lee (`portal/serveix.py:960`, `:985`). Detrás del intermediario de la plataforma, todas las personas pueden compartir dirección: **no verificado**, no hay despliegue (`PENDING`, `T-F09-05`).

### 2.6. Compresión y caché

- Sitio: gzip precalculado al arrancar para `.css .html .js .json .md .mjs .py .wasm` si ocupa menos que el original, `Vary: Accept-Encoding` y `ETag` (huella SHA-256 truncada a 32 hex; con sufijo `-gzip` si va comprimido). `If-None-Match` que coincide (o `*`) da `304` (`portal/serveix.py:136`, `:257-263`, `:1049-1063`; sonda: `GET /big.json` con gzip, y 304 con el `ETag`).
- Carpetas del expediente: gzip si el cliente lo acepta y el cuerpo pasa de 1024 octetos, `Vary: Accept-Encoding`, sin `ETag` (`portal/serveix.py:1076-1080`).
- Un `Accept-Encoding` con `gzip;q=0` no activa la compresión (`portal/serveix.py:727-734`).

## 3. Rutas

`operation` es el valor del campo del mismo nombre del registro por petición (`portal/serveix.py:1026-1034`, `:1114`). Todas las rutas con `GET` aceptan también `HEAD`: misma respuesta y mismas cabeceras (incluido `Content-Length`), sin cuerpo (`portal/serveix.py:775-776`).

| Método | Ruta | Autenticación | `operation` | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| GET, HEAD | `/salut` | No | `salut` | — | 200, 503 |
| GET, HEAD | `/metriques` | Sí, si hay credencial | `metriques` | — | 200, 401, 429 |
| GET, HEAD | `/dades/expedient.js` | Sí, si hay credencial | `carpetes.estat` | — | 200, 401, 429 |
| GET, HEAD | `/dades/{carpeta}/{fitxer}` | Sí, si hay credencial | `carpetes.llegeix` | — | 200, 401, 404, 429 |
| PUT | `/dades/{carpeta}/{fitxer}` | Sí, si hay credencial | `carpetes.desa` | Texto UTF-8, hasta 1 MiB | 200, 400, 401, 404, 408, 411, 413, 429, 500 |
| DELETE | `/dades/{carpeta}/{fitxer}` | Sí, si hay credencial | `carpetes.treu` | Se lee y se ignora | 200, 401, 404, 408, 429, 500 |
| DELETE | `/dades/` | Sí, si hay credencial | `carpetes.buida` | Se lee y se ignora | 200, 401, 408, 429, 500 |
| GET, HEAD | cualquier otra ruta | Sí, si hay credencial | `lloc.llegeix` | — | 200, 301, 304, 401, 404, 429 |
| PUT, DELETE | `/salut`, `/metriques` | No se mira | el de la ruta | Se lee y se ignora | 405 |
| PUT, DELETE | cualquier otra ruta fuera de la lista cerrada | Sí, si hay credencial | `carpetes.desa` o `carpetes.treu` | Se lee y se ignora | 401, 404, 429 |
| Cualquier otro método | cualquiera | No | `peticio` | — | 501 |

Los estados 400, 408, 414, 431, 500 y 505 de la capa HTTP pueden darse en cualquier ruta (§5). Ninguna ruta lleva versión, y no hay paginación, filtros ni ordenación: el estado se devuelve entero (el expediente son, como máximo, 87 ficheros).

### 3.1. `GET`/`HEAD /salut`

Respuesta `200` `text/plain; charset=utf-8`, cuerpo `ok\n`, **sin credencial** aunque el servidor la tenga. Responde `503` `SAL-503` («El servidor no pot desar l’expedient.») si falta alguna carpeta del expediente o no se puede escribir en ellas (`portal/serveix.py:1019-1024`, `:588-590`). La escritura se prueba de verdad (crea y borra `.prova` en la carpeta de datos, `portal/serveix.py:569-573`), y el resultado se recuerda **5 s** (`portal/serveix.py:226`, `:575-586`): tras un cambio, `/salut` puede tardar hasta 5 s en reflejarlo. `PUT`/`DELETE` dan `405` (§3.8). Evidencia: sonda (200, sin credencial, 200 con credencial configurada); `503`: `tests/test_observabilitat.py`, `tests/test_fum.py` (no provocado en la sonda).

### 3.2. `GET`/`HEAD /metriques`

Con credencial, si la hay. `200`, `Content-Type: text/plain; version=0.0.4; charset=utf-8` (formato de texto de Prometheus) (`portal/serveix.py:233`, `:1013-1017`). Los valores viven en la memoria del proceso y vuelven a cero al reiniciar (`portal/serveix.py:403-406`). Una lectura correcta se registra con nivel `DEBUG` (`portal/serveix.py:883-884`). Familias publicadas (`portal/serveix.py:433-531`; sonda: todas presentes salvo que se indica):

| Familia | Tipo | Etiquetas | Qué cuenta |
|---|---|---|---|
| `cedial_info` | gauge | `versio`, `entorn` | Versión y entorno, saneados a `[A-Za-z0-9.+_-]` |
| `cedial_engegat_segons` | gauge | — | Segundos desde que arrancó el proceso |
| `cedial_peticions_total` | counter | `metode`, `estat` | Respuestas. `metode` es uno de `GET HEAD PUT DELETE POST OPTIONS PATCH`; cualquier otro, `altres` (`portal/serveix.py:235`) |
| `cedial_durada_segons` | histogram | `le` | Cubos de 0,05 / 0,1 / 0,25 / 0,5 / 1 / 2,5 s y `+Inf`, suma y cuenta (`portal/serveix.py:237`) |
| `cedial_errors_total` | counter | `codi` | Respuestas de error, por código del catálogo |
| `cedial_escriptures_total` | counter | `operacio` | Cambios hechos al expediente: `desa`, `treu`, `buida` |
| `cedial_autenticacions_fallides_total` | counter | — | Peticiones con una credencial que no es la esperada |
| `cedial_peticions_limitades_total` | counter | — | Respuestas `429` |
| `cedial_errors_registre_total` | counter | `desti` (`auditoria`, `log`) | Líneas de registro y registros de auditoría que no se pudieron escribir |
| `cedial_auditoria_registres` | gauge | — | Número del último registro de auditoría |
| `cedial_fitxers_expedient` | gauge | — | Ficheros que hay ahora en las carpetas |
| `cedial_moduls_avaluats` | gauge | — | Módulos que tienen `resultat.json` |

Ninguna etiqueta lleva texto que haya escrito quien hace la petición (`portal/serveix.py:405`). Evidencia de prueba: `tests/test_metriques.py`.

### 3.3. `GET`/`HEAD /dades/expedient.js`

Devuelve un script que asigna `window.CEDIAL_DADES` con el contenido de todas las carpetas. `Content-Type: text/javascript; charset=utf-8`, JSON en ASCII y con las claves ordenadas, para que ningún texto guardado pueda cerrar el script (`portal/serveix.py:683-687`, `:1068-1070`). Forma del objeto, en `docs/generada/modelo_datos.md` §4. Lo cargan las páginas con `<script src="../dades/expedient.js">` (`motor/index.html:166`; `portal/construeix.py:76`). Si el servidor lo sirve el sitio sin carpetas, el fichero del sitio no define nada (`portal/construeix.py:82-86`). Sonda: 200, empieza por `window.CEDIAL_DADES = {"carpetes": {"M00": {}, …`.

### 3.4. `GET`/`HEAD /dades/{carpeta}/{fitxer}`

`carpeta` y `fitxer` son los de la lista cerrada (§4). Sirve el fichero tal como se guardó; el tipo depende de la extensión: `application/json; charset=utf-8` para `.json`, `text/plain; charset=utf-8` para `.md` y `.txt` (`portal/serveix.py:120-133`, `:1071-1075`). `404` `DAD-404` si la ruta no es de la lista o el fichero todavía no existe (cuerpo «Aquest fitxer no és a les carpetes de l’expedient.»). Cualquier ruta bajo `/dades/` que no sea un fichero de la lista da este mismo `404`, incluidas `/dades/`, `/dades/index.html` y `/dades/.auditoria/registre.jsonl` (`portal/serveix.py:592-597`, `:1031-1033`). Sonda: 200 tras guardar, 404 antes; 404 para `M99` y para el registro de auditoría.

### 3.5. `PUT /dades/{carpeta}/{fitxer}`

Guarda el fichero. Cuerpo: el contenido, texto UTF-8 de hasta `LIMIT` octetos, con `Content-Length` obligatorio. El servidor ignora `Content-Type` y no interpreta el contenido (`portal/serveix.py:1097-1158`; ver `docs/generada/modelo_datos.md` §3). Respuesta `200` `text/plain`, cuerpo `desat\n`.

Orden de las comprobaciones, tal como las hace el código (`portal/serveix.py:1097-1158`):

1. Se fuerza el cierre de la conexión tras responder (`:1102`).
2. Se lee el cuerpo si `Content-Length` es numérico y no pasa de `LIMIT`; si no, se trata como vacío (`:1106-1110`). Si la petición no llega entera en 30 s, `408` `PET-408`.
3. Si la ruta es `/salut` o `/metriques`, `405` (`SAL-405`/`MTR-405`) con `Allow: GET, HEAD`, **antes de mirar la credencial** (`:1111-1113`).
4. Credencial (`401`/`429`, §2.1) (`:1115-1116`).
5. Límite de escrituras (`429`) (`:1117-1119`).
6. La ruta es un fichero de la lista; si no, `404` `DAD-404` («Aquí no s’hi pot desar res: no és cap fitxer de les carpetes de l’expedient.») (`:1120-1124`).
7. Sin `Content-Length` numérico, `411` `DAD-411`; si pasa de `LIMIT`, `413` `DAD-413`; si el cuerpo recibido es más corto que lo anunciado, `400` `DAD-400-INCOMPLET`; si no es UTF-8, `400` `DAD-400-UTF8` (`:1082-1095`). Cada rechazo deja un registro de auditoría (acción `desa`, resultado `error`); si no se puede dejar, la respuesta es la del rechazo (`:1127-1132`).
8. Se deja constancia en la auditoría **antes** de escribir, con el mismo cerrojo; si no se puede, `500` `AUD-500` y no se escribe (`:1134-1145`, `:632-644`).
9. Se escribe a un fichero provisional `.<nombre>.nou` y se sustituye con `os.replace`, bajo un cerrojo: el fichero queda entero o intacto (`:632-644`). Si el sistema no deja, `500` `DAD-500` con un segundo registro de auditoría con el estado 500 (`:1146-1156`).

Idempotente en el estado del expediente (repetir la petición lo deja igual), no en la auditoría (cada repetición añade un registro). Se acepta un cuerpo vacío (`Content-Length: 0`): deja un fichero vacío (sonda). Sonda: 200, 400 (UTF-8 inválido, y cuerpo incompleto con una conexión en bruto), 404 (fichero ajeno a la lista, `/dades/`, `/dades/M05/../x`, `/index.html`), 411 (en bruto, sin la cabecera), 413 (1 MiB + 1 y 2 MiB anunciados).

### 3.6. `DELETE /dades/{carpeta}/{fitxer}`

Quita el fichero. Idempotente: quitar uno que no existe también responde `200` y cuerpo `tret\n` (`portal/serveix.py:646-650`, `:1158`; sonda). La ruta fuera de la lista da `404` `DAD-404` (sonda: `/dades/M05/zzz`). Deja un registro de auditoría con acción `treu` antes de borrar (`portal/serveix.py:1125-1126`, `:1141-1143`).

### 3.7. `DELETE /dades/`

Quita todos los ficheros de la lista cerrada, para todas las personas; deja las carpetas. No toca nada que no sea de la lista: ni el registro de auditoría (`.auditoria/`) ni los ficheros provisionales (`portal/serveix.py:652-658`). Respuesta `200`, `tret\n`. Registro de auditoría con acción `buida`, recurso `*`, y `abans_sha256` igual a la huella del conjunto de lo que había (`portal/serveix.py:655`, `portal/auditoria.py:79-81`). No hay deshacer salvo restaurar una copia (`portal/copia.py`, §7.1). Sonda: 200, y 8 registros de auditoría tras la secuencia de pruebas.

### 3.8. `GET`/`HEAD` de cualquier otra ruta: el sitio

Solo responde con los ficheros que había en la carpeta del sitio al arrancar (los que empiezan por punto se ignoran) (`portal/serveix.py:246-264`). Una ruta acabada en `/` sirve su `index.html`. Una carpeta del sitio sin la barra final da `301` con `Location: <ruta>/` (`quote`-ada), dentro del mismo sitio (`portal/serveix.py:1041-1047`; sonda: `/sub` → `/sub/`). El tipo sale de la extensión, no del sistema (`portal/serveix.py:120-134`). Una ruta que no es del sitio da `404` `LLOC-404`. Con el sitio servido por este servidor, `/dades/…` nunca cae al sitio: lo atiende el apartado de carpetas (`portal/serveix.py:1031-1039`).

`PUT`/`DELETE /salut` y `/metriques`: `405`, `Allow: GET, HEAD`, cuerpo «Aquesta ruta només es pot llegir.» (`portal/serveix.py:204`, `:1111-1113`; sonda).

### 3.9. Otros métodos y peticiones ilegibles

`POST`, `OPTIONS`, `PATCH` y cualquier otro método: `501` `MET-501` («Aquest servidor no admet aquest mètode.») (`portal/serveix.py:868-869`; sonda). Los rechazos de la capa HTTP de Python (línea mal formada, dirección demasiado larga, cabeceras demasiado largas, versión no admitida) salen con `Connection: close` y el código `PET-<estado>` si está en el catálogo, y si no `PET-400` (`portal/serveix.py:862-874`).

## 4. El expediente como ficheros

Esta tabla es lo que atiende la API; la descripción del contenido está en `docs/generada/modelo_datos.md` §3.

| Carpeta | Ficheros admitidos | Cuántas |
|---|---|---|
| `formulari` | `formulari.json`, `pendent-de-revisio.txt` | 1 |
| `revisio` | `revisio.json` | 1 |
| `M00` … `M18` | `entrada.json`, `resultat.json`, `informe.md`, `resum.txt` | 19 |

Son 22 carpetas y, como máximo, 87 ficheros (`portal/serveix.py:115-123`; la carpeta `M19/` admite cuatro más que las otras, ADR-012). Cualquier otra combinación carpeta/fichero da `404` (`portal/serveix.py:595-597`). Todas las carpetas se crean al arrancar, y si no se puede escribir en la carpeta de datos el servidor no arranca (`portal/serveix.py:559-567`; sonda: no probado con permisos, lo cubre `tests/test_desplegament.py`).

## 5. Errores de la capa HTTP y fallos de arranque

- **Capa HTTP** (antes de llegar a una ruta): `PET-400` (línea mal formada, `Content-Length` ilegible), `PET-414`, `PET-431`, `PET-505` (sonda: `HTTP/2.0` da 505), `PET-408` y `MET-501` (§3.9). Una conexión que se rompe fuera de una petición deja una línea `WARN` sin traza (`portal/serveix.py:1186-1190`).
- **Fallo inesperado en una petición:** `500` `INT-500` («El servidor ha tingut un error intern.»), sin detalle; si la respuesta ya había empezado, solo queda la línea de registro (`portal/serveix.py:939-951`; `tests/test_observabilitat.py`).
- **El servicio no arranca:** no es una respuesta HTTP. El proceso termina con código 2 y una línea JSON por la salida de errores con `error_code: ENG-001` (`portal/serveix.py:198`, `:1221-1228`). Motivos comprobados en la sonda (todos terminan con 2): `PORT` no numérico o fuera de 1-65535, `CEDIAL_NIVELL` que no es `DEBUG`/`INFO`/`WARN`/`ERROR`, una sola de las dos variables de acceso, usuario con `:`, `CEDIAL_ESCRIPTURES_PER_MINUT` fuera de 1-100 000, falta el sitio construido. También termina con 2 si no se puede escribir en la carpeta de datos o continuar la cadena de auditoría (`portal/serveix.py:1217-1221`).
- **Línea de registro que no se puede escribir:** no hay respuesta; se cuenta y se avisa por la salida de errores con `REG-001` (`portal/serveix.py:200`, `:323-354`).

## 6. Catálogo de códigos de error (`ERRORS`)

El catálogo es el diccionario `ERRORS` (`portal/serveix.py:175-196`): código → (estado HTTP, nivel de registro). El nivel es el de esta tabla, no el que se deduciría del estado (`portal/serveix.py:880-884`). 20 códigos HTTP, más `ENG-001` y `REG-001`, que no son respuestas.

| Código | HTTP | Nivel | Cuándo | Cabeceras propias | Cuerpo | Evidencia |
|---|---|---|---|---|---|---|
| `AUT-401` | 401 | WARN | Falta la credencial o no es la esperada, con credencial configurada | `WWW-Authenticate` | «Cal l’usuari i la contrasenya que t’han donat amb l’adreça.» (`:992-998`) | sonda |
| `LLOC-404` | 404 | WARN | La ruta no es un fichero del sitio | — | «Aquesta pàgina no existeix.» (`:1048`) | sonda |
| `DAD-404` | 404 | WARN | Leer: la ruta no es de la lista o el fichero no existe. Guardar o quitar: la ruta no es de la lista | — | «Aquest fitxer no és a les carpetes de l’expedient.» (`:1074`) / «Aquí no s’hi pot desar res: no és cap fitxer de les carpetes de l’expedient.» (`:1123`) | sonda |
| `DAD-411` | 411 | WARN | `PUT` sin `Content-Length` numérico | — | «Cal dir la mida del fitxer.» (`:1086`) | sonda (en bruto) |
| `DAD-413` | 413 | WARN | `PUT` de más de `LIMIT`; el cuerpo no se lee | — | «El fitxer és massa gran: el límit és de 1024 kB.» (`:1088`) | sonda |
| `DAD-400-INCOMPLET` | 400 | WARN | El cuerpo recibido es más corto que `Content-Length` | — | «El fitxer no ha arribat sencer.» (`:1090`) | sonda (en bruto) |
| `DAD-400-UTF8` | 400 | WARN | El cuerpo no es UTF-8 | — | «A les carpetes de l’expedient només s’hi desa text UTF-8.» (`:1094`) | sonda |
| `DAD-500` | 500 | ERROR | El sistema no deja escribir, quitar o vaciar | — | «El servidor no ha pogut escriure a les carpetes de l’expedient.» (`:1151-1156`), sin el texto del sistema | no provocado; `tests/test_auditoria.py`, `tests/test_fum.py`, `tests/test_observabilitat.py` |
| `AUD-500` | 500 | ERROR | No se puede dejar el registro de auditoría de una acción: la acción **no se hace** | — | «No s’ha pogut registrar l’acció i no s’ha fet.» (`:1145`) | no provocado; `tests/test_auditoria.py` |
| `LIM-429` | 429 | WARN | Demasiadas escrituras o demasiados intentos con una credencial errónea desde una dirección | `Retry-After` | «Massa peticions seguides. Torna-ho a provar d’aquí a una estona.» (`:974-981`) | sonda; `tests/test_limits.py` |
| `SAL-405` | 405 | WARN | `PUT`/`DELETE` sobre `/salut` | `Allow: GET, HEAD` | «Aquesta ruta només es pot llegir.» (`:1113`) | sonda |
| `MTR-405` | 405 | WARN | `PUT`/`DELETE` sobre `/metriques` | `Allow: GET, HEAD` | ídem | sonda; `tests/test_metriques.py` |
| `SAL-503` | 503 | ERROR | `/salut` y no se puede escribir en las carpetas | — | «El servidor no pot desar l’expedient.» (`:1023`) | no provocado; `tests/test_observabilitat.py`, `tests/test_fum.py` |
| `MET-501` | 501 | WARN | Método que no es `GET`, `HEAD`, `PUT` ni `DELETE` | `Connection: close` | «Aquest servidor no admet aquest mètode.» (`:869`) | sonda |
| `PET-400` | 400 | WARN | Petición ilegible: línea mal formada, `Content-Length` o dirección ilegibles | `Connection: close` | «El servidor no ha pogut llegir la petició.» (`:874`) | sonda |
| `PET-408` | 408 | WARN | La petición no ha acabado de llegar en 30 s | `Connection: close` | «La petició ha trigat massa a arribar.» (`:872`) | no provocado; `tests/test_limits.py` |
| `PET-414` | 414 | WARN | Dirección demasiado larga | `Connection: close` | el de `PET-400` | sonda |
| `PET-431` | 431 | WARN | Cabeceras demasiado largas | `Connection: close` | el de `PET-400` | sonda; `tests/test_observabilitat.py` |
| `PET-505` | 505 | WARN | Versión de HTTP que el servidor no habla | `Connection: close` | el de `PET-400` | sonda |
| `INT-500` | 500 | ERROR | Fallo que no se esperaba | — | «El servidor ha tingut un error intern.» (`:944`) | no provocado; `tests/test_observabilitat.py` |
| `ENG-001` | — | ERROR | El servicio no arranca (§5) | — | No es una respuesta: línea JSON por la salida de errores y código de salida 2 | sonda |
| `REG-001` | — | ERROR | Una línea del registro no se ha podido escribir | — | No es una respuesta: línea por la salida de errores | `tests/test_observabilitat.py` (no comprobado uno a uno) |

Reglas del catálogo comprobadas en el código: toda respuesta con estado de error pasa por `Peticio.error`, que fija código, motivo y detalle, y envía `X-Error-Code` (`portal/serveix.py:934-937`); un código de la capa HTTP que no está en el catálogo se convierte en `PET-400` (`portal/serveix.py:873-874`).

## 7. Interfaces que no son HTTP

### 7.1. Órdenes de operación (biblioteca estándar, desde la raíz del repositorio)

| Orden | Para qué | Argumentos | Códigos de salida | Fuente |
|---|---|---|---|---|
| `python portal/copia.py desa --origen <dirección o carpeta> --sortida <fichero.zip>` | Guarda todas las carpetas del expediente en un zip nuevo | `--origen`, `--sortida` (obligatorios; no pisa un fichero que existe) | 0, 1 (copia o servicio incorrectos), 2 (orden mal escrita, carpeta o fichero que no existen, salida que ya existe, una sola de las dos variables de credencial) | `portal/copia.py:1-40`, `:582-612` |
| `python portal/copia.py comprova <fichero.zip>` | Dice si una copia es correcta; no toca nada | `copia` | 0, 1, 2 | ídem |
| `python portal/copia.py restaura --copia <zip> --desti <dirección o carpeta> [--substitueix]` | Deja el expediente exactamente como dice la copia; sin `--substitueix` no escribe si ya hay uno | `--copia`, `--desti`, `--substitueix` | 0, 1, 2 | ídem; `portal/copia.py:547-572` |
| `python portal/fum.py <dirección> [--escriu] [--exigeix-moduls N]` | Prueba de humo de un despliegue: 9 comprobaciones (salud, acceso, página principal, cabeceras, carpetas, ficheros del motor, módulos evaluados, ciclo guardar-leer-quitar, métricas) | `adreca`, `--escriu`, `--exigeix-moduls` | 0 (ninguna falla), 1, 2 | `portal/fum.py:1-36`, `:62-72`, `:568-602` |
| `python portal/auditoria.py verifica <carpeta de datos>` | Recorre la cadena de registros de auditoría y da su número y la última huella | `carpeta` | 0 (íntegra), 1 (rota) | `portal/auditoria.py:218-232` |
| `python portal/obte_pyodide.py [--arxiu F] [--desti C]` | Obtiene Pyodide y lo verifica contra `portal/pyodide.lock.json` | `--arxiu`, `--desti` | 0, 2 | `portal/obte_pyodide.py:1-15`, `:128-144` |
| `python portal/construeix.py [--sortida C] [--versio V] [--sense-motor] [--pyodide C]` | Construye el sitio | los indicados | 0, 2 | `portal/construeix.py:245-276` |
| `python portal/serveix.py [--lloc C] [--dades C] [--adreca A] [--port N]` | Arranca el servidor | los indicados; `PORT` por entorno | 0, 2 | `portal/serveix.py:1197-1250` |

`copia.py` y `fum.py` leen la credencial de `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, nunca de la línea de órdenes ni de la dirección (`portal/copia.py:33-35`, `portal/fum.py:9-11`). `copia.py` contra un servicio usa esta misma API (`GET /dades/expedient.js`, `DELETE /dades/`, `PUT /dades/…`) y repite una escritura rechazada con `429` esperando lo que dice `Retry-After`, hasta 5 veces y solo si la espera no pasa de 60 s (`portal/copia.py:99-100`, `:279-295`).

### 7.2. Línea de órdenes del motor: `python -m motor_cedial`

```
python -m motor_cedial ENTRADA.json [--modul M00..M18] --sortida CARPETA_NUEVA [--depura]
```

| Elemento | Valor | Fuente |
|---|---|---|
| `entrada` | Ruta de un JSON (posicional, obligatorio) | `motor_cedial/__main__.py:146` |
| `--modul` | `M00` … `M18`; por defecto `M05` | `motor_cedial/__main__.py:10`, `:147` |
| `--sortida` | Carpeta que **no** exista (`mkdir(exist_ok=False)`) (RN-009) | `motor_cedial/__main__.py:148`, `:154` |
| `--depura` | Con un error no previsto, muestra la traza de Python en lugar de convertirlo en un rechazo de la entrada | `motor_cedial/__main__.py:149`, `:153` |
| Lectura de la entrada | Rechaza claves repetidas, números no finitos, valores que no son JSON y más de 100 niveles de anidamiento | `motor_cedial/__main__.py:14-70` |
| Salida en disco | `entrada.json`, `resultat.json` (JSON con claves ordenadas, sangría 2, sin escapar a ASCII, salto de línea final) e `informe.md` | `motor_cedial/__main__.py:95-96`, `:155-157` |
| Salida en pantalla | Línea 1: `<estat>: <conclusión> / <régimen>. Prototip no aprovat.`; línea 2: `Empremta del resultat (sha256): <hex>` | `motor_cedial/__main__.py:158-161` |
| Código de salida | 0 si se completa; 2 con una entrada, un paquete o un fichero inválidos (`No s’ha completat l’avaluació: …` por la salida de errores) | `motor_cedial/__main__.py:162-164` |

El navegador llama a esta misma función `main` dentro de Pyodide (`motor/executor.mjs:28-41`), de modo que la interfaz es la misma.

### 7.3. Interfaz del motor con las páginas (hilo de trabajo)

Mensajes entre la página y `motor/treballador.mjs` (`motor/treballador.mjs:29-43`; cliente en `motor/expedient.js:413-477`):

| Dirección | Mensaje | Campos |
|---|---|---|
| Página → hilo | `{tipus: 'prepara', refresca}` | `refresca` hace pedir todo al servidor sin la caché del navegador |
| Página → hilo | `{tipus: 'avalua', id, modul, entrada (ArrayBuffer), depura}` | `modul` ∈ `M00`…`M18` |
| Hilo → página | `{tipus: 'progres', fase: 'interpret' \| 'paquet', …}` | `fets`, `total`, `bytes` |
| Hilo → página | `{tipus: 'a_punt', fitxers, bytes, python, pyodide, versio}` | |
| Hilo → página | `{tipus: 'resultat', id, codi, stdout, stderr, fitxers}` | `fitxers` ⊂ `entrada.json`, `resultat.json`, `informe.md` |
| Hilo → página | `{tipus: 'error', id, missatge}` | Un error del hilo no es un rechazo de la entrada: la página lo descarta y crea otro |

Límites: una entrada de más de 5 MiB se rechaza antes de evaluar con código 2 (`motor/executor.mjs:10`, `:106-108`); una evaluación de más de 120 s detiene y descarta el hilo (`motor/expedient.js:25`, `:471`). Las peticiones del hilo van siempre a ficheros del propio sitio, con la credencial de la página (`credentials: 'same-origin'`) (`motor/treballador.mjs:9-18`; tarea `T-014`).

El hilo lee `motor/paquet.json` (versión, versión de Pyodide y de Python, y `fitxers`: lista de `{ruta, mida, sha256}`), sus ficheros bajo `motor/paquet/` y el intérprete bajo `motor/pyodide/` (`portal/construeix.py:139-163`). Antes de evaluar, `munta` comprueba la huella de cada fichero y rechaza rutas absolutas, con `..`, con `\` o vacías (`motor/executor.mjs:64-99`).

## 8. Contratos de entrada y salida del motor

No se copian: se enlazan. Son el contrato de cada módulo, en Markdown, junto al código.

| Módulo | Contrato de la entrada | Paquete de reglas (`lock`) |
|---|---|---|
| M00 | `motor_cedial/contracte-m00.md` | `motor_cedial/paquet-m00.lock.json` |
| M01 … M04 | `motor_cedial/contracte-m01.md` … `contracte-m04.md` | `paquet-m01.lock.json` … `paquet-m04.lock.json` |
| M05 | `motor_cedial/contracte-entrada.md` (no hay `contracte-m05.md`) | `motor_cedial/paquet-m05.lock.json` |
| M06 … M18 | `motor_cedial/contracte-m06.md` … `contracte-m18.md` | `paquet-m06.lock.json` … `paquet-m18.lock.json` |

- 20 ficheros `motor_cedial/paquet-mNN.lock.json` y 20 módulos `motor_cedial/mNN.py` (M19 desde `P-006`); `motor_cedial/versions/0.1.0/` guarda 4 `lock` antiguos (M04, M14, M15, M16).
- **Esquemas formales (JSON Schema u otros): No encontrado en el código ni en specs.** Ningún fichero `*.schema.json`. Los contratos son prosa y los validan los propios módulos (`validate` de cada `mNN.py`, p. ej. `motor_cedial/m00.py:30-34`). Las plantillas de formulario de cada módulo (`disseny/Mnn-*/formulari.json`) describen el formulario del diseño, no son un esquema del motor.
- **Salida:** el `resultat.json` de cada módulo lleva campos comunes (`modul`, `versio_motor`, `mode`, `habilitat_per_dictamens`, `estat`, `reproduccio`, `limits`: `motor_cedial/m00.py:46-52`) y el resto depende del módulo; el contrato de salida no está escrito aparte: se lee en el `evaluate` de cada módulo y en su `report`. `reproduccio` lleva `entrada_sha256`, `paquet_sha256` y `motor_sha256` (`motor_cedial/m00.py:49-50`).
- **Antecedentes (RN-013):** M06←M05; M07←M06; M09←M08; M10←M09; M11←M07, M09, M10; M12←M09, M10; M13←M08, M09, M10; M15←M14; M16←M15, con el campo de huella de cada uno (`revisor/antecedents.js:7`).

## 9. Diferencias con el contrato (`docs/specs/api/openapi.yaml` y `docs/specs/api/README.md` @ `1e9e8da`)

> **Sección rehecha en la nueva ejecución de `T-F08-01` (TP-1 de `docs/auditorias/T-F08-05.md` §6).** La versión anterior comparaba con las specs de `5c089f8`, antes de su reescritura (`e8d12cc` y la tercera ejecución de `T-F02-01`, `8fa87ae`). Esta compara con el contrato tal como está en el commit `1e9e8da` (`git show 1e9e8da:docs/specs/api/openapi.yaml`), porque el árbol de trabajo puede cambiar. El código que cita el documento es el mismo en `5c089f8` y en `1e9e8da`: `git diff 5c089f8 1e9e8da -- portal/serveix.py portal/auditoria.py portal/copia.py portal/fum.py portal/construeix.py` no devuelve nada. Todas las diferencias son propuestas a la persona que decide: no se ha tocado ningún contrato.

### 9.1. Diferencias que siguen

| N.º | Contrato (`@ 1e9e8da`) | Código (`@ 1e9e8da`) | Efecto | Pregunta |
|---|---|---|---|---|
| D-11 | `docs/specs/api/openapi.yaml:1617-1622` → «El servidor cierra la conexión.» (cabecera `Connection: close`, declarada solo en los rechazos de la capa HTTP y en el `408`). `docs/specs/api/README.md:27` → «cierra la conexión después» (solo `PUT` y `DELETE`). La cadena `HTTP/1.0` no aparece en ninguno de los dos ficheros (0 coincidencias) | `portal/serveix.py:767-770` → «class Peticio(BaseHTTPRequestHandler):» sin `protocol_version`: todas las respuestas llevan la línea de estado `HTTP/1.0` y el servidor cierra la conexión tras cada petición (sonda; §1) | El contrato no dice la versión de HTTP ni que no hay conexiones persistentes. Informativo: un cliente que espere `keep-alive` pierde la conexión en cada petición | `Q-210` |

### 9.2. Diferencias de la versión anterior que ya no existen

D-01 a D-10 de la versión anterior de este §9 dejaron de ser ciertas con la reescritura de `docs/specs/api/`: el contrato las recoge, con la misma redacción que el código. La comparación una por una, con la cita de cada lado, está en el §5.1 del log de esta ejecución (`docs/logs/T-F08-01_20261215-0251.md`). En resumen:

- D-01 (estado «a construir»): `docs/specs/api/openapi.yaml:6` → «ninguna está «a construir»». Cada operación lleva `x-origen`.
- D-02 (`429` en lecturas), D-03 (respuestas de la capa HTTP sin referenciar) y D-04 (`408` en `PUT` y `DELETE`): las 49 operaciones con `operationId` único declaran `408`, y las que piden credencial, `429` (`docs/specs/api/openapi.yaml:232`, `:401`, `:596`, `:805`, `:1046`, `:1255`); las respuestas `Peticio400`, `Temps408`, `Adreca414`, `Capcaleres431`, `Versio505` y `Metode501` están referenciadas en cada operación (`docs/specs/api/openapi.yaml:52-58`, `:156`).
- D-05 (orden de las comprobaciones), D-06 (variable del límite), D-07 (`PUT`/`DELETE` fuera de la lista), D-08 (texto del `408`), D-09 (memoria de `/salut`) y D-10 (gzip del fichero): `docs/specs/api/openapi.yaml:855`, `:1918`, `:1755`, `:1839`, `:2051` y `:780`; `docs/specs/api/README.md:28`, `:29`, `:84`, `:101` y `:130`.

`Q-114` (si es deseable que un `PUT` o un `DELETE` a una ruta fuera de la lista gaste una escritura del límite) sigue abierta, pero ya no es una diferencia: el contrato lo describe (`docs/specs/api/README.md:29` → «cuenta para el límite de escrituras antes de recibir el `404`»). `Q-113` preguntaba si D-02, D-03 y D-04 se corregirían en la reescritura de `docs/specs/`: la reescritura ya está hecha y las corrige; se propone al responsable darla por respondida por los hechos.

### 9.3. Coincide con el código

Comprobado con un guion de solo lectura sobre `1e9e8da`: las 20 claves de `ERRORS` (`portal/serveix.py:175-196`) son exactamente la lista de `CodigoDeError` del contrato menos `ENG-001` y `REG-001`, que el contrato añade porque no son HTTP (`docs/specs/api/README.md:86-87`); las 49 operaciones tienen `operationId` único; las 7 rutas del contrato (`/salut`, `/metriques`, `/dades/`, `/dades/expedient.js`, `/dades/{carpeta}/{fitxer}`, `/` y `/{ruta}`) son las del §3. Además coincidían, por lectura: los ficheros y las carpetas de entonces (79 y 21; con M19 son 87 y 22, ADR-012), los límites de 1 MiB, 300 escrituras por minuto y 10 intentos en 300 s, el formato `cedial-carpetes-1.0`, los textos de los demás códigos, las cabeceras de seguridad y `Retry-After` mínimo 1.

## 10. No encontrado en el código ni en specs

- Esquemas formales de las entradas y salidas del motor (§8).
- Tiempo máximo de espera, cabeceras que añade y dirección de cliente que ve el proceso detrás del intermediario de Sliplane: no hay despliegue (`PENDING`, `T-F09-05`).
- Versionado de rutas, paginación, filtros, CORS, sesiones y tokens.
- Un campo de versión o de formato en el registro de auditoría.
- Documento de contrato que defina el cuerpo de `resultat.json` por módulo fuera de cada `evaluate`.

## 11. Estado propuesto

`CT-59` se propone `PENDING` con «Propuesto `PASS`» para la parte de API: cada ruta, método, autenticación, cuerpo, límite, respuesta y código de error del servidor tiene su fuente en el código. Queda `PENDING` hasta que el responsable técnico lo apruebe y por dos limitaciones declaradas: lo que se vio de la sonda se hizo en local, no en el entorno desplegado, y cinco códigos (`DAD-500`, `AUD-500`, `SAL-503`, `PET-408`, `INT-500`) no se pudieron provocar en la sonda y se apoyan en el código y en sus pruebas. La parte de modelo de datos está en `docs/generada/modelo_datos.md`.
