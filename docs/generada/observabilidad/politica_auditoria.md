# Política de auditoría — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-03`, petición `P-001`). Controla `CT-58`.
> **Código descrito:** commit `5c089f8`. Toda cita es `ruta:líneas @ 5c089f8`.
> Diseño de referencia: `docs/specs/observabilidad.md` §7, `docs/specs/modelo_datos.md` §3.2 e incremento I01 (`T-002`). Estándar §6.6.

## 1. Qué acciones se auditan

Constante `ACCIONS = ('desa', 'treu', 'buida', 'autenticacio_fallida')` (`portal/auditoria.py:43`).

| Acción | Cuándo se registra | Recurso | Cita |
|---|---|---|---|
| `desa` | Cada `PUT` a un fichero de la lista cerrada que pasa la credencial y el límite de escrituras, **se guarde o se rechace** (un rechazo queda como `resultat: error`) | `carpeta/fichero` | `portal/serveix.py:1125-1132`, `:1138-1139` |
| `treu` | Cada `DELETE` de un fichero | `carpeta/fichero` | `:1125-1126`, `:1142-1143` |
| `buida` | Cada `DELETE /dades/` (vaciar todas las carpetas) | `*` | `:1125-1126`, `:1140-1141` |
| `autenticacio_fallida` | Cada petición con una credencial que no es la esperada y que recibe `401` | La ruta pedida (≤200, sin consulta) | `:983-991` |

Qué **no** se audita, por diseño:

- Las **lecturas**: el expediente es ficticio y quien tiene acceso lo ve entero (resumen §10; `portal/auditoria.py:5`).
- Las peticiones sin credencial cuando el sitio la pide: es lo que hace un navegador antes de preguntarla (`portal/serveix.py:1009-1010`).
- Los intentos que el límite de intentos rechaza con `429`: quedan en el registro del servicio y en `cedial_peticions_limitades_total`, no en la auditoría (`:985-988`).
- Las autenticaciones correctas: quedan en el log por petición con `user_id`.
- Las copias y restauraciones con `portal/copia.py` contra una dirección: pasan por la API y por tanto se auditan como `desa`/`buida`; contra una carpeta de un servidor parado **no** hay servidor que audite (`portal/copia.py:1-40`).

## 2. Dónde se escribe y qué contiene

**Fichero:** `<carpeta de datos>/.auditoria/registre.jsonl` (la carpeta de `CEDIAL_DADES`), una línea JSON por registro, solo se añade (`portal/auditoria.py:7-9`, `:39`, `:200-215`). No es parte de la lista cerrada de carpetas del expediente: no se sirve por HTTP, no se puede escribir por HTTP y vaciar el expediente no lo toca (`portal/serveix.py:93-115`; prueba `tests/test_auditoria.py:280`).

**Copia en el log:** cada registro se repite como una línea del registro del servicio con `"audit": true`, `operation: auditoria`, y sin `origen` ni `actor` (`portal/serveix.py:202`, `:885-896`; prueba `tests/test_auditoria.py:290`). La copia queda fuera del volumen, en la plataforma.

Campos de cada registro (`CAMPS`, `portal/auditoria.py:44-59`, `:173-198`):

| Campo | Contenido | Estándar §6.6 |
|---|---|---|
| `n` | Número del registro, consecutivo desde 1 | Orden |
| `timestamp` | UTC, ISO 8601 con milisegundos | Cuándo |
| `actor` | El nombre de usuario de la credencial compartida, o `anonim` | Quién |
| `origen` | La dirección de red del otro extremo de la conexión, tal como la ve el proceso (no se lee `X-Forwarded-For`) | Desde dónde |
| `accio`, `resultat` (`ok` si estado < 400, si no `error`), `estat` | Qué y con qué resultado | Qué |
| `recurs` | Sobre qué | Sobre qué |
| `abans_sha256`, `despres_sha256` | Huella del fichero antes y después; `null` si no había o ya no hay. Para `buida`, la huella del conjunto (`{ruta: sha256}`) | Estado anterior y posterior |
| `mida` | Octetos escritos | — |
| `correlation_id` | El de la petición | Contexto |
| `anterior`, `empremta` | Huella del registro anterior y la propia (§3) | Integridad |

