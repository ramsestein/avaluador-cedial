# Modelo de datos — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, segunda ejecución; petición `P-001`).
> **Commit de referencia:** `5c089f8`. Toda cita `ruta:líneas` se refiere a ese commit; el nombre entre paréntesis es el símbolo o el texto que contienen esas líneas.
> No hay base de datos (ADR-006). El «modelo» son ficheros de texto con formato declarado y huellas que los enlazan. Lo que añadió I01 se nombra con su tarea; su diseño está en `docs/specs/incrementos/I01/diseno_tecnico.md`.

## 1. Vista general

```mermaid
erDiagram
  EXPEDIENTE ||--o| FORMULARIO : "formulari/formulari.json"
  EXPEDIENTE ||--o| REVISION : "revisio/revisio.json"
  EXPEDIENTE ||--o{ PASO_MODULO : "M00 … M18"
  PASO_MODULO ||--|| ENTRADA : "entrada.json"
  PASO_MODULO ||--o| RESULTADO : "resultat.json"
  PASO_MODULO ||--o| INFORME : "informe.md"
  RESULTADO }o--|| PAQUETE_REGLAS : "paquet_sha256"
  RESULTADO }o--|| MODULO_MOTOR : "motor_sha256"
  RESULTADO ||--|| ENTRADA : "entrada_sha256"
  ENTRADA }o--o{ RESULTADO : "antecedentes por huella (RN-013)"
  PAQUETE_REGLAS ||--|| LOCK : "paquet-mNN.lock.json"
  SITIO ||--|| MANIFIESTO_MOTOR : "motor/paquet.json"
  SITIO ||--|| INTERPRETE : "pyodide.lock.json"
  EXPEDIENTE ||--o{ REGISTRO_AUDITORIA : ".auditoria/registre.jsonl (T-002)"
  EXPEDIENTE ||--o{ COPIA : "zip con manifiesto (T-004)"
```

## 2. Expediente y motor

### 2.1. Expediente en las carpetas del servidor (RF-027, RN-014)

Un solo expediente, compartido: el contenido de la carpeta de datos (`portal/serveix.py:703-705` (`def carpeta_dades`)).

| Carpeta | Ficheros admitidos | Quién lo escribe |
|---|---|---|
| `formulari/` | `formulari.json`, `pendent-de-revisio.txt` | El formulario |
| `revisio/` | `revisio.json` | El revisor |
| `M00/` … `M18/` (19 carpetas) | `entrada.json`, `resultat.json`, `informe.md`, `resum.txt` | El revisor (M04–M06) y la página del expediente (el resto) |

Fuente: `portal/serveix.py:115-123` (`MODULS`, `CARPETES = {`). Son 22 carpetas y, como máximo, 87 ficheros: los cuatro de cada módulo y, en `M19/`, cuatro más (`dictamen.md`, `orientacio.md`, `dictamen-signat.md` y `signatura.json`; ADR-012).

| Restricción | Valor | Dónde se impone |
|---|---|---|
| Rutas | Solo `carpeta/fichero` de la lista; cualquier otra, `404` con `DAD-404` | `portal/serveix.py:592-597` (`def fitxer`), `portal/serveix.py:1121-1124` (`DAD-404`) |
| Contenido | Texto UTF-8 válido; si no, `400` con `DAD-400-UTF8` | `portal/serveix.py:1083-1095` (`DAD-400-UTF8`) |
| Tamaño | ≤ 1 048 576 bytes por fichero; si no, `413` con `DAD-413` | `portal/serveix.py:108` (`LIMIT = 1024 * 1024`), `portal/serveix.py:1083-1095` (`DAD-413`) |
| Integridad de escritura | Fichero entero o intacto: provisional + `os.replace`, con cerrojo | `portal/serveix.py:632-644` (`os.replace`) |
| Unicidad | Un fichero por nombre y carpeta; escribir sustituye | `portal/serveix.py:632-644` (`def desa`) |
| Concurrencia | Gana la última escritura: no hay versión ni bloqueo optimista. No encontrado en el código ningún control de escrituras concurrentes sobre el mismo fichero más allá del cerrojo | `portal/serveix.py:548-553` (`self.pany = threading.Lock()`) |
| Borrado | Un fichero (`DELETE` de su ruta) o todos (`DELETE /dades/`) | `portal/serveix.py:646-658` (`def treu`, `def buida`) |
| Lo ajeno a la lista | No se sirve ni se borra, aunque esté en la carpeta | `tests/test_desplegament.py:402` (`test_nothing_but_the_files_of_the_circuit_can_be_stored`) |

