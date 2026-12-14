# Observabilidad — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, petición `P-001`).
> **Decisión de arquitectura:** `docs/specs/adr/ADR-008_observabilidad_en_un_solo_proceso.md`.
> **Citas:** comprobadas el 2026-12-14 contra el commit `73e21de`.

## 1. Punto de partida y reparto del trabajo

**Hoy (commit `73e21de`) no existe nada de lo que describe este documento**, salvo la ruta de salud. El servidor no redefine `log_message` (`grep -n log_message portal/serveix.py` no devuelve nada): escribe la línea de acceso por defecto de `http.server`, sin estructura; no hay métricas ni auditoría; el `500` de escritura devuelve el texto de la excepción (`portal/serveix.py:397`).

| Pieza | Requisito | Quién la construye | Estado el 2026-12-14 |
|---|---|---|---|
| Log estructurado por petición | RF-029, RNF-009 | **Base: `T-F04-03`** | En `73e21de`, tests escritos y en rojo (`tests/test_observabilitat.py`); implementado después, en `e697edf` |
| `correlation_id`, `trace_id`, cabeceras | RF-029 | **Base: `T-F04-03`** | Ídem |
| Códigos de error (`X-Error-Code`) | RF-029 | **Base: `T-F04-03`** | Ídem |
| Salud ampliada (`SAL-503`) | RF-028, RNF-002 | **Base: `T-F04-03`** | Ídem |
| Métricas (`/metriques`) | RF-029, KPI-01, KPI-03 | Incremento I01: `T-001` | A construir en `73e21de`; implementadas después, en `77d3cf3` |
| Auditoría encadenada y su verificación | RF-029, R-011 | Incremento I01: `T-002` | A construir |
| Límite de peticiones | RNF-004 | Incremento I01: `T-003` | A construir |
| Vigilancia programada y alertas | RNF-002, KPI-03 | Fase 9 (propuesta `Q-024`) | Sin tarea todavía |

El resumen (v0.3, RF-029 y RNF-009) recoge este mismo reparto: la base del registro en `T-F04-03`, y las métricas y la auditoría en I01.

## 2. Log estructurado (base, `T-F04-03`)

### 2.1. Formato

Una línea JSON por petición, escrita al terminar de responder, por la **salida estándar**, en ASCII (los acentos van escapados). La plataforma recoge la salida.

| Campo | Tipo | Contenido | Estándar §6.1 |
|---|---|---|---|
| `timestamp` | texto | UTC, ISO 8601 con milisegundos, acabado en `Z` | timestamp |
| `level` | texto | `DEBUG`, `INFO`, `WARN` o `ERROR` (§2.2) | level |
| `service` | texto | `avaluador-cedial` | service |
| `environment` | texto | `CEDIAL_ENTORN`; `local` por defecto. Valores previstos: `local`, `proves`, `validacio` | environment |
| `version` | texto | `CEDIAL_VERSIO`; si no está, `lloc-` más los 12 primeros dígitos de una huella del sitio servido | version |
| `message` | texto | Descripción breve del evento | message |
| `correlation_id` | texto | §3 | correlation_id |
| `trace_id` | texto | §3 | trace_id |
| `operation` | texto | §2.3 | operation |
| `method` | texto | Método HTTP | — |
| `path` | texto | Ruta **sin la consulta**, como máximo 200 caracteres | — |
| `status` | entero | Estado HTTP de la respuesta | — |
| `duration_ms` | número | Duración de la petición | duration_ms |
| `bytes` | entero | Bytes del cuerpo de la respuesta | — |
| `user_id` | texto | El usuario configurado, **solo** si la petición entró con credencial válida | user_id |
| `error_code` | texto | Código del catálogo (`docs/specs/api/README.md` §5), solo en errores | error_code |
| `detail` | texto | Detalle interno de un error (texto de la excepción), solo en el log | — |

