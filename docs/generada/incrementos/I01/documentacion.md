# Documentación del incremento I01

> **Estado:** propuesto, pendiente de revisión del responsable técnico. Nada de lo que sigue está aprobado. Los estados son `PASS`, `FAIL`, `PENDING` o `N/A`.
> **Lo escribe:** `T-I01-08` (petición `P-001`), control `CT-26`.
> **Commit descrito (código congelado):** `5c089f8`; último commit que cambió código o flujos, `44207d0`. Toda cita `ruta:línea` es **@ `5c089f8`**.
> **Fuentes:** el código, `docs/specs/incrementos/I01/` (alcance, diseño funcional y técnico), `docs/specs/observabilidad.md`, `docs/specs/api/openapi.yaml`, `docs/RESUMEN_PROYECTO.md`, los logs `docs/logs/T-0nn_*.md` y los dictámenes. Lo que no se ha encontrado en ellos se escribe «No encontrado en el código ni en specs».
> **Qué es el despliegue:** un entorno de validación con datos ficticios (`ADR-009`). No hay producción. Las reglas del motor están pendientes de aprobación jurídica; el servicio no se usa con expedientes reales.
> **Qué no es este documento:** no describe nada que no esté en el código. No se ha ejecutado ningún flujo de GitHub Actions ni se ha desplegado en Sliplane: lo que depende de ellos se dice como «sin verificar».

## 1. Qué cambia el incremento

I01 verifica `RF-001 … RF-028` (heredados) y construye `RF-029` (log, métricas y auditoría), `RF-030` (copia y restauración) y `RF-031` (prueba de humo), con catorce tareas de implementación (`T-001` … `T-014`; `T-009` … `T-014` son de corrección). El log estructurado, la correlación, los códigos de error y la salud ampliada son de la tarea base `T-F04-03`, no de I01 (`docs/specs/incrementos/I01/alcance.md` §1 y §3).

| Tarea | Qué añade o cambia | Dónde (`ruta:línea`) |
|---|---|---|
| `T-001` | Ruta `GET /metriques` con métricas en formato de texto de Prometheus | `portal/serveix.py:402-531`, `:1013-1017` |
| `T-002` | Auditoría de cuatro acciones, cadena de huellas y orden `verifica` | `portal/auditoria.py:1-232`, `portal/serveix.py:1097-1158` |
| `T-003` | Límite de escrituras y de credenciales no válidas; tiempo máximo; sin otro origen | `portal/serveix.py:208-209`, `:357-399` |
| `T-004` | `portal/copia.py`: `desa`, `comprova`, `restaura` | `portal/copia.py:1-616` |
| `T-005` | `portal/fum.py`: prueba de humo de un despliegue; paso del CI y flujo «Verifica el desplegament» | `portal/fum.py:1-606`, `.github/workflows/qualitat.yml:91-92`, `.github/workflows/desplegament.yml` |
| `T-006`, `T-012` | Accesibilidad de las páginas (nombre en controles, también los que crea el JavaScript) | `tests/test_accessibilitat.py`, `motor/index.html:96`, `revisor/index.html:73` |
| `T-007` | Guion de rendimiento fuera de la batería | `tests/performance/carrega.py` |
| `T-008` | Pruebas de M11 y M12 hasta el 100 % | `tests/test_m11.py`, `tests/test_m12.py` |
| `T-009` | Longitud mal formada, salud que prueba la escritura, topes en el log | `portal/serveix.py:221`, `:226-228`, `:230`, `:569-590` |
| `T-010` | Puerta de calidad que no falla abierta; acciones fijadas por huella | `scripts/qualitat.py`, `.github/workflows/*.yml` |
| `T-011` | Tope total de 30 s para recibir una petición; respuesta en trozos | `portal/serveix.py:214-218`, `:737-764` |
| `T-013` | Cola de escucha de 128; límite de escrituras fijable con `CEDIAL_ESCRIPTURES_PER_MINUT` | `portal/serveix.py:717-724`, `:1165` |
| `T-014` | Los ficheros del motor se piden con la credencial de la página | `motor/treballador.mjs:16`, `motor/index.html:381` |

## 2. Endpoints

