# API del servidor — convenciones y catálogo de errores

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, segunda ejecución; petición `P-001`).
> **Contrato:** `docs/specs/api/openapi.yaml` (OpenAPI 3.0.3, `info.version` 1.1.0). Este documento explica las convenciones y contiene el catálogo de códigos de error.
> **Commit de referencia:** `5c089f8`. Toda cita `ruta:líneas` se refiere a ese commit; el nombre entre paréntesis es el símbolo o el texto que contienen esas líneas. Lo que añadió I01 se nombra con su tarea; nada de lo que aquí se describe está por construir.

## 1. Qué API es

La única API del sistema es la del servidor, `portal/serveix.py`. La usan las páginas del propio sitio, la plataforma (salud) y las órdenes de operación (`portal/copia.py`, `portal/fum.py`). No es una API pública para terceros. El motor no tiene API HTTP (§11).

| Recurso | Ruta | Métodos | Código | Origen |
|---|---|---|---|---|
| Salud | `/salut` | `GET`, `HEAD` | `portal/serveix.py:1019-1024` (`def salut`) | `T-F04-03`; comprobación de escritura, `T-009` |
| Métricas | `/metriques` | `GET`, `HEAD` | `portal/serveix.py:1013-1017` (`def publica_metriques`) | `T-001` |
| Sitio construido | `/` y la ruta de cada fichero del sitio | `GET`, `HEAD` | `portal/serveix.py:1026-1063` (`def respon`) | Anterior a Kodex |
| Estado del expediente | `/dades/expedient.js` | `GET`, `HEAD` | `portal/serveix.py:1065-1080` (`def carpetes`) | Anterior a Kodex |
| Fichero del expediente | `/dades/{carpeta}/{fitxer}` | `GET`, `HEAD`, `PUT`, `DELETE` | `portal/serveix.py:1065-1080` (`def carpetes`), `portal/serveix.py:1097-1158` (`def canvia`) | Anterior a Kodex; límite `T-003`; auditoría `T-002` |
| Todas las carpetas | `/dades/` | `DELETE` | `portal/serveix.py:1097-1158` (`def canvia`) | Anterior a Kodex; auditoría `T-002` |

`openapi.yaml` declara además lo que el servidor responde cuando se usa mal una ruta: `PUT` y `DELETE` sobre `/salut` y `/metriques` (`405`), `GET` y `HEAD` sobre `/dades/` (`404` `DAD-404`: no es ningún fichero de la lista), `PUT` sobre `/dades/` y `PUT` y `DELETE` sobre `/dades/expedient.js`, sobre `/` y sobre el resto del sitio (`404` `DAD-404`: no hay nada que guardar ni quitar; `portal/serveix.py:1031-1038` (`amb_carpetes`), `portal/serveix.py:1071-1074` (`DAD-404`), `portal/serveix.py:1121-1124` (`Aquí no s’hi pot desar res`)), y `POST`, `PATCH` y `OPTIONS` en todas las rutas (`501`). Las seis combinaciones de `404` (`GET` y `HEAD` sobre `/dades/`, `PUT` y `DELETE` sobre `/dades/expedient.js`, `PUT` y `DELETE` sobre `/`) las añadió la tercera ejecución de `T-F02-01` por el hallazgo N-01 de `T-F02-02`; es una propuesta pendiente de `Q-191`, que pregunta si el contrato recoge los usos indebidos que no tienen operación. `GET /` y `HEAD /` ya no declaran `404`: el servidor no arranca sin `index.html` (`portal/serveix.py:249` (`index.html`)).

## 2. Métodos e idempotencia

