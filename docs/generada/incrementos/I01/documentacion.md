# Documentación del incremento I01

> **Estado:** propuesto, pendiente de revisión del responsable técnico. Nada de lo que sigue está aprobado. Los estados son `PASS`, `FAIL`, `PENDING` o `N/A`.
> **Lo escribe:** `T-I01-08` (petición `P-001`), control `CT-26`. **Segunda ejecución** (2026-12-15, HEAD `0e408ef`): la primera (`docs/logs/T-I01-08_20261215-0051.md`) se hizo antes de que existiera `T-015`, que puso al día las guías del producto; esta repite la comprobación de los documentos del producto (§10) y los criterios (§11) y conserva lo demás (§1 a §9).
> **Commit descrito (código congelado):** `5c089f8`; último commit que cambió código o flujos, `44207d0`; sin cambios de código hasta `0e408ef` (`git diff 5c089f8 0e408ef -- portal/serveix.py portal/auditoria.py portal/copia.py portal/fum.py portal/construeix.py motor tests formulari revisor pipeline demo marca motor_cedial scripts .github .env.example` vacío). Toda cita `ruta:línea` de código es **@ `5c089f8`**; la de las guías del producto y de otros documentos, **@ `0e408ef`**.
> **Tercera ejecución** (2026-12-15 02:58, HEAD `e824758`): solo el recuento y la tabla del §1 y la fila 5 del §9, para recoger `T-015`, `T-016` y `T-017`. Las dos correcciones cambian textos de la página del expediente de ejemplo y no tocan ningún endpoint, métrica, variable ni guía del producto descrita aquí; el último cambio de código es `ad6c3bd`. Lo demás se conserva tal como estaba.
> **Fuentes:** el código, `docs/specs/incrementos/I01/` (alcance, diseño funcional y técnico), `docs/specs/observabilidad.md`, `docs/specs/api/openapi.yaml`, `docs/RESUMEN_PROYECTO.md`, los logs `docs/logs/T-0nn_*.md` y los dictámenes. Lo que no se ha encontrado en ellos se escribe «No encontrado en el código ni en specs».
> **Qué es el despliegue:** un entorno de validación con datos ficticios (`ADR-009`). No hay producción. Las reglas del motor están pendientes de aprobación jurídica; el servicio no se usa con expedientes reales.
> **Qué no es este documento:** no describe nada que no esté en el código. No se ha ejecutado ningún flujo de GitHub Actions ni se ha desplegado en Sliplane: lo que depende de ellos se dice como «sin verificar».

## 1. Qué cambia el incremento

I01 verifica `RF-001 … RF-028` (heredados) y construye `RF-029` (log, métricas y auditoría), `RF-030` (copia y restauración) y `RF-031` (prueba de humo), con diecisiete tareas (`T-001` … `T-017`; `T-009` … `T-014`, `T-016` y `T-017` son de corrección; `T-015` es documentación del producto). El log estructurado, la correlación, los códigos de error y la salud ampliada son de la tarea base `T-F04-03`, no de I01 (`docs/specs/incrementos/I01/alcance.md` §1 y §3).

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
| `T-015` | Guías del producto al día con I01 (solo documentación) | `portal/README.md`, `GUIA-VALIDACIO.md`, `MANUAL-CEDIAL.md` (§10 de este documento) |
| `T-016` | La página del expediente de ejemplo no llama prototipo a la aplicación | `portal/expedient_demo.py` @ `a077c62`; prueba `tests/test_portal.py:273` @ `ad6c3bd` |
| `T-017` | El expediente de ejemplo no se llama «demostració» (la ruta `/demo/` y `EXP-DEMO-2026-001` no cambian: `Q-206`) | `portal/expedient_demo.py`, `demo/index.html:72-73` @ `ad6c3bd`; prueba `tests/test_portal.py:281` @ `ad6c3bd` |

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
| Cualquier petición que no llega entera en 30 s | — | **`408` `PET-408`** (cabeceras y cuerpo juntos); si ni la primera línea de la petición llega, la conexión se cierra **sin respuesta** y solo queda una línea `WARN` en el log (`tests/test_limits.py:241-246`) | `portal/serveix.py:214-218`, `:737-764` |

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
- **Copia y restauración:** el uso de `copia.py` está en `portal/copia.py:1-45`, `:109-115`. Desde la primera ejecución existen, propuestos y pendientes de aprobación, `docs/generada/backups_y_restauracion.md` (`T-F09-04`: RTO propuesto en `:49`, resultado frente al RTO en `PENDING` en `:117`) y `docs/generada/runbooks/restaurar_expediente.md` (`:1-3`), con otros ocho runbooks en `docs/generada/runbooks/` @ `0e408ef`. No los he contrastado con el código: son de `T-F09-04` y `T-F10-01`.
- **Auditoría:** sin rotación ni retención (hay un runbook propuesto, `docs/generada/runbooks/auditoria_revisar_y_rotar.md`, y un diseño de alertas en `docs/generada/observabilidad/alertas.md`, ambos de otras tareas y sin contrastar aquí); el fichero crece sin límite (`docs/specs/observabilidad.md` §7.5, `T-F10-01`). La última huella debe guardarse fuera del servidor (lo dice `verifica`).
- **Credencial:** los ficheros del motor se piden con la credencial de la página (`motor/treballador.mjs:16`); comprobado a mano solo en Chromium (`T-014`).