El servidor es `portal/serveix.py`. Estas son las rutas, **solo las que I01 añade o cambia**; el resto (páginas del sitio, `GET /dades/expedient.js`, `GET/PUT/DELETE /dades/CARPETA/FITXER`, `DELETE /dades/`) es de la base y está en `docs/specs/api/openapi.yaml`.

| Método y ruta | Credencial | Respuestas | Cita |
|---|---|---|---|
| `GET /metriques` (y `HEAD`) | **Sí**, si el servicio la tiene configurada; sin credencial configurada, abierta | `200` con las métricas de §7 en texto plano; `401` `AUT-401`; `429` `LIM-429` con `Retry-After`; `405` `MTR-405` para cualquier método que no sea de lectura | `portal/serveix.py:1013-1017`, `:200-204`; `docs/specs/api/openapi.yaml:96-129` |
| `GET /salut` | No | `200` «ok»; **`503` `SAL-503`** si el servidor no puede escribir en las carpetas del expediente (desde `T-009` lo comprueba escribiendo `.prova`, que vale 5 s); `405` `SAL-405` | `portal/serveix.py:1019-1024`, `:226-228`, `:569-590` |
| `PUT /dades/CARPETA/FITXER` | Sí | `200` «desat»; `401`; `404` `DAD-404` fuera de la lista cerrada; `411` `DAD-411` sin longitud; `413` `DAD-413` más de 1 MiB; `400` `DAD-400-INCOMPLET` y `DAD-400-UTF8`; `408` `PET-408`; **`429` `LIM-429`** por más de 300 escrituras en 60 s desde una dirección; **`500` `AUD-500`** si la acción no se puede anotar en la auditoría (no se hace); `500` `DAD-500` si el sistema no deja escribir | `portal/serveix.py:1097-1158`, `:1082-1096` |
| `DELETE /dades/CARPETA/FITXER` y `DELETE /dades/` | Sí | `200` «tret»; mismos errores que `PUT`, salvo los del cuerpo | `portal/serveix.py:1097-1158` |
| Cualquier ruta con credencial inválida | — | **`429` `LIM-429`** con `Retry-After` tras 10 credenciales no válidas en 300 s desde una dirección; la credencial correcta sigue entrando | `portal/serveix.py:209`, `:974-1011` |
| Cualquier petición con longitud mal formada | — | **`400` `PET-400`**, con cualquier método, y se cierra la conexión | `portal/serveix.py:221`, `:834-845` |
| Cualquier petición que no llega entera en 30 s | — | **`408` `PET-408`** (cabeceras y cuerpo juntos) | `portal/serveix.py:214-218`, `:737-764` |

**Catálogo de errores** (`ERRORS`, 20 códigos de respuesta; `portal/serveix.py:175-196`), ordenado por nivel de log: `WARN` para `AUT-401`, `LLOC-404`, `DAD-404`, `DAD-411`, `DAD-413`, `DAD-400-INCOMPLET`, `DAD-400-UTF8`, `LIM-429`, `SAL-405`, `MTR-405`, `MET-501`, `PET-400`, `PET-408`, `PET-414`, `PET-431`, `PET-505`; `ERROR` para `DAD-500`, `AUD-500`, `SAL-503`, `INT-500`. Los nuevos de I01 son `AUD-500`, `LIM-429`, `MTR-405` y `PET-408`; el texto de `PET-408` es una propuesta de la tarea que no coincide con el catálogo base (`Q-084`). `ENG-001` (el servicio no arranca) y `REG-001` (el log no se puede escribir) no son respuestas: solo salen al log (`portal/serveix.py:198-200`).

Cada respuesta lleva las cabeceras de seguridad (`CAPCALERES`, `portal/serveix.py:155-162`); ninguna lleva cabeceras CORS (`tests/test_limits.py:418`).

## 3. Entidades

No hay base de datos (`ADR-006`): el expediente son ficheros de una lista cerrada (`CARPETES`, `portal/serveix.py:111-115`). I01 añade estas estructuras de datos:

### 3.1. Registro de auditoría

Fichero `<carpeta de datos>/.auditoria/registre.jsonl`, una línea JSON por acción, encadenadas por huella (`portal/auditoria.py:44-59`, `:68-133`).

