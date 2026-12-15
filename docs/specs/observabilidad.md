# Observabilidad — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, segunda ejecución; petición `P-001`).
> **Decisión de arquitectura:** `docs/specs/adr/ADR-008_observabilidad_en_un_solo_proceso.md`.
> **Commit de referencia:** `5c089f8`. Toda cita `ruta:líneas` se refiere a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian); el nombre entre paréntesis es el símbolo o el texto que contienen esas líneas.

## 1. Punto de partida y reparto del trabajo

En `5c089f8` existe todo lo que describe este documento dentro del proceso: el log estructurado, la correlación, los códigos de error y la salud (base, `T-F04-03`), y las métricas, la auditoría y el límite (I01). Lo que no existe es quién vigile las alertas (§6.1).

| Pieza | Requisito | Quién la construyó | Código en `5c089f8` |
|---|---|---|---|
| Log estructurado por petición | RF-029, RNF-009 | Base: `T-F04-03`; topes de campos, `T-009` | `portal/serveix.py:287` (`class Registre`), `portal/serveix.py:876-915` (`def anota`) |
| `correlation_id`, `trace_id`, cabeceras | RF-029 | Base: `T-F04-03` | `portal/serveix.py:814-832` (`def parse_request`) |
| Códigos de error (`X-Error-Code`) | RF-029 | Base: `T-F04-03` | `portal/serveix.py:175-196` (`ERRORS = {`) |
| Salud (`SAL-503`) | RF-028, RNF-002 | Base: `T-F04-03`; comprobación de escritura, `T-009` | `portal/serveix.py:1019-1024` (`def salut`) |
| Métricas (`/metriques`) | RF-029, KPI-01, KPI-03 | I01: `T-001` | `portal/serveix.py:402` (`class Metriques`) |
| Auditoría encadenada y su verificación | RF-029, R-011 | I01: `T-002` | `portal/auditoria.py:163` (`class Auditoria`) |
| Límite de peticiones | Sin requisito literal (`Q-026`, `Q-042`) | I01: `T-003`; configurable, `T-013` | `portal/serveix.py:357` (`class Limit`) |
| Vigilancia programada y alertas | RNF-002, KPI-03 | Fase 9 (propuesta, `Q-024`) | No existe en `5c089f8` |

El código de `T-001` … `T-003` se escribió antes del mapa de incrementos y de la auditoría de diseño y plan de I01 (`Q-027`). Su diseño detallado está en `docs/specs/incrementos/I01/diseno_tecnico.md` §5.1 … §5.3 y §7.

## 2. Log estructurado

### 2.1. Formato

Una línea JSON por petición, escrita al terminar de responder, por la **salida estándar**, en ASCII (`portal/serveix.py:305-321` (`ensure_ascii=True`)). La plataforma recoge la salida. Los campos sin valor no se escriben.

| Campo | Tipo | Contenido | Estándar §6.1 |
|---|---|---|---|
| `timestamp` | texto | UTC, con milisegundos, acabado en `Z` | timestamp |
| `level` | texto | `DEBUG`, `INFO`, `WARN` o `ERROR` (§2.2) | level |
| `service` | texto | `avaluador-cedial` (`portal/serveix.py:165` (`SERVEI = 'avaluador-cedial'`)) | service |
| `environment` | texto | `CEDIAL_ENTORN`; `local` por defecto | environment |
| `version` | texto | `CEDIAL_VERSIO`; si no está, `lloc-` y 12 dígitos de una huella del sitio (`portal/serveix.py:267-272` (`def versio_del_lloc`)) | version |
| `message` | texto | Método, ruta y estado, y el motivo si es un error | message |
| `correlation_id` | texto | §3 | correlation_id |
| `trace_id` | texto | §3 | trace_id |
| `operation` | texto | §2.3 | operation |
| `method` | texto | Método HTTP, 16 caracteres como máximo | — |
| `path` | texto | Ruta **sin la consulta**, 200 caracteres como máximo | — |
| `status` | entero | Estado HTTP | — |
| `duration_ms` | número | Duración | duration_ms |
| `bytes` | entero | Bytes del cuerpo de la respuesta | — |
| `user_id` | texto | El usuario configurado, **solo** si la petición entró con credencial válida | user_id |
| `error_code` | texto | Código del catálogo (`docs/specs/api/README.md` §5), solo en errores | error_code |
| `detail` | texto | Detalle interno de un error: tipo, texto acotado a 400 caracteres y fichero:línea (`portal/serveix.py:280-284` (`def detall_de`)) | — |

