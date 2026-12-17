# Manual de operación — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`, control `CT-71`). Describe el código del commit `5c089f8`. Cada cita de código es `ruta:líneas @ 5c089f8`.
> **Alcance:** el entorno de validación con datos ficticios (ADR-009). No hay producción. **Nada de lo que depende de Sliplane o de GitHub Actions se ha verificado**: no hay despliegue y la rama no se ha subido. Lo que sí se ha ejecutado, en local el 2026-12-15, está en el log de `T-F10-01`.
> **Actualización de `T-021` (`P-002`, 2026-12-15):** el servicio de validación ya existe en Sliplane y va **sin contraseña y sin volumen**, por decisión del responsable: «No pondremos contraseña ni disco persistente.» (`ramsestein`, 2026-12-15; `docs/peticiones/P-002_20261215-0501.md` §6). En este entorno, por tanto:
>
> - el sitio está abierto a quien tenga la dirección;
> - cada despliegue vacía el expediente, como describen §5 (paso 6) y §6 (paso 4) para el caso «sin volumen»;
> - la copia previa de §5 (paso 1) es la única forma de conservarlo;
> - lo que este manual dice del volumen (alertas `AL-06`, escalado, acceso) solo aplica si se añade uno.
>
> Documentos hermanos: [despliegue](despliegue.md), [rollback](rollback.md), [copias y restauración](backups_y_restauracion.md), [respuesta a incidentes](respuesta_incidentes.md), [operación continua](operacion_continua.md), [runbooks](runbooks/).

## 1. Qué se opera

Un único proceso Python, solo con la biblioteca estándar (`portal/serveix.py`), que hace dos cosas: sirve el sitio construido (cargado en memoria al arrancar) y guarda el expediente en una lista cerrada de carpetas de disco (`portal/serveix.py:1-25`, `:246-264 @ 5c089f8`). No ejecuta el motor (se ejecuta en el navegador) ni consulta otros servicios. No hay base de datos (ADR-006). Una instancia (RNF-003). Se despliega en Sliplane, que construye desde GitHub con Railpack (`railpack.json:1-21 @ 5c089f8`; ADR-003). No hay Dockerfile ni docker-compose y no debe haberlos (`AGENTS.md` §17).

| Pieza | Qué es | Dónde |
|---|---|---|
| Sitio | `_site/`, construido por `python portal/construeix.py` | `portal/construeix.py` |
| Expediente | 87 ficheros como máximo en 22 carpetas (`formulari/`, `revisio/`, `M00/`…`M19/`; `M19/` guarda además el dictamen o la orientación y la firma interna, ADR-012), texto UTF-8, hasta 1 MiB cada uno | `portal/serveix.py:115-123` |
| Auditoría | `<CEDIAL_DADES>/.auditoria/registre.jsonl`, encadenada | `portal/auditoria.py:1-28 @ 5c089f8` |
| Intérprete del navegador | Pyodide 314.0.8, fijado por tamaño y huella; se obtiene al construir | `portal/obte_pyodide.py`, `portal/pyodide.lock.json` |
| Herramientas de operación | `portal/fum.py` (prueba de humo), `portal/copia.py` (copia y restauración), `portal/auditoria.py verifica` | §8 |

Responsable de operación: `ramsestein`, que es también responsable del proyecto, funcional, técnico, de seguridad y de soporte (resumen §1). **No hay suplente ni segunda persona** (riesgo R-010, `Q-018`).

## 2. Configuración

Todo se fija con variables de entorno al arrancar; se leen una sola vez, así que cambiar una exige reiniciar (`portal/serveix.py:1212-1220 @ 5c089f8`). Un valor inválido impide arrancar (línea `ENG-001`, salida 2: `portal/serveix.py:1221-1228 @ 5c089f8`).