## 9. Discordancias con el diseño del incremento

| # | Discordancia | Dónde | Estado |
|---|---|---|---|
| 1 | Las citas `ruta:línea` del diseño técnico son de `aa306fe` y han derivado respecto a `5c089f8` (por ejemplo, `Magatzem` y `Peticio` se mueven 30–80 líneas) | `docs/specs/incrementos/I01/diseno_tecnico.md` | Esta documentación usa las de `5c089f8`; el diseño no se toca aquí |
| 2 | El comentario de `TEMPS_CONNEXIO` dice «sense enviar ni rebre» y desde `T-011` el tope es total para recibir la petición. `T-I01-05` debía corregirlo y no lo hizo | `portal/serveix.py:212-214` | Propuesta `Q-158` |
| 3 | `ACCIONS` está definida y no la lee nadie | `portal/auditoria.py:43` | `Q-099` |
| 4 | El texto de `PET-408` no es el del catálogo base | `portal/serveix.py:175-196` | `Q-084` |
| 5 | El diseño hablaba de trece tareas; había catorce (`T-014`). Hoy son diecisiete y el alcance y el plan lo recogen (sexta ejecución de `T-I01-02`/`T-I01-03`, `8055b76`, `e6c6642`) | `docs/specs/incrementos/I01/diseno_tecnico.md:65`, `docs/generada/plan_implementacion.md` | El propio diseño lo declara; falta unificar |
| 6 | El ancla de la primera sección del formulario pasó de `#expedient` a `#identificacio` | `T-012` | `Q-080` |
| 7 | La segunda ejecución de `T-005` modificó ficheros de `T-010` fuera de su lista | `docs/logs/T-005_20261214-2346.md` | `Q-087` |
| 8 | El diseño solo pedía avisar de `http` sin cifrar; la prueba de humo avisa pero envía la credencial, y la copia la envía sin avisar | `portal/fum.py:296-322`, `portal/copia.py:211-229` | `Q-065`, `Q-073` |
| 9 | La primera ejecución encontró que `portal/README.md` decía que la contraseña compartida «no identifica qui hi entra ni en deixa registre», falso desde `T-002` | `portal/README.md:107 @ 5c089f8` | **Corregida por `T-015`**: esa frase ya no existe y `portal/README.md:108` remite a la auditoría; queda una inexactitud menor en la misma frase (§10.2, N-1). `Q-159` (aprobación de `T-015` pendiente) |
| 10 | Las citas de líneas de `docs/RESUMEN_PROYECTO.md` §8 han derivado respecto a las pruebas actuales | `docs/RESUMEN_PROYECTO.md:270-300` | `Q-155` (en el informe de tests) |
| 11 | La documentación de la primera ejecución decía que `.env.example` «no dice que `copia.py` y `fum.py` leen la credencial de las mismas variables»: sí lo dice | `.env.example:5-6 @ 5c089f8` | Corregido en §10 (error de la primera ejecución, no del repositorio) |

## 10. Documentos del producto: ¿están al día?

Segunda comprobación, contra el código de `5c089f8` (sin cambios hasta `0e408ef`) y las guías de `0e408ef`, es decir, después de `T-015` (`tareas/revision/T-015_guias_del_producto_al_dia_con_i01.md`, en revisión, no aprobada). «Al día» significa que no contradice el código y recoge lo que I01 cambia para quien lo lee. He leído el código yo; no he copiado la tabla de fuentes del log de `T-015`.

### 10.1. Las carencias de la primera ejecución, una por una

