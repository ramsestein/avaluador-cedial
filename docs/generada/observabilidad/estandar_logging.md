# Estándar de logging — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-03`, petición `P-001`). Controla `CT-53`.
> **Código descrito:** commit `5c089f8` (último cambio de código: `44207d0`). Toda cita es `ruta:líneas @ 5c089f8`.
> Diseño de referencia: `docs/specs/observabilidad.md` §2 y ADR-008. Estándar: Estándar de desarrollo §6.1 (los campos están en `AGENTS.md` §9).

## 1. Qué es el registro

Una línea JSON por hecho, escrita por la **salida estándar** del proceso `portal/serveix.py`; los fallos que no se pueden decir por ahí van, también en JSON, por la **salida de errores**. Los escribe la clase `Registre` (`portal/serveix.py:287-354`). La plataforma recoge la salida; el proceso no guarda ningún fichero de log (`Registre` solo escribe en el flujo que se le da: `:323-341`).

- Una línea es una línea: `json.dumps(..., ensure_ascii=True)` escapa cualquier carácter no ASCII y los saltos de línea de un texto, de modo que nada de lo que envía el cliente puede partirla (`portal/serveix.py:320-321`). Prueba: `tests/test_observabilitat.py:369`.
- Lo que viene de fuera está acotado: el método, a 16 caracteres; la ruta, a 200; el detalle de una excepción, a 400 (`portal/serveix.py:230`, `:275-277`, `:897-899`). Prueba: `tests/test_observabilitat.py:592`.
- Un fallo al escribir una línea no detiene el servicio: se cuenta (`cedial_errors_registre_total{desti="log"}`) y se dice por la salida de errores con `REG-001` (`portal/serveix.py:200`, `:328-354`). Prueba: `tests/test_observabilitat.py:213`.

## 2. Campos reales frente al Estándar §6.1

`Registre.linia` pone siempre nueve campos y añade los demás solo si tienen valor (`portal/serveix.py:305-321`).

| Campo del Estándar §6.1 | Campo real | ¿Presente? | Detalle | Cita |
|---|---|---|---|---|
| `timestamp` (UTC) | `timestamp` | Siempre | ISO 8601 con milisegundos y `Z`, por ejemplo `2026-12-14T15:38:32.507Z` | `portal/serveix.py:307`, `:309` |
| `level` | `level` | Siempre | `DEBUG`, `INFO`, `WARN` o `ERROR` | `:167`, `:310` |
| `service` | `service` | Siempre | `avaluador-cedial` | `:165`, `:311` |
| `environment` | `environment` | Siempre | `CEDIAL_ENTORN`; `local` por defecto | `:312`, `:541` |
| `version` | `version` | Siempre | `CEDIAL_VERSIO`; por defecto `lloc-` y 12 hexadecimales de una huella del sitio | `:267-272`, `:313`, `:542` |
| `message` | `message` | Siempre | Texto breve: método, ruta y estado, y el motivo si hay error | `:314`, `:900-903` |
| `correlation_id` | `correlation_id` | Siempre | Ver `instrumentacion_trazas.md`; si la línea no es de una petición, el identificador del proceso | `:315` |
| `trace_id` | `trace_id` | Siempre | Ídem | `:316` |
| `operation` | `operation` | Siempre | Ver §3 | `:317` |
| `user_id` (solo si es necesario y permitido) | `user_id` | Solo si la petición entró con la credencial válida | Es el **nombre de usuario compartido**, no una persona; nunca la contraseña | `:907`, `:1007`, `:1172` |
| `duration_ms` | `duration_ms` | En las líneas de petición | Redondeado a una décima | `:911` |
| `error_code` | `error_code` | Solo si hay error | Código del catálogo `ERRORS` (20 códigos) más `ENG-001` y `REG-001` | `:175-200`, `:913` |

Campos propios del servicio, además de los del Estándar (todos «sin valor, sin campo»):

| Campo | Cuándo | Qué es |
|---|---|---|
| `method`, `path`, `status`, `bytes` | Línea de petición | Método (≤16), ruta **sin consulta** (≤200), estado HTTP, bytes del cuerpo enviado (`portal/serveix.py:908-912`) |
| `detail` | Error interno | De qué clase es la excepción, su texto acotado y fichero:línea de donde salió; solo va al registro, nunca a quien hizo la petición (`:280-284`, `:935-937`) |
| `audit` (`true`), `n`, `accio`, `recurs`, `resultat`, `abans_sha256`, `despres_sha256`, `mida`, `anterior`, `empremta`, `status` | Copia de un registro de auditoría | `COPIA_AUDITORIA` (`:202`) y `:885-896`. **No lleva `origen` ni `actor`** |
| `address`, `files`, `access`, `data_folder`, `audit_records` | Línea de arranque (`servei.engega`) | Dirección de escucha, número de ficheros del sitio, `obert` o `amb contrasenya`, carpeta de datos y registros de auditoría con los que continúa (`:1233-1242`) |