Todos los nombres van en `snake_case`. Las líneas que no son de una petición (arranque y parada) llevan los identificadores del proceso y campos propios: la de arranque, `files` (ficheros del sitio), `access` (`obert` o con credencial), `address` y `data_folder`.

Ejemplo ilustrativo (el texto de `message` lo fija la implementación):

```json
{"timestamp": "2026-12-14T20:41:07.123Z", "level": "WARN", "service": "avaluador-cedial", "environment": "validacio", "version": "lloc-3f2a9c1b7d4e", "message": "fitxer massa gran", "correlation_id": "expedient-42.prova_A", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "operation": "carpetes.desa", "method": "PUT", "path": "/dades/M05/entrada.json", "status": 413, "duration_ms": 1.4, "bytes": 48, "user_id": "validadors", "error_code": "DAD-413"}
```

### 2.2. Niveles

El nivel de un error es el de su código en el catálogo, no el que se deduciría del estado HTTP.

| Nivel | Cuándo |
|---|---|
| `DEBUG` | Peticiones correctas a `/salut` y a `/metriques` (la plataforma y la vigilancia las consultan cada pocos segundos) |
| `INFO` | Peticiones correctas; arranque y parada |
| `WARN` | Peticiones rechazadas: `AUT-401`, `LLOC-404`, `DAD-404`, `DAD-411`, `DAD-413`, `DAD-400-*`, `SAL-405`, `MET-501`, `PET-*` y, en I01, `MTR-405` y `LIM-429` |
| `ERROR` | `DAD-500`, `SAL-503`, `INT-500`, `ENG-001` y, en I01, `AUD-500` |

`CEDIAL_NIVELL` fija el nivel mínimo que se escribe: `DEBUG`, `INFO` (por defecto), `WARN` o `ERROR`. Un valor no válido impide arrancar (`ENG-001`). No se usa `FATAL`: un fallo que impide arrancar es `ERROR` con `ENG-001` y código de salida 2.

### 2.3. Operaciones

| `operation` | Qué es | Tarea |
|---|---|---|
| `salut` | `GET` o `HEAD` de `/salut` | `T-F04-03` |
| `lloc.llegeix` | Un fichero del sitio | `T-F04-03` |
| `carpetes.estat` | `GET /dades/expedient.js` | `T-F04-03` |
| `carpetes.llegeix`, `carpetes.desa`, `carpetes.treu`, `carpetes.buida` | Leer, guardar o quitar un fichero; vaciar | `T-F04-03` |
| `peticio` | Petición rechazada antes de llegar a una ruta | `T-F04-03` |
| `servei.engega`, `servei.atura` | Arranque y parada | `T-F04-03` |
| `metriques` | `GET /metriques` | `T-001` (I01) |
| `auditoria` | La copia en el log de un registro de auditoría (`"audit": true`) | `T-002` (I01) |

### 2.4. Qué se registra y qué no

| Se registra | Nunca se registra |
|---|---|
| Cada petición, con su resultado y su duración | El cuerpo de la petición o de la respuesta |
| Cada error, con su código y, si es interno, el detalle | La cabecera `Authorization`, la contraseña o cualquier otra cabecera completa |
| Arranque (con el tipo de acceso) y parada | La consulta de la dirección (lo que va tras `?`) |
| Cada acción sensible, además, con `"audit": true` (I01, §7) | El contenido de los ficheros del expediente |
| Un fallo al escribir el log o la auditoría: por la salida de errores y en una métrica (RF-029) | La dirección de red del cliente (solo va en la auditoría, §7) |

Verificación: `tests/test_observabilitat.py:95` (campos), `:118` (operaciones), `:192` (lo que no debe salir), `:282` (una línea es una línea).

### 2.5. Retención y acceso

El proceso no guarda el log: lo conserva la plataforma. **Cuánto tiempo y quién puede leerlo no se ha verificado** (el entorno no está desplegado): se comprueba en `T-F09-05`. Acceso previsto: solo el administrador (USR-008), por el panel de la plataforma.

## 3. Correlación y trazas