- `GET` y `HEAD` no cambian nada. `HEAD` responde como `GET`, sin cuerpo (`portal/serveix.py:775-776` (`self.respon(amb_cos=False)`); `tests/test_desplegament.py:242` (`test_head_answers_as_get_without_the_file`)).
- `PUT` sustituye el fichero entero; `DELETE` quita un fichero o los vacía todos. Repetir la petición deja el mismo estado. Quitar un fichero que no existe responde `200` (`portal/serveix.py:646-650` (`missing_ok=True`)).
- Cualquier método distinto de `GET`, `HEAD`, `PUT` y `DELETE` responde `501` con `MET-501` (`portal/serveix.py:868-869` (`MET-501`)).
- En `PUT` y `DELETE` el servidor lee el cuerpo antes de responder, también si va a rechazar la petición, y cierra la conexión después (`portal/serveix.py:1102-1110` (`self.close_connection = True`)). Leer el cuerpo antes de comprobar la credencial es una decisión pendiente (`Q-056`).
- **Orden de las comprobaciones de un `PUT`** (`portal/serveix.py:1097-1158` (`def canvia`)): lectura del cuerpo si declara 1 MiB o menos (`408`) → ruta de solo lectura (`405`) → credencial (`401`, o `429` tras 10 no válidas) → límite de escrituras (`429`) → ruta de la lista (`404`) → `Content-Length` (`411`) → tamaño (`413`) → cuerpo entero (`400`) → UTF-8 (`400`) → registro de auditoría (`500` `AUD-500`) → escritura atómica (`500` `DAD-500`). `DELETE` sigue el mismo orden sin las comprobaciones del cuerpo.
- Un `PUT` o `DELETE` a una ruta que no es de la lista cuenta para el límite de escrituras antes de recibir el `404` (`portal/serveix.py:1117-1124` (`escriptures.passa`)).

## 3. Autenticación y autorización por recurso