| # | Carencia de la primera ejecución | Estado | Guía (`@ 0e408ef`) | Código (`@ 5c089f8`) que lo respalda |
|---|---|---|---|---|
| C-1 | `portal/README.md` no decía que `/metriques` pide credencial ni qué mide | **Resuelta** | `portal/README.md:108`, `:148` | `portal/serveix.py:1013-1017` (`publica_metriques` llama a `autoritzada`), `:1028-1030`; `:402-531` |
| C-2 | No decía qué queda registrado (log del servicio y auditoría) | **Resuelta** | `portal/README.md:139-140` | `portal/serveix.py:34-42`; `portal/auditoria.py:4-14` |
| C-3 | No decía `python portal/auditoria.py verifica` ni sus códigos | **Resuelta** | `portal/README.md:140-144` | `portal/auditoria.py:24-27`, `:218-232` (`0` íntegra, `1` rota); `--help` coincide |
| C-4 | No decía los límites ni el `429` con su mensaje | **Resuelta** | `portal/README.md:95`, `:149` | `portal/serveix.py:44-47`, `:208-209`, `:974-981`, `:1117-1119`; `:717-724` (variable, 1 a 100000) |
| C-5 | No decía el tope de 30 s | **Resuelta con un matiz** (N-2) | `portal/README.md:149` | `portal/serveix.py:214`, `:737-764`, `:870-872`; `tests/test_limits.py:219-246` |
| C-6 | No documentaba `copia.py` | **Resuelta** | `portal/README.md:164-172` | `portal/copia.py:6-21`, `:99-115`, `:205`; `--help` de las tres órdenes coincide |
| C-7 | No documentaba `fum.py` ni sus opciones | **Resuelta** | `portal/README.md:154-161` | `portal/fum.py:1-36`, `:62-72`; `--help` coincide (`--escriu`, `--exigeix-moduls N`, credencial por `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`) |
| C-8 | No documentaba el flujo «Verifica el desplegament» | **Resuelta** (con una omisión menor) | `portal/README.md:162` | `.github/workflows/desplegament.yml:1`, `:10-24`, `:42-52`; el README no nombra las entradas `escriu` y `moduls` |
| C-9 | Para comprobar un despliegue solo daba un procedimiento manual | **Resuelta** | `portal/README.md:151-162` (navegador, `fum.py`, flujo) | `motor/index.html:199`, `:232` (columna «Carpeta» y «Motor a punt.»); `portal/fum.py:1-36` |
| C-10 | `portal/README.md:107` afirmaba que la contraseña «no deixa registre» (falso desde `T-002`) | **Resuelta**, con una inexactitud en la frase nueva (N-1) | `portal/README.md:108` (la frase antigua ya no está: `git grep "ni en deixa registre" 0e408ef` vacío) | `portal/auditoria.py:4-14` |
| C-11 | `GUIA-VALIDACIO.md` no decía que guardar, quitar y vaciar quedan anotados con el usuario | **Resuelta** (omite los intentos de entrada, N-1) | `GUIA-VALIDACIO.md:10` | `portal/auditoria.py:4-9`, `:11-14` (no se sirve por HTTP: solo lo ve quien administra); `portal/serveix.py:1097-1158` |
| C-12 | `GUIA-VALIDACIO.md` no decía qué hacer ante «Massa peticions seguides» | **Resuelta** | `GUIA-VALIDACIO.md:90` | texto en `portal/serveix.py:976-981`; la página lo muestra en `motor/expedient.js:177-193`; ventana de 60 s en `portal/serveix.py:208` |
| C-13 | Comentario obsoleto de `TEMPS_CONNEXIO` (`portal/serveix.py:212-214`) | **Abierta**: es código congelado, ninguna guía lo arregla | — | `portal/serveix.py:212-214` sigue diciendo «sense enviar ni rebre»; el tope es total desde `T-011` (`:737-764`). `Q-158` (abierta) |
| C-14 | Los siete borradores de `docs/generada/` no mencionaban nada de I01 | **Resuelta por otras tareas** (no por `T-015`) | Ya no tienen la frase «BORRADOR» (`git grep BORRADOR 0e408ef -- docs/generada/*.md` vacío para esos siete); `docs/generada/api.md:35`, `:60`, `:82` (`/metriques` con credencial, 300 por minuto), `docs/generada/configuracion_entornos.md:33`, `:42`, `docs/generada/instalacion_y_ejecucion.md:78`, `docs/generada/modelo_datos.md:36`, `:43`, `docs/generada/testing.md:32-33`, `docs/generada/arquitectura.md:23`, `docs/generada/despliegue.md:57` | No los he contrastado con el código: son de `T-F08-01` … `T-F08-04` y `T-F09-02`, propuestos y pendientes de aprobación |
| C-15 | Sin runbooks de operación | **Resuelta por otra tarea** | `docs/generada/runbooks/` tiene nueve runbooks (`docs/generada/runbooks/limite_escrituras_429.md:1-3`, `docs/generada/runbooks/restaurar_expediente.md:1-3`…) y `docs/generada/manual_operacion.md:1-3`, propuestos (`T-F10-01`) | Sin contrastar aquí |
| C-16 | `.env.example` «no dice que `copia.py` y `fum.py` leen la credencial» | **Error de la primera ejecución**: sí lo dice | — | `.env.example:5-6` |