Fuente de los campos de petición: `portal/serveix.py:901-915` (`duration_ms=round(segons * 1000, 1)`). Todos en `snake_case`.

Líneas que no son de una petición, con los identificadores del proceso:

| Línea | Campos propios | Fuente |
|---|---|---|
| Arranque (`servei.engega`, `INFO`) | `address`, `files`, `access` (`obert` o `amb contrasenya`), `data_folder` y `audit_records` (registros de auditoría al arrancar) | `portal/serveix.py:1233-1242` (`audit_records=constancia.n`) |
| Arranque fallido (`servei.engega`, `ERROR`, `ENG-001`) | — ; por la salida de errores | `portal/serveix.py:1221-1228` (`NO_ENGEGA`) |
| Parada (`servei.atura`, `INFO`) | — | `portal/serveix.py:1249` (`Servei aturat.`) |
| Copia de un registro de auditoría (`auditoria`, `INFO`, `"audit": true`) | `n`, `accio`, `recurs`, `resultat`, `abans_sha256`, `despres_sha256`, `mida`, `anterior`, `empremta`, `status`, `user_id`; **sin `origen`** | `portal/serveix.py:202` (`COPIA_AUDITORIA`), `portal/serveix.py:885-896` (`audit=True`) |
| Lo que dice la capa HTTP por su cuenta (`peticio`, `WARN`) | — | `portal/serveix.py:858-860` (`def log_message`) |
| Línea que no se ha podido escribir (`ERROR`, `REG-001`) | `detail`; por la salida de errores | `portal/serveix.py:323-341` (`error_code=NO_ESCRIU`) |
| Auditoría que no se ha podido escribir (`auditoria`, `ERROR`, `AUD-500`) | `detail`; por la salida de errores | `portal/serveix.py:963-971` (`error_code='AUD-500'`) |

### 2.2. Niveles

El nivel de un error es el de su código en el catálogo (`portal/serveix.py:880-884` (`ERRORS[self.codi_error][1]`)).

| Nivel | Cuándo |
|---|---|
| `DEBUG` | Peticiones correctas a `/salut` y a `/metriques` |
| `INFO` | Peticiones correctas; arranque y parada; copias de la auditoría |
| `WARN` | `AUT-401`, `LLOC-404`, `DAD-404`, `DAD-411`, `DAD-413`, `DAD-400-*`, `SAL-405`, `MTR-405`, `MET-501`, `PET-*`, `LIM-429`; lo que dice la capa HTTP |
| `ERROR` | `DAD-500`, `AUD-500`, `SAL-503`, `INT-500`, `ENG-001`, `REG-001` |

`CEDIAL_NIVELL` fija el mínimo: `DEBUG`, `INFO` (por defecto), `WARN` o `ERROR`; otro valor impide arrancar (`portal/serveix.py:534-538` (`def registre_de`)). No se usa `FATAL`.

### 2.3. Operaciones

| `operation` | Qué es | Origen |
|---|---|---|
| `salut` | `/salut` | `T-F04-03` |
| `metriques` | `/metriques` | `T-001` |
| `lloc.llegeix` | Un fichero del sitio | `T-F04-03` |
| `carpetes.estat` | `GET /dades/expedient.js` | `T-F04-03` |
| `carpetes.llegeix`, `carpetes.desa`, `carpetes.treu`, `carpetes.buida` | Leer, guardar o quitar un fichero; vaciar | `T-F04-03` |
| `peticio` | Petición rechazada antes de llegar a una ruta | `T-F04-03` |
| `servei.engega`, `servei.atura` | Arranque y parada | `T-F04-03` |
| `auditoria` | Copia de un registro de auditoría, o su fallo | `T-002` |

Fuente: `portal/serveix.py:1026-1035` (`carpetes.estat`), `portal/serveix.py:1114` (`carpetes.buida`), `portal/serveix.py:204` (`NOMES_LECTURA`); prueba `tests/test_observabilitat.py:120` (`test_each_part_of_the_service_has_its_own_operation`). Los valores coinciden con `x-operation` de `openapi.yaml`.