| Recurso | Sin credencial configurada | Con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` |
|---|---|---|
| `/salut` | Abierto | Abierto (lo necesita la plataforma) |
| `/metriques` | Abierto | Autenticación básica |
| Sitio | Abierto | Autenticación básica |
| `/dades/…` (leer, guardar, quitar, vaciar) | Abierto | Autenticación básica |

- Una sola credencial, compartida. No hay perfiles ni permisos por recurso (ADR-006).
- Sin credencial válida: `401` con `WWW-Authenticate: Basic realm="Avaluador CEDIAL", charset="UTF-8"` (`portal/serveix.py:996` (`WWW-Authenticate`)). Comparación en tiempo constante (`portal/serveix.py:1006` (`hmac.compare_digest`)).
- Una petición que **trae** `Authorization` no válida es un intento fallido: cuenta para el límite de credenciales y deja un registro `autenticacio_fallida` en la auditoría. La primera petición de un navegador, sin cabecera, recibe `401` y no cuenta (`portal/serveix.py:1009-1010` (`self.fallida = bool(rebuda.strip())`)).
- La autorización sobre **qué** se puede escribir es la lista cerrada de `carpeta/fichero` (`portal/serveix.py:111-115` (`CARPETES = {`); RN-014).

## 4. Formato de error normalizado

| Parte | Contenido | Fuente |
|---|---|---|
| Estado HTTP | El del catálogo | `portal/serveix.py:934-937` (`def error`) |
| Cabecera `X-Error-Code` | Un código del catálogo (§5); el mismo valor va al campo `error_code` del log | `portal/serveix.py:937` (`CODI_ERROR`) |
| Cabecera `X-Correlation-ID` | El identificador de la petición (§7), en todas las respuestas | `portal/serveix.py:849-853` (`def end_headers`) |
| Cuerpo | `text/plain; charset=utf-8`: una frase en catalán acabada en salto de línea, sin rutas, trazas ni textos del sistema. El detalle de una excepción va solo al log (`detail`) | `portal/serveix.py:931-932` (`def text`), `portal/serveix.py:1151-1156` (`detall=detall_de(exc)`) |
| Cabeceras de seguridad | Las de todas las respuestas (§8) | `portal/serveix.py:155-162` (`CAPCALERES = {`) |

**Por qué el cuerpo es texto y no JSON.** Las páginas muestran el cuerpo tal cual cuando un guardado falla (`motor/expedient.js:175` (`async function enviaAlServidor`)). El código para máquinas va en la cabecera.

**Qué no dice nunca un error:** la ruta de la carpeta de datos, el texto de una excepción, nombres de ficheros internos ni si la credencial falló por el usuario o por la contraseña.

**Observación sobre `HEAD`.** Los rechazos de la capa HTTP `PET-400`, `PET-414`, `PET-431` y `PET-505` se envían con cuerpo también a una petición `HEAD` (`portal/serveix.py:873-874` (`True, tanca`)); `MET-501`, `PET-408` e `INT-500`, no. `openapi.yaml` lo declara así. Si se corrige o se acepta: pregunta propuesta en el log de esta ejecución.

## 5. Catálogo de códigos de error

Formato: `<ámbito>-<estado HTTP>[-<variante>]`, o `<ámbito>-<número>` para lo que no es una respuesta. Ámbitos: `AUT` acceso, `LLOC` sitio, `DAD` carpetas del expediente, `SAL` salud, `MTR` métricas, `MET` método, `PET` capa HTTP, `INT` interno, `LIM` límite, `AUD` auditoría, `ENG` arranque, `REG` registro.

Fuente de los 20 códigos HTTP, su estado y su nivel: `portal/serveix.py:175-196` (`ERRORS = {`). El nivel del log es el de esta tabla, no el que se deduciría del estado. Los cuerpos son los literales del código.

| Código | HTTP | Cuándo | Qué se guarda | Nivel | Cuerpo | Origen |
|---|---|---|---|---|---|---|
| `AUT-401` | 401 | Falta la credencial o no es válida | Si traía credencial, un registro de auditoría | WARN | «Cal l’usuari i la contrasenya que t’han donat amb l’adreça.» (`portal/serveix.py:994` (`Cal l’usuari`)) | Estado anterior a Kodex; código `T-F04-03`; auditoría `T-002` |
| `LLOC-404` | 404 | La ruta no es un fichero del sitio | — | WARN | «Aquesta pàgina no existeix.» (`portal/serveix.py:1048` (`LLOC-404`)) | `T-F04-03` |
| `DAD-404` | 404 | Leer: la ruta no es de la lista o el fichero no existe. Guardar o quitar: la ruta no es de la lista | Nada | WARN | Leer: «Aquest fitxer no és a les carpetes de l’expedient.» (`portal/serveix.py:1074` (`DAD-404`)). Guardar o quitar: «Aquí no s’hi pot desar res: no és cap fitxer de les carpetes de l’expedient.» (`portal/serveix.py:1123` (`Aquí no s’hi pot desar res`)) | `T-F04-03` |
| `DAD-411` | 411 | `PUT` sin `Content-Length` | Registro de auditoría con el rechazo | WARN | «Cal dir la mida del fitxer.» (`portal/serveix.py:1086` (`DAD-411`)) | `T-F04-03` |
| `DAD-413` | 413 | `PUT` de más de 1 MiB; el cuerpo no se lee | Ídem | WARN | «El fitxer és massa gran: el límit és de 1024 kB.» (`portal/serveix.py:1088` (`DAD-413`)) | `T-F04-03` |
| `DAD-400-INCOMPLET` | 400 | Cuerpo más corto que `Content-Length` | Ídem | WARN | «El fitxer no ha arribat sencer.» (`portal/serveix.py:1090` (`DAD-400-INCOMPLET`)) | `T-F04-03` |
| `DAD-400-UTF8` | 400 | El cuerpo no es UTF-8 | Ídem | WARN | «A les carpetes de l’expedient només s’hi desa text UTF-8.» (`portal/serveix.py:1094` (`DAD-400-UTF8`)) | `T-F04-03` |
| `DAD-500` | 500 | No se puede escribir, quitar o vaciar | Nada (escritura atómica); segundo registro de auditoría con el fallo | ERROR | «El servidor no ha pogut escriure a les carpetes de l’expedient.» (`portal/serveix.py:1151-1156` (`DAD-500`)) | `T-F04-03` |
| `AUD-500` | 500 | No se puede escribir el registro de auditoría: la acción **no se hace** | Nada; línea `AUD-500` por la salida de errores | ERROR | «No s’ha pogut registrar l’acció i no s’ha fet.» (`portal/serveix.py:1145` (`AUD-500`)) | `T-002` |
| `LIM-429` | 429 | Más escrituras por minuto de las permitidas desde una dirección, o una credencial no válida tras 10 en 5 minutos; lleva `Retry-After` | Nada; no se audita | WARN | «Massa peticions seguides. Torna-ho a provar d’aquí a una estona.» (`portal/serveix.py:974-981` (`LIM-429`)) | `T-003` |
| `SAL-405` | 405 | `PUT` o `DELETE` sobre `/salut`; lleva `Allow: GET, HEAD` | Nada | WARN | «Aquesta ruta només es pot llegir.» (`portal/serveix.py:1113` (`Aquesta ruta només es pot llegir.`)) | `T-F04-03` |
| `MTR-405` | 405 | `PUT` o `DELETE` sobre `/metriques`; lleva `Allow: GET, HEAD` | Nada | WARN | Igual que `SAL-405` | `T-001` |
| `SAL-503` | 503 | `/salut` cuando no se puede escribir en la carpeta de datos | — | ERROR | «El servidor no pot desar l’expedient.» (`portal/serveix.py:1023` (`SAL-503`)) | `T-F04-03`; comprobación de escritura `T-009` |
| `MET-501` | 501 | Método distinto de `GET`, `HEAD`, `PUT`, `DELETE` | Nada | WARN | «Aquest servidor no admet aquest mètode.» (`portal/serveix.py:869` (`MET-501`)) | `T-F04-03` |
| `PET-400`, `PET-414`, `PET-431`, `PET-505` | 400, 414, 431, 505 | La capa HTTP rechaza la petición antes de llegar a una ruta: línea mal formada, `Content-Length` o dirección ilegibles, dirección demasiado larga, cabeceras demasiado grandes, versión no admitida | Nada | WARN | «El servidor no ha pogut llegir la petició.» (`portal/serveix.py:874` (`El servidor no ha pogut llegir la petició.`)) | `T-F04-03`; casos ilegibles `T-009` |
| `PET-408` | 408 | La petición no llega entera en 30 s (cabeceras o cuerpo) | Nada | WARN | «La petició ha trigat massa a arribar.» (`portal/serveix.py:872` (`PET-408`)). El diseño de I01 proponía otro texto: `Q-084` | `T-003`, `T-011` |
| `INT-500` | 500 | Error interno inesperado | La escritura sigue siendo atómica | ERROR | «El servidor ha tingut un error intern.» (`portal/serveix.py:944` (`El servidor ha tingut un error intern.`)) | `T-F04-03` |
| `ENG-001` | — (no es HTTP) | El servicio no arranca: falta el sitio; solo hay una de las dos variables de acceso o el usuario tiene dos puntos; `PORT`, `CEDIAL_NIVELL` o `CEDIAL_ESCRIPTURES_PER_MINUT` no son válidos; no se puede escribir en la carpeta de datos; la auditoría no se puede continuar. Línea por la salida de errores; el proceso termina con código 2 | — | ERROR | — | `portal/serveix.py:198` (`NO_ENGEGA = 'ENG-001'`), `portal/serveix.py:1221-1228` (`return 2`) |
| `REG-001` | — (no es HTTP) | Una línea del log no se ha podido escribir: va por la salida de errores y suma a `cedial_errors_registre_total{desti="log"}`. No detiene la petición | — | ERROR | — | `portal/serveix.py:200` (`NO_ESCRIU = 'REG-001'`), `portal/serveix.py:323-341` (`error_code=NO_ESCRIU`) (`T-002`); prueba en `tests/test_auditoria.py:338` (`REG-001`) |

Reglas del catálogo:

1. Un código no cambia de significado. Un error nuevo recibe un código nuevo y entra en esta tabla y en `openapi.yaml` en la misma tarea.
2. Toda respuesta con estado ≥ 400 lleva exactamente un código; ninguna respuesta correcta lleva `X-Error-Code`.
3. `AUD-500` es una decisión del diseño de I01 (RF-029): se rechaza la acción. Una credencial fallida que no puede auditarse se responde igualmente con `401`, y el fallo queda en la salida de errores y en `cedial_errors_registre_total{desti="auditoria"}` (`portal/serveix.py:989-991` (`suppress(auditoria.ErrorAuditoria)`)).

## 6. Límite de peticiones (I01, `T-003`; configurable, `T-013`)

El límite no tiene requisito en el resumen: ni RF-029 ni RNF-004 lo contienen (`Q-026`, `Q-042`). Todas las partes de la base lo describen igual: existe, lo construyó `T-003`, y su requisito está pendiente de esas dos preguntas.

| Regla | Valor | Respuesta | Fuente |
|---|---|---|---|
| Escrituras (`PUT` y `DELETE`, cualquier ruta salvo `/salut` y `/metriques`) por dirección | 300 por minuto, ventana deslizante; configurable con `CEDIAL_ESCRIPTURES_PER_MINUT` (1 a 100 000) | `429`, `LIM-429`, `Retry-After` | `portal/serveix.py:208` (`LIMIT_ESCRIPTURES = (300, 60)`), `portal/serveix.py:717-724` (`def limits_de`) |
| Credenciales no válidas por dirección | Tras 10 en 5 minutos, las peticiones con credencial no válida reciben `429` hasta que la ventana deja pasar otra | `429`, `LIM-429`, `Retry-After` | `portal/serveix.py:209` (`LIMIT_ENTRADES = (10, 300)`), `portal/serveix.py:983-988` (`entrades.passa`) |
| `/salut` y `/metriques` | Las escrituras sobre ellas no cuentan (responden `405` antes) | — | `portal/serveix.py:1111-1113` (`NOMES_LECTURA`) |

Precisiones:

- **Dirección** es la del extremo de la conexión que ve el proceso; no se lee `X-Forwarded-For`. Detrás del proxy todas las personas pueden compartir dirección, y entonces el límite es global (`Q-022`).
- Lo que se rechaza no se cuenta: insistir no alarga la espera (`portal/serveix.py:370-386` (`def passa`)).
- **La credencial correcta pasa también durante el bloqueo.** El bloqueo frena, no impide, la fuerza bruta; la defensa es la longitud de la contraseña (RS-03) y la alerta AL-09 (`Q-023`).
- **Tabla acotada a 10 000 direcciones.** Cuando se llena, se olvidan primero las direcciones cuya última petición ya ha salido de la ventana y, si no basta, las que hace más tiempo que no se ven; la que se está mirando nunca (`portal/serveix.py:388-399` (`def fa_lloc`)).
- El estado es del proceso: se pierde al reiniciar (hay una sola instancia).
- El servicio no dice al arrancar qué límite está en vigor (`Q-086`).

Valor por defecto: una evaluación completa guarda 76 ficheros; 300 por minuto deja margen a unas cuatro evaluaciones completas por minuto detrás de una misma dirección (`.env.example`; medida en `docs/logs/T-007_20261214-2332.md:11` (`76 escrituras`)). Subirlo en el entorno de validación: `Q-070`.

## 7. Correlación

| Cabecera | Sentido | Regla | Fuente |
|---|---|---|---|
| `traceparent` | Entrada | Si es válida (W3C Trace Context), su traza de 32 dígitos hexadecimales es el `trace_id` y, si no llega otro, el `correlation_id` | `portal/serveix.py:172` (`TRACA = re.compile`), `portal/serveix.py:826-828` (`traceparent`) |
| `X-Correlation-ID` | Entrada | Se acepta si cumple `[A-Za-z0-9._-]{8,64}`; si no, se ignora | `portal/serveix.py:170` (`IDENTIFICADOR`), `portal/serveix.py:829-831` (`IDENTIFICADOR.fullmatch`) |
| `X-Correlation-ID` | Salida | Siempre, también en los errores; sin ninguna de las dos de entrada, un identificador nuevo | `portal/serveix.py:800` (`secrets.token_hex(16)`), `portal/serveix.py:852` (`CORRELACIO`) |

Un valor que no cumple el patrón no se copia al log ni a la respuesta.

## 8. Cabeceras, caché y compresión

- **En todas las respuestas, también las de error** (`portal/serveix.py:155-162` (`CAPCALERES = {`); `tests/test_desplegament.py:173` (`test_every_answer_forbids_loading_or_sending_anything_elsewhere`)): `Cache-Control: no-cache`, `Content-Security-Policy` (`portal/serveix.py:140-153` (`POLITICA`)), `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-Robots-Tag: noindex, nofollow`. El servidor se presenta como `CEDIAL`, sin versión de Python (`portal/serveix.py:769-770` (`server_version = 'CEDIAL'`)).
- **Sitio:** `ETag` con la huella del fichero y `304` si el cliente ya lo tiene; gzip si el cliente lo acepta, con `Vary: Accept-Encoding` (`portal/serveix.py:1049-1063` (`If-None-Match`)).
- **Carpetas:** gzip si el cliente lo acepta y el cuerpo pasa de 1024 bytes; sin `ETag` (`portal/serveix.py:1076-1079` (`len(cos) > 1024`)).
- **Tipos:** cada extensión tiene su tipo exacto (`portal/serveix.py:120-133` (`TIPUS = {`)).
- **Sin CORS:** no se emite ninguna cabecera `Access-Control-*`. `/dades/expedient.js` es un script y un sitio ajeno podría incluirlo con `<script>`; qué protección aplica: `Q-094`.
- **Métricas:** `text/plain; version=0.0.4; charset=utf-8` (`portal/serveix.py:233` (`TIPUS_METRIQUES`)).

## 9. Paginación, filtros y ordenación

`N/A` propuesto. No hay colecciones: el estado del expediente es un conjunto fijo de, como máximo, 87 ficheros (ADR-012) que se devuelve entero en `GET /dades/expedient.js`. Si resulta demasiado costoso en el entorno desplegado (`Q-071`), las páginas pueden pedir los ficheros de uno en uno, que ya es posible.

## 10. Versionado y compatibilidad

- Las rutas no llevan versión. El formato del estado sí: `cedial-carpetes-1.0` (`portal/serveix.py:106` (`FORMAT_CARPETES`)), y las páginas lo comprueban (`motor/expedient.js:262` (`dades.format === CARPETES`)).
- `info.version` sigue versionado semántico: tercer número, correcciones del documento; segundo, rutas, cabeceras o códigos nuevos; primero, cambio incompatible. Pasa de 1.0.0 a 1.1.0 en esta ejecución porque declara respuestas y códigos que el documento anterior no tenía.
- Compatible: añadir una ruta, una cabecera, un código o un campo al estado. Incompatible: quitar o renombrar rutas o ficheros de la lista, cambiar el cuerpo de un `200` o el significado de un código (`docs/specs/modelo_datos.md` §7).
- Las páginas y el servidor se despliegan juntos, desde el mismo commit.

## 11. Interfaces que no son HTTP

| Orden | Entrada | Salida y código de salida | Fuente |
|---|---|---|---|
| `python -m motor_cedial <entrada> --modul <Mnn> --sortida <carpeta>` | JSON, módulo y carpeta nueva | `entrada.json`, `resultat.json`, `informe.md` y dos líneas; 2 ante una entrada inválida o un paquete alterado (RF-020) | `motor_cedial/__main__.py:144-164` (`def main`) |
| `python portal/serveix.py [--lloc] [--dades] [--adreca] [--port]` | Variables de entorno (`docs/specs/modelo_datos.md` §4) | 2 con `ENG-001` si no puede arrancar | `portal/serveix.py:1197-1228` (`NO_ENGEGA`) |
| `python portal/construeix.py [--sortida] [--versio] [--sense-motor] [--pyodide]` | El repositorio | El sitio en `_site/` (RF-024) | `portal/construeix.py:245` (`def main`) |
| `python portal/obte_pyodide.py [--arxiu]` | El `lock` | Distinto de 0 si la descarga o la verificación fallan | `portal/obte_pyodide.py:128` (`def main`) |
| `python portal/copia.py desa\|comprova\|restaura …` | Dirección o carpeta; credencial por variables de entorno | 0 bien; 1 copia incorrecta u operación fallida; 2 orden que no puede empezar (RF-030, `T-004`) | `portal/copia.py:36-39` (`Acaba amb 0`) |
| `python portal/fum.py <dirección> [--escriu] [--exigeix-moduls N]` | Dirección; credencial por variables de entorno | Una línea por comprobación; 0 si ninguna falla, 1 si alguna falla, 2 argumentos o variables incorrectos (RF-031, `T-005`) | `portal/fum.py:13-14` (`Acaba amb 0`) |
| `python portal/auditoria.py verifica <carpeta de datos>` | La carpeta de datos | Registros y última huella; 0 íntegra, 1 no (RF-029, `T-002`) | `portal/auditoria.py:218-232` (`def main`) |

## 12. Cómo se ha validado `openapi.yaml`

En esta ejecución, con `openapi-spec-validator` (validador de OpenAPI 3.0 y 3.1) instalado en un entorno virtual fuera del proyecto, que no es una dependencia del repositorio (`Q-064`):

```
python -m openapi_spec_validator docs/specs/api/openapi.yaml
docs/specs/api/openapi.yaml: OK
```

El fichero se generó desde un guion de la tarea que no forma parte del repositorio (y la tercera ejecución añadió a mano las seis declaraciones de `404` de §1); la salida y la comprobación estructural (49 operaciones con `operationId` único, ningún componente sin usar, los 20 códigos de `ERRORS` presentes en alguna respuesta, ninguna respuesta a `HEAD` con cuerpo salvo los rechazos `PET-*` de §4) están en el log `docs/logs/T-F02-01_*` de esta ejecución. Dónde se valida de forma permanente (CI u otra herramienta) es `Q-064`.