| Campo | Contenido |
|---|---|
| `n`, `timestamp` | Número de orden y momento (UTC) |
| `actor` | El usuario de la credencial compartida, o `anonim` (`ANONIM`, `portal/auditoria.py:42`); no es una persona (`Q-046`) |
| `origen` | **La dirección de red de quien se conecta.** Solo en este fichero, nunca en el log; puede ser un dato personal (`Q-022`) |
| `accio`, `recurs`, `resultat`, `estat` | Una de `desa`, `treu`, `buida`, `autenticacio_fallida`; la ruta o `*`; resultado y estado HTTP |
| `abans_sha256`, `despres_sha256`, `mida` | Huellas del fichero antes y después, y su tamaño; nunca el contenido |
| `correlation_id` | El de la petición |
| `anterior`, `empremta` | Huella del registro anterior y la de este (`INICI` es 64 ceros) |

Cada registro se copia también al log con `"audit": true`, menos el `origen` (`portal/serveix.py:202`, `:876-915`). La constante `ACCIONS` (`portal/auditoria.py:43`) no la lee ningún código (`Q-099`).

### 3.2. Copia del expediente

Un zip con `manifest.json` y `dades/CARPETA/FITXER` (`portal/copia.py:62-82`). El manifiesto lleva el formato `cedial-copia-1.0` y, por cada fichero, `ruta`, `mida` y `sha256` (`CAMPS`, `:73`). Solo vale la lista cerrada de rutas; 1 MiB como máximo por entrada; no se extrae a disco. Los datos van sin cifrar.

### 3.3. Otras estructuras en memoria o en disco

| Estructura | Qué es | Cita |
|---|---|---|
| Ventanas de `Limit` | Por dirección, una ventana deslizante de escrituras (300 en 60 s) y otra de credenciales no válidas (10 en 300 s); hasta 10 000 direcciones; se pierden al reiniciar | `portal/serveix.py:208-211`, `:357-399` |
| `.prova` | Fichero vacío que `/salut` crea y borra en la raíz de la carpeta de datos, como mucho cada 5 s; no sale en el estado | `portal/serveix.py:226-228`, `:569-590` |
| Contadores de métricas | En memoria; se pierden al reiniciar | `portal/serveix.py:402-531` |
| Línea de arranque | Añade `audit_records` (registros de auditoría que continúa) a `files`, `access`, `address` y `data_folder` | `portal/serveix.py:1233-1242` |

## 4. Migraciones

**No hay.** No existe base de datos ni migraciones (`ADR-006`; `AGENTS.md` §2). Las únicas «migraciones» son de formato de fichero y I01 no cambia ninguno: las carpetas del expediente son las mismas. La carpeta `.auditoria/` se crea al arrancar si no existe (`portal/auditoria.py:163-215`). Una instalación que ya tenía datos arranca con una cadena nueva.

## 5. Configuración

Todas son variables de entorno y opcionales; la lista está en `.env.example`. Solo se añade en I01 `CEDIAL_ESCRIPTURES_PER_MINUT`; `copia.py` y `fum.py` leen la credencial de las mismas dos variables que el servidor.

| Variable | Qué hace | Valor por defecto | Cita |
|---|---|---|---|
| `PORT` | Puerto de escucha; ahora rechaza dígitos que no son ASCII (`PORT=²`) | `8080` | `portal/serveix.py:708-714`, `.env.example:8-9` |
| `CEDIAL_USUARI`, `CEDIAL_CONTRASENYA` | Credencial compartida; las dos o ninguna; sin dos puntos en el usuario. Si faltan las dos, el sitio, el expediente y `/metriques` quedan abiertos | Sin credencial | `portal/serveix.py:690-700`, `.env.example:11-14` |
| `CEDIAL_DADES` | Carpeta de datos (debe ser un volumen persistente en Sliplane); contiene `.auditoria/` | `_dades/` | `portal/serveix.py:703-705`, `.env.example:16-18` |
| **`CEDIAL_ESCRIPTURES_PER_MINUT`** | Escrituras por minuto y dirección antes del `429`; entero de 1 a 100000, otra cosa impide arrancar (`ENG-001`, salida 2) | `300` | `portal/serveix.py:717-724`, `.env.example:20-23` |
| `CEDIAL_ENTORN`, `CEDIAL_VERSIO` | Entorno y versión que salen en cada línea de log y en `cedial_info` | `local`; una huella del sitio servido | `portal/serveix.py:534-545`, `.env.example:25-28` |
| `GITHUB_SHA` | Solo al construir el sitio (`portal/construeix.py`): su commit da la versión que se escribe en el sitio | Sin definir en local | `.env.example:37-40` |
| `CEDIAL_NIVELL` | Nivel mínimo del log: `DEBUG`, `INFO`, `WARN` o `ERROR` (`DEBUG` escribe también las comprobaciones de salud); otro valor impide arrancar | `INFO` | `portal/serveix.py:534-545`, `.env.example:30-31` |
| `CEDIAL_EXIGEIX_PYODIDE` | Solo para pruebas: omitir una prueba que necesita el intérprete es un error | Sin definir: se omiten | `tests/test_motor_navegador.py:14`, `.env.example:33-35` |