Los once campos del Estándar §6.1 que aplican están implementados. **Desviaciones y límites**:

- `user_id` identifica la credencial compartida, no a una persona (ADR-006; no hay cuentas).
- `data_folder` de la línea de arranque es la **ruta absoluta** de la carpeta de datos (`portal/serveix.py:1240`); en una máquina de desarrollo es una ruta local. No es contenido del expediente, pero conviene que el responsable decida si se mantiene (`Q-123`).
- El nivel `FATAL` no se usa: un fallo de arranque es `ERROR` con `ENG-001` y código de salida 2 (`portal/serveix.py:198`, `:1221-1228`).

## 3. Niveles y operaciones

El nivel de un error es el de su código en `ERRORS`, no el que se deduciría del estado HTTP (`portal/serveix.py:880-884`). Sin error: `INFO`, salvo `salut` y `metriques` correctas, que van a `DEBUG` porque la plataforma y la vigilancia las consultan cada pocos segundos (`:883-884`).

| Nivel | Cuándo | Cita |
|---|---|---|
| `DEBUG` | `/salut` y `/metriques` correctas | `:884` |
| `INFO` | Peticiones correctas; arranque, parada y copia de cada registro de auditoría | `:884`, `:886-896`, `:1233`, `:1249` |
| `WARN` | Códigos `AUT-401`, `LLOC-404`, `DAD-404`, `DAD-411`, `DAD-413`, `DAD-400-INCOMPLET`, `DAD-400-UTF8`, `LIM-429`, `SAL-405`, `MTR-405`, `MET-501`, `PET-400/408/414/431/505`; y una conexión rota fuera de una petición | `:175-196`, `:1190` |
| `ERROR` | `DAD-500`, `AUD-500`, `SAL-503`, `INT-500`; `ENG-001` y `REG-001` por la salida de errores | `:183-187`, `:195-200` |

`CEDIAL_NIVELL` fija el mínimo que se escribe (`INFO` por defecto); un valor desconocido impide arrancar (`:536-538`). Con el valor por defecto, `/salut` y `/metriques` correctas **no** dejan línea: RNF-009 («100 % de las peticiones») solo se cumple con `CEDIAL_NIVELL=DEBUG`; es `Q-020`.

`operation` toma estos valores (`portal/serveix.py:795-796`, `:1029-1035`, `:1114`, `:1249`, `:1226`):

| `operation` | Qué es |
|---|---|
| `salut` | `GET`/`HEAD` de `/salut` |
| `metriques` | `GET`/`HEAD` de `/metriques` |
| `lloc.llegeix` | Un fichero del sitio |
| `carpetes.estat` | `GET /dades/expedient.js` |
| `carpetes.llegeix`, `carpetes.desa`, `carpetes.treu`, `carpetes.buida` | Leer, guardar, quitar un fichero; vaciar |
| `peticio` | Petición rechazada antes de llegar a una ruta, o conexión rota |
| `auditoria` | Copia en el registro de un registro de auditoría (`"audit": true`) |
| `servei.engega`, `servei.atura` | Arranque (también el fallido) y parada |

## 4. Lo que nunca se registra

Regla de proyecto: «Nunca se registra el contenido del expediente, la consulta de una dirección, una credencial ni la dirección de quien se conecta» (`AGENTS.md` §17; `portal/serveix.py:290-291`).

| No se registra | Cómo se garantiza en el código | Prueba |
|---|---|---|
| Cuerpo de la petición ni de la respuesta | `anota` solo pasa método, ruta, estado, duración, bytes y códigos; el cuerpo no es un argumento (`portal/serveix.py:901-915`) | `tests/test_observabilitat.py:279` |
| Cabecera `Authorization`, contraseña o credencial | No se lee más que para comparar (`hmac.compare_digest`); no se pasa al registro (`:1000-1011`); un intento fallido dice «s’ha enviat una credencial que no és l’esperada» sin el valor (`:997`) | `tests/test_observabilitat.py:279`; `tests/test_metriques.py:209` |
| Consulta de la dirección (lo que va tras `?`) | La ruta se obtiene con `urlsplit(self.path).path` (`:840`) | `tests/test_observabilitat.py:279` |
| Dirección de red de quien se conecta | No es argumento de `escriu`; la copia de auditoría excluye `origen` (`:202`) | `tests/test_auditoria.py:290` |
| Contenido de los ficheros del expediente | Solo huellas SHA-256 y tamaño en las copias de auditoría (`:202`) | `tests/test_auditoria.py:169` |
| Trazas de pila | `detall_de` da la clase, el texto acotado y `fichero:línea`; no la pila (`:280-284`) | `tests/test_observabilitat.py:226` |