### 2.4. Qué se registra y qué no

| Se registra | Nunca se registra |
|---|---|
| Cada petición, con su resultado y su duración | El cuerpo de la petición o de la respuesta |
| Cada error, con su código y, si es interno, el detalle | `Authorization`, la contraseña o cualquier otra cabecera completa |
| Arranque (con el tipo de acceso y los registros de auditoría) y parada | La consulta de la dirección (lo que va tras `?`) |
| Cada acción sensible, además, con `"audit": true` (§7) | El contenido de los ficheros del expediente |
| Un fallo al escribir el log o la auditoría: por la salida de errores y en una métrica | La dirección de red del cliente (solo va en la auditoría) |

Verificación: `tests/test_observabilitat.py:97` (`test_each_request_leaves_one_json_line_with_the_standard_fields`), `tests/test_observabilitat.py:279` (`test_what_is_stored_and_the_password_never_reach_the_log`), `tests/test_observabilitat.py:369` (`test_a_line_is_one_line_whatever_it_carries`), `tests/test_auditoria.py:290` (`test_each_record_is_also_a_line_of_the_log_marked_as_audit`).

### 2.5. Retención y acceso

El proceso no guarda el log: lo conserva la plataforma. **Cuánto tiempo y quién puede leerlo no se ha verificado** (el entorno no está desplegado): `T-F09-05`. Acceso previsto: el administrador (USR-008), por el panel de la plataforma.

## 3. Correlación y trazas

| Identificador | Origen | Regla |
|---|---|---|
| `trace_id` | Cabecera W3C `traceparent` | Si es válida, su traza de 32 dígitos hexadecimales; si no, uno nuevo (`portal/serveix.py:800` (`secrets.token_hex(16)`), `portal/serveix.py:826-828` (`traceparent`)) |
| `correlation_id` | Cabecera `X-Correlation-ID` | Si cumple `[A-Za-z0-9._-]{8,64}`, ese valor; si no, igual al `trace_id` (`portal/serveix.py:829-831` (`IDENTIFICADOR.fullmatch`)) |
| `X-Correlation-ID` de la respuesta | — | Siempre (`portal/serveix.py:852` (`CORRELACIO`)) |

Las órdenes de operación envían su propio `X-Correlation-ID`: la prueba de humo, `fum-<prueba>-<número>` (`portal/fum.py:33-35` (`X-Correlation-ID`); `tests/test_fum.py:719` (`test_every_request_carries_its_own_correlation_id`)).

**Trazas distribuidas: `N/A` propuesto para CT-54.** Un solo proceso que no llama a otros servicios (`portal/serveix.py:25` (`cap altre servei`)): cada petición sería una traza de un tramo, y la línea del log ya lleva operación, duración, resultado e identificadores. La trazabilidad del cálculo es de contenido: cada resultado lleva las huellas de entrada, paquete y código (`motor_cedial/m00.py:49-50` (`motor_sha256`)).

## 4. Métricas (I01, `T-001`)

`GET /metriques`, con la misma credencial que el resto, en formato de texto de Prometheus (`portal/serveix.py:233` (`version=0.0.4`)). En memoria del proceso; se reinician con él. Fuente: `portal/serveix.py:433-531` (`def text`).

| Métrica | Tipo | Etiquetas | Qué mide | Señal |
|---|---|---|---|---|
| `cedial_info` | medida | `versio`, `entorn` | Vale 1: qué versión y qué entorno responden | Estado |
| `cedial_engegat_segons` | medida | — | Segundos desde el arranque | Disponibilidad, reinicios |
| `cedial_peticions_total` | contador | `metode` (`GET`, `HEAD`, `PUT`, `DELETE`, `POST`, `OPTIONS`, `PATCH`; otro, `altres`), `estat` | Respuestas enviadas | Tráfico, errores |
| `cedial_durada_segons` | histograma | — | Duración; cubos 0,05, 0,1, 0,25, 0,5, 1, 2,5 y +Inf (`portal/serveix.py:237` (`GALLEDES`)) | Latencia |
| `cedial_errors_total` | contador | `codi` | Respuestas de error, por código | Errores |
| `cedial_escriptures_total` | contador | `operacio` (`desa`, `treu`, `buida`) | Escrituras hechas | Tráfico |
| `cedial_autenticacions_fallides_total` | contador | — | Peticiones con credencial no válida | Seguridad |
| `cedial_peticions_limitades_total` | contador | — | Respuestas `429` | Seguridad, saturación |
| `cedial_errors_registre_total` | contador | `desti` (`auditoria`, `log`) | Fallos al escribir la auditoría o el log | Errores |
| `cedial_auditoria_registres` | medida | — | Número del último registro de auditoría | Auditoría, disco |
| `cedial_fitxers_expedient` | medida | — | Ficheros que hay ahora en las carpetas | Estado |
| `cedial_moduls_avaluats` | medida | — | Módulos (0 a 19) con `resultat.json` | KPI-01 |