| Identificador | Origen | Regla |
|---|---|---|
| `trace_id` | Cabecera W3C `traceparent` | Si llega y es válida, su identificador de traza (32 dígitos hexadecimales); si no, se genera uno |
| `correlation_id` | Cabecera `X-Correlation-ID` | Si cumple `^[A-Za-z0-9._-]{8,64}$`, ese valor; si no, es igual al `trace_id` |
| `X-Correlation-ID` de la respuesta | — | Se devuelve siempre |

Las órdenes de operación (`portal/copia.py`, `portal/fum.py`, a construir) envían su propio `X-Correlation-ID`, de modo que una copia o una prueba de humo se puedan seguir en el log.

**Trazas distribuidas: `N/A` propuesto para CT-54.** Hay un solo proceso que no llama a otros servicios (`portal/serveix.py:25`): cada petición sería una traza de un solo tramo, y la línea del log ya lleva operación, duración, resultado e identificadores. No se emiten ni se exportan tramos. El cálculo del motor tiene su propia trazabilidad, que no es de ejecución sino de contenido: cada resultado lleva las huellas de la entrada, del paquete y del código (`motor_cedial/m00.py:49-50`).

## 4. Métricas (I01, `T-001`)

`GET /metriques`, con la misma credencial que el resto, en el formato de texto de Prometheus (`text/plain; version=0.0.4`). Los valores viven en la memoria del proceso y se reinician con él.

| Métrica | Tipo | Etiquetas | Qué mide | Señal |
|---|---|---|---|---|
| `cedial_info` | medida | `versio`, `entorn` | Vale siempre 1: dice qué versión y qué entorno responden | Estado |
| `cedial_peticions_total` | contador | `metode` (`GET`, `HEAD`, `PUT`, `DELETE`, `POST`, `OPTIONS`, `PATCH`; cualquier otro, `altres`), `estat` | Respuestas enviadas | Tráfico y errores |
| `cedial_durada_segons` | histograma | — | Duración de cada petición; cubos 0,05, 0,1, 0,25, 0,5, 1, 2,5 y +Inf, con suma y recuento | Latencia |
| `cedial_errors_total` | contador | `codi` (un código del catálogo) | Respuestas de error, por código | Errores |
| `cedial_escriptures_total` | contador | `operacio` (`desa`, `treu`, `buida`) | Escrituras hechas | Tráfico |
| `cedial_autenticacions_fallides_total` | contador | — | Peticiones con credencial no válida | Seguridad |
| `cedial_peticions_limitades_total` | contador | — | Respuestas `429` | Seguridad, saturación |
| `cedial_fitxers_expedient` | medida | — | Ficheros que hay ahora en las carpetas | Estado |
| `cedial_moduls_avaluats` | medida | — | Módulos (0 a 19) que tienen `resultat.json` | KPI-01 |
| `cedial_engegat_segons` | medida | — | Segundos desde el arranque | Disponibilidad, reinicios |
| `cedial_errors_registre_total` | contador | `desti` (`log`, `auditoria`) | Fallos al escribir el log o la auditoría (lo pide RF-029) | Errores |
| `cedial_auditoria_registres` | medida | — | Número del último registro de auditoría | Auditoría, disco |

Reglas:

- **Cardinalidad acotada:** ninguna etiqueta lleva rutas, usuarios, direcciones ni identificadores, ni nada que haya escrito quien hace la petición: un método desconocido se cuenta como `altres`.
- Las dos medidas del expediente se calculan al pedir `/metriques`, leyendo qué ficheros existen, no su contenido.
- Las dos últimas métricas son una propuesta de este diseño, añadidas a la lista inicial para cubrir el caso de error de RF-029 y el indicador de auditoría de RNF-009.
- **Saturación (CPU, memoria, disco):** el proceso no la mide; la da el panel de Sliplane. **No verificado** qué métricas ofrece el plan contratado.

## 5. Indicadores

### 5.1. SLO del resumen y su SLI

