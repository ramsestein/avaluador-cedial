# API del servidor — convenciones y catálogo de errores

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, petición `P-001`).
> **Contrato:** `docs/specs/api/openapi.yaml` (OpenAPI 3.0.3). Este documento explica las convenciones y contiene el catálogo de códigos de error.
> **Citas:** comprobadas el 2026-12-14 contra el commit `73e21de` (`git show 73e21de:portal/serveix.py`). Después de ese commit, `T-F04-03` (`e697edf`) y `T-001` (`77d3cf3`) han construido parte de lo que aquí figura como «a construir»; las citas de líneas siguen refiriéndose a `73e21de`.

## 1. Qué API es

La única API del sistema es la del servidor de la aplicación, `portal/serveix.py`. La usan las páginas del propio sitio, la plataforma (salud) y, a construir, las órdenes de operación. No es una API pública para terceros. El motor no tiene API HTTP: se ejecuta en el navegador o por línea de órdenes (§11).

| Recurso | Ruta | Métodos | Estado |
|---|---|---|---|
| Salud | `/salut` | `GET`, `HEAD` | Existente (`portal/serveix.py:313-314`); el `503`, a construir en `T-F04-03` |
| Sitio construido | `/` y cualquier ruta de un fichero del sitio | `GET`, `HEAD` | Existente (`portal/serveix.py:311-342`) |
| Estado del expediente | `/dades/expedient.js` | `GET`, `HEAD` | Existente (`portal/serveix.py:344-359`) |
| Fichero del expediente | `/dades/{carpeta}/{fitxer}` | `GET`, `HEAD`, `PUT`, `DELETE` | Existente (`portal/serveix.py:344-397`) |
| Todas las carpetas | `/dades/` | `DELETE` | Existente (`portal/serveix.py:374-383`) |
| Métricas | `/metriques` | `GET`, `HEAD` | **A construir** en `T-001` (I01): no existe en `73e21de`; implementada después, en `77d3cf3` |

## 2. Métodos e idempotencia

- `GET` y `HEAD` no cambian nada. `HEAD` responde como `GET`, sin cuerpo (`portal/serveix.py:265-269`).
- `PUT` sustituye el fichero entero; `DELETE` quita un fichero o los vacía todos. Los dos son idempotentes: repetir la petición deja el mismo estado. Quitar un fichero que no existe responde `200` (`portal/serveix.py:193-195`).
- No hay `POST`, `PATCH` ni `OPTIONS`: cualquier otro método responde `501` (`tests/test_desplegament.py:435-436`).
- En `PUT` y `DELETE` el servidor lee el cuerpo antes de responder y cierra la conexión después (`portal/serveix.py:363-369`).
- Orden de las comprobaciones de un `PUT` (`portal/serveix.py:370-395`): salud (405) → credencial (401) → ruta de la lista (404) → `Content-Length` (411) → tamaño (413) → cuerpo completo (400) → UTF-8 (400) → escritura. A construir: el límite de peticiones (429) se comprueba justo después de la credencial.

## 3. Autenticación y autorización por recurso