El servidor **no valida el contenido** más allá de que sea texto: que un `resultat.json` corresponda a su `entrada.json` lo comprueba la página (`motor/expedient.js:71-84` (`entrada_sha256 !== empremta`)). Lo que haya en las carpetas se trata como no fiable al leerlo.

### 2.2. Estado que reciben las páginas

`GET /dades/expedient.js` devuelve un script que asigna `window.CEDIAL_DADES` (`portal/serveix.py:683-687` (`def estat`)):

| Campo | Tipo | Valor |
|---|---|---|
| `format` | texto | `cedial-carpetes-1.0` (`portal/serveix.py:106` (`FORMAT_CARPETES`)) |
| `limit` | entero | 1048576 |
| `carpetes` | objeto | `{carpeta: {fichero: texto}}`; las carpetas vacías también aparecen (`portal/serveix.py:660-671` (`def tot`)) |

Se serializa en ASCII con claves ordenadas, para que ningún texto guardado pueda cerrar el script (`portal/serveix.py:686-687` (`ensure_ascii=True`); `tests/test_desplegament.py:487` (`test_all_the_folders_travel_compressed_and_no_text_can_break_the_script`)).

### 2.3. Entrada, resultado e informe de un módulo (RF-001 … RF-020)

| Entidad | Formato | Definición |
|---|---|---|
| Entrada | JSON, un objeto por módulo | Contrato de cada módulo: `motor_cedial/contracte-m00.md` … `contracte-m18.md` y `motor_cedial/contracte-entrada.md` (M05). La lectura rechaza claves duplicadas y anidamientos excesivos (`motor_cedial/__main__.py:17` (`def no_duplicates`), `motor_cedial/__main__.py:34` (`def check_nesting`)) |
| Resultado | JSON | Lo produce cada módulo; campos comunes en M00 (`motor_cedial/m00.py:46-52` (`reproduccio`)): `modul`, `versio_motor`, `mode`, `habilitat_per_dictamens` (`false`), `estat`, `reproduccio` y `limits` |
| Informe | Markdown | Lo produce cada módulo; dice que el resultado no está aprobado |
| Resumen | Texto, una línea | La primera línea de la salida del motor (`motor/expedient.js:488` (`resum: linies[0]`); `motor_cedial/__main__.py:112` (`def summary`)) |

Bloque `reproduccio` (`motor_cedial/m00.py:49-50` (`motor_sha256`)):

| Campo | Qué es |
|---|---|
| `entrada_sha256` | SHA-256 del JSON canónico de la entrada (claves ordenadas, separadores `,` y `:`, sin escapar a ASCII) |
| `paquet_sha256` | SHA-256 del `lock` del paquete de reglas |
| `motor_sha256` | SHA-256 del fichero fuente del módulo (ADR-004) |

**Cadena de antecedentes (RN-013).** Una entrada que depende de otro módulo incorpora la entrada del antecedente y la huella de su resultado; el motor recalcula el antecedente y rechaza una huella que no coincide. Dependencias en `revisor/antecedents.js`: M06←M05; M07←M06; M09←M08; M10←M09; M11←M07, M09, M10; M12←M09, M10; M13←M08, M09, M10; M15←M14; M16←M15.

**Estados de un resultado.** `resolt`, `pendent_informacio`, `revisio_experta` y los propios de cada módulo; lo desconocido no se convierte en negativo (RN-002, RN-004).

### 2.4. Paquetes de reglas y `lock` (RF-025, RN-005)

Cada módulo tiene su paquete y un `motor_cedial/paquet-mNN.lock.json` con la ruta y la huella de cada fichero. Si un fichero no coincide, el módulo lanza un error de integridad y no calcula (`motor_cedial/m05.py:109-123` (`El paquet ha canviat`)). El `lock` es la unidad de versión de las reglas: su huella es el `paquet_sha256`.

### 2.5. Formulario, revisión y sesión