| SLO (resumen §13) | SLI | Fuente | Ventana |
|---|---|---|---|
| Disponibilidad ≥ 99 % mensual en horario laboral, de lunes a viernes de 8:00 a 18:00, hora de Barcelona (RNF-002, KPI-03) | Comprobaciones de `/salut` respondidas con `200` ÷ comprobaciones hechas en ese horario | La comprobación de salud de la plataforma y la vigilancia programada (§6.1) | Mes natural |

Con unas 217 horas laborables al mes, el 99 % admite algo más de 2 horas de indisponibilidad.

### 5.2. Métrica y alerta de cada RNF

| RNF | Umbral del resumen | Métrica o medida | Alerta |
|---|---|---|---|
| RNF-001 Rendimiento | Servidor: p95 ≤ 500 ms y 0 errores con 20 clientes; motor: ≤ 5 s por módulo; navegador: ≤ 120 s | En ejecución: fracción de `cedial_durada_segons` en el cubo ≤ 0,5 s (debe ser ≥ 95 %). Los tres umbrales se miden en `T-007` y `T-F06-04` | AL-04 |
| RNF-002 Disponibilidad | ≥ 99 % mensual en horario laboral | SLI de §5.1; `cedial_engegat_segons` | AL-01, AL-02 |
| RNF-003 Escalabilidad | ≥ 20 clientes concurrentes sin errores, una instancia | Prueba de carga (`T-007`); en ejecución, `cedial_peticions_total{estat="5xx"}` | AL-03, AL-05 |
| RNF-004 Seguridad | 0 hallazgos críticos o altos sin excepción; cabeceras en el 100 % | Análisis del CI; `cedial_autenticacions_fallides_total`, `cedial_peticions_limitades_total` | AL-09, AL-10 |
| RNF-005 Privacidad | 0 cuerpos o credenciales en los registros | Tests (`tests/test_observabilitat.py:192`; test de la auditoría en `T-002`) | — (se verifica en el CI, no en ejecución) |
| RNF-006 Accesibilidad | 0 incumplimientos del subconjunto automático | Tests de `T-006` | — (CI) |
| RNF-007 Compatibilidad | Batería en verde en las cuatro combinaciones | CI (`.github/workflows/tests.yml:22-26`) | — (CI) |
| RNF-008 Mantenibilidad | Complejidad, duplicación y cobertura | `scripts/qualitat.py` | — (CI) |
| RNF-009 Observabilidad | 100 % de las peticiones con línea y `correlation_id`; 100 % de las acciones sensibles auditadas | Tests de `T-F04-03` y `T-002`; `cedial_errors_registre_total`; `cedial_auditoria_registres` frente a escrituras más fallos de autenticación | AL-07, AL-12 |
| RNF-010 Recuperación ante errores | 0 ficheros escritos ante una entrada inválida | Tests existentes (`tests/test_desplegament.py:399`, `:446`) | AL-03 (un `DAD-500` es un fallo de escritura) |
| RNF-011 Copias | Copia restaurada idéntica a su manifiesto; RTO de un día laborable | Código de salida de `portal/copia.py comprova` y prueba de restauración (`T-F09-04`) | AL-06 (volumen) |
| RNF-012 Determinismo | Resultado idéntico byte a byte | Tests existentes (`tests/test_motor_navegador.py:495`) | — (CI) |

**Precisión sobre RNF-009:** las peticiones correctas a `/salut` y a `/metriques` se escriben con nivel `DEBUG`, que por defecto no se emite. El «100 % de las peticiones con su línea» se cumple con `CEDIAL_NIVELL=DEBUG`; con el nivel por defecto se cumple para todas menos esas. Se propone precisarlo en el resumen (`Q-020`).

### 5.3. KPI

