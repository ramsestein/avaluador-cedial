# Modelo de datos — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (tarea `T-F08-01`, control `CT-59`).
> **Qué describe:** el código congelado, commit **`5c089f8`**. Toda cita `ruta:líneas` es `@ 5c089f8`, salvo que lleve otro commit. Las diferencias con `docs/specs/modelo_datos.md` (leído con `git show 1e9e8da:docs/specs/modelo_datos.md`) están en el §10.
> **Cambios de esta ejecución (nueva ejecución de `T-F08-01`, TP-1 de `docs/auditorias/T-F08-05.md`):** solo el §10, rehecho contra la spec de `1e9e8da`, y esta nota. El resto no se ha tocado y sigue siendo `@ 5c089f8`; el código citado es idéntico en `1e9e8da` (§10).
> **No hay base de datos** (ADR-006): el modelo son ficheros de texto con formato declarado y huellas que los enlazan. **No hay migraciones**: ni carpeta de migraciones, ni herramienta, ni versión de esquema de base de datos (No encontrado en el código ni en specs). El equivalente son las versiones de formato del §8.
> Las rutas HTTP que leen y escriben estos ficheros están en `docs/generada/api.md`.

## 1. Vista general

```mermaid
erDiagram
  EXPEDIENTE ||--o| FORMULARIO : "formulari/formulari.json"
  EXPEDIENTE ||--o| AVISO_NUEVO : "formulari/pendent-de-revisio.txt"
  EXPEDIENTE ||--o| REVISION : "revisio/revisio.json"
  EXPEDIENTE ||--o{ PASO_MODULO : "M00 … M18"
  PASO_MODULO ||--|| ENTRADA : "entrada.json"
  PASO_MODULO ||--o| RESULTADO : "resultat.json"
  PASO_MODULO ||--o| INFORME : "informe.md"
  PASO_MODULO ||--o| RESUMEN : "resum.txt"
  RESULTADO ||--|| ENTRADA : "reproduccio.entrada_sha256"
  RESULTADO }o--|| PAQUETE_REGLAS : "reproduccio.paquet_sha256"
  RESULTADO }o--|| MODULO_MOTOR : "reproduccio.motor_sha256"
  ENTRADA }o--o{ RESULTADO : "antecedentes por huella (RN-013)"
  PAQUETE_REGLAS ||--|| LOCK : "paquet-mNN.lock.json"
  EXPEDIENTE ||--o{ REGISTRO_AUDITORIA : ".auditoria/registre.jsonl (fuera de la lista)"
  EXPEDIENTE ||--o{ COPIA : "zip con manifest.json"
  SITIO ||--|| MANIFIESTO_MOTOR : "motor/paquet.json"
  SITIO ||--|| INTERPRETE : "portal/pyodide.lock.json"
```

## 2. Dónde está cada dato

| Dato | Dónde | Quién lo escribe | Persistencia |
|---|---|---|---|
| Expediente compartido | Carpeta de datos del servidor: `CEDIAL_DADES`, `--dades` o `_dades/` (`portal/serveix.py:95-96`, `:703-705`) | Las páginas, por `PUT`/`DELETE` | Volumen; sin volumen se pierde en cada despliegue (`.env.example:16-18`) |
| Registro de auditoría | `<carpeta de datos>/.auditoria/registre.jsonl` (`portal/auditoria.py:39`) | El servidor, antes de cada acción sensible | Volumen; solo se añade; no rota |
| Línea de registro por petición | Salida estándar del proceso | `Registre` (`portal/serveix.py:287-354`) | La de la plataforma (no verificada) |
| Métricas | Memoria del proceso (`portal/serveix.py:402-417`) | `Metriques` | Se pierden al reiniciar |
| Estado de los límites de peticiones | Memoria del proceso (`portal/serveix.py:357-369`) | `Limit` | Se pierde al reiniciar |
| Sesión de la página | Las carpetas del servidor; si no las hay, `sessionStorage`; si tampoco, memoria de la página (`motor/expedient.js:260-282`) | `motor/expedient.js` | Ver §6 |
| Borrador del formulario | `localStorage`, clave `cedial-formulari-preparacio` (`formulari/index.html:460`) | El formulario | En el navegador de cada persona |
| Sitio construido | `_site/` (`portal/construeix.py:247`) y, en memoria, el servidor | `portal/construeix.py` | Dentro de la imagen del despliegue |
| Copia del expediente | Un zip que elige quien la hace (`portal/copia.py`) | `portal/copia.py` | Bajo custodia de quien la guarda |