| Variable | Valor | Por defecto | Cita |
|---|---|---|---|
| `PORT` | 1 a 65535 | 8080 | `portal/serveix.py:708-714 @ 5c089f8` |
| `CEDIAL_DADES` | Carpeta del expediente; en Sliplane, el punto de montaje del volumen | `_dades/` junto a `_site/` | `portal/serveix.py:94-96`, `:703-705 @ 5c089f8` |
| `CEDIAL_USUARI`, `CEDIAL_CONTRASENYA` | Credencial compartida; las dos o ninguna; sin `:` en el usuario | Sin ellas, el servicio es abierto | `portal/serveix.py:690-700 @ 5c089f8` |
| `CEDIAL_ESCRIPTURES_PER_MINUT` | 1 a 100 000 | 300 | `portal/serveix.py:97-99`, `:208`, `:717-724 @ 5c089f8` |
| `CEDIAL_ENTORN` | Texto, sale en cada línea de log | `local` | `portal/serveix.py:534-545 @ 5c089f8` |
| `CEDIAL_VERSIO` | Texto, sale en cada línea y en `cedial_info` | `lloc-<12 hex>`: huella del sitio | `portal/serveix.py:267-272`, `:534-545 @ 5c089f8` |
| `CEDIAL_NIVELL` | `DEBUG`, `INFO`, `WARN`, `ERROR` | `INFO` | `portal/serveix.py:167`, `:534-538 @ 5c089f8` |

Opciones de la orden: `--lloc`, `--dades`, `--adreca` (por defecto `127.0.0.1`; el despliegue usa `0.0.0.0`) y `--port` (`portal/serveix.py:1197-1210 @ 5c089f8`; `railpack.json:18-20 @ 5c089f8`). La credencial se guarda en las variables de la plataforma, nunca en el repositorio (resumen INT-003; escaneo de secretos en `.github/workflows/qualitat.yml:54-65 @ 5c089f8`). Configuración completa por entorno: [`configuracion_entornos.md`](configuracion_entornos.md).

## 3. Arranque

**En Sliplane.** El servicio se construye desde `main` con los pasos de `railpack.json:8-17 @ 5c089f8`: obtener Pyodide, ejecutar la batería de pruebas completa y construir el sitio; después arranca con `python portal/serveix.py --adreca 0.0.0.0`. Si un paso falla, no se despliega la versión nueva y queda la anterior (`portal/README.md:80 @ 5c089f8`). Alta del servicio y valores del panel (rama, ruta de salud `/salut`, `PORT`, volumen): [`despliegue.md`](despliegue.md) y `portal/README.md:82-99 @ 5c089f8`.