Valores fijos del código que **no** se configuran: tiempo máximo de 30 s para recibir una petición, cola de escucha de 128, ventana de 10 credenciales no válidas en 300 s, tope de 1 MiB, memoria de la salud de 5 s, trozos de respuesta de 64 KiB (`portal/serveix.py:208-228`, `:1165`). Esto se debe a que el diseño no pide hacerlos configurables; que el límite de escrituras en vigor no aparece en la línea de arranque es `Q-086`.

Variables de herramientas (no del servidor): `portal/fum.py` y `portal/copia.py` leen la credencial solo de `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`; rechazan una dirección con usuario y contraseña dentro (`portal/copia.py:315-340`, `portal/fum.py:136-153`).

## 6. Órdenes nuevas

| Orden | Qué hace | Salida | Cita |
|---|---|---|---|
| `python portal/auditoria.py verifica <carpeta de datos>` | Recorre la cadena entera; dice cuántos registros hay y la última huella (que conviene guardar fuera del servidor) | `0` íntegra; `1` rota; `2` argumentos | `portal/auditoria.py:218-232` |
| `python portal/copia.py desa --origen <dirección o carpeta> --sortida <fichero.zip>` | Guarda las carpetas del expediente en un zip nuevo (no sobrescribe uno que exista) | `0` bien; `1` fallo; `2` uso | `portal/copia.py:109-115`, `:540-616` |
| `python portal/copia.py comprova <fichero.zip>` | Comprueba una copia sin escribir nada | Ídem | `portal/copia.py:540` |
| `python portal/copia.py restaura --copia <zip> --desti <dirección o carpeta> [--substitueix]` | Deja el expediente como dice la copia; si el destino tiene ficheros, exige `--substitueix`; si falla a medias, intenta volver atrás; ante un `429` espera lo que dice `Retry-After` (hasta 5 veces) | Ídem | `portal/copia.py:96-100`, `:503-572`, `:554-557` |
| `python portal/fum.py <dirección> [--escriu] [--exigeix-moduls N]` | Prueba de humo en nueve comprobaciones (salud, acceso, página, cabeceras, carpetas, ficheros del motor, módulos evaluados, ciclo guardar-leer-quitar solo con `--escriu`, métricas) | `0` ninguna falla; `1` alguna falla; `2` argumentos | `portal/fum.py:1-40`, `:62-75` |
| `python tests/performance/carrega.py [--adreca …]` | Mide rendimiento, carga y concurrencia; fuera de la batería | Informe en `_qualitat/`; `2` si algo no se pudo medir | `tests/performance/carrega.py:466-472`, `:1017-1020` |
| `python scripts/qualitat.py [comprobación]` | Puerta de calidad: `lint`, `tipus`, `motor`, `duplicacio`, `js`, `cobertura`, `dependencies`, `llicencies`, `sbom`; una herramienta que no se ejecuta ya hace fallar la comprobación | `0` todo bien | `scripts/qualitat.py:21`, `:289-290`, `:363` |
| `python scripts/sbom.py` | Regenera `docs/generada/sbom.json`, que ahora declara su alcance | — | `scripts/sbom.py:29-39`, `:93-94` |