## 3. El expediente en carpetas (RF-027, RN-014)

Un solo expediente, compartido por todas las personas que entran. Lista cerrada: carpeta → ficheros (`CARPETES`, `portal/serveix.py:115-123`). 22 carpetas y, como máximo, 87 ficheros: la carpeta `M19/` admite además `dictamen.md`, `orientacio.md`, `dictamen-signat.md` y `signatura.json` (ADR-012). El servidor crea las carpetas al arrancar (`portal/serveix.py:559-562`).

| Carpeta | Fichero | Qué contiene | Quién lo escribe | Fuente |
|---|---|---|---|---|
| `formulari/` | `formulari.json` | El formulario enviado al revisor: JSON con `format: cedial-formulari-preparacio-1.0`, `creat_localment`, `estat: declaracions_pendents_de_revisio`, `identitat`, `respostes`, `notes`, `revisio`… (el mismo texto que «Descarrega l’expedient»; una pregunta sin respuesta no se exporta, RN-012) | «Continua al revisor» del formulario | `formulari/index.html:440`; `motor/pont.js:111-118`; `motor/expedient.js:32`, `:135` |
| `formulari/` | `pendent-de-revisio.txt` | Marca: el texto fijo «El formulari s’ha enviat i la revisió encara no n’ha incorporat les respostes.» Su presencia dice que el revisor no ha recogido aún la última versión | El mismo botón; el revisor la quita al cargar | `motor/expedient.js:33`, `:136`, `:109-112` |
| `revisio/` | `revisio.json` | La revisión en curso: la salida de `contracte.build()` del revisor (hechos, evidencias, estado de cada hecho y justificación) | El revisor, al evaluar y a los 1,5 s de cada cambio | `motor/pont.js:226-232`, `:405-413`; `revisor/index.html:409` |
| `Mnn/` | `entrada.json` | La entrada del módulo, como texto UTF-8: la que ha recibido el motor (módulo evaluado) o la desada para evaluar (pendiente) | El revisor (M04, M05, M06) y la página del expediente (el resto) | `motor/expedient.js:115-125`, `:481-488` |
| `Mnn/` | `resultat.json` | El resultado que el motor ha escrito (§5) | La página, solo tras una evaluación aceptada | `motor/expedient.js:71-84`, `:119-125` |
| `Mnn/` | `informe.md` | El informe en Markdown que el motor ha escrito | Ídem | `motor_cedial/__main__.py:157` |
| `Mnn/` | `resum.txt` | La primera línea de la pantalla del motor: `<estat>: <conclusión> / <régimen>. Prototip no aprovat.` | Ídem | `motor/expedient.js:484-488`; `motor_cedial/__main__.py:158-159` |

Restricciones que impone el servidor (todas en `portal/serveix.py`; códigos en `docs/generada/api.md` §6):

| Restricción | Valor | Dónde |
|---|---|---|
| Rutas | Solo `/dades/<carpeta>/<fichero>` de la lista; cualquier otra, `404` | `:592-597` |
| Contenido | Texto UTF-8 válido; cualquier otra cosa, `400` | `:1091-1094` |
| Tamaño | Hasta 1 048 576 octetos por fichero (`LIMIT`); se acepta vacío | `:108`, `:1087-1088` |
| Integridad de escritura | Fichero provisional `.<nombre>.nou` en la misma carpeta y `os.replace`, bajo cerrojo: queda entero o intacto | `:632-644` |
| Unicidad | Un fichero por nombre y carpeta; escribir sustituye | `:632-644` |
| Concurrencia | Gana la última escritura; no hay versión ni bloqueo optimista | `:632-644` (un cerrojo por almacén, sin comparar versiones) |
| Borrado | Un fichero (`DELETE` de su ruta) o todos los de la lista (`DELETE /dades/`) | `:646-658` |
| Lo ajeno a la lista | No se sirve ni se borra, aunque esté en la carpeta: `.auditoria/`, `.prova` y los provisionales `.….nou` | `:652-658`, `:569-573` |