Reglas: ninguna etiqueta lleva rutas, usuarios, direcciones ni nada que escriba quien pide (`portal/serveix.py:235` (`METODES`); `tests/test_metriques.py:142` (`test_no_label_carries_what_the_caller_wrote`)); las medidas del expediente se calculan al pedir `/metriques`, mirando qué ficheros existen (`portal/serveix.py:673-681` (`def recompte`)). **Saturación (CPU, memoria, disco):** el proceso no la mide; la da el panel de Sliplane, **sin verificar**. Las conexiones que el sistema no llega a entregar al proceso tampoco se ven (`T-007`; R-015).

## 5. Indicadores

### 5.1. SLO del resumen y su SLI

| SLO (resumen §13) | SLI | Fuente | Ventana |
|---|---|---|---|
| Disponibilidad ≥ 99 % mensual en horario laboral, de lunes a viernes de 8:00 a 18:00, hora de Barcelona (RNF-002, KPI-03) | Comprobaciones de `/salut` respondidas con `200` ÷ comprobaciones hechas en ese horario | Comprobación de salud de la plataforma y vigilancia programada (§6.1) | Mes natural |

Con unas 217 horas laborables al mes, el 99 % admite algo más de 2 horas de indisponibilidad.

### 5.2. Métrica y alerta de cada RNF

| RNF | Umbral del resumen | Métrica o medida | Alerta |
|---|---|---|---|
| RNF-001 Rendimiento | Servidor: p95 ≤ 500 ms y 0 errores con 20 clientes; motor ≤ 5 s por módulo; navegador ≤ 120 s | Fracción de `cedial_durada_segons` ≤ 0,5 s (≥ 95 %). Medido en local por `T-007` (`tests/performance/carrega.py`); el entorno, en `T-F06-04` (`Q-040`, `Q-069`) | AL-04 |
| RNF-002 Disponibilidad | ≥ 99 % mensual en horario laboral | SLI de §5.1; `cedial_engegat_segons` | AL-01, AL-02, AL-13 |
| RNF-003 Escalabilidad | ≥ 20 clientes sin errores, una instancia | Prueba de carga (`T-007`); `cedial_peticions_total` con `estat` 5xx | AL-03, AL-05 |
| RNF-004 Seguridad | 0 hallazgos críticos o altos sin excepción; cabeceras en el 100 % | Análisis del CI; `cedial_autenticacions_fallides_total`, `cedial_peticions_limitades_total` | AL-09, AL-10 |
| RNF-005 Privacidad | 0 cuerpos o credenciales en los registros | `tests/test_observabilitat.py:279` (`test_what_is_stored_and_the_password_never_reach_the_log`), `tests/test_auditoria.py:169` (`test_no_record_holds_what_was_stored_nor_any_credential`) | — (CI) |
| RNF-006 Accesibilidad | 0 incumplimientos del subconjunto automático | `tests/test_accessibilitat.py` (`T-006`, `T-012`) | — (CI) |
| RNF-007 Compatibilidad | Batería en verde en las cuatro combinaciones | `.github/workflows/tests.yml:23-27` (`windows-latest`). Sin ejecución para I01 (`Q-044`) | — (CI) |
| RNF-008 Mantenibilidad | Complejidad, duplicación y cobertura | `scripts/qualitat.py:379` (`def main`) | — (CI) |
| RNF-009 Observabilidad | 100 % de las peticiones con línea y `correlation_id`; 100 % de las acciones sensibles auditadas | `tests/test_observabilitat.py:97` (`test_each_request_leaves_one_json_line_with_the_standard_fields`), `tests/test_auditoria.py:67` (`test_each_sensitive_action_leaves_who_what_when_and_on_what`); `cedial_errors_registre_total` | AL-07, AL-12 |
| RNF-010 Recuperación ante errores | 0 ficheros escritos ante una entrada inválida | `tests/test_desplegament.py:449` (`test_a_file_is_text_of_limited_size`) | AL-03 |
| RNF-011 Copias | Copia restaurada idéntica a su manifiesto; RTO de un día laborable | `tests/test_copia.py:228` (`test_the_copy_holds_every_file_and_a_manifest_with_its_fingerprint`); prueba de restauración en `T-F09-04` | AL-06 |
| RNF-012 Determinismo | Resultado idéntico byte a byte | `tests/test_motor_navegador.py:495` (`test_every_entry_gives_the_same_bytes_as_the_command_line`) | — (CI) |