**Los cinco flujos de GitHub Actions** (`.github/workflows/`): `tests.yml` (batería en ubuntu y windows, Python 3.12 y 3.9; `:42-45`), `qualitat.yml` (puerta de calidad, escaneo de secretos con gitleaks, y servicio con la prueba de humo y ZAP pasivo sin bloqueo; `:91-92`, `:97-104`), `codeql.yml` (python y javascript-typescript, cada lunes), `portal.yml` (construcción y publicación; la atestación firmada solo en `push` a `main`) y `desplegament.yml` («Verifica el desplegament», solo manual: dirección, `--escriu` y módulos como entradas; credencial en secretos del repositorio). Las acciones van fijadas por huella de commit. **Sin verificar: ninguno se ha ejecutado en GitHub** (`Q-044`).

## 7. Métricas y alertas

### 7.1. Métricas de `GET /metriques`

Definidas en `portal/serveix.py:447-530`. Ninguna etiqueta lleva datos de quien pide.

| Métrica | Tipo | Etiquetas |
|---|---|---|
| `cedial_info` | gauge | `versio`, `entorn` |
| `cedial_engegat_segons` | gauge | — |
| `cedial_peticions_total` | counter | `metode`, `estat` |
| `cedial_durada_segons` | histograma | cubos `le` |
| `cedial_errors_total` | counter | `codi` |
| `cedial_escriptures_total` | counter | `operacio` |
| `cedial_autenticacions_fallides_total` | counter | — |
| `cedial_peticions_limitades_total` | counter | — |
| `cedial_errors_registre_total` | counter | `desti` (`auditoria`, `log`) |
| `cedial_auditoria_registres` | gauge | — (solo con auditoría) |
| `cedial_fitxers_expedient` | gauge | — (solo con las carpetas) |
| `cedial_moduls_avaluats` | gauge | — (solo con las carpetas) |

Pruebas: `tests/test_metriques.py:69` a `:222` (diez).

### 7.2. Alertas

Las 14 alertas (`AL-01` … `AL-14`) están diseñadas en `docs/specs/observabilidad.md` §6.2. **Ninguna se evalúa en ningún sistema**: no hay plataforma de alertas (`ADR-008`) y la propuesta de un flujo programado es `Q-024`, abierta. Lo que el código ofrece para cada una:

| Alerta | Qué da el código |
|---|---|
| AL-01, AL-05 | La plataforma (`/salut`, CPU y memoria): sin verificar en Sliplane |
| AL-02 | `/salut` responde `503` (`portal/serveix.py:1019-1024`) |
| AL-03 | `cedial_errors_total`, `cedial_peticions_total` (`DAD-500`, `INT-500`, `AUD-500`) |
| AL-04 | `cedial_durada_segons` |
| AL-06 | `cedial_auditoria_registres` |
| AL-07 | `cedial_errors_registre_total` |
| AL-08 | `portal/fum.py --exigeix-moduls 19` y `cedial_moduls_avaluats` |
| AL-09, AL-10 | `cedial_autenticacions_fallides_total`, `cedial_peticions_limitades_total` |
| AL-11 | Un registro `buida` en la auditoría y la línea de log con `"audit": true` |
| AL-12 | `python portal/auditoria.py verifica` (código 1) |
| AL-13 | Bajada de `cedial_engegat_segons` y la línea `servei.engega` |
| AL-14 | `access: obert` en la línea de arranque (`portal/serveix.py:1233-1242`) y el aviso de `portal/fum.py` |

## 8. Cambios de instalación y operación

- **Instalar:** no cambia (la aplicación no instala nada; las herramientas de calidad siguen fijadas por huella en `requirements-dev.txt`). Sin dependencias nuevas: los logs de las trece tareas con código lo declaran («Dependencias añadidas o actualizadas: ninguna», por ejemplo `docs/logs/T-001_20261214-2257.md:51`, `docs/logs/T-013_20261214-2345.md:53`); el de `T-014` (`docs/logs/T-014_20261215-0023.md`) no tiene esa línea y declara dos palabras cambiadas.
- **Desplegar en Sliplane:** el comando de arranque y `railpack.json` no cambian por I01. Cambia lo que hay que saber al configurar: `CEDIAL_ESCRIPTURES_PER_MINUT` (§5); `/salut` ahora escribe y puede devolver `503` si falla el volumen, por lo que una comprobación de la plataforma que lo use reiniciará el servicio (sin verificar en Sliplane); detrás del proxy la dirección que ve el servidor puede ser siempre la misma (`Q-022`), de modo que los límites contarían a todos juntos.
- **Después de cada despliegue:** `portal/fum.py` o el flujo «Verifica el desplegament»; antes, `python portal/copia.py desa` si hay un expediente que conservar.
- **Copia y restauración:** el procedimiento, el RTO y la prueba de restauración son de `T-F09-04`; no hay runbook (`docs/generada/runbooks/` solo contiene `.gitkeep`). Lo que existe es el uso de `copia.py` (`portal/copia.py:1-45`, `:109-115`).
- **Auditoría:** sin rotación ni retención; el fichero crece sin límite (`docs/specs/observabilidad.md` §7.5, `T-F10-01`). La última huella debe guardarse fuera del servidor (lo dice `verifica`).
- **Credencial:** los ficheros del motor se piden con la credencial de la página (`motor/treballador.mjs:16`); comprobado a mano solo en Chromium (`T-014`).