El servidor **no valida el contenido** más allá de que sea texto UTF-8: que un `resultat.json` corresponda a su `entrada.json` lo comprueba la página (`motor/expedient.js:71-84`). Lo que haya en las carpetas debe tratarse como no fiable al leerlo.

## 4. El estado que reciben las páginas

`GET /dades/expedient.js` devuelve `window.CEDIAL_DADES = <JSON>;` en ASCII y con las claves ordenadas (`portal/serveix.py:683-687`):

| Campo | Tipo | Valor |
|---|---|---|
| `format` | texto | `cedial-carpetes-1.0` (`portal/serveix.py:106`) |
| `limit` | entero | 1048576 |
| `carpetes` | objeto | `{carpeta: {fichero: texto}}` de los ficheros que existen; las 22 carpetas siempre aparecen, aunque vacías (`portal/serveix.py:660-671`) |

Un fichero que no se puede leer o que no es UTF-8 se omite en silencio del estado (`portal/serveix.py:667-670`). Sonda local: con el expediente vacío, el script empieza por `window.CEDIAL_DADES = {"carpetes": {"M00": {}, "M01": {}, …`.

**Cómo lo interpreta la página** (`motor/expedient.js:148-172`): un módulo consta como evaluado si tiene sus cuatro ficheros y, con `revisor/antecedents.js` cargado, `resultat.reproduccio.entrada_sha256` es la huella canónica de su `entrada`; si no, solo aporta su entrada como pendiente. Lo que hay en las carpetas y la página no recoge (por ejemplo un resultado que no es el de su entrada) no se toca hasta que la página cambia algo de la misma carpeta (`motor/expedient.js:210-212`, `:226-231`).

## 5. Entrada, resultado e informe de un módulo (RF-001 … RF-020)

Son los ficheros que escribe el motor. No se copian aquí: los contratos son `motor_cedial/contracte-m00.md` … `contracte-m18.md` y `motor_cedial/contracte-entrada.md` (M05); ver `docs/generada/api.md` §8.

| Entidad | Formato | Regla común | Fuente |
|---|---|---|---|
| Entrada | JSON, un objeto por módulo, con su `schema_version` (p. ej. `M00-1.0`) | Se rechazan claves repetidas, números no finitos y más de 100 niveles de anidamiento | `motor_cedial/__main__.py:14-70`; `motor_cedial/m00.py:31-34` |
| Resultado | JSON con claves ordenadas, sangría 2, sin escapar a ASCII, salto de línea final | Campos comunes (en M00): `modul`, `versio_motor`, `mode` (`prototip_no_aprovat`), `habilitat_per_dictamens` (`false`), `estat`, `reproduccio`, `limits`; el resto depende del módulo | `motor_cedial/__main__.py:95-96`; `motor_cedial/m00.py:46-52` |
| Informe | Markdown | Lo produce `report` de cada módulo | `motor_cedial/m00.py:55-60` |
| Resumen | Una línea de texto | `<estat>: <conclusión> / <régimen>. Prototip no aprovat.` | `motor_cedial/__main__.py:98-138`, `:159` |

Bloque `reproduccio`: `entrada_sha256` (SHA-256 del JSON canónico de la entrada: claves ordenadas, separadores `,` y `:`, sin escapar a ASCII), `paquet_sha256` (SHA-256 del `lock` del paquete) y `motor_sha256` (SHA-256 del fichero fuente del módulo, ADR-004) (`motor_cedial/m00.py:49-50`; `motor_cedial/m05.py:35-39`).

**Cadena de antecedentes (RN-013).** Una entrada que depende de otro módulo incorpora la entrada del antecedente y la huella de su resultado; el motor recalcula el antecedente y rechaza una huella que no coincide. Dependencias y campo de huella (`revisor/antecedents.js:7`): M06←M05 (`resultat_m05_sha256`); M07←M06; M09←M08; M10←M09; M11←M07, M09, M10 (`sha_m07`, `sha_m09`, `sha_m10`); M12←M09, M10; M13←M08, M09, M10; M15←M14; M16←M15.