**No verificado:** el texto de una excepción del sistema (campo `detail`) puede incluir una ruta de fichero de la carpeta de datos (por ejemplo, el de un `OSError` de disco lleno). No contiene datos del expediente, pero sí podría contener un nombre de carpeta del servidor; no se ha provocado ese error en esta tarea.

## 5. Evidencia: líneas de prueba

Salida real de un servidor local arrancado en esta tarea con datos ficticios (`CEDIAL_ENTORN=validacio`, `CEDIAL_VERSIO=exemple-1`, `CEDIAL_NIVELL=DEBUG`, sitio construido en una carpeta temporal, sin credencial), tras estas peticiones: `GET /salut`; `PUT /dades/M05/entrada.json` con `X-Correlation-ID: prova-doc-0001` y un `traceparent`; `GET /dades/M99/x.json?token=secret`; `GET /metriques`. Líneas literales, sin editar:

```json
{"timestamp": "2026-12-14T15:38:32.500Z", "level": "DEBUG", "service": "avaluador-cedial", "environment": "validacio", "version": "exemple-1", "message": "GET /salut 200", "correlation_id": "4529b2d5e92b9be009d7ffe08123fdc6", "trace_id": "4529b2d5e92b9be009d7ffe08123fdc6", "operation": "salut", "method": "GET", "path": "/salut", "status": 200, "duration_ms": 8.8, "bytes": 3}
{"timestamp": "2026-12-14T15:38:32.507Z", "level": "INFO", "service": "avaluador-cedial", "environment": "validacio", "version": "exemple-1", "message": "PUT /dades/M05/entrada.json 200", "correlation_id": "prova-doc-0001", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "operation": "carpetes.desa", "method": "PUT", "path": "/dades/M05/entrada.json", "status": 200, "duration_ms": 3.4, "bytes": 6}
{"timestamp": "2026-12-14T15:38:32.512Z", "level": "WARN", "service": "avaluador-cedial", "environment": "validacio", "version": "exemple-1", "message": "GET /dades/M99/x.json 404: Aquest fitxer no és a les carpetes de l’expedient.", "correlation_id": "26345a3a36ae036c7fa66c31e65ec62d", "trace_id": "26345a3a36ae036c7fa66c31e65ec62d", "operation": "carpetes.llegeix", "method": "GET", "path": "/dades/M99/x.json", "status": 404, "duration_ms": 0.2, "bytes": 54, "error_code": "DAD-404"}
```

Se ve que la consulta `?token=secret` no llega a la línea (`path` termina en `x.json`), que el cuerpo guardado (`{"a":1}`) no aparece, y que no hay dirección de red. Los ejemplos no contienen secretos ni datos sensibles (criterio de la tarea).

Pruebas ejecutadas en esta tarea (solo estos ficheros, no la batería completa): `tests/test_observabilitat.py` → 27 pruebas, `OK`; `tests/test_auditoria.py` → 15, `OK`; `tests/test_metriques.py` → 10, `OK`; `tests/test_limits.py` → 27, `OK`.

## 6. Retención y acceso

| Aspecto | Estado | Fuente |
|---|---|---|
| Quién guarda el log | La plataforma de despliegue recoge la salida estándar; el proceso no lo guarda | `portal/serveix.py:323-331`; `docs/specs/observabilidad.md` §2.5 |
| Cuánto tiempo se conserva en Sliplane | **No encontrado en el código ni en specs.** No verificado: el entorno no está desplegado | Resumen §10 («Política de retención | No encontrada»); `Q-121` |
| Quién puede leerlo | Propuesta: solo el administrador (USR-008) por el panel de Sliplane. **No verificado** | `docs/specs/observabilidad.md` §2.5 |
| Lo que se conserva en GitHub | El flujo `Qualitat` imprime el registro del servicio de prueba en el log de la ejecución (`.github/workflows/qualitat.yml:105-107`); datos ficticios | Ídem |

## 7. Estado de `CT-53`

**`PENDING`.** Implementado y probado: log estructurado con los campos del Estándar, niveles, errores y operaciones críticas registrados, sin secretos ni datos del expediente. **Falta, y no depende del código:** política de retención del log y control de acceso, que dependen de Sliplane (no desplegado). La fila actual del checklist («N/A propuesto, no hay servicio») está obsoleta: hay servicio y registro. Propuesta: sustituirla por «`PENDING`; implementado; retención y acceso, a verificar en `T-F09-05`».

Cómo se cierra: el responsable de operación, tras el primer despliegue, (1) copia una línea de registro real del panel de Sliplane, (2) anota la retención que ofrece el plan contratado y quién tiene acceso al panel, y (3) fija `CEDIAL_NIVELL`.