| Entidad | Formato | Fuente |
|---|---|---|
| Formulario exportado | JSON `cedial-formulari-preparacio-1.0` con `creat_localment`, `estat` y las respuestas dadas; una pregunta sin respuesta no se exporta (RN-012) | `formulari/index.html:440` (`cedial-formulari-preparacio-1.0`) |
| Borrador del formulario | El mismo objeto en el `localStorage` del navegador, clave `cedial-formulari-preparacio` | `formulari/index.html:460-461` (`DRAFT='cedial-formulari-preparacio'`) |
| Revisión | Registro de supervisión `registre-supervisio-cedial-1.0` | `revisor/index.html:409` (`registre-supervisio-cedial-1.0`); `pipeline/index.html:59` (`registre-supervisio-cedial-1.0`) |
| Sesión de la página del expediente | `cedial-expedient-sessio-1.0` | `motor/expedient.js:22` (`cedial-expedient-sessio-1.0`) |
| Expediente guardado en un fichero | `cedial-expedient-desat-1.0`; al cargarlo, el motor vuelve a evaluar | `motor/expedient.js:23` (`cedial-expedient-desat-1.0`), `motor/expedient.js:384` (`function llegeixDesat`) |

### 2.6. Sitio construido

| Entidad | Contenido | Fuente |
|---|---|---|
| Lista de publicación | Los únicos ficheros del repositorio que llegan al sitio | `portal/construeix.py:44-61` (`PUBLICAT`) |
| Manifiesto del motor (`motor/paquet.json`) | Ruta, tamaño y SHA-256 de cada fichero del motor | `portal/construeix.py:139` (`def lloc_motor`); se verifica en `motor/executor.mjs:79` (`export async function munta`) |
| `portal/pyodide.lock.json` | Versión 314.0.8, licencia, origen, tamaño y huella del archivo y de cada fichero | `portal/obte_pyodide.py:27` (`pyodide.lock.json`) |
| Marca de carpeta construida | Identifica una carpeta escrita por el constructor: solo esas se reescriben | `portal/construeix.py:63` (`MARCA = '.portal-cedial'`) |

## 3. Datos de operación

### 3.1. Línea de log (base, `T-F04-03`)

No es un dato persistente de la aplicación: sale por la salida estándar y lo conserva la plataforma. Campos en `docs/specs/observabilidad.md` §2; los escribe `portal/serveix.py:305-321` (`def linia`).

### 3.2. Registro de auditoría (I01, `T-002`; RF-029)

Fichero `<carpeta de datos>/.auditoria/registre.jsonl` (`portal/auditoria.py:39` (`CARPETA, FITXER = '.auditoria', 'registre.jsonl'`)), una línea JSON por registro; solo se añade. Fuera de la lista cerrada: no se sirve por HTTP ni lo borra «vaciar». Campos en `portal/auditoria.py:44-59` (`CAMPS = (`):

| Campo | Tipo | Restricción |
|---|---|---|
| `n` | entero | Correlativo desde 1, sin saltos |
| `timestamp` | texto | UTC, con milisegundos, acabado en `Z` (`portal/auditoria.py:158-160` (`def ara`)) |
| `actor` | texto | El usuario de la credencial compartida o `anonim` |
| `origen` | texto | Dirección de red del cliente tal como la ve el proceso (§5) |
| `accio` | texto | `desa`, `treu`, `buida` o `autenticacio_fallida` (`portal/auditoria.py:43` (`ACCIONS`); la constante no se usa en el código: `Q-099`) |
| `recurs` | texto | `carpeta/fichero` de la lista, o `*` |
| `resultat` | texto | `ok` si `estat` < 400; si no, `error` (`portal/auditoria.py:183` (`'ok' if estat < 400 else 'error'`)) |
| `estat` | entero | Estado HTTP |
| `abans_sha256` | texto o nulo | SHA-256 del fichero antes; nulo si no existía. En `buida`, huella del conjunto (`portal/auditoria.py:79-81` (`def empremta_del_conjunt`)) |
| `despres_sha256` | texto o nulo | SHA-256 después; nulo si se ha quitado o si falló |
| `mida` | entero o nulo | Bytes escritos |
| `correlation_id` | texto | El de la petición |
| `anterior` | texto | `empremta` del registro anterior; 64 ceros en el primero (`portal/auditoria.py:41` (`INICI = '0' * 64`)) |
| `empremta` | texto | SHA-256 del JSON canónico del registro sin este campo (`portal/auditoria.py:73-76` (`def empremta`)) |

Reglas: el JSON canónico es el del motor (`portal/auditoria.py:68-70` (`def canonic`)). El registro guarda huellas, **nunca contenido** (RNF-005). La escritura es sin memoria intermedia y con `fsync`; una línea a medias se trunca (`portal/auditoria.py:200-215` (`os.fsync`)). El registro se escribe antes de hacer efectivo el cambio, bajo el mismo cerrojo; si no se puede escribir, el cambio no se hace (`portal/serveix.py:629-630` (`si no se’n pot deixar constància el canvi no es fa`)).