## 9. Discordancias con el diseño del incremento

| # | Discordancia | Dónde | Estado |
|---|---|---|---|
| 1 | Las citas `ruta:línea` del diseño técnico son de `aa306fe` y han derivado respecto a `5c089f8` (por ejemplo, `Magatzem` y `Peticio` se mueven 30–80 líneas) | `docs/specs/incrementos/I01/diseno_tecnico.md` | Esta documentación usa las de `5c089f8`; el diseño no se toca aquí |
| 2 | El comentario de `TEMPS_CONNEXIO` dice «sense enviar ni rebre» y desde `T-011` el tope es total para recibir la petición. `T-I01-05` debía corregirlo y no lo hizo | `portal/serveix.py:212-214` | Propuesta `Q-158` |
| 3 | `ACCIONS` está definida y no la lee nadie | `portal/auditoria.py:43` | `Q-099` |
| 4 | El texto de `PET-408` no es el del catálogo base | `portal/serveix.py:175-196` | `Q-084` |
| 5 | El diseño habla de trece tareas; hay catorce (`T-014`) | `docs/specs/incrementos/I01/diseno_tecnico.md:65`, `docs/generada/plan_implementacion.md` | El propio diseño lo declara; falta unificar |
| 6 | El ancla de la primera sección del formulario pasó de `#expedient` a `#identificacio` | `T-012` | `Q-080` |
| 7 | La segunda ejecución de `T-005` modificó ficheros de `T-010` fuera de su lista | `docs/logs/T-005_20261214-2346.md` | `Q-087` |
| 8 | El diseño solo pedía avisar de `http` sin cifrar; la prueba de humo avisa pero envía la credencial, y la copia la envía sin avisar | `portal/fum.py:296-322`, `portal/copia.py:211-229` | `Q-065`, `Q-073` |
| 9 | `portal/README.md` dice que la contraseña compartida «no identifica qui hi entra ni en deixa registre»: desde `T-002` la auditoría deja registro con el nombre del usuario | `portal/README.md:107` | Propuesta `Q-159` |
| 10 | Las citas de líneas de `docs/RESUMEN_PROYECTO.md` §8 han derivado respecto a las pruebas actuales | `docs/RESUMEN_PROYECTO.md:270-300` | `Q-155` (en el informe de tests) |

## 10. Documentos del producto: ¿están al día?

Comprobado contra el código de `5c089f8`. «Al día» significa que no contradice el código y recoge lo que I01 cambia para quien lo lee.