**Precisión sobre RNF-009:** las peticiones correctas a `/salut` y `/metriques` se escriben con nivel `DEBUG`, que por defecto no se emite (`portal/serveix.py:883-884` (`'DEBUG' if self.operacio in ('salut', 'metriques')`)). Con el nivel por defecto el «100 %» se cumple para todas menos esas (`Q-020`).

### 5.3. KPI

| KPI | Métrica | Fuente | Dónde se ve |
|---|---|---|---|
| KPI-01 Módulos evaluables en el entorno (19 de 19) | `cedial_moduls_avaluats` | `/metriques` y `portal/fum.py --exigeix-moduls 19` (`portal/fum.py:415` (`def moduls`)), tras «Avalua tots els mòduls que tenen entrada». **Límite:** cuenta ficheros `resultat.json`; no comprueba que sean el resultado de su entrada (RN-015) | Panel 2 |
| KPI-02 Concordancia con la decisión humana en el piloto (≥ 90 %) | Ninguna automática | Acta de la prueba piloto | Informe del piloto |
| KPI-03 Disponibilidad (≥ 99 %) | SLI de §5.1 | Vigilancia programada y plataforma | Paneles 1 y 2 |
| KPI-04 Tiempo del expediente completo en el navegador (≤ 120 s) | Ninguna en ejecución: el servidor no ve el cálculo | `tests/performance/carrega.py`, escenario del expediente, bajo `node` (`Q-069`); `T-F06-04` | Informe de la prueba |
| KPI-05 Observaciones jurídicas críticas abiertas (0 al cierre) | Recuento de incidencias | Incidencias del repositorio (propuesta del resumen) | Lista de incidencias |

CT-75 (KPI medidos) no se cierra con este diseño: ningún KPI se ha medido en el entorno; se mide en `T-F10-03`.

## 6. Alertas

### 6.1. Quién las evalúa

No hay un sistema de monitorización en el alcance ni en el presupuesto (resumen §14). Tres vías:

1. **La plataforma:** comprobación de salud sobre `/salut`. **No verificado** qué avisos envía Sliplane ni a quién.
2. **Vigilancia programada (fase 9; propuesta `Q-024`):** un workflow que, en horario laboral, ejecute `portal/fum.py` contra el entorno y lea `/metriques`. Hoy existe el workflow manual `Verifica el desplegament` (`.github/workflows/desplegament.yml:10-11` (`workflow_dispatch`)), que no se programa solo.
3. **Revisión manual semanal** de la auditoría (`portal/auditoria.py verifica`) y de las métricas, mientras no exista la vía 2.

**Es la parte más débil del diseño:** hasta que exista la vía 2, solo la caída completa del servicio tiene detección automática (R-015).

### 6.2. Catálogo

Responsable de todas: el responsable de operación (`ramsestein`, resumen §13). Canal: incidencias del repositorio. Acción detallada: runbook de `docs/generada/runbooks/` (`T-F10-01`).