**En local** (desde la raíz): `python portal/obte_pyodide.py`, `python portal/construeix.py` y `python portal/serveix.py` (http://127.0.0.1:8080/) (`AGENTS.md` §2). Para un sitio sin motor, `construeix.py --sense-motor`.

**Qué hace el proceso al arrancar:** carga el sitio, crea las 22 carpetas y comprueba que puede escribir (si no, `ENG-001`), continúa la cadena de auditoría (si el último registro no está entero, `ENG-001`) y escribe la línea `Servei engegat a …: N fitxers, amb contrasenya|obert` con `operation: servei.engega` y los campos `files`, `access`, `data_folder`, `audit_records` (`portal/serveix.py:551-567`, `:1217-1242 @ 5c089f8`). **Mirar `access`: `obert` significa que no hay contraseña** (`AL-14`).

## 4. Parada

El proceso termina con `SIGTERM` (lo que envía un contenedor) o Ctrl-C: cierra el servidor y escribe `Servei aturat.` con `operation: servei.atura` (`portal/serveix.py:1193-1194`, `:1229-1230`, `:1243-1249 @ 5c089f8`). En Windows el proceso se mata sin esa línea; en Linux con `SIGTERM` no está verificado (`docs/logs/T-F04-03_20261214-2149.md`). Al parar se pierden las métricas y las tablas del límite de peticiones, que viven en memoria (`portal/serveix.py:361-362`, `:403 @ 5c089f8`). El expediente y la auditoría están en disco: sobreviven si hay volumen.

## 5. Actualización

1. **Copia previa del expediente: obligatoria antes de cada despliegue** (`docs/generada/despliegue.md:84`, §5.2 paso 2; ADR-009: «la única red para el expediente», `docs/specs/adr/ADR-009_un_unico_entorno_desplegado_validacion.md:49 @ 8fa87ae`). Hay que hacerla **antes** de integrar el cambio en `main`, porque la integración dispara el despliegue. Con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` en el entorno (nunca en la orden):

   ```sh
   python portal/copia.py desa --origen https://<dirección> --sortida copia-<AAAAMMDD>.zip
   python portal/copia.py comprova copia-<AAAAMMDD>.zip
   ```

   `desa` debe acabar con `Còpia desada` y `comprova` con código 0 (`portal/copia.py:585-590 @ 5c089f8`). Guardar el fichero fuera del repositorio. Sin esta copia, el paso 6 no tiene de dónde restaurar. Detalle: [copias y restauración](backups_y_restauracion.md) y [`despliegue.md`](despliegue.md) §5.2.
2. El cambio llega a `main` por Pull Request aprobado por el responsable técnico (flujo de Kodex, `AGENTS.md` §4). `main` no está protegida y el responsable pidió «No toques el repo» (`Q-019`).
3. Cada `push` a la rama vuelve a construir y a desplegar (se puede desactivar en el servicio: `portal/README.md:97 @ 5c089f8`). La construcción pasa toda la batería antes de servir nada (`railpack.json:13 @ 5c089f8`).
4. **Reinicio y ventana:** cada despliegue reinicia el servicio; con volumen, el servicio deja de responder unos momentos mientras cambia de versión (`portal/README.md:120 @ 5c089f8`). El resumen propone hacer mantenimiento fuera de lunes a viernes 8:00–18:00 (hora de Barcelona) (resumen §13). Avisar antes a los validadores: no hay canal (`Q-125`; `Q-131` y `Q-135` son la misma pregunta, duplicadas).
5. **Comprobar el despliegue:** ejecutar a mano el flujo «Verifica el desplegament» (`.github/workflows/desplegament.yml:10-52 @ 5c089f8`; entradas: dirección, `escriu`, número de módulos) o, en local, `python portal/fum.py https://<dirección> [--escriu] [--exigeix-moduls N]`. Si falla, el despliegue no se da por bueno: [`rollback.md`](rollback.md).
6. Tras un despliegue sin volumen el expediente está vacío (`portal/README.md:120 @ 5c089f8`): restaurar la copia del paso 1 con el [runbook de restauración](runbooks/restaurar_expediente.md). Tras cualquiera, alguien debe pulsar «Avalua tots els mòduls que tenen entrada» para que KPI-01 (19 de 19) se pueda medir (`portal/fum.py:31-32 @ 5c089f8`).
7. Dependencias y acciones de CI: [`operacion_continua.md`](operacion_continua.md).

## 6. Recuperación de un contenedor caído

El servicio es un único proceso: si cae, no hay réplica. Qué hace Sliplane ante la caída o ante un `503` de `/salut` (reinicio, aviso): **no verificado** (`docs/specs/observabilidad.md:183 @ 5c089f8`). Procedimiento: [`runbooks/servicio_no_responde.md`](runbooks/servicio_no_responde.md). Resumen:

1. Confirmar con `python portal/fum.py`: la primera línea es la cabecera «Prova de fum de …» (`portal/fum.py:592`) y la comprobación que falla sale como `FALLA Salut: …`.
2. Buscar `ENG-001` en el log y corregir la causa (tabla del runbook).
3. Si el arranque falla tras un despliegue, desplegar el último commit bueno ([`rollback.md`](rollback.md)).
4. Con volumen, el expediente sigue; sin volumen, se pierde y se restaura de una copia ([runbook](runbooks/restaurar_expediente.md)).
5. Objetivos del resumen §13, propuestos y sin verificar: horario de lunes a viernes de 8:00 a 18:00, disponibilidad 99 % mensual en ese horario, **RTO de 1 día laborable** y **RPO sin máximo fijado**.

## 7. Diagnóstico

**Log.** Una línea JSON ASCII por petición, por la salida estándar, con `timestamp` (UTC), `level`, `service`, `environment`, `version`, `message`, `correlation_id`, `trace_id`, `operation` y, cuando aplican, `method`, `path` (sin la consulta, máximo 200 caracteres), `status`, `duration_ms`, `bytes`, `user_id`, `error_code` y `detail` (`portal/serveix.py:305-321`, `:876-915 @ 5c089f8`). La plataforma lo recoge; retención y acceso: no verificado (`docs/specs/observabilidad.md:98 @ 5c089f8`). Nunca se escribe el cuerpo, la consulta, la cabecera `Authorization`, la contraseña ni la dirección de quien se conecta (`AGENTS.md` §17; `portal/serveix.py:290-291 @ 5c089f8`).

- Las respuestas correctas a `/salut` y `/metriques` solo se escriben con `CEDIAL_NIVELL=DEBUG` (`portal/serveix.py:883-884 @ 5c089f8`); para ver cada comprobación de salud, bajar el nivel (requiere reiniciar).
- Cada respuesta lleva `X-Correlation-ID` (si el cliente manda uno de 8 a 64 caracteres `[A-Za-z0-9._-]`, se respeta; si no, se genera) y, si es un error, `X-Error-Code` (`portal/serveix.py:168-172`, `:814-832`, `:849-853 @ 5c089f8`). `fum.py` usa `fum-<prueba>-<n>` y `copia.py` `copia-<hex>`: sirven para buscar en el log.
- Las acciones sensibles salen además como línea con `"audit": true` y sin `origen` (`portal/serveix.py:885-896 @ 5c089f8`).

**Códigos de error** (`portal/serveix.py:175-200 @ 5c089f8`):

| Código | Estado | Significado | Runbook |
|---|---|---|---|
| `AUT-401` | 401 | Falta la credencial o no es la esperada | [`autenticaciones_fallidas.md`](runbooks/autenticaciones_fallidas.md) |
| `LIM-429` | 429 | Demasiadas escrituras o intentos fallidos desde una dirección | [`limite_escrituras_429.md`](runbooks/limite_escrituras_429.md) |
| `SAL-503` | 503 | No se puede guardar el expediente | [`salut_falla.md`](runbooks/salut_falla.md) |
| `DAD-500`, `AUD-500` | 500 | Fallo de escritura; acción no auditable (no se hace) | [`disco_o_volumen_lleno.md`](runbooks/disco_o_volumen_lleno.md) |
| `INT-500` | 500 | Fallo inesperado | [`errores_5xx.md`](runbooks/errores_5xx.md) |
| `DAD-404`, `LLOC-404` | 404 | Fichero fuera de la lista cerrada / no existe en el sitio | — (petición del cliente; `LLOC-404` en `motor/` sí: [`motor_no_carga.md`](runbooks/motor_no_carga.md)) |
| `DAD-411`, `DAD-413`, `DAD-400-INCOMPLET`, `DAD-400-UTF8` | 411/413/400 | Cuerpo sin longitud, de más de 1 MiB, incompleto o no UTF-8 | — (petición del cliente) |
| `PET-400/408/414/431/505`, `MET-501`, `SAL-405`, `MTR-405` | varios | Petición ilegible, que tarda más de 30 s, demasiado larga, método o ruta no admitidos | — |
| `ENG-001` | — (solo log) | El servicio no arranca (salida 2) | [`servicio_no_responde.md`](runbooks/servicio_no_responde.md) |
| `REG-001` | — (solo salida de errores) | Una línea del log no se pudo escribir | [`disco_o_volumen_lleno.md`](runbooks/disco_o_volumen_lleno.md) |

**Métricas.** `GET /metriques`, formato de texto de Prometheus, con la misma credencial que el resto; se reinician con el proceso (`portal/serveix.py:402-531 @ 5c089f8`). Las que usan los runbooks: `cedial_info`, `cedial_engegat_segons`, `cedial_peticions_total{metode,estat}`, `cedial_durada_segons` (cubos 0,05 a 2,5 s), `cedial_errors_total{codi}`, `cedial_escriptures_total{operacio}`, `cedial_autenticacions_fallides_total`, `cedial_peticions_limitades_total`, `cedial_errors_registre_total{desti}`, `cedial_auditoria_registres`, `cedial_fitxers_expedient`, `cedial_moduls_avaluats`. No hay una orden del proyecto que las muestre; `fum.py` solo comprueba que respondan y lee versión y entorno (`portal/fum.py:508-519 @ 5c089f8`). No miden CPU, memoria ni disco: eso lo da el panel de la plataforma (`docs/specs/observabilidad.md:136 @ 5c089f8`).

**Prueba de humo.** `python portal/fum.py <dirección> [--escriu] [--exigeix-moduls N]` hace nueve comprobaciones (salud, acceso, página principal, cabeceras, carpetas, ficheros del motor, módulos evaluados, ciclo desa–llegeix–treu con `--escriu`, métricas) y escribe una línea `BÉ`, `AVÍS`, `OMESA` o `FALLA` por cada una; termina con 0 si ninguna falla, 1 si alguna falla y 2 si los argumentos o las variables son incorrectos (`portal/fum.py:1-36`, `:62-72`, `:568-602 @ 5c089f8`). Sin `--escriu` solo lee; con `--escriu` escribe un único fichero (`formulari/pendent-de-revisio.txt`) y solo si no existía. No prueba que el motor cargue en un navegador (ver [`motor_no_carga.md`](runbooks/motor_no_carga.md)).

## 8. Órdenes de operación

| Orden | Para qué | Probada en local el 2026-12-15 | Probada en staging |
|---|---|---|---|
| `python portal/fum.py <dirección> [--escriu] [--exigeix-moduls N]` | Comprobar un servicio | Sí: servicio con y sin contraseña, sin servicio, sitio sin motor | `PENDING` (no hay despliegue) |
| `python portal/copia.py desa --origen <dirección o carpeta> --sortida <zip>` | Copia | Sí, contra servicio local | `PENDING` |
| `python portal/copia.py comprova <zip>` | Verificar una copia | Sí | `PENDING` |
| `python portal/copia.py restaura --copia <zip> --desti <dirección o carpeta> [--substitueix]` | Restaurar | Sí: sin `--substitueix` (código 1, no escribe) y con él (código 0) | `PENDING` |
| `python portal/auditoria.py verifica <carpeta de datos>` | Verificar la cadena del registro activo (`<carpeta>/.auditoria/registre.jsonl`; no admite un fichero: para un archivo rotado, ver el [runbook](runbooks/auditoria_revisar_y_rotar.md) y `Q-171`) | Sí: íntegra (0) y alterada (1) | `PENDING` |
| `python portal/serveix.py [--lloc … --dades … --adreca … --port …]` | Arrancar | Sí, con las variables de §2 y con valores inválidos (`ENG-001`, salida 2) | `PENDING` |

El criterio «los comandos se han probado en staging» de `T-F10-01` **no se puede dar por cumplido**: no hay staging. Lo cierra quien despliegue (`T-F09-05`) repitiendo esta tabla.

## 9. Escalado y capacidad

**Política (propuesta, pendiente de aprobación).**

1. **Una sola instancia.** El expediente es una carpeta del servidor y el cerrojo de escritura, el límite de peticiones y las métricas viven en el proceso (`portal/serveix.py:551-553`, `:357-366`, `:402-415 @ 5c089f8`): dos instancias sobre el mismo volumen no compartirían ninguno. El escalado horizontal está fuera del alcance (RNF-003; ADR-006).
2. **Escalado vertical, solo con evidencia.** Subir de plan si CPU o memoria pasan del 80 % durante 15 minutos de forma repetida (`AL-05`) o si el volumen pasa del 80 % (`AL-06`), mirando antes el tráfico (`docs/specs/observabilidad.md:199-200 @ 5c089f8`). Subir de plan cuesta dinero: dentro del límite propuesto de 20 €/mes (resumen §14; `Q-011`) lo aprueba `ramsestein`.
3. **Escalado de lo configurable:** el límite de escrituras (`CEDIAL_ESCRIPTURES_PER_MINUT`, `Q-070`) y la comprobación de que una dirección compartida por el proxy no frena a los validadores (`Q-022`).

**Capacidad objetivo** (resumen RNF-001, RNF-003, §3.2/Q-005, propuestas): hasta 10 personas, 5 a la vez, y como mínimo 20 clientes concurrentes sin errores en una instancia; servidor con p95 ≤ 500 ms.

**Qué hay medido y qué no.** `T-007` midió la carga en una sola máquina local (servidor y clientes juntos, sin red, sin proxy, sin TLS); **no se ha medido el entorno desplegado** (`docs/logs/T-007_20261214-2332.md`, `Q-071`). La cola de escucha es de 128 conexiones (con las 5 por defecto se rechazaban conexiones con 100 clientes); el servidor atiende cada conexión en un hilo, y una conexión que no acaba de enviar la petición se corta a los 30 s (`portal/serveix.py:1161-1165`, `:214`, `:737-764 @ 5c089f8`). Topes duros: 1 MiB por fichero, 87 ficheros, 10 000 direcciones recordadas por el límite (`portal/serveix.py:108`, `:211 @ 5c089f8`).

**Cuándo revisar la política:** si los validadores pasan de 10, si KPI-04 o RNF-001 se incumplen en el entorno desplegado, o si aparece cualquier necesidad de dos instancias (entonces el expediente tendría que dejar de ser una carpeta: decisión de diseño, no de operación).

## 10. Alertas y runbooks

No hay sistema de alertas continuo (`docs/specs/observabilidad.md:181-187 @ 5c089f8`): hoy solo hay la comprobación de salud de la plataforma (no verificada), la revisión manual semanal ([`operacion_continua.md`](operacion_continua.md)) y, si se construye, la vigilancia programada (`Q-024`). **Hasta entonces, solo la caída completa tiene detección automática (riesgo propuesto R-015).** El catálogo `AL-01`…`AL-14` es del diseño (`docs/specs/observabilidad.md:193-208 @ 5c089f8`); su implementación localizada, la señal de cada alerta y cómo probarla están en [`observabilidad/alertas.md`](observabilidad/alertas.md) (`T-F08-03`), que enlaza a su vez el runbook de cada alerta.

| Alerta | Gravedad | Qué | Runbook |
|---|---|---|---|
| `AL-01` | **Crítica** | `/salut` sin `200` dos veces seguidas | [`servicio_no_responde.md`](runbooks/servicio_no_responde.md) |
| `AL-02` | **Crítica** | `/salut` responde `503` | [`salut_falla.md`](runbooks/salut_falla.md) |
| `AL-12` | **Crítica** | La verificación de la auditoría da 1, o la última huella no coincide | [`auditoria_revisar_y_rotar.md`](runbooks/auditoria_revisar_y_rotar.md) |
| `AL-03` | Alta | `5xx` en 15 minutos | [`errores_5xx.md`](runbooks/errores_5xx.md) |
| `AL-07` | Alta | `cedial_errors_registre_total` > 0 | [`disco_o_volumen_lleno.md`](runbooks/disco_o_volumen_lleno.md) |
| `AL-08` | Alta | Tras un despliegue y evaluar el expediente sintético (los 19 módulos de la cadena), `cedial_moduls_avaluats` < 19 | [`motor_no_carga.md`](runbooks/motor_no_carga.md) |
| `AL-09` | Alta | 10 o más autenticaciones fallidas en 5 minutos | [`autenticaciones_fallidas.md`](runbooks/autenticaciones_fallidas.md) |
| `AL-14` | Alta | Arranque con acceso abierto | [`cambiar_contrasena.md`](runbooks/cambiar_contrasena.md) |
| `AL-04` | Media | Menos del 95 % de peticiones bajo 0,5 s en 15 minutos | §9 (capacidad); sin runbook propio |
| `AL-05` | Media | CPU o memoria > 80 % durante 15 minutos | §9 (capacidad) |
| `AL-06` | Media | Volumen > 80 % o > 100 000 registros de auditoría | [`disco_o_volumen_lleno.md`](runbooks/disco_o_volumen_lleno.md), [`auditoria_revisar_y_rotar.md`](runbooks/auditoria_revisar_y_rotar.md) |
| `AL-10` | Media | `cedial_peticions_limitades_total` sube | [`limite_escrituras_429.md`](runbooks/limite_escrituras_429.md) |
| `AL-13` | Media | Reinicio sin despliegue | [`servicio_no_responde.md`](runbooks/servicio_no_responde.md) |
| `AL-11` | Informativa | Vaciado del expediente | [`restaurar_expediente.md`](runbooks/restaurar_expediente.md) |

Además: [cambiar la contraseña](runbooks/cambiar_contrasena.md) (rutina y respuesta a incidentes). Las tres alertas críticas tienen runbook.

## 11. A quién avisar

Todo recae en `ramsestein` (resumen §13: responsable de responder a alertas, del escalado y del soporte mientras dure la validación). Canal: incidencias del repositorio de GitHub, que es **público**: no pegar en ellas credenciales, contenido del expediente ni la dirección del servicio si no se quiere publicar. No hay canal para los validadores, ni contacto del proveedor de alojamiento, ni DPD (`Q-125`, `Q-029`). Clasificación y plazos: [`respuesta_incidentes.md`](respuesta_incidentes.md).

## 12. Lo que no está verificado

- Todo lo de Sliplane: reinicio ante caída, comprobación de salud, avisos, retención y acceso al log, métricas de CPU/memoria/disco, acceso al volumen, edición de variables, redespliegue de un commit anterior.
- Las órdenes en el entorno desplegado (`PENDING`, §8) y detrás de su proxy (dirección del cliente: `Q-022`).
- El motor en el entorno desplegado y en Firefox y Safari.
- `SIGTERM` en Linux (`docs/logs/T-F04-03_20261214-2149.md`).
- Que los umbrales de RNF-001 y RNF-003 se cumplan fuera de la máquina de desarrollo (`Q-071`).

Preguntas propuestas por esta tarea (claves provisionales, en `preguntas.json`): `Q-124` (acceso al volumen), `Q-125` (aviso a los validadores; duplicada después como `Q-131` y `Q-135`), `Q-126` (versión desplegada identificable; es la misma cuestión que `Q-047`, la más antigua) y `Q-127` (dónde guardar la última huella de la auditoría).