**Estados de un módulo en la página** (`motor/expedient.js:286-327`): `avaluat` (en la sesión, con los antecedentes de ahora, todos vigentes), `desfasat` (se evaluó con un antecedente que cambió o ya no está), `a_punt` (no evaluado y sin antecedentes que falten), `falten` (no evaluado y le faltan antecedentes o los tiene desfasados).

**Paquetes de reglas.** Cada módulo tiene `motor_cedial/paquet-mNN.lock.json` con `versio`, `politica`, `estat`, `modul` y `fitxers`: lista de `{ruta, sha256}` (p. ej. M05: versión `M05-0.2.0-prototip`, estado `prototip_no_aprovat`, 8 ficheros). Si un fichero no coincide con su huella, el módulo falla con un error de integridad y no calcula (RF-025, RN-005). Hay 19 `lock` y 4 antiguos en `motor_cedial/versions/0.1.0/`.

## 6. Sesión de la página y expediente en un fichero

| Entidad | Formato | Contenido | Fuente |
|---|---|---|---|
| Sesión | `cedial-expedient-sessio-1.0` | `formulari` (texto o nulo), `formulari_nou` (booleano), `revisio` (texto o nulo), `moduls` (módulo → `{entrada, resultat, informe, resum}`, evaluados), `pendents` (módulo → texto de entrada sin evaluar). Un módulo está en `moduls` o en `pendents`, o en ninguno | `motor/expedient.js:22`, `:51`, `:53-69` |
| Dónde se guarda | `servidor` (carpetas), `pestanya` (`sessionStorage`, clave `cedial-expedient-sessio`) o `memoria` | Con `servidor` se envía fichero a fichero, en orden y solo lo que cambia | `motor/expedient.js:24`, `:207-282` |
| Expediente en un fichero | `cedial-expedient-desat-1.0` | `format`, `avis`, `moduls`: módulo → `{entrada, resultat}`. Al cargarlo el motor vuelve a evaluar cada entrada y los resultados guardados solo sirven para comparar; máximo 20 MiB | `motor/expedient.js:23`, `:26`, `:373-402` |
| Formulario exportado | `cedial-formulari-preparacio-1.0` | Ver §3 | `formulari/index.html:440` |
| Registro de supervisión | `tipus: registre-supervisio-cedial-1.0`, con `font` y `entrada_revisada` | Lo descarga «Desa supervisió» del revisor; en el sitio con las carpetas del servidor, «Exporta el registre de supervisió», y «Desa supervisió» guarda entonces la revisión en `revisio/revisio.json` (`T-019`) | `revisor/index.html:409`; `motor/pont.js:237-254 @ 346b4bf` |

## 7. Entidades de operación

### 7.1. Registro de auditoría (RF-029)

Fichero `.auditoria/registre.jsonl` en la carpeta de datos: una línea JSON canónica por registro, solo se añade, `fsync` tras cada línea, y si se escribe a medias se recorta al tamaño anterior (`portal/auditoria.py:200-215`). Fuera de la lista cerrada: no se sirve ni se puede escribir por HTTP y vaciar el expediente no lo toca. Se anota al guardar, quitar, vaciar y al intentar entrar con una credencial errónea (`ACCIONS`, `portal/auditoria.py:43`); las lecturas no se anotan.

| Campo | Tipo | Valor |
|---|---|---|
| `n` | entero | Correlativo desde 1 |
| `timestamp` | texto | UTC, `AAAA-MM-DDThh:mm:ss.mmmZ` |
| `actor` | texto | El usuario de la credencial compartida o `anonim` |
| `origen` | texto | La dirección de red del cliente que ve el proceso |
| `accio` | texto | `desa`, `treu`, `buida` o `autenticacio_fallida` |
| `recurs` | texto | `carpeta/fichero`, `*` (vaciar) o la ruta (autenticación, hasta 200 caracteres) |
| `resultat` | texto | `ok` si el estado es menor de 400; si no, `error` |
| `estat` | entero | Estado HTTP de la respuesta |
| `abans_sha256`, `despres_sha256` | texto o nulo | SHA-256 del fichero antes y después; en `buida`, `abans` es el SHA-256 del JSON canónico de `{ruta: sha256}` de lo que había |
| `mida` | entero o nulo | Octetos escritos |
| `correlation_id` | texto | El de la petición |
| `anterior` | texto | `empremta` del registro anterior; 64 ceros en el primero |
| `empremta` | texto | SHA-256 del JSON canónico del registro sin este campo |

