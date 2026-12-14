# Modelo de datos — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, petición `P-001`).
> **Citas:** comprobadas el 2026-12-14 contra el commit `73e21de`. `T-F04-03` está modificando `portal/serveix.py` en paralelo.
> No hay base de datos (ADR-006). El «modelo» son ficheros de texto con formato declarado y huellas que los enlazan. Lo que no existe todavía va marcado **«a construir»**.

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
  EXPEDIENTE ||--o{ REGISTRO_AUDITORIA : "a construir (T-002)"
  EXPEDIENTE ||--o{ COPIA : "a construir (T-004)"
```

## 2. Entidades existentes

### 2.1. Expediente en las carpetas del servidor (RF-027, RN-014)

Un solo expediente, compartido. Es el contenido de la carpeta de datos (`portal/serveix.py:60-61`, `:236-238`).

| Carpeta | Ficheros admitidos | Quién lo escribe |
|---|---|---|
| `formulari/` | `formulari.json`, `pendent-de-revisio.txt` | El formulario |
| `revisio/` | `revisio.json` | El revisor |
| `M00/` … `M18/` (19 carpetas) | `entrada.json`, `resultat.json`, `informe.md`, `resum.txt` | El revisor (M04–M06) y la página del expediente (el resto) |

Fuente: `portal/serveix.py:71-77`. Son 21 carpetas y, como máximo, 79 ficheros.

| Restricción | Valor | Dónde se impone |
|---|---|---|
| Rutas | Solo `carpeta/fichero` de la lista; cualquier otra, `404` | `portal/serveix.py:172-177` |
| Contenido | Texto UTF-8 válido | `portal/serveix.py:390-393` |
| Tamaño | ≤ 1 048 576 bytes por fichero | `portal/serveix.py:70`, `:386-387` |
| Integridad de escritura | Fichero entero o intacto (provisional + `os.replace`, con cerrojo) | `portal/serveix.py:186-191` |
| Unicidad | Un fichero por nombre y carpeta; escribir sustituye | `portal/serveix.py:186-191` |
| Concurrencia | Gana la última escritura; sin versión ni bloqueo optimista | `portal/README.md:122` |
| Borrado | Un fichero (`DELETE` de su ruta) o todos (`DELETE /dades/`) | `portal/serveix.py:193-201` |
| Lo ajeno a la lista | No se sirve ni se borra, aunque esté en la carpeta | `tests/test_desplegament.py:399` |

El servidor **no valida el contenido** de los ficheros más allá de que sean texto: que un `resultat.json` corresponda a su `entrada.json` lo comprueba la página (`motor/expedient.js:71-84`), no el servidor. Lo que haya en las carpetas debe tratarse como no fiable al leerlo.

### 2.2. Estado que reciben las páginas

`GET /dades/expedient.js` devuelve un script que asigna `window.CEDIAL_DADES` (`portal/serveix.py:216-220`):

| Campo | Tipo | Valor |
|---|---|---|
| `format` | texto | `cedial-carpetes-1.0` (`portal/serveix.py:68`) |
| `limit` | entero | 1048576 |
| `carpetes` | objeto | `{carpeta: {fichero: texto}}`; las carpetas vacías también aparecen (`portal/serveix.py:203-214`) |

Se serializa en ASCII con claves ordenadas, para que ningún texto guardado pueda cerrar el script (`portal/serveix.py:219-220`; `tests/test_desplegament.py:484`).

### 2.3. Entrada, resultado e informe de un módulo (RF-001 … RF-020)

| Entidad | Formato | Definición |
|---|---|---|
| Entrada | JSON, un objeto por módulo | Contrato de cada módulo: `motor_cedial/contracte-m00.md` … `contracte-m18.md` y `motor_cedial/contracte-entrada.md` (M05). La lectura rechaza claves duplicadas y más de 100 niveles de anidamiento (`motor_cedial/__main__.py:14`, `:58-70`) |
| Resultado | JSON | Lo produce `evaluate` de cada módulo. Campos comunes comprobados en M00 (`motor_cedial/m00.py:46-52`): `modul`, `versio_motor`, `mode` (`prototip_no_aprovat`), `habilitat_per_dictamens` (`false`), `estat`, `reproduccio` y `limits`. El resto de campos depende del módulo |
| Informe | Markdown | Lo produce `report` de cada módulo (`motor_cedial/m00.py:55-60`); lleva la marca «PROTOTIP NO APROVAT» |
| Resumen | Texto, una línea | La primera línea que escribe la línea de órdenes (`motor/expedient.js:488`; `motor_cedial/__main__.py:112-138`) |

Bloque `reproduccio` (`motor_cedial/m00.py:49-50`):

| Campo | Qué es |
|---|---|
| `entrada_sha256` | SHA-256 del JSON canónico de la entrada (`motor_cedial/m05.py:35-39`: claves ordenadas, separadores `,` y `:`, sin escapar a ASCII) |
| `paquet_sha256` | SHA-256 del `lock` del paquete de reglas |
| `motor_sha256` | SHA-256 del fichero fuente del módulo (ADR-004) |

**Cadena de antecedentes (RN-013).** Una entrada que depende de otro módulo incorpora la entrada del antecedente y la huella de su resultado; el motor recalcula el antecedente y rechaza una huella que no coincide. Dependencias (`revisor/antecedents.js:7`): M06←M05; M07←M06; M09←M08; M10←M09; M11←M07, M09, M10; M12←M09, M10; M13←M08, M09, M10; M15←M14; M16←M15.

**Estados de un resultado.** `resolt`, `pendent_informacio`, `revisio_experta` y los propios de cada módulo; el motor no convierte lo desconocido en negativo (RN-002, RN-004).

### 2.4. Paquetes de reglas y `lock` (RF-025, RN-005)

Cada módulo tiene su paquete de reglas y un `motor_cedial/paquet-mNN.lock.json` con la ruta y la huella de cada fichero del paquete. Si un fichero no coincide con su huella, el módulo lanza un error de integridad y no calcula (`motor_cedial/m05.py:105-125`; `tests/test_m05.py`, `tests/test_m06.py`). El `lock` es la unidad de versión de las reglas: su huella es el `paquet_sha256` de cada resultado.

### 2.5. Formulario y revisión

| Entidad | Formato | Fuente |
|---|---|---|
| Formulario exportado | JSON con `format: cedial-formulari-preparacio-1.0`, `creat_localment`, `estat: declaracions_pendents_de_revisio` y las respuestas dadas; una pregunta sin respuesta no se exporta (RN-012) | `formulari/index.html:440-443` |
| Borrador del formulario | El mismo objeto, en el `localStorage` del navegador con la clave `cedial-formulari-preparacio` | `formulari/index.html:460-469` |
| Revisión | Registro de supervisión del revisor (`tipus: registre-supervisio-cedial-1.0`), con el estado de cada hecho | `pipeline/index.html:59`; `revisor/index.html:325` |
| Sesión de la página del expediente | `cedial-expedient-sessio-1.0`: `formulari`, `revisio`, `moduls`, `pendents` | `motor/expedient.js:22`, `:51` |
| Expediente guardado en un fichero | `cedial-expedient-desat-1.0`: las entradas evaluadas y, para comparar al recargar, los resultados. Al cargarlo, el motor vuelve a evaluar: no se da por bueno ningún resultado guardado | `motor/expedient.js:23`, `:379` |

### 2.6. Sitio construido

| Entidad | Contenido | Fuente |
|---|---|---|
| Lista de publicación | Los únicos ficheros del repositorio que llegan al sitio | `portal/construeix.py:44-71` |
| Manifiesto del motor (`motor/paquet.json`) | Ruta, tamaño y SHA-256 de cada fichero del motor que carga el navegador | `portal/construeix.py:139-163`; se verifica en `motor/executor.mjs:79-99` |
| `portal/pyodide.lock.json` | Versión 314.0.8, licencia, origen, tamaño y huella del archivo y de cada uno de sus cinco ficheros | `portal/pyodide.lock.json` |
| Marca de carpeta construida (`.portal-cedial`) | Identifica una carpeta escrita por el constructor: solo esas se pueden reescribir | `portal/construeix.py:63` |

## 3. Entidades a construir

### 3.1. Línea de log (base, `T-F04-03`)

No es un dato persistente de la aplicación: sale por la salida estándar y lo conserva la plataforma. Campos en `docs/specs/observabilidad.md` §2.

### 3.2. Registro de auditoría (I01, `T-002`; RF-029)

Fichero `<carpeta de datos>/.auditoria/registre.jsonl`, una línea JSON por registro, solo se añade. Está fuera de la lista cerrada: no se sirve por HTTP ni lo borra «vaciar».

| Campo | Tipo | Restricción |
|---|---|---|
| `n` | entero | Correlativo desde 1, sin saltos |
| `timestamp` | texto | UTC, ISO 8601, acabado en `Z` |
| `actor` | texto | El usuario de la credencial compartida o `anonim` |
| `origen` | texto | Dirección de red del cliente tal como la ve el proceso (§5) |
| `accio` | texto | `desa`, `treu`, `buida` o `autenticacio_fallida` |
| `recurs` | texto | `carpeta/fichero` de la lista, o `*` |
| `resultat` | texto | `ok` o `error` |
| `estat` | entero | Estado HTTP de la respuesta |
| `abans_sha256` | texto o nulo | SHA-256 del fichero antes de la acción; nulo si no existía. En `buida`, huella del conjunto (§3.2.1) |
| `despres_sha256` | texto o nulo | SHA-256 después; nulo si se ha quitado o si la acción falló |
| `mida` | entero o nulo | Bytes escritos |
| `correlation_id` | texto | El de la petición |
| `anterior` | texto | `empremta` del registro anterior; 64 ceros en el primero |
| `empremta` | texto | SHA-256 del JSON canónico del registro sin este campo |

**3.2.1. Reglas.** El JSON canónico es el del motor (claves ordenadas, separadores `,` y `:`, UTF-8 sin escapar). En `buida`, `abans_sha256` es el SHA-256 del JSON canónico de `{ruta: sha256}` de los ficheros que había. El registro guarda huellas, **nunca contenido** (RNF-005). Unicidad: `n`. Integridad: `anterior` de cada registro es la `empremta` del anterior.

### 3.3. Copia del expediente (I01, `T-004`; RF-030)

Un fichero zip:

| Entrada del zip | Contenido |
|---|---|
| `manifest.json` | `format: cedial-copia-1.0`; `creada` (UTC); `origen` (dirección sin credenciales, o ruta de la carpeta); `fitxers`: lista de `{ruta, mida, sha256}` ordenada por ruta |
| `dades/<carpeta>/<fichero>` | Cada fichero del expediente, tal cual |

Restricciones: solo rutas de la lista cerrada (§2.1); cada fichero, texto UTF-8 de hasta 1 MiB; el zip no contiene nada que no esté en el manifiesto ni al revés. La copia **no incluye la auditoría** ni va cifrada (§6).

### 3.4. Métricas (I01, `T-001`)

En memoria del proceso; no se persisten. Catálogo en `docs/specs/observabilidad.md` §4.

## 4. Configuración

| Variable | Uso | Estado |
|---|---|---|
| `PORT` | Puerto de escucha; 8080 por defecto | Existente (`portal/serveix.py:241-247`) |
| `CEDIAL_USUARI`, `CEDIAL_CONTRASENYA` | Credencial compartida; las dos o ninguna | Existente (`portal/serveix.py:56`, `:223-233`) |
| `CEDIAL_DADES` | Carpeta de datos | Existente (`portal/serveix.py:61`, `:236-238`) |
| `CEDIAL_EXIGEIX_PYODIDE` | Hace obligatorias las pruebas con el intérprete real | Existente (`railpack.json:10-15`) |
| `CEDIAL_ENTORN`, `CEDIAL_VERSIO`, `CEDIAL_NIVELL` | Entorno, versión y nivel del log | **A construir** en `T-F04-03`; ya documentadas en `.env.example` |

Ningún secreto se guarda en el repositorio ni en la carpeta de datos.

## 5. Inventario de datos personales

En el entorno de validación **solo hay datos ficticios** (decisión del responsable, S-002; resumen §10). El inventario recoge los campos que podrían contener datos personales si alguien los introdujera o en un uso real, y los que genera el propio sistema.

| Dato | Dónde | ¿Personal? | Propietario | Protección | Retención |
|---|---|---|---|---|---|
| Solicitante, organización, responsables, conflictos de interés | Formulario (`formulari/index.html:189`) y entrada M01 (`motor_cedial/m01.py:30`, `:35-37`) | Sí, si son reales. En validación, ficticios | Responsable del proyecto (resumen §10) | Aviso de uso; contraseña compartida opcional; sin cifrado en reposo | Hasta que alguien vacía el expediente o hasta un despliegue sin volumen (resumen §10) |
| Actores: nombre, entidad jurídica, país | Entrada M04 (`motor_cedial/m04.py:56`) | Sí, si son personas físicas reales | Ídem | Ídem | Ídem |
| Revisor de cada hecho, emisor, autor | Entradas M03, M05, M06 y M15 (`motor_cedial/m03.py:38`, `motor_cedial/m05.py:74`, `:85`, `motor_cedial/m06.py:141`, `:149`, `motor_cedial/m15.py:46`) | Sí, en un uso real (identifica a quien revisa) | Ídem | Ídem | Ídem |
| Participantes, abstenciones, responsable y firma de la decisión | Entrada M17 (`motor_cedial/m17.py:19-25`) | Sí, en un uso real | Ídem | Ídem | Ídem |
| Datos de pacientes | **No deben introducirse** (`formulari/index.html:93`; `GUIA-VALIDACIO.md:8`). Sin control técnico (R-005) | Categoría especial, si ocurriera | — | Aviso de uso | Si ocurre: vaciar el expediente y tratarlo como incidente (`T-F10-02`) |
| Borrador del formulario | `localStorage` del navegador de cada persona (`formulari/index.html:460-469`) | Igual que el formulario | La persona que lo rellena | Queda en su navegador | Hasta que la persona lo borra |
| Usuario de la credencial compartida (`user_id` del log, `actor` de la auditoría) | Log y auditoría (a construir) | No: es una cuenta compartida, no identifica a nadie (R-011) | Responsable de operación | — | La del log y la de la auditoría |
| Dirección de red del cliente (`origen`) | Solo en la auditoría (a construir, `T-002`). **No** va en el log por petición | **Sí, cuando es la del equipo de la persona.** Detrás del proxy de la plataforma, el proceso ve la del proxy. La cabecera `X-Forwarded-For` no se lee (`Q-022`) | Responsable de seguridad | El fichero de auditoría no se sirve por HTTP; solo lo lee quien tiene acceso al volumen | La de la auditoría: mientras dure la fase de validación; se borra con el volumen al cerrarla |
| Credencial (`CEDIAL_CONTRASENYA`) | Variable de la plataforma | Secreto, no dato personal | Administrador (USR-008) | No se escribe en log, auditoría, copia ni repositorio | Hasta que se rota |

**Retención.** El resumen no fija una política de retención («No encontrada», §10): en validación el expediente dura hasta que alguien lo vacía. Este diseño propone, para lo que se construye: log, la retención de la plataforma (**no verificada**; se comprueba en `T-F09-05`); auditoría, mientras dure la fase de validación; copias, las que el administrador decida conservar, bajo su custodia. No contradice el resumen, que deja la retención de los registros de RF-029 al diseño de I01.

**Base jurídica, EIPD, derechos de los interesados:** `N/A` propuesto en el resumen mientras solo haya datos ficticios (§10).

## 6. Clasificación y protección

| Información | Clasificación (resumen §10) | En tránsito | En reposo |
|---|---|---|---|
| Código, reglas, ejemplos sintéticos | Pública | HTTPS | Repositorio público |
| Expediente del entorno de validación | Ficticia; accesible a quien tenga la dirección y, si la hay, la contraseña | HTTPS en la plataforma (a verificar en `T-F09-05`) | En claro en el volumen (`portal/README.md:50`) |
| Auditoría | Interna de operación | No viaja | En claro en el volumen; íntegra por encadenamiento |
| Copias | Igual que el expediente | La descarga usa la misma conexión que la aplicación | **Sin cifrar.** El Estándar §7.8 pide copias cifradas: con datos ficticios se propone registrar la excepción en `T-F07-03`; con datos reales, la cifra quien opera |

## 7. Evolución del formato («migraciones»)

No hay base de datos ni migraciones de esquema: se propone `N/A` para CT-65 (ADR-006). Lo que puede cambiar son los formatos de fichero:

| Cambio | Estrategia | Vuelta atrás |
|---|---|---|
| Lista de carpetas o ficheros, o forma del estado | Subir la versión (`cedial-carpetes-1.1`). Las páginas ya comprueban el formato antes de usar las carpetas (`motor/expedient.js:260-262`). Antes de desplegar, copia con `portal/copia.py`; si el cambio quita ficheros, la tarea que lo haga decide qué pasa con lo guardado | Redesplegar la versión anterior y restaurar la copia |
| Contrato de entrada de un módulo, o reglas | Es una versión nueva del motor o del paquete (ADR-004): los resultados anteriores no se modifican (RN-008); se reevalúa | Los resultados anteriores siguen siendo reproducibles con el commit que los produjo |
| Formato de la copia | Subir `cedial-copia-1.0`; `restaura` rechaza un formato que no conoce | — |
| Formato de la auditoría | Añadir campos no rompe la cadena de los registros anteriores; cambiar el cálculo de `empremta` exige empezar un fichero nuevo y anotar la última huella del anterior | — |
| Pyodide | Cambiar `portal/pyodide.lock.json` y volver a comprobar la igualdad con la línea de órdenes | Restaurar el `lock` anterior |

## 8. Datos de prueba

Solo sintéticos (resumen §10): `exemples/`, `tests/casos_m05.json` y el expediente de demostración que genera `portal/expedient_demo.py:1-8` con el motor actual, de modo que sus huellas corresponden siempre al código vigente. El formulario de ejemplo sitúa su caso ficticio en un hospital real (R-008, Q-012).