| ID | Tipo | Condición y umbral | Gravedad | Fuente | Acción |
|---|---|---|---|---|---|
| AL-01 | Operativa | `/salut` no responde `200` en dos comprobaciones seguidas | Crítica | Vías 1 y 2 | Mirar el log; redesplegar el último commit bueno |
| AL-02 | Operativa | `/salut` responde `503` (`SAL-503`) | Crítica | Vías 1 y 2 | Comprobar el volumen y `CEDIAL_DADES`; restaurar la copia |
| AL-03 | Operativa | Alguna respuesta `5xx` (`DAD-500`, `INT-500`, `AUD-500`) en 15 minutos | Alta | Vía 2 (`cedial_errors_total`) | Buscar `error_code` y `detail` en el log por `correlation_id` |
| AL-04 | Operativa | Menos del 95 % por debajo de 0,5 s durante 15 minutos | Media | Vía 2 (`cedial_durada_segons`) | Mirar la saturación y el tamaño del expediente |
| AL-05 | Operativa | CPU o memoria > 80 % durante 15 minutos | Media | Vía 1 | Revisar el tráfico; subir de plan si se repite |
| AL-06 | Operativa | Volumen > 80 %, o `cedial_auditoria_registres` > 100 000 | Media | Vías 1 y 2 | Archivar la auditoría (§7.5) |
| AL-07 | Operativa | `cedial_errors_registre_total` > 0 (líneas `REG-001` o `AUD-500` en la salida de errores) | Alta | Vía 2 | Revisar la salida de errores y el volumen |
| AL-08 | Negocio | Tras un despliegue, `cedial_moduls_avaluats` < 19 tras evaluar el expediente sintético (KPI-01) | Alta | `portal/fum.py` | No avisar a los validadores; revisar el despliegue |
| AL-09 | Seguridad | 10 o más credenciales fallidas en 5 minutos | Alta | Vía 2 (`cedial_autenticacions_fallides_total`) y auditoría | Revisar el `origen` en la auditoría; cambiar la contraseña si hay indicios |
| AL-10 | Seguridad | `cedial_peticions_limitades_total` aumenta; vigilar a la vez `cedial_errors_total{codi="PET-408"}` | Media | Vía 2 | Identificar el origen: cliente descontrolado o intento de retener hilos |
| AL-11 | Seguridad | Vaciado del expediente (`accio: buida`) | Informativa | Auditoría y log (`"audit": true`) | Confirmar que fue voluntario; restaurar si no |
| AL-12 | Seguridad | `portal/auditoria.py verifica` termina con 1, o la última huella no coincide con la guardada fuera | Crítica | Vía 3 | Incidente (`T-F10-02`); conservar el fichero |
| AL-13 | Seguridad | `cedial_engegat_segons` baja sin despliegue; la línea de arranque da `audit_records` menor que el último conocido | Media | Vía 2 y log (`servei.engega`) | Revisar la plataforma y el volumen |
| AL-14 | Seguridad | El servicio arranca con `access: obert`, o `portal/fum.py` entra sin credencial | Alta | Log y `portal/fum.py` | Fijar las dos variables y redesplegar |

Las alertas de seguridad cubren lo que pide el Estándar §7.7 dentro de lo que tiene este sistema: fallos repetidos (AL-09), patrones anómalos (AL-10, AL-13), cambios no autorizados (AL-11, AL-12) y caída de controles (AL-07, AL-14). «Escalada de privilegios» y «cambios de permisos» no aplican: no hay permisos (ADR-006). Para «exfiltración» no hay alerta propia: el expediente es ficticio y quien tiene acceso lo lee entero; la CSP impide que las páginas envíen datos a otro origen (`portal/serveix.py:146` (`connect-src 'self'`)).

## 7. Auditoría (I01, `T-002`)

### 7.1. Qué se audita

| Acción (`accio`) | Cuándo | Recurso |
|---|---|---|
| `desa` | Cada `PUT` a un fichero de la lista que pasa credencial y límite, se guarde o se rechace | `carpeta/fichero` |
| `treu` | Cada `DELETE` de un fichero de la lista | `carpeta/fichero` |
| `buida` | Cada `DELETE /dades/` | `*` |
| `autenticacio_fallida` | Cada petición con credencial no válida que recibe `401`; las que reciben `429` no | La ruta pedida, sin consulta, 200 caracteres |

Fuente: `portal/serveix.py:1125-1143` (`accio = 'desa' if desa`), `portal/serveix.py:983-991` (`autenticacio_fallida`). No se auditan las lecturas (`tests/test_auditoria.py:201` (`test_reading_and_asking_without_a_credential_leave_no_record`)).

### 7.2. Registro

Campos en `docs/specs/modelo_datos.md` §3.2. Responde al Estándar §6.6: quién (`actor`, `origen`), qué (`accio`, `resultat`, `estat`), cuándo, sobre qué, antes y después (`abans_sha256`, `despres_sha256`) y contexto (`correlation_id`). Cada registro va al fichero y, sin `origen`, al log (§2.1).