### 3.3. Copia del expediente (I01, `T-004`; RF-030)

Un zip (`portal/copia.py:19-20` (`manifest.json`)):

| Entrada del zip | Contenido |
|---|---|
| `manifest.json` | `format: cedial-copia-1.0` (`portal/copia.py:69` (`FORMAT = 'cedial-copia-1.0'`)); `creada`; `origen`; de cada fichero, `ruta`, `mida` y `sha256` (`portal/copia.py:76` (`CAMPS = {'ruta', 'mida', 'sha256'}`)) |
| `dades/<carpeta>/<fichero>` | Cada fichero del expediente, tal cual (`portal/copia.py:72` (`DADES = 'dades/'`)) |

Restricciones: solo rutas de la lista cerrada (`portal/copia.py:74` (`RUTES = tuple(sorted(`)); cada fichero, texto UTF-8 de hasta 1 MiB; el zip contiene exactamente el manifiesto y lo que dice. No se extrae nunca al disco. La copia **no incluye la auditoría** ni va cifrada (§6).

### 3.4. Métricas (I01, `T-001`)

En memoria del proceso; no se persisten (`portal/serveix.py:402` (`class Metriques`)). Catálogo en `docs/specs/observabilidad.md` §4.

### 3.5. Tabla del límite (I01, `T-003`)

En memoria: por dirección, los instantes de las últimas escrituras y de las credenciales no válidas, como mucho 10 000 direcciones (`portal/serveix.py:357-399` (`class Limit`), `portal/serveix.py:211` (`ADRECES = 10_000`)). Se pierde al reiniciar.

## 4. Configuración

| Variable | Uso | Fuente |
|---|---|---|
| `PORT` | Puerto de escucha; 8080 por defecto | `portal/serveix.py:708-714` (`def port_de`) |
| `CEDIAL_USUARI`, `CEDIAL_CONTRASENYA` | Credencial compartida; las dos o ninguna | `portal/serveix.py:91` (`CEDIAL_USUARI`), `portal/serveix.py:690-700` (`def credencial`) |
| `CEDIAL_DADES` | Carpeta de datos | `portal/serveix.py:96` (`CARPETA_DADES = 'CEDIAL_DADES'`) |
| `CEDIAL_ESCRIPTURES_PER_MINUT` | Escrituras por minuto y dirección; entero de 1 a 100 000; 300 por defecto; otro valor impide arrancar (`T-013`) | `portal/serveix.py:98-99` (`ESCRIPTURES`), `portal/serveix.py:717-724` (`def limits_de`) |
| `CEDIAL_ENTORN`, `CEDIAL_VERSIO`, `CEDIAL_NIVELL` | Entorno, versión y nivel del log | `portal/serveix.py:166` (`ENTORN, VERSIO, NIVELL`) (`T-F04-03`) |
| `CEDIAL_EXIGEIX_PYODIDE` | Solo pruebas: hace obligatorias las del intérprete real | `railpack.json:13` (`CEDIAL_EXIGEIX_PYODIDE=1`) |

Todas están descritas en `.env.example`. Ningún secreto se guarda en el repositorio ni en la carpeta de datos. Qué límite está en vigor no lo dice el servicio al arrancar (`Q-086`).

## 5. Inventario de datos personales

En el entorno de validación **solo hay datos ficticios** (S-002; resumen §10). El inventario recoge los campos que podrían contener datos personales si alguien los introdujera o en un uso real, y los que genera el propio sistema.