Fuente: `portal/auditoria.py:44-59`, `:68-81`, `:173-198`. Solo hay huellas, nunca contenido, y ninguna credencial. Una acción que no se puede anotar no se hace (`AUD-500`). La cadena detecta cambios, no los impide, y no detecta que se hayan quitado los últimos registros si la última huella no se guardó fuera (`portal/auditoria.py:16-22`); la verifica `python portal/auditoria.py verifica <carpeta>`. Al arrancar se continúa la cadena y, si el último registro no es íntegro, el servicio no arranca (`portal/auditoria.py:133-155`). El registro **no lleva campo de versión o formato** (No encontrado). Un registro `ok` seguido de uno `error` de la misma acción y correlación significa que la acción se anotó y al final no se pudo hacer (`portal/serveix.py:1146-1156`).

### 7.2. Línea del registro del servicio

Una línea JSON (ASCII) por hecho, por la salida estándar; las que no se pueden escribir avisan por la de errores. Campos siempre presentes: `timestamp`, `level`, `service` (`avaluador-cedial`), `environment`, `version`, `message`, `correlation_id`, `trace_id`, `operation`. En las de petición, además `method`, `path` (hasta 200 caracteres), `status`, `duration_ms`, `bytes` y, si aplican, `user_id`, `error_code`, `detail`. Las copias de auditoría (`audit: true`) añaden `n`, `accio`, `recurs`, `resultat`, `abans_sha256`, `despres_sha256`, `mida`, `anterior`, `empremta` y **no** la dirección de origen. La línea de arranque añade `address`, `files`, `access`, `data_folder`, `audit_records`. Nunca se escriben contenido del expediente, consulta de la dirección ni credencial (`portal/serveix.py:287-321`, `:202`, `:876-915`, `:1233-1242`). Niveles: `DEBUG`, `INFO`, `WARN`, `ERROR` (`CEDIAL_NIVELL`).

### 7.3. Copia del expediente (RF-030)

Un zip creado con `portal/copia.py`: `manifest.json` y `dades/<carpeta>/<fichero>` (`portal/copia.py:20-27`, `:69-72`, `:345-360`).

| Elemento | Contenido |
|---|---|
| `manifest.json` | `format: cedial-copia-1.0`, `creada` (UTC, `AAAA-MM-DDThh:mm:ssZ`), `origen` (dirección sin credencial o ruta de la carpeta) y `fitxers`: lista, por ruta, de `{ruta, mida, sha256}` |
| `dades/<carpeta>/<fichero>` | Cada fichero, tal cual |

Se rechaza: entradas repetidas, entradas que el manifiesto no dice o al revés, rutas fuera de la lista cerrada, mida o empremta que no coinciden, más de 1 MiB, no UTF-8, compresión que no sea `STORED` o `DEFLATED`, manifiesto con campos que no son exactamente `ruta`, `mida`, `sha256` (`portal/copia.py:80-82`, `:382-478`). El zip no se extrae nunca al disco. No incluye la auditoría ni va cifrado (`portal/copia.py:20-21`).

### 7.4. Métricas

Doce familias en la memoria del proceso (`docs/generada/api.md` §3.2).

## 8. Versiones de formato (lo más parecido a «migraciones»)