### 7.3. Protección

- **Encadenado y verificación:** `portal/auditoria.py:114-130` (`def comprova`); orden `python portal/auditoria.py verifica <carpeta>` (`portal/auditoria.py:218-232` (`def main`)).
- **Fuera de la API:** `.auditoria/` no está en la lista cerrada (`tests/test_auditoria.py:280` (`test_the_audit_folder_is_out_of_reach_of_the_api`)).
- **Orden:** el registro se escribe bajo el mismo cerrojo que la acción y antes de hacerla (`portal/serveix.py:629-630` (`anota(abans, despres, mida)`)).
- **Si no se puede auditar:** la acción no se hace (`500`, `AUD-500`; `tests/test_auditoria.py:213` (`test_what_cannot_be_recorded_is_not_done`)); si la acción falla después, un segundo registro lo dice (`tests/test_auditoria.py:237` (`test_a_write_that_fails_after_its_record_gets_a_second_record_that_says_so`)).
- **Al arrancar:** continúa la cadena; si no puede, no arranca (`tests/test_auditoria.py:258` (`test_the_service_does_not_start_over_a_record_it_cannot_continue`)).
- **Límite:** detecta, no impide; no detecta que falte el fichero entero salvo que la última huella se guarde fuera (A-12, R-017).

### 7.4. Acceso

Solo quien tiene acceso al volumen: el administrador (USR-008). Contiene la dirección de red del cliente (`docs/specs/modelo_datos.md` §5; `Q-022`).

### 7.5. Retención

Propuesta: mientras dure la fase de validación, sin rotación automática (`Q-031`). Al cerrarla, o si salta AL-06, el administrador verifica el fichero, anota la última huella, lo renombra y el servidor empieza una cadena nueva al arrancar. El resumen no fija la retención (§10) y la deja al diseño de I01.

## 8. Paneles

No hay herramienta de paneles. Tres vistas, que la fase 8 documenta en `docs/generada/observabilidad/dashboards.md`:

| Panel | Contenido | Soporte | Estado |
|---|---|---|---|
| 1. Plataforma | Estado, CPU, memoria, volumen, log en vivo | Panel de Sliplane | Sin verificar |
| 2. Vigilancia | Resultado de cada comprobación de `portal/fum.py`; tráfico, errores, latencia, KPI-01, disponibilidad | Resumen del workflow en GitHub Actions | Hoy, manual (`Verifica el desplegament`); programado, fase 9 (`Q-024`) |
| 3. Validación | KPI-02 y KPI-05 | Incidencias y acta del piloto | Manual |

## 9. Cómo se verifica

| Qué | Pruebas en `5c089f8` | Tarea |
|---|---|---|
| Campos, operaciones, correlación, códigos, lo prohibido, salud, configuración, topes | `tests/test_observabilitat.py` | `T-F04-03`, `T-009` |
| Métricas: formato, valores, protección por credencial, etiquetas acotadas | `tests/test_metriques.py` | `T-001` |
| Auditoría: un registro por acción, cadena, verificación, `AUD-500`, `REG-001`, nada de contenido | `tests/test_auditoria.py` | `T-002` |
| Límite, tiempo máximo, cola, límite configurable | `tests/test_limits.py` | `T-003`, `T-011`, `T-013` |
| Evidencia en el entorno desplegado: una línea real, las métricas, una verificación de la auditoría | — | `T-F09-05`, `T-F08-03` |

La batería completa dio 545 pruebas correctas en `44207d0` (ejecución registrada: `docs/logs/T-F05-01_20261215-0030.md:48 @ 337288c` (`Ran 545 tests`) y, con el intérprete exigido, `docs/logs/T-F06-02_20261215-0149.md:46-53 @ 337288c` (`Ran 545 tests in 135.097s`); esta ejecución no la ha vuelto a pasar).

## 10. Lo que este diseño no cubre o no ha podido comprobar

- No hay sistema de alertas continuo (§6.1).
- Nada de la plataforma está verificado: retención del log, avisos, saturación, proxy.
- El servidor no ve el cálculo del motor, que ocurre en el navegador.
- Las métricas se reinician con el proceso; no hay histórico salvo el que guarde la vigilancia.