| Dato | Dónde | ¿Personal? | Propietario | Protección | Retención |
|---|---|---|---|---|---|
| Solicitante, organización, responsables, conflictos de interés | Formulario y entrada M01 (`motor_cedial/contracte-m01.md`) | Sí, si son reales. En validación, ficticios | Responsable del proyecto (resumen §10) | Aviso de uso; contraseña compartida opcional; sin cifrado en reposo | Hasta que alguien vacía el expediente o un despliegue sin volumen (resumen §10) |
| Actores: nombre, entidad, país | Entrada M04 (`motor_cedial/contracte-m04.md`) | Sí, si son personas físicas reales | Ídem | Ídem | Ídem |
| Quien revisa, emite o firma | Entradas M03, M05, M06, M15 y M17 (sus `contracte-mNN.md`) | Sí, en un uso real | Ídem | Ídem | Ídem |
| Datos de pacientes | **No deben introducirse** (`formulari/index.html:93` (`No incloguis dades identificatives de pacients`); `GUIA-VALIDACIO.md:8` (`ficticis`)). Sin control técnico (R-005) | Categoría especial, si ocurriera | — | Aviso de uso | Si ocurre: vaciar el expediente y tratarlo como incidente (`T-F10-02`) |
| Borrador del formulario | `localStorage` de cada navegador | Igual que el formulario | Quien lo rellena | Queda en su navegador | Hasta que la persona lo borra |
| Usuario de la credencial compartida (`user_id` del log, `actor` de la auditoría) | Log y auditoría | No: cuenta compartida (R-011) | Responsable de operación | — | La del log y la de la auditoría |
| Dirección de red del cliente (`origen`) | Solo en la auditoría; **no** en el log (AGENTS.md §17) | **Sí, cuando es la del equipo de la persona.** Detrás del proxy, el proceso ve la del proxy; `X-Forwarded-For` no se lee (`Q-022`) | Responsable de seguridad | El fichero no se sirve por HTTP; solo lo lee quien tiene acceso al volumen | Mientras dure la fase de validación; se borra con el volumen |
| Credencial (`CEDIAL_CONTRASENYA`) | Variable de la plataforma | Secreto | Administrador (USR-008) | No se escribe en log, auditoría, copia ni repositorio | Hasta que se rota |

**Retención.** El resumen no fija una política de retención (§10): en validación el expediente dura hasta que alguien lo vacía. Propuesta: log, la retención de la plataforma (**no verificada**; `T-F09-05`); auditoría, mientras dure la fase de validación (no rota: `Q-031`); copias, las que el administrador conserve, bajo su custodia. No contradice el resumen, que deja la retención de los registros de RF-029 al diseño de I01.

**Base jurídica, EIPD, derechos:** `N/A` propuesto en el resumen mientras solo haya datos ficticios (§10).

## 6. Clasificación y protección

| Información | Clasificación (resumen §10) | En tránsito | En reposo |
|---|---|---|---|
| Código, reglas, ejemplos sintéticos | Pública | HTTPS | Repositorio público |
| Expediente del entorno de validación | Ficticia; accesible con la dirección y, si la hay, la contraseña | HTTPS en la plataforma (`T-F09-05`) | En claro en el volumen |
| Auditoría | Interna de operación | No viaja | En claro en el volumen; íntegra por encadenamiento |
| Copias | Igual que el expediente | La misma conexión que la aplicación | **Sin cifrar.** El Estándar §7.8 pide copias cifradas: con datos ficticios se propone la excepción en `T-F07-03`; con datos reales, la cifra quien opera |

## 7. Evolución del formato («migraciones»)

No hay base de datos ni migraciones de esquema: `N/A` propuesto para CT-65 (ADR-006). Lo que puede cambiar son los formatos de fichero:

| Cambio | Estrategia | Vuelta atrás |
|---|---|---|
| Lista de carpetas o forma del estado | Subir la versión (`cedial-carpetes-1.1`). Las páginas comprueban el formato antes de usar las carpetas (`motor/expedient.js:262` (`dades.format === CARPETES`)). Antes de desplegar, copia con `portal/copia.py` | Redesplegar la versión anterior y restaurar la copia |
| Contrato de entrada o reglas | Versión nueva del motor o del paquete (ADR-004): los resultados anteriores no se modifican (RN-008) | Los anteriores siguen siendo reproducibles con su commit |
| Formato de la copia | Subir `cedial-copia-1.0`; la restauración rechaza un formato que no conoce | — |
| Formato de la auditoría | Añadir campos no rompe la cadena; cambiar el cálculo de `empremta` exige un fichero nuevo y anotar la última huella del anterior | — |
| Pyodide | Cambiar `portal/pyodide.lock.json` y volver a comprobar la igualdad con la línea de órdenes | Restaurar el `lock` anterior |

## 8. Datos de prueba

Solo sintéticos (resumen §10): `exemples/`, `tests/casos_m05.json` y el expediente que genera `portal/expedient_demo.py` con el motor actual, de modo que sus huellas corresponden al código vigente. El formulario de ejemplo sitúa su caso ficticio en un hospital real (R-008, Q-012).