| Formato | Versión | Dónde se declara | Cómo se comprueba |
|---|---|---|---|
| Estado de las carpetas | `cedial-carpetes-1.0` | `portal/serveix.py:106` | La página y `portal/copia.py` rechazan otro (`motor/expedient.js:262`; `portal/copia.py:262-263`) |
| Copia | `cedial-copia-1.0` | `portal/copia.py:69` | `comprova` y `restaura` rechazan otra (`portal/copia.py:428-429`) |
| Sesión de la página | `cedial-expedient-sessio-1.0` | `motor/expedient.js:22` | `neteja` descarta lo que no la lleva (`motor/expedient.js:53-55`) |
| Expediente en un fichero | `cedial-expedient-desat-1.0` | `motor/expedient.js:23` | `llegeixDesat` (`motor/expedient.js:392`) |
| Formulario | `cedial-formulari-preparacio-1.0` | `formulari/index.html:440` | `formulari/index.html:443` |
| Entrada de cada módulo | `schema_version` por módulo (`M00-1.0`, …) | `motor_cedial/m00.py:33` y análogos | Cada `validate` |
| Paquete de reglas | `versio` del `lock` (p. ej. `M05-0.2.0-prototip`) | `motor_cedial/paquet-mNN.lock.json` | Huella de cada fichero (RF-025) |
| Intérprete | Pyodide `314.0.8`, Python `3.14.2`, licencia MPL-2.0 | `portal/pyodide.lock.json` | Tamaño y SHA-256 del archivo y de cada fichero (`portal/obte_pyodide.py:9-14`) |
| Manifiesto del motor | sin campo de versión de formato; lleva `versio` (identificador del código publicado) y `pyodide` | `portal/construeix.py:153` | `motor/executor.mjs:79-99` |
| Registro de auditoría | sin versión (No encontrado) | — | `portal/auditoria.py:98-130` |

Migraciones de datos guardados: No encontrado en el código ni en specs. Al cambiar de formato no hay código que convierta lo guardado; `restaura` y la página rechazan lo que no reconocen.

## 9. Configuración que afecta a los datos

| Variable | Efecto | Fuente |
|---|---|---|
| `CEDIAL_DADES` | Carpeta de datos (si no, `_dades/` en la raíz) | `portal/serveix.py:96`, `:703-705` |
| `CEDIAL_USUARI`, `CEDIAL_CONTRASENYA` | Credencial compartida; las dos o ninguna | `portal/serveix.py:91`, `:690-700` |
| `CEDIAL_ESCRIPTURES_PER_MINUT` | Escrituras por minuto y dirección, 1-100 000; por defecto 300 | `portal/serveix.py:98-99`, `:717-724` |
| `CEDIAL_ENTORN`, `CEDIAL_VERSIO`, `CEDIAL_NIVELL` | Entorno, versión y nivel del registro; por defecto `local`, huella del sitio e `INFO` | `portal/serveix.py:166`, `:534-545` |
| `PORT` | Puerto; por defecto 8080 | `portal/serveix.py:86`, `:708-714` |
| `CEDIAL_EXIGEIX_PYODIDE` | Solo pruebas: hace obligatorias las del motor en el navegador | `railpack.json:13`; `.env.example:33-35` |
| `GITHUB_SHA` | Solo al construir: siete primeros caracteres como versión del sitio | `portal/construeix.py:250` |

Ningún secreto se guarda en el repositorio ni en la carpeta de datos (`.env.example:1-4`).

## 10. Diferencias con `docs/specs/modelo_datos.md` @ `1e9e8da`

> **Sección rehecha en la nueva ejecución de `T-F08-01` (TP-1 de `docs/auditorias/T-F08-05.md` §6).** La versión anterior comparaba con la spec de `5c089f8`, antes de su reescritura. Esta compara con `git show 1e9e8da:docs/specs/modelo_datos.md`. El código citado es el mismo en `5c089f8` y en `1e9e8da` (`git diff 5c089f8 1e9e8da -- portal/serveix.py portal/auditoria.py portal/copia.py motor/expedient.js` no devuelve nada). Todas son propuestas a la persona que decide.

### 10.1. Diferencias que siguen