Resumen: de las doce carencias de las guías (C-1 a C-12), **doce resueltas** (C-5, C-8, C-10 y C-11 con un matiz o una omisión menor, §10.2) y **ninguna parcial ni abierta** en las guías; la única abierta es C-13, que está en el código (`Q-158`).

### 10.2. Lo que `T-015` añadió, contrastado con el código

He contrastado cada dato nuevo (límites, códigos, mensajes, órdenes y opciones). Todo lo siguiente coincide con el código: 300 escrituras por minuto y 10 intentos no válidos en 300 s (`portal/serveix.py:208-209`), `429` con `Retry-After` y el mensaje «Massa peticions seguides. Torna-ho a provar d’aquí a una estona.» (`:976-981`), lectura sin límite y no anotación del `429` (`:44-47`, `:983-991`, `:1117-1119`), `/salut` sin credencial y `/metriques` con ella (`:1013-1015`, `:1028-1030`), `CEDIAL_ENTORN`/`CEDIAL_VERSIO`/`CEDIAL_NIVELL` con sus valores por defecto y niveles (`:167`, `:534-545`), `CEDIAL_ESCRIPTURES_PER_MINUT` entre 1 y 100000 (`:99`, `:717-724`), las tres órdenes de `copia.py` y sus opciones (`portal/copia.py:6-8`; `--help`), `--substitueix` (`:12-14`), la restauración por los controles del servidor solo contra una dirección (`:15-18`, `:205`), la copia sin auditoría ni cifrado (`:20-21`), las nueve comprobaciones y las dos opciones de `fum.py` (`portal/fum.py:13-32`, `:62-72`), el flujo solo manual que no despliega (`.github/workflows/desplegament.yml:3-12`), los secretos del repositorio (`:47-48`) y el aviso de la página con el motivo del servidor (`motor/expedient.js:177-193`).

Inexactitudes que quedan en lo que añadió `T-015` (menores; ninguna es de seguridad):

| # | Dónde | Qué dice | Qué hace el código | Cita |
|---|---|---|---|---|
| N-1 | `portal/README.md:108` y `:140` | Los intentos de entrada con credencial no válida se anotan «amb l’usuari compartit»; la auditoría guarda `anonim` si «el lloc és obert» | Un intento no válido no fija `usuari` (solo lo fija una credencial correcta), de modo que se anota como `anonim` **aunque el sitio tenga contraseña**; lo prueba `tests/test_auditoria.py:92` (`[USUARI] * 5 + ['anonim']`) | `portal/serveix.py:795`, `:960`, `:1000-1011`; `portal/auditoria.py:179` |
| N-2 | `portal/README.md:149` | «Cada petició ha d’acabar d’arribar en 30 segons, sencera: si no, rep un `408`» | Cierto si ha llegado la primera línea; si no ha llegado ni eso, la conexión se cierra **sin respuesta** | `tests/test_limits.py:241-246`; `portal/serveix.py:814-820` |
| N-3 | `portal/README.md:167` | Muestra `--sortida <fitxer.zip>` sin decir que el fichero no puede existir | `desa` no escribe sobre un fichero existente y sale con `2` | `portal/copia.py:10`, `:37-39`; `--help` («No pot existir») |
| N-4 | `portal/README.md:162` | El flujo «agafa l’adreça» | Tiene además las entradas `escriu` y `moduls` (por defecto `0`) | `.github/workflows/desplegament.yml:12-24`, `:49-52` |
| N-5 | `GUIA-VALIDACIO.md:10`, `:90` | El validador ve que se anota guardar, quitar y vaciar; «des de la mateixa connexió» | También se anota el intento de entrar con credencial no válida; el límite cuenta por dirección de red (puede ser compartida: `Q-022`) | `portal/serveix.py:983-991`, `:1117`; `portal/auditoria.py:4-9` |

Que la plataforma muestre la salida estándar como registros del servicio (`portal/README.md:139`) no está verificado: no hay despliegue (`Q-044`).

### 10.3. El resto de documentos