| KPI | Métrica | Fuente | Dónde se ve |
|---|---|---|---|
| KPI-01 Módulos evaluables en el entorno desplegado (meta: 19 de 19) | `cedial_moduls_avaluats` | `/metriques` y la salida de `portal/fum.py`, tras pulsar «Avalua tots els mòduls que tenen entrada» en un navegador. **Límite:** cuenta ficheros `resultat.json`; no comprueba que cada uno sea el resultado de su entrada (el servidor no ejecuta el motor, RN-015). La comprobación completa la hace la página | Panel 2 |
| KPI-02 Concordancia con la decisión humana en el piloto (≥ 90 %) | Ninguna automática | Acta de la prueba piloto | Informe del piloto |
| KPI-03 Disponibilidad (≥ 99 %) | SLI de §5.1 | Vigilancia programada y plataforma | Panel 1 y panel 2 |
| KPI-04 Tiempo de evaluación del expediente completo en el navegador (≤ 120 s) | Ninguna en ejecución: el servidor no ve el cálculo | Prueba de rendimiento (`T-007`, `T-F06-04`) | Informe de la prueba |
| KPI-05 Observaciones jurídicas críticas abiertas (0 al cierre) | Recuento de incidencias | Incidencias del repositorio en GitHub (propuesta del resumen, a confirmar) | Lista de incidencias |

## 6. Alertas

### 6.1. Quién las evalúa

No hay un sistema de monitorización en el alcance ni en el presupuesto (resumen §14). Las alertas se evalúan por tres vías:

1. **La plataforma:** comprobación de salud sobre `/salut` y sus avisos. **No verificado** qué avisos envía Sliplane ni a quién.
2. **Vigilancia programada (a construir en la fase 9; propuesta `Q-024`):** un workflow de GitHub Actions que, en horario laboral, ejecuta `portal/fum.py` contra el entorno, lee `/metriques` y compara con los umbrales de la tabla; si algo falla, el workflow falla y GitHub avisa al propietario del repositorio. Exige guardar la dirección y la credencial como secretos del repositorio, que solo puede hacer el responsable.
3. **Revisión manual semanal** de la auditoría (`portal/auditoria.py verifica`) y de las métricas, mientras no exista la vía 2.

**Es la parte más débil del diseño:** hasta que exista la vía 2, solo la caída completa del servicio tiene detección automática (riesgo propuesto R-015).

### 6.2. Catálogo

Responsable de responder en todos los casos: el responsable de operación (`ramsestein`, resumen §13). Canal: incidencias del repositorio en GitHub. La acción detallada de cada una será un runbook de `docs/generada/runbooks/` (`T-F10-01`).

| ID | Tipo | Condición y umbral | Gravedad | Fuente | Acción |
|---|---|---|---|---|---|
| AL-01 | Operativa | `/salut` no responde `200` en dos comprobaciones seguidas | Crítica | Vías 1 y 2 | Mirar el log de la plataforma; redesplegar el último commit bueno |
| AL-02 | Operativa | `/salut` responde `503` (`SAL-503`) | Crítica | Vías 1 y 2 | Comprobar el volumen y `CEDIAL_DADES`; restaurar la copia si se ha perdido |
| AL-03 | Operativa | Alguna respuesta `5xx` (`DAD-500`, `INT-500`, `AUD-500`) en 15 minutos | Alta | Vía 2 (`cedial_errors_total`, `cedial_peticions_total`) | Buscar el `error_code` y el `detail` en el log por `correlation_id` |
| AL-04 | Operativa | Menos del 95 % de las peticiones por debajo de 0,5 s durante 15 minutos | Media | Vía 2 (`cedial_durada_segons`) | Mirar la saturación en la plataforma y el tamaño del expediente |
| AL-05 | Operativa | CPU o memoria por encima del 80 % durante 15 minutos | Media | Vía 1 | Revisar el tráfico; subir de plan si se repite |
| AL-06 | Operativa | Volumen por encima del 80 %, o `cedial_auditoria_registres` por encima de 100 000 | Media | Vías 1 y 2 | Archivar la auditoría (§7.5) |
| AL-07 | Operativa | `cedial_errors_registre_total` mayor que 0 | Alta | Vía 2 | Revisar la salida de errores; comprobar el volumen |
| AL-08 | Negocio | Tras un despliegue, `cedial_moduls_avaluats` menor que 19 después de evaluar el expediente sintético (KPI-01) | Alta | `portal/fum.py` | No avisar a los validadores; revisar el despliegue |
| AL-09 | Seguridad | 10 o más autenticaciones fallidas en 5 minutos | Alta | Vía 2 (`cedial_autenticacions_fallides_total`) y auditoría | Revisar el `origen` en la auditoría; cambiar la contraseña si hay indicios |
| AL-10 | Seguridad | `cedial_peticions_limitades_total` aumenta | Media | Vía 2 | Identificar el origen; puede ser un cliente descontrolado |
| AL-11 | Seguridad | Vaciado del expediente (`accio: buida` en la auditoría) | Informativa | Auditoría y log (`"audit": true`) | Confirmar con los validadores que fue voluntario; restaurar si no |
| AL-12 | Seguridad | `portal/auditoria.py verifica` termina con código 1, o la última huella no coincide con la guardada fuera | Crítica | Vía 3 | Tratar como incidente (`T-F10-02`); conservar el fichero |
| AL-13 | Seguridad | Arranque inesperado: `cedial_engegat_segons` baja sin que haya habido un despliegue | Media | Vía 2 y log (`servei.engega`) | Revisar el panel de la plataforma |
| AL-14 | Seguridad | El servicio de validación arranca con acceso abierto (`access: obert` en la línea de arranque) o `portal/fum.py` entra sin credencial | Alta | Log y `portal/fum.py` | Fijar las dos variables y redesplegar |