| Documento | Estado | Qué falta o está mal | Cita |
|---|---|---|---|
| `.env.example` | **Al día** | Recoge todas las variables que lee el servidor, incluida la nueva (`CEDIAL_ESCRIPTURES_PER_MINUT`). No dice que `copia.py` y `fum.py` leen la credencial de las mismas variables | `.env.example:11-14`, `:20-23` |
| `portal/README.md` | **Parcialmente al día** (`PENDING`) | Recoge la variable nueva y el `503` de `/salut`. **No dice:** `/metriques`; la auditoría y `python portal/auditoria.py verifica`; los `429` (`LIM-429`) salvo la variable; el tope de 30 s; la copia (`copia.py`); la prueba de humo (`fum.py`) y el flujo «Verifica el desplegament». Para comprobar un despliegue da un procedimiento manual. **Contiene una afirmación que ya no es cierta** (discordancia 9) | `portal/README.md:95`, `:96`, `:107` |
| `README.md` (raíz) | **Al día en lo que dice** | La nota de variables remite a `.env.example`; las órdenes de prueba son correctas. No menciona `copia.py`, `fum.py` ni `/metriques` (no está obligado: es la entrada del proyecto) | `README.md:16-36` |
| `MANUAL-CEDIAL.md` | **N/A propuesto** | Es el manual del motor y del circuito; no describe el servidor. Su nota de que un desplegamiento real necesitaría «registre d’accés» no contradice I01 (la auditoría es de la validación con datos ficticios) | `MANUAL-CEDIAL.md:322` |
| `GUIA-VALIDACIO.md` | **Parcialmente al día** (`PENDING`) | Dice que el expediente es compartido y que lo que hace el último sustituye lo anterior; no dice que ahora las acciones de guardar, quitar y vaciar quedan registradas con el nombre de usuario ni que un exceso de guardados seguidos recibe «Massa peticions seguides» (`LIM-429`) | `GUIA-VALIDACIO.md` (sección «Abans de començar») |
| `motor/README.md` | **Al día** | Describe `treballador.mjs` como el fil que carga el motor del mismo lugar; no contradice `credentials: 'same-origin'` | `motor/README.md:60`, `motor/treballador.mjs:16` |
| `docs/specs/api/openapi.yaml` | **Al día en `/salut` y `/metriques`** | Las describe; los códigos de I01 (`PET-408`, `LIM-429`, `AUD-500`) están en la tabla de `ERRORS`; que el catálogo y el OpenAPI coincidan es `Q-084` | `docs/specs/api/openapi.yaml:31`, `:96` |
| `docs/generada/api.md`, `configuracion_entornos.md`, `instalacion_y_ejecucion.md`, `despliegue.md`, `arquitectura.md`, `modelo_datos.md`, `testing.md` | **No al día** (`PENDING`) | Son borradores generados fuera del flujo de tareas, con la frase «BORRADOR … sin tarea»; **ninguno menciona** `/metriques`, la auditoría, `copia.py`, `fum.py` ni `CEDIAL_ESCRIPTURES_PER_MINUT` (cero coincidencias). No son de I01: los reescriben las tareas del cierre de producto | `docs/generada/*.md` @ `5c089f8` |
| `docs/generada/sbom.json` | **Al día** | Declara su alcance; `qualitat.py sbom` en verde | `scripts/sbom.py:29-39` |
| `docs/generada/reglas_desarrollo.md` | **Al día en lo que cambió `T-010`** | Reglas de lint, tipos y longitud reescritas | `docs/generada/reglas_desarrollo.md:79-80`, `:94` |
| Runbooks de operación | **No encontrado en el código ni en specs** | `docs/generada/runbooks/` solo tiene `.gitkeep` | `T-F10-*` |

## 11. Resultado frente a los criterios de `T-I01-08`

Estados propuestos; los confirma el responsable técnico.

| Criterio | Estado | Evidencia |
|---|---|---|
| Endpoints, entidades, migraciones, configuración, métricas, alertas y cambios de instalación y operación del incremento documentados, cada uno con su cita | `PENDING`. Propuesto `PASS` | §2 a §8, todo con `ruta:línea @ 5c089f8`; migraciones: ninguna |
| Las diferencias con el diseño del incremento están listadas | `PENDING`. Propuesto `PASS` | §9: diez discordancias, con su pregunta |
| Se dice si los documentos del producto están al día | `PENDING`. Propuesto `PASS` | §10 |
| Los documentos del producto afectados por I01 están al día | `FAIL` propuesto | `portal/README.md` y `GUIA-VALIDACIO.md` incompletos, y una afirmación obsoleta en `portal/README.md:107`; sin tarea de corrección (se propone en `Q-159`) |

**Qué depende de quién:** el responsable técnico, para crear una tarea que actualice `portal/README.md`, `GUIA-VALIDACIO.md` y el comentario de `portal/serveix.py:212-214` (el código está congelado: un cambio exige una tarea de corrección); el responsable de operación, para el runbook y la verificación en Sliplane; una persona con acceso a GitHub, para ejecutar los flujos.