| Recurso | Sin credencial configurada | Con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` |
|---|---|---|
| `/salut` | Abierto | Abierto (lo necesita la plataforma) |
| Sitio | Abierto | Autenticación básica |
| `/dades/…` (leer, guardar, quitar, vaciar) | Abierto | Autenticación básica |
| `/metriques` (a construir) | Abierto | Autenticación básica |

- Hay una sola credencial, compartida. No hay perfiles ni permisos por recurso: quien se autentica puede hacer todo (ADR-006).
- Una petición sin credencial válida recibe `401` con `WWW-Authenticate: Basic realm="Avaluador CEDIAL", charset="UTF-8"` (`portal/serveix.py:296-302`).
- La comparación es en tiempo constante (`portal/serveix.py:304-309`).
- La autorización sobre **qué** se puede escribir es la lista cerrada de `carpeta/fichero` (`portal/serveix.py:172-177`; RN-014).

## 4. Formato de error normalizado

Toda respuesta de error tiene la misma forma:

| Parte | Contenido | Estado |
|---|---|---|
| Estado HTTP | El de la tabla del catálogo | Existente |
| Cabecera `X-Error-Code` | Un código del catálogo (§5). El mismo valor queda en el campo `error_code` del log | **A construir** en `T-F04-03` |
| Cabecera `X-Correlation-ID` | El identificador de la petición (§7) | **A construir** en `T-F04-03` |
| Cuerpo | `text/plain; charset=utf-8`: una frase en catalán acabada en salto de línea, sin rutas del servidor, trazas ni textos del sistema | Existente, salvo el `500` de escritura, que hoy añade el texto del error del sistema (`portal/serveix.py:397`); se corrige en `T-F04-03` |
| Cabeceras de seguridad | Las de todas las respuestas (§8) | Existente (`portal/serveix.py:277-280`) |

**Por qué el cuerpo es texto y no JSON.** Las páginas muestran el cuerpo tal cual a la persona cuando un guardado falla (`motor/expedient.js:186-194`). El código para máquinas va en la cabecera, de modo que el contrato con las páginas existentes no cambia.

**Qué no dice nunca un error:** la ruta de la carpeta de datos, el texto de una excepción, nombres de ficheros internos ni si la credencial falló por el usuario o por la contraseña. El detalle interno va solo al log, en el campo `detail`.

## 5. Catálogo de códigos de error

Formato del código: `<ámbito>-<estado HTTP>[-<variante>]`. Ámbitos: `AUT` acceso, `LLOC` sitio, `DAD` carpetas del expediente, `SAL` salud, `MET` método, `PET` capa HTTP, `INT` interno, `LIM` límite, `AUD` auditoría, `ENG` arranque.

El nivel del log es el de esta tabla, no el que se deduciría del estado HTTP.

| Código | HTTP | Cuándo | Qué se guarda | Nivel | Cuerpo (catalán) | Lo construye |
|---|---|---|---|---|---|---|
| `AUT-401` | 401 | Falta la credencial o no es válida | Nada | WARN | «Cal l’usuari i la contrasenya que t’han donat amb l’adreça.» | Estado existente; código en `T-F04-03` |
| `LLOC-404` | 404 | La ruta no es un fichero del sitio construido | — | WARN | «Aquesta pàgina no existeix.» | Estado existente; código en `T-F04-03` |
| `DAD-404` | 404 | Leer: la ruta no es de la lista cerrada o el fichero no existe todavía. Guardar o quitar: la ruta no es de la lista | Nada | WARN | «Aquest fitxer no és a les carpetes de l’expedient.» / «Aquí no s’hi pot desar res: no és cap fitxer de les carpetes de l’expedient.» | Estado existente; código en `T-F04-03` |
| `DAD-411` | 411 | `PUT` sin `Content-Length` numérico | Nada | WARN | «Cal dir la mida del fitxer.» | Estado existente; código en `T-F04-03` |
| `DAD-413` | 413 | `PUT` de más de 1 MiB; el cuerpo no se lee | Nada | WARN | «El fitxer és massa gran: el límit és de 1024 kB.» | Estado existente; código en `T-F04-03` |
| `DAD-400-INCOMPLET` | 400 | El cuerpo recibido es más corto que `Content-Length` | Nada | WARN | «El fitxer no ha arribat sencer.» | Estado existente; código en `T-F04-03` |
| `DAD-400-UTF8` | 400 | El cuerpo no es texto UTF-8 | Nada | WARN | «A les carpetes de l’expedient només s’hi desa text UTF-8.» | Estado existente; código en `T-F04-03` |
| `DAD-500` | 500 | El servidor no puede escribir, quitar o vaciar | Nada (escritura atómica) | ERROR | «El servidor no ha pogut escriure a les carpetes de l’expedient.», sin el texto del sistema | Estado existente; código y cuerpo sin detalle en `T-F04-03` |
| `SAL-405` | 405 | `PUT` o `DELETE` sobre `/salut`; lleva `Allow: GET, HEAD` | Nada | WARN | «Aquesta ruta només es pot llegir.» | Estado existente; código en `T-F04-03` |
| `MTR-405` | 405 | `PUT` o `DELETE` sobre `/metriques`; lleva `Allow: GET, HEAD` | Nada | WARN | «Aquesta ruta només es pot llegir.» | `T-001` (I01) |
| `SAL-503` | 503 | `/salut` cuando no se puede escribir en las carpetas del expediente | — | ERROR | Sin rutas internas | `T-F04-03` |
| `MET-501` | 501 | Método distinto de `GET`, `HEAD`, `PUT`, `DELETE` | Nada | WARN | El de la biblioteca estándar | Estado existente; código en `T-F04-03` |
| `PET-400`, `PET-414`, `PET-431`, `PET-505` | 400, 414, 431, 505 | La capa HTTP rechaza la petición antes de llegar a una ruta: línea de petición mal formada, dirección demasiado larga, cabeceras demasiado grandes, versión de HTTP no admitida | Nada | WARN | El de la biblioteca estándar | `T-F04-03` |
| `PET-408` | 408 | La petición no llega entera en 30 s (cabeceras o cuerpo a medias); se cierra la conexión | Nada | WARN | Propuesto: «La petició no ha arribat sencera.» | `T-003` (I01) |
| `INT-500` | 500 | Error interno inesperado | Depende de dónde ocurra; la escritura de ficheros sigue siendo atómica | ERROR | Sin nada interno; el detalle va al log (`detail`) | `T-F04-03` |
| `ENG-001` | — (no es HTTP) | El servicio no arranca: falta el sitio, solo hay una de las dos variables de acceso, `PORT` o `CEDIAL_NIVELL` no son válidos, o no se puede escribir en la carpeta de datos. Sale por la salida de errores y el proceso termina con código 2 | — | ERROR | — | Los motivos existen (`portal/serveix.py:415-437`); el código, en `T-F04-03` |
| `LIM-429` | 429 | Más de 300 escrituras por minuto desde una dirección, o intento con credencial no válida tras 10 fallos en 5 minutos; lleva `Retry-After` | Nada | WARN | Propuesto: «Massa peticions seguides. Torna-ho a provar d’aquí a una estona.» | `T-003` (I01) |
| `AUD-500` | 500 | No se puede dejar el registro de auditoría de una acción sensible: la acción **no se hace** | Nada | ERROR | Propuesto: «No s’ha pogut registrar l’acció i no s’ha fet.» | `T-002` (I01) |

Reglas del catálogo:

1. Un código no cambia de significado. Un error nuevo recibe un código nuevo y entra en esta tabla y en `openapi.yaml` en la misma tarea.
2. Toda respuesta con estado ≥ 400 lleva exactamente un código; ninguna respuesta correcta lleva `X-Error-Code`.
3. `AUD-500` es una decisión de este diseño, pedida por RF-029 («qué se hace con una acción sensible que no puede auditarse lo fija el diseño de I01»): se rechaza la acción. Una autenticación fallida que no puede auditarse se responde igualmente con `401` y el fallo queda en la salida de errores y en una métrica.

## 6. Límite de peticiones (a construir en `T-003`)

| Regla | Valor | Respuesta |
|---|---|---|
| Escrituras (`PUT` y `DELETE` bajo `/dades/`) por dirección de cliente | 300 por minuto, ventana deslizante | `429`, `LIM-429`, `Retry-After` con los segundos que faltan |
| Autenticaciones fallidas por dirección de cliente | Tras 10 en 5 minutos, las peticiones con una credencial no válida reciben `429` hasta que acaba la ventana | `429`, `LIM-429`, `Retry-After` |
| `/salut` | Nunca se limita | — |

Precisiones:

- **Cuenta como autenticación fallida** una petición que trae la cabecera `Authorization` y no es válida. La primera petición de un navegador, sin cabecera, recibe `401` (hace falta para que pida la contraseña) y no cuenta.
- **Dirección de cliente** es la del extremo de la conexión que ve el proceso. No se lee `X-Forwarded-For` (se puede falsificar). **Limitación:** detrás del proxy de la plataforma todas las personas pueden compartir dirección, y entonces el límite es global (`Q-022`).
- **Limitación conocida:** una petición con la credencial correcta pasa también durante el bloqueo. El bloqueo no impide por sí solo un ataque de fuerza bruta; deja constancia (métrica y auditoría) y reduce el ruido. La defensa real es la longitud de la contraseña (requisito RS-03 del modelo de amenazas) y la alerta de fallos de autenticación (`Q-023`).
- La tabla de direcciones está acotada (como máximo 10 000 entradas; se descartan las más antiguas) para que no sea ella misma una vía de agotamiento de memoria.
- El estado es del proceso: se pierde al reiniciar y no se comparte entre instancias (hay una sola, RNF-003).

Justificación del valor: una evaluación completa del expediente guarda 76 ficheros (19 módulos × 4); 300 por minuto deja margen a varias personas detrás de una misma dirección y corta un bucle descontrolado.

## 7. Correlación (a construir en `T-F04-03`)

| Cabecera | Sentido | Regla |
|---|---|---|
| `traceparent` | Entrada | Si llega y es válida (W3C Trace Context), su identificador de traza de 32 dígitos hexadecimales es el `trace_id` del log; si no, el servidor genera uno |
| `X-Correlation-ID` | Entrada | Se acepta si cumple `^[A-Za-z0-9._-]{8,64}$`; si no, el `correlation_id` es igual al `trace_id` |
| `X-Correlation-ID` | Salida | Se devuelve siempre, también en los errores |

Un valor que no cumple el patrón no se copia al log ni a la respuesta: así no puede inyectar líneas ni marcas en el registro.

## 8. Cabeceras, caché y compresión

- **En todas las respuestas, también las de error** (`portal/serveix.py:117-124`, `:277-280`; `tests/test_desplegament.py:170`): `Cache-Control: no-cache`, `Content-Security-Policy` (`portal/serveix.py:102-115`), `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-Robots-Tag: noindex, nofollow`.
- **Sitio:** `ETag` con la huella del fichero y `304` si el cliente ya lo tiene (`portal/serveix.py:328-339`); gzip si el cliente lo acepta, con `Vary: Accept-Encoding` (`portal/serveix.py:98`, `:250-257`).
- **Carpetas:** gzip si el cliente lo acepta y el cuerpo pasa de 1024 bytes (`portal/serveix.py:355-358`). Sin `ETag`.
- **Tipos:** cada extensión tiene su tipo exacto (`portal/serveix.py:82-96`); los ficheros de texto llevan `charset=utf-8`.
- **Sin CORS:** no se emite ninguna cabecera `Access-Control-*`; la API solo se usa desde el propio origen.

## 9. Paginación, filtros y ordenación

`N/A`. No hay colecciones: el estado del expediente es un conjunto fijo de, como máximo, 79 ficheros que se devuelve entero en `GET /dades/expedient.js`. Si la prueba de carga de `T-007` muestra que esa respuesta es demasiado costosa, la alternativa es que las páginas pidan los ficheros de uno en uno, que ya es posible.

## 10. Versionado y compatibilidad

- Las rutas no llevan versión. El formato del estado sí: `format: cedial-carpetes-1.0` (`portal/serveix.py:68`), y las páginas lo comprueban antes de usar las carpetas (`motor/expedient.js:260-262`).
- `info.version` de `openapi.yaml` es `1.0.0` y sigue versionado semántico: sube el tercer número con correcciones del documento, el segundo al añadir rutas, cabeceras o códigos, y el primero con un cambio incompatible.
- Compatible: añadir una ruta, una cabecera de respuesta, un código de error o un campo al estado. Incompatible: quitar o renombrar rutas o ficheros de la lista cerrada, cambiar el cuerpo de un `200` o el significado de un código. Un cambio incompatible exige subir la versión del formato y decidir qué pasa con lo guardado (`docs/specs/modelo_datos.md` §7).
- Las páginas y el servidor se despliegan juntos, desde el mismo commit: no hay clientes antiguos que mantener.

## 11. Interfaces que no son HTTP

| Orden | Entrada | Salida y código de salida | Estado |
|---|---|---|---|
| `python -m motor_cedial <entrada> --modul <Mnn> --sortida <carpeta>` | Fichero JSON, módulo (`M05` por defecto) y una carpeta de salida nueva | Escribe `entrada.json`, `resultat.json`, `informe.md` y dos líneas en pantalla; 0 si va bien, 2 ante una entrada inválida, un paquete alterado o una carpeta que ya existe (`motor_cedial/__main__.py:144-165`) | Existente (RF-020) |
| `python portal/serveix.py [--lloc] [--dades] [--adreca] [--port]` | Variables de entorno | 2 si no puede arrancar (`portal/serveix.py:415-437`) | Existente |
| `python portal/construeix.py [--sortida] [--versio] [--sense-motor] [--pyodide]` | El repositorio | El sitio en `_site/` (`portal/construeix.py:245-276`) | Existente (RF-024) |
| `python portal/obte_pyodide.py [--arxiu]` | El `lock` | 2 si la descarga o la verificación fallan (`portal/obte_pyodide.py:128-144`) | Existente |
| `python portal/copia.py desa\|restaura\|comprova …` | Dirección o carpeta; credencial por variables de entorno | 0 si va bien; 1 si la copia no coincide con su manifiesto o la operación falla; 2 si los argumentos no son válidos | **A construir** en `T-004` (RF-030) |
| `python portal/fum.py <dirección> [--escriu]` | Dirección; credencial por variables de entorno | Una línea por comprobación; 0 si todas pasan, 1 si alguna falla, 2 si los argumentos no son válidos | **A construir** en `T-005` (RF-031) |
| `python portal/auditoria.py verifica <carpeta de datos>` | La carpeta de datos | Número de registros y última huella; 0 si la cadena es íntegra, 1 si hay un registro alterado, quitado o reordenado | **A construir** en `T-002` (RF-029) |

## 12. Cómo se ha validado `openapi.yaml`

No había ningún parser YAML disponible (`python -c "import yaml"` falla en los dos intérpretes del equipo; `node` tampoco trae uno). El fichero se ha generado desde un diccionario de Python en un subconjunto de YAML (mapas y listas en bloque; cadenas con la sintaxis de JSON) y se ha vuelto a leer con un lector independiente de ese subconjunto: lo leído es igual a lo emitido, no hay claves repetidas ni tabuladores, todas las referencias `$ref` se resuelven, cada operación tiene `operationId` único y respuestas, los parámetros de ruta coinciden con la ruta y todos los códigos usados están en el catálogo. **No se ha pasado un validador de OpenAPI estándar:** queda pendiente para el CI (`T-F04-04`), que puede hacerlo sin añadir dependencias a la aplicación.