Las alertas de seguridad cubren lo que pide el Estándar §7.7 dentro de lo que este sistema tiene: repetición de fallos de autenticación (AL-09), patrones anómalos (AL-10, AL-13), cambios no autorizados (AL-11, AL-12) y caída de controles (AL-07, AL-14). No aplican «escalada de privilegios» ni «cambios de permisos»: no hay permisos (ADR-006). Para «exfiltración» no hay alerta propia: el expediente es ficticio y quien tiene acceso lo lee entero por diseño, y la política de contenido impide que las páginas envíen datos a otro origen (`portal/serveix.py:108`); una lectura masiva se vería como aumento de tráfico o de latencia (AL-04, AL-05).

## 7. Auditoría (I01, `T-002`)

### 7.1. Qué se audita

| Acción (`accio`) | Cuándo | Recurso |
|---|---|---|
| `desa` | Cada `PUT` a un fichero del expediente que pasa la credencial y el límite de peticiones, se guarde o no | `carpeta/fichero` |
| `treu` | Cada `DELETE` de un fichero | `carpeta/fichero` |
| `buida` | Cada `DELETE /dades/` | `*` |
| `autenticacio_fallida` | Cada petición con credencial no válida que recibe `401` (las que el límite rechaza con `429` quedan en el log y en su métrica, no en la auditoría) | La ruta pedida, sin la consulta |

No se auditan las lecturas: el expediente es ficticio y cualquiera con acceso lo ve entero (resumen §10). Las autenticaciones correctas quedan en el log por petición, con `user_id`.

### 7.2. Registro

Campos en `docs/specs/modelo_datos.md` §3.2. Responde a lo que pide el Estándar §6.6: quién (`actor`, `origen`), qué (`accio`, `resultat`, `estat`), cuándo (`timestamp`), sobre qué (`recurs`), estado anterior y posterior (`abans_sha256`, `despres_sha256`) y desde qué contexto (`correlation_id`).

Cada registro se escribe en dos sitios: en `<carpeta de datos>/.auditoria/registre.jsonl` y en el log, como una línea más con `"audit": true`. La segunda copia queda fuera del volumen, en la plataforma, y **no lleva `origen`**: la dirección de quien se conecta no se escribe nunca en el log (`AGENTS.md` §17); solo queda en el fichero de auditoría.

### 7.3. Protección