| N.º | Spec (`@ 1e9e8da`) | Código (`@ 1e9e8da`) | Efecto | Pregunta |
|---|---|---|---|---|
| M-03 | `docs/specs/modelo_datos.md:99` → «`cedial-expedient-sessio-1.0`»: nombra el formato de la sesión y no sus campos | La sesión tiene `format`, `formulari`, `formulari_nou`, `revisio`, `moduls` y `pendents` (`motor/expedient.js:51` → «formulari_nou: false»; `:57`, `:109-110`) | `formulari_nou` (el formulario recibido todavía no cargado en el revisor) no se recoge | `Q-211` |
| M-04 | `docs/specs/modelo_datos.md:51` → «No se sirve ni se borra, aunque esté en la carpeta» (sin decir cuáles son) | Hay ficheros propios del servidor en la carpeta de datos: `.auditoria/` (`portal/auditoria.py:39`), el fichero de comprobación `.prova` (`portal/serveix.py:228` → «PROVA = '.prova'»; `:569-573`) y los provisionales `.….nou` (`portal/serveix.py:634` → «'.' + fitxer.name + '.nou'») | Informativo: la spec nombra `.auditoria/` (§3.2) pero no `.prova` ni `.….nou` | `Q-211` |
| M-05 | `docs/specs/modelo_datos.md:57-58` (§2.2) describe el estado que reciben las páginas y no dice qué pasa con un fichero ilegible | Un fichero que no se puede leer o no es UTF-8 se omite del estado en silencio (`portal/serveix.py:667-670` → «except (OSError, UnicodeDecodeError):») | Comportamiento no descrito | `Q-211` |
| M-06 | `docs/specs/modelo_datos.md:119-120` (§3.2) describe los campos del registro y `:209` (§7) → «Añadir campos no rompe la cadena» | Los campos coinciden con `CAMPS` (`portal/auditoria.py:44-59`); el registro no lleva campo de versión de formato | Coincide en los campos; la ausencia de versión no está dicha | `Q-115` |

### 10.2. Diferencias de la versión anterior que ya no existen

- **M-01** (registro de auditoría, copia y métricas «a construir»): `git grep -i "a construir" 1e9e8da -- docs/specs/modelo_datos.md` devuelve 0 coincidencias; el §3 de la spec los describe como existentes (`docs/specs/modelo_datos.md:117` → «### 3.2. Registro de auditoría (I01, `T-002`; RF-029)»).
- **M-02** (variables): `docs/specs/modelo_datos.md:166` → «`CEDIAL_ESCRIPTURES_PER_MINUT`», con el rango de 1 a 100 000, y las tres variables de entorno ya no están «a construir».
- **M-07** (migraciones): nunca fue una discordancia; la spec sigue diciendo `docs/specs/modelo_datos.md:202` → «No hay base de datos ni migraciones de esquema».
- **M-08** (citas de línea desfasadas): un guion comprobó 304 citas `ruta:líneas (símbolo)` de `docs/specs/arquitectura.md`, `docs/specs/modelo_datos.md` y `docs/specs/api/` contra `1e9e8da`: 0 fallos (el símbolo está en las líneas citadas). Otras 56 no llevan símbolo y no se comprobaron.

`Q-113` no afecta a este documento. Detalle de la comparación en el §5.1 del log de esta ejecución (`docs/logs/T-F08-01_20261215-0251.md`).

### 10.3. Coincide con el código

22 carpetas y 87 ficheros; 1 MiB; texto UTF-8; escritura atómica; `cedial-carpetes-1.0`; forma de `window.CEDIAL_DADES`; campos del registro de auditoría y de la copia; las dependencias entre módulos.

## 11. Datos personales

La clasificación y el inventario de datos personales están en `docs/specs/modelo_datos.md` §5 y no se repiten. Lo que se comprueba en el código: la dirección de red (`origen`) solo va a la auditoría y no al registro por petición (`portal/serveix.py:202`, `:895`); `X-Forwarded-For` no se lee; el contenido del expediente, la consulta de la dirección y las credenciales nunca llegan al registro (`portal/serveix.py:290-291`). Todo dato del entorno de validación es ficticio (resumen §10).

## 12. No encontrado en el código ni en specs

- Migraciones, herramienta de migración y versión de esquema de base de datos.
- Un campo de versión en el registro de auditoría.
- Política de retención aplicada por el código (la auditoría no rota; el expediente dura hasta que alguien lo vacía).
- Cifrado en reposo del expediente, de la auditoría y de las copias.
- Esquemas formales (JSON Schema) de las entradas y los resultados del motor.

## 13. Estado propuesto

`CT-59` (parte de modelo de datos): `PENDING` con «Propuesto `PASS`»: cada entidad y formato tiene su fuente en el código, las migraciones se listan (no hay) y las diferencias con la spec están en el §10. Lo aprueba el responsable técnico.