**Nunca contiene** contenido del expediente ni credenciales: solo huellas y tamaños (`tests/test_auditoria.py:169`).

Limitaciones del actor (ADR-006; `docs/specs/modelo_datos.md` §5): no hay cuentas ni permisos por persona. `actor` identifica la credencial compartida, o es `anonim` si el sitio está abierto; **no identifica a la persona que actúa**. `origen` puede ser un dato personal; detrás de un intermediario, todas las personas pueden compartir la misma dirección (`portal/serveix.py:360-362`).

## 3. Integridad

- **Cadena de huellas:** cada registro lleva la huella SHA-256 del anterior (`anterior`; `0`×64 en el primero) y la suya, calculada sobre el JSON canónico sin el campo `empremta` (`portal/auditoria.py:41`, `:68-81`). Alterar, quitar o reordenar un registro rompe la cadena. Pruebas: `tests/test_auditoria.py:116`, `:128`.
- **Verificación:** `python portal/auditoria.py verifica <carpeta de datos>` recorre el fichero entero, imprime el número de registros y la última huella y sale con 0 si es íntegra o con 1 si no (diciendo en qué línea se rompe) (`:98-130`, `:218-232`). Prueba: `tests/test_auditoria.py:155`.
- **Orden y atomicidad:** el registro se escribe bajo el mismo cerrojo que la acción (`portal/serveix.py:632-644`, `:646-650`), sin memoria intermedia y con `fsync`; si la escritura queda a medias se trunca el fichero a como estaba (`portal/auditoria.py:200-215`).
- **Si no se puede auditar, la acción no se hace:** respuesta 500 con `AUD-500` y nada se escribe (`portal/serveix.py:1144-1145`); la autenticación fallida que no se puede auditar se responde igualmente con 401 (`:990`). En ambos casos el fallo sale por la salida de errores y suma en `cedial_errors_registre_total{desti="auditoria"}` (`:953-972`; `tests/test_auditoria.py:213`, `:322`).
- **Una acción que se auditó y luego no se pudo hacer** deja un segundo registro `error` con la misma correlación (`portal/serveix.py:1146-1149`; `tests/test_auditoria.py:237`).
- **Al arrancar,** el servidor lee el final del fichero (últimos 64 KiB) para continuar la cadena; si el último registro no es íntegro, no arranca (`ENG-001`) y hay que verificar y archivar el fichero antes (`portal/auditoria.py:60-61`, `:133-155`; `portal/serveix.py:1219`; `tests/test_auditoria.py:249`, `:258`).
- **Límite de la protección, dicho tal cual:** detecta la alteración, **no la impide**, y no puede decir que se hayan quitado los últimos registros o todo el fichero salvo que la última huella se haya guardado fuera del servidor. Por eso `verifica` imprime «Guarda-la fora del servidor» y por eso el servicio deja una copia de cada registro en su propio log (`portal/auditoria.py:16-19`, `:231`). La auditoría vive en el mismo volumen que los datos (ADR-008; amenaza A-12, riesgo propuesto R-017).

## 4. Retención

**Lo que hace el código:** nada. No hay rotación, purga ni caducidad: el fichero crece mientras el servicio escribe (`portal/auditoria.py:200-215`). **No encontrado en el código ni en specs** una política de retención aprobada; el resumen §10 dice que no la hay y deja la de estos registros al diseño de I01.

**Propuesta del diseño** (`docs/specs/observabilidad.md` §7.5), pendiente de aprobación (`Q-122`):

1. Se conservan **mientras dure la fase de validación**, sin rotación automática.
2. Al cerrar la validación, o si salta AL-06 (más de 100 000 registros o volumen al 80 %), el administrador (a) ejecuta `verifica`, (b) anota la última huella **fuera del servidor**, (c) renombra el fichero a `registre-<fecha>.jsonl` y (d) arranca de nuevo; el servidor empieza una cadena nueva.
3. La copia de seguridad del expediente (`portal/copia.py`) **no incluye** el registro de auditoría (`portal/copia.py:1-40`): hay que archivarlo aparte.
4. La copia del registro en el log del servicio sigue la retención del log de la plataforma, que no se ha verificado (`estandar_logging.md` §6).