| Documento | Estado | Qué falta o está mal | Cita |
|---|---|---|---|
| `.env.example` | **Al día** | Recoge todas las variables que lee el servidor, incluida la nueva, y dice que `copia.py` y `fum.py` leen la credencial (corrección de la primera ejecución) | `.env.example:5-6`, `:11-14`, `:20-23` |
| `portal/README.md` | **Al día en lo esencial**; propuesto `PASS` salvo las inexactitudes N-1 a N-4 | Recoge `/metriques`, auditoría y `verifica`, límites y `429`, 30 s, comprobación del despliegue, copia y restauración; ya no contradice el código en nada que importe | `portal/README.md:95-96`, `:108`, `:139-172` |
| `GUIA-VALIDACIO.md` | **Al día en lo esencial**; propuesto `PASS` salvo N-5 | Dice que los cambios se anotan y qué hacer ante «Massa peticions seguides» | `GUIA-VALIDACIO.md:10`, `:90` |
| `README.md` (raíz) | **Al día en lo que dice** | Sin cambios; no menciona `copia.py`, `fum.py` ni `/metriques` (no está obligado: remite a `portal/README.md`) | `README.md:16-36` |
| `MANUAL-CEDIAL.md` | **N/A propuesto** | Manual del motor y del circuito; no describe el servidor. Su nota de que un despliegue real necesitaría «registre d’accés» no contradice I01 | `MANUAL-CEDIAL.md:322` |
| `motor/README.md` | **Al día** | Describe `treballador.mjs` como el hilo que carga el motor del mismo lugar; no contradice `credentials: 'same-origin'` | `motor/README.md:60`, `motor/treballador.mjs:16` |
| `docs/specs/api/openapi.yaml` | **Al día en `/salut` y `/metriques`** | Los códigos de I01 están en `ERRORS`; que catálogo y OpenAPI coincidan es `Q-084` | `docs/specs/api/openapi.yaml:31`, `:96` |
| `docs/generada/sbom.json`, `reglas_desarrollo.md` | **Al día** | Sin cambios respecto a la primera ejecución | `scripts/sbom.py:29-39`, `docs/generada/reglas_desarrollo.md:79-80` |

## 11. Resultado frente a los criterios de `T-I01-08`

Estados propuestos; los confirma el responsable técnico. Nada está aprobado.

| Criterio | Estado | Evidencia |
|---|---|---|
| Cada endpoint, entidad, variable, métrica y alerta nuevos citan su fuente en el código | `PENDING`. Propuesto `PASS` | §2 a §8, con `ruta:línea @ 5c089f8`; migraciones: ninguna |
| Las diferencias con el diseño del incremento se listan como discordancias | `PENDING`. Propuesto `PASS` | §9: once discordancias, con su pregunta |
| Si cambian la instalación o la ejecución, el README está actualizado | `PENDING`. Propuesto `PASS` | `portal/README.md:95-96`, `:108`, `:139-172` frente al código (§10.1: C-1 a C-10 resueltas; el README de la raíz no necesita cambios, §10.3). La primera ejecución lo dejó en `FAIL` propuesto; ya no |
| Los documentos del producto afectados por I01 están al día (criterio añadido por la primera ejecución) | `PENDING`. Propuesto `PASS` con reservas | §10.1: todas las carencias de las guías resueltas; quedan cinco inexactitudes menores (§10.2, N-1 a N-5) y C-13 en el código. Depende de que se apruebe `T-015` |

**`CT-26` (propuesto):** `PENDING`. Propuesto `PASS` si el responsable aprueba `T-015` y acepta las reservas; el `FAIL` propuesto de la primera ejecución queda sustituido por esta propuesta.

**Qué queda abierto y de quién depende:**
- **Responsable técnico:** aprobar `T-015` (`Q-159`, en parte respondida por la tarea); decidir si se corrige el comentario de `TEMPS_CONNEXIO` con una tarea de corrección de código (`Q-158`) y si se retocan N-1 a N-5 en las guías (una tarea nueva o una repetición de `T-015`; las guías no las toco aquí); aceptar el orden `T-015` frente a `T-I01-05` y las parejas sin dependencia (`Q-189`).
- **Responsable de operación:** verificar en Sliplane lo que depende de la plataforma (registros del servicio, `/salut`, volumen) y ejecutar los flujos en GitHub (`Q-044`); la prueba de la copia, la prueba de humo y el flujo contra un servicio desplegado (`Q-183`).
- **Sin cambios respecto a la primera ejecución:** `Q-084` (texto de `PET-408`), `Q-099` (`ACCIONS`), `Q-080`, `Q-087`, `Q-065`/`Q-073`, `Q-024` (alertas sin evaluar). Las preguntas `Q-153` … `Q-157` de la ejecución anterior no son de este documento (son de `T-I01-06` y `T-I01-07`).