- **Encadenado:** cada registro lleva la huella del anterior y la suya propia; alterar, quitar o reordenar un registro rompe la cadena.
- **Verificación:** `python portal/auditoria.py verifica <carpeta de datos>` recorre el fichero, imprime el número de registros y la última huella, y termina con código 1 si la cadena no es íntegra.
- **Fuera de la API:** `.auditoria/` no está en la lista cerrada: no se sirve por HTTP, no se puede escribir por HTTP y «vaciar» no lo toca.
- **Orden:** el registro se escribe bajo el mismo cerrojo que la acción, de modo que el orden de los registros es el de las acciones.
- **Si no se puede auditar:** la acción no se hace y la respuesta es `500` con `AUD-500`; una autenticación fallida que no puede auditarse se responde igualmente con `401`. En los dos casos el fallo sale por la salida de errores y suma en `cedial_errors_registre_total{desti="auditoria"}`.
- **Al arrancar:** el servidor lee el último registro para continuar la cadena. Si no puede leerlo, no arranca (`ENG-001`): hay que verificar y archivar el fichero antes.
- **Límite de la protección:** detecta la alteración, no la impide, y no detecta que el fichero entero haya desaparecido salvo que la última huella se haya guardado fuera (amenaza A-12, riesgo propuesto R-017).

### 7.4. Acceso

Solo quien tiene acceso al volumen: el administrador (USR-008). No hay lectura por HTTP. La auditoría contiene la dirección de red del cliente, que puede ser un dato personal (`docs/specs/modelo_datos.md` §5).

### 7.5. Retención

Propuesta: **mientras dure la fase de validación**, sin rotación automática. Al cerrar la validación, o si salta AL-06, el administrador verifica el fichero, anota la última huella, lo renombra a `registre-<fecha>.jsonl` y el servidor empieza una cadena nueva al arrancar. El resumen no fija una política de retención (§10) y deja la de estos registros al diseño de I01.

## 8. Paneles

No hay herramienta de paneles. Se definen tres vistas, que la fase 8 documenta en `docs/generada/observabilidad/dashboards.md`:

| Panel | Contenido | Soporte | Estado |
|---|---|---|---|
| 1. Plataforma | Estado del servicio, CPU, memoria, volumen, log en vivo | Panel de Sliplane | No verificado: el entorno no está desplegado |
| 2. Vigilancia | Resultado de cada comprobación de `portal/fum.py`; tráfico, errores, latencia, KPI-01 y disponibilidad acumulada, leídos de `/metriques` | Resumen del workflow de vigilancia en GitHub Actions | A construir en la fase 9 (`Q-024`) |
| 3. Validación | KPI-02 y KPI-05: concordancia del piloto y observaciones abiertas | Incidencias del repositorio y acta del piloto | Manual |

## 9. Cómo se verifica

| Qué | Test | Tarea |
|---|---|---|
| Campos, operaciones, correlación, códigos, lo prohibido, salud, configuración | `tests/test_observabilitat.py` (12 pruebas, en rojo en `73e21de`) | `T-F04-03` |
| Métricas: formato, valores tras un conjunto de peticiones, protección por credencial | A escribir | `T-001` |
| Auditoría: un registro por acción, cadena, verificación, `AUD-500`, nada de contenido | A escribir | `T-002` |
| Límite de peticiones | A escribir | `T-003` |
| Evidencia en el entorno desplegado: una línea de log real, las métricas, una verificación de la auditoría | — | `T-F09-05`, `T-F08-03` |

## 10. Lo que este diseño no cubre o no ha podido comprobar

- No hay sistema de alertas continuo (§6.1).
- No se ha verificado nada de la plataforma: retención del log, avisos, métricas de saturación, comportamiento del proxy.
- El servidor no puede observar el cálculo del motor, que ocurre en el navegador: errores y tiempos de evaluación solo se conocen por las pruebas y por lo que cuenten los validadores.
- Las métricas se reinician con el proceso; no hay histórico salvo el que guarde la vigilancia programada.