El expediente y su auditoría son ficticios; si se dejara de usar el entorno, el borrado del volumen los elimina juntos (resumen §10).

## 5. Quién lo lee

| Quién | Cómo | Estado |
|---|---|---|
| Administrador del despliegue (USR-008, `ramsestein`) | Acceso al volumen (Sliplane) o al log de la plataforma; ejecuta `verifica` | Previsto; **no verificado**: el servicio no existe |
| Cualquier persona del sitio | **No puede**: `.auditoria/` no es una ruta de la API (`portal/serveix.py:93-115`) | Probado (`tests/test_auditoria.py:280`) |
| Quien acceda a la copia de seguridad | No contiene la auditoría | `portal/copia.py:1-40` |

No hay lectura por HTTP ni herramienta de consulta más allá de `verifica`; para leer los registros se lee el fichero JSONL. Los permisos del volumen y quién entra al panel de Sliplane son de la plataforma: **No encontrado en el código ni en specs**.

## 6. Evidencia (Checklist §7.5: «prueba de auditoría»)

Ejecutado en esta tarea con un servidor local de datos ficticios (ver `estandar_logging.md` §5):

1. `PUT /dades/M05/entrada.json` con `X-Correlation-ID: prova-doc-0001` → 200. El fichero de auditoría quedó con **un** registro:

```json
{"abans_sha256":null,"accio":"desa","actor":"anonim","anterior":"0000000000000000000000000000000000000000000000000000000000000000","correlation_id":"prova-doc-0001","despres_sha256":"015abd7f5cc57a2dd94b7590f04ad8084273905ee33ec5cebeae62276a97f862","empremta":"f49264677f5fc708b01b43ed6d00ee6087f807d2b5b4cd3b222cff5b5b9c7dbe","estat":200,"mida":7,"n":1,"origen":"127.0.0.1","recurs":"M05/entrada.json","resultat":"ok","timestamp":"2026-12-14T15:38:32.507Z"}
```

2. `python portal/auditoria.py verifica <carpeta de datos>` → «El registre d’auditoria és íntegre: 1 registres.», la última huella (la de arriba) y el aviso de guardarla fuera; código 0.
3. Se alteró una **copia** del fichero (`"desa"` → `"treu"`) y `verifica` respondió «El registre d’auditoria NO és íntegre. La línia 1 … s’ha canviat: la seva empremta no és la seva.»; código 1.
4. `GET /metriques` dio `cedial_auditoria_registres 1`; la copia en el log lleva `"audit": true` con el mismo `correlation_id` (`instrumentacion_trazas.md` §4).
5. Pruebas: `tests/test_auditoria.py` → 15 pruebas, `OK` (ejecutado en esta tarea).

Los ejemplos son de un entorno de pruebas con datos ficticios y no contienen credenciales ni datos personales.

## 7. Estado de `CT-58`

**`PENDING`.** Implementado y probado: acciones sensibles auditadas con actor (compartido), qué, cuándo, sobre qué y huellas antes/después; integridad por cadena con verificación; la acción no se hace si no se puede auditar; acceso solo por el volumen. **Pendiente:** (1) aprobar la política de retención de §4 (`Q-122`); (2) verificar en Sliplane quién accede al volumen y al panel; (3) guardar fuera del servidor la última huella de cada verificación, que es una práctica de operación, no de código; (4) el actor identifica a una credencial y no a una persona, limitación aceptada por el diseño (ADR-006). Propuesta: tras aprobar la retención y verificar el acceso, `PASS`.

La fila actual del checklist («Parcial; no hay registro de accesos ni de exportaciones») está obsoleta: el registro de acciones sensibles existe desde `T-002`. Sigue sin registrarse el acceso de lectura y las exportaciones: **por diseño** (no se auditan lecturas) y porque las exportaciones se hacen en el navegador, donde el servidor no las ve.
