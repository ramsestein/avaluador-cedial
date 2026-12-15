# Modelo de amenazas — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, segunda ejecución; petición `P-001`).
> **Commit de referencia:** `5c089f8`. Toda cita `ruta:líneas` se refiere a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian); el nombre entre paréntesis es el símbolo o el texto que contienen esas líneas.
> **Método:** inventario de activos, fronteras de confianza y análisis STRIDE por componente. Impacto y probabilidad: A (alto), M (medio), B (bajo), como en el resumen §15.
> **Supuesto de partida (S-001, S-002):** entorno de validación con datos ficticios, sin producción. Varias amenazas se aceptan solo bajo ese supuesto; un uso con datos reales invalida este documento.

## 1. Alcance

Todo lo de `docs/specs/arquitectura.md`: motor, páginas, constructor, servidor (con el registro, las métricas, la auditoría y el límite que añadió I01), carpeta de datos, órdenes de operación (`portal/auditoria.py`, `portal/copia.py`, `portal/fum.py`) e integraciones INT-001 a INT-004. Fuera: la seguridad interna de GitHub y de Sliplane, que se toman como proveedores.

## 2. Inventario de activos

| ID | Activo | Qué hay que proteger | Dónde | Clasificación |
|---|---|---|---|---|
| AC-01 | Reglas del motor y sus paquetes | Integridad | `motor_cedial/`, `lock` de cada paquete | Pública |
| AC-02 | Expediente del entorno de validación | Integridad y disponibilidad; confidencialidad baja (ficticio) | Carpeta de datos (`portal/serveix.py:703-705` (`def carpeta_dades`)) | Ficticia |
| AC-03 | Credencial compartida | Confidencialidad | Variables de la plataforma (`portal/serveix.py:91` (`CEDIAL_CONTRASENYA`)) | Secreto |
| AC-04 | Sitio construido e intérprete | Integridad: lo ejecuta el navegador de cada persona | `_site/`, `portal/pyodide.lock.json` | Pública |
| AC-05 | Registro de auditoría (`T-002`) | Integridad y disponibilidad | `<carpeta de datos>/.auditoria/` (`portal/auditoria.py:39` (`.auditoria`)) | Interna |
| AC-06 | Log y métricas (`T-F04-03`, `T-001`) | Que no contengan secretos ni contenido | Salida estándar; `/metriques` | Interna |
| AC-07 | Copias del expediente (`T-004`) | Integridad; custodia | Donde las guarde el administrador | Ficticia |
| AC-08 | Repositorio y CI | Integridad del código y de los workflows | GitHub (INT-001) | Pública |
| AC-09 | Cuenta y configuración de la plataforma | Despliegue, variables y volumen | Sliplane (INT-003) | Secreto |
| AC-10 | Identidad del hospital (marca) | Que no se interprete como respaldo | `marca/` (R-009) | Pública |
| AC-11 | Navegador de cada persona | Que el sitio no ejecute ni envíe nada ajeno | Equipo del usuario | — |

Componentes e integraciones cubiertos: páginas (A-06, A-07, A-15); motor y línea de órdenes (A-07, A-15, A-18); constructor y Pyodide (A-08); servidor: sitio, carpetas, acceso, salud, registro, métricas, auditoría y límite (A-01 … A-06, A-09 … A-13, A-16, A-21); órdenes de operación (A-19, A-20 y, en el diseño de I01, A-24 … A-32); INT-001 (A-17), INT-002 (A-22), INT-003 (A-03, A-08, A-23), INT-004 (A-08).

## 3. Fronteras de confianza

```mermaid
flowchart LR
  subgraph F0["Internet — no fiable"]
    ANON["Cualquiera con la dirección"]
    VAL["Validador con la contraseña"]
  end
  subgraph F1["Plataforma — proveedor"]
    PROXY["Proxy HTTPS"]
    subgraph F2["Proceso del servidor"]
      SRV["portal/serveix.py"]
    end
    VOL[("Volumen de datos")]
    VARS["Variables con la credencial"]
  end
  subgraph F3["Cadena de construcción"]
    GH["GitHub: código y Actions"]
    RP["Railpack"]
    PYO["Publicaciones de Pyodide"]
  end
  subgraph F4["Navegador del usuario"]
    PAG["Páginas + motor en Pyodide"]
  end
  ANON -- "① HTTPS" --> PROXY
  VAL -- "① HTTPS + credencial" --> PROXY
  PROXY -- "② HTTP" --> SRV
  SRV -- "③ ficheros" --> VOL
  VARS -- "④" --> SRV
  GH -- "⑤" --> RP --> SRV
  PYO -- "⑥ descarga verificada" --> RP
  SRV -- "⑦ sitio y estado" --> PAG
```

| Frontera | Qué la cruza | Control principal y dónde está |
|---|---|---|
| ① Internet → plataforma | Toda petición | HTTPS de la plataforma (`T-F09-05`); credencial opcional (`portal/serveix.py:1000-1011` (`def autoritzada`)) |
| ② Proxy → proceso | Peticiones HTTP; la dirección que ve el proceso puede ser la del proxy | Rutas, métodos, tamaños, tiempo y credencial (`portal/serveix.py:1097-1158` (`def canvia`), `portal/serveix.py:737` (`class Entrada`)) |
| ③ Proceso → volumen | Texto de la lista cerrada | Lista cerrada, UTF-8, 1 MiB, escritura atómica (`portal/serveix.py:592-597` (`def fitxer`), `portal/serveix.py:632-644` (`os.replace`)) |
| ④ Plataforma → proceso | Credencial y configuración | Variables de entorno, validadas al arrancar (`portal/serveix.py:1210-1228` (`NO_ENGEGA`)); no se registran |
| ⑤ GitHub → despliegue | El código | Batería en la construcción (`railpack.json:13` (`unittest discover`)); **rama principal sin proteger** (R-003) |
| ⑥ Pyodide → construcción | El intérprete | Tamaño y SHA-256 contra el `lock` (`portal/obte_pyodide.py:65` (`def verifica`)) |
| ⑦ Servidor → navegador | Código y datos guardados por terceros | CSP, tipos exactos, escapado, verificación del paquete del motor (`portal/serveix.py:140-153` (`POLITICA`), `motor/executor.mjs:79` (`export async function munta`)) |

## 4. Actores de amenaza

| Actor | Capacidad | Motivación |
|---|---|---|
| Anónimo en Internet | Conoce o adivina la dirección; sin credencial | Curiosidad, vandalismo, automatismos |
| Persona con la contraseña | Leer, cambiar y vaciar el expediente | Error; menos probable, mala fe |
| Quien obtiene acceso a GitHub o Sliplane | Cambiar código, variables o volumen | Ataque dirigido |
| Tercero en la cadena de suministro | Alterar un artefacto de construcción | Ataque oportunista |
| El propio equipo | Desplegar sin segunda revisión (R-003, R-010) | Error |

## 5. Amenazas

Cada amenaza tiene su riesgo R: uno del resumen (§15) o uno propuesto en §7. «Control» dice qué hay y dónde está en el código de `5c089f8`; la columna «Origen» dice quién lo añadió. «Residual» es el riesgo con esos controles.

| ID | STRIDE | Amenaza | Activo | Imp. | Prob. | Control y dónde está | Origen | Residual | R |
|---|---|---|---|---|---|---|---|---|---|
| A-01 | S | El servicio se despliega sin credencial y queda abierto | AC-02 | M | M | Con una sola variable no arranca (`portal/serveix.py:690-700` (`def credencial`)); la línea de arranque dice si es abierto (`portal/serveix.py:1232` (`acces = 'amb contrasenya' if servidor.credencial else 'obert'`)); la prueba de humo avisa si responde sin credencial (`portal/fum.py:325` (`def acces_obert`)); `X-Robots-Tag` (`portal/serveix.py:161` (`X-Robots-Tag`)) | Anterior; `T-F04-03`; `T-005` | M — abrirlo es una opción legítima | R-011, R-005 |
| A-02 | S | Fuerza bruta contra la contraseña compartida | AC-03 | M | M | Tiempo constante (`portal/serveix.py:1006` (`hmac.compare_digest`)); auditoría de cada intento (`portal/serveix.py:989-991` (`autenticacio_fallida`)); métrica (`portal/serveix.py:490` (`cedial_autenticacions_fallides_total`)); `429` tras 10 en 5 minutos (`portal/serveix.py:983-988` (`entrades.passa`)). **La credencial correcta pasa durante el bloqueo** | `T-001`, `T-002`, `T-003` | M — la defensa es RS-03 (`Q-023`) | R-016 (propuesto) |
| A-03 | I | La credencial se expone: sin HTTPS, en un log, en una orden o en el repositorio | AC-03 | A | B | El log no recibe cabeceras ni cuerpos (`portal/serveix.py:876-915` (`def anota`)); prueba `tests/test_observabilitat.py:279` (`test_what_is_stored_and_the_password_never_reach_the_log`); las órdenes la toman del entorno y no la muestran (`tests/test_copia.py:726` (`test_the_password_comes_from_the_environment_and_is_never_shown`), `tests/test_fum.py:619` (`test_the_password_comes_from_the_environment_and_is_never_shown`)); gitleaks en el CI (`.github/workflows/qualitat.yml:62` (`gitleaks`)) | `T-F04-03`, `T-004`, `T-005`; HTTPS sin verificar (`T-F09-05`) | B | R-016 (propuesto) |
| A-04 | T | Alguien con acceso cambia o vacía el expediente | AC-02 | M | A | Auditoría con huella de antes y después (`portal/serveix.py:1134-1143` (`def anota`)); copia y restauración (`portal/copia.py:527` (`def desa`)); límite de escrituras (`portal/serveix.py:1117-1119` (`escriptures.passa`)) | `T-002`, `T-003`, `T-004` | M — se detecta y se recupera, no se impide | R-011 |
| A-05 | T, E | Escritura o lectura fuera de la lista cerrada | AC-02 | A | B | Solo `carpeta/fichero` de la lista (`portal/serveix.py:592-597` (`def fitxer`)); el sitio se sirve desde memoria (`portal/serveix.py:246-264` (`def carrega`)); la auditoría queda fuera del alcance de la API (`tests/test_auditoria.py:280` (`test_the_audit_folder_is_out_of_reach_of_the_api`)); `tests/test_desplegament.py:402` (`test_nothing_but_the_files_of_the_circuit_can_be_stored`) | Anterior a Kodex | B | R-027 (propuesto) |
| A-06 | T, E | Un texto guardado se ejecuta en el navegador de otra persona (XSS almacenado) | AC-11 | A | M | Estado en JSON ASCII (`portal/serveix.py:686-687` (`ensure_ascii=True`)); ficheros servidos como JSON o texto con `nosniff`; las páginas escapan (`tests/test_escapament_html.py:104` (`test_revisor_escapa_els_valors_carregats`)); CSP sin orígenes externos (`portal/serveix.py:140-153` (`connect-src 'self'`)); ZAP pasivo en el CI (`.github/workflows/qualitat.yml:97` (`ZAP`)) | Anterior; ZAP `T-F04-04` | M — la CSP admite `'unsafe-inline'` (`portal/serveix.py:143` (`'unsafe-inline'`)) | R-027 (propuesto) |
| A-07 | T | Un fichero del motor llega alterado al navegador | AC-01, AC-04 | A | B | El navegador verifica cada huella contra el manifiesto (`motor/executor.mjs:79` (`export async function munta`); `tests/test_motor_navegador.py:578` (`test_a_package_file_altered_on_the_way_is_refused_before_evaluating`)) y solo pide a su origen (`motor/treballador.mjs:11-12` (`Adreça fora del lloc`)); cada módulo verifica su `lock` (RN-005) | Anterior a Kodex | B frente a corrupción; **no frente a un servidor comprometido**. Contraste: la línea de órdenes | R-028 (propuesto) |
| A-08 | T | Un artefacto de construcción se altera (Pyodide, herramientas, acciones, imagen) | AC-04, AC-08 | A | B | Pyodide verificado (`tests/test_motor_navegador.py:169` (`test_an_archive_that_is_not_the_locked_one_is_refused_and_nothing_is_written`)); herramientas con huellas (`requirements-dev.txt`); acciones fijadas por huella (`.github/workflows/qualitat.yml:62` (`gitleaks-action@e0c47f4f`)); SBOM (`scripts/sbom.py:25` (`sbom.json`)) | Anterior; `T-010` | M — la imagen la produce un tercero (ADR-003); SBOM incompleto (`Q-079`) | R-014, R-018 (propuestos) |
| A-09 | D | Agotamiento: conexiones lentas, ráfagas, lecturas del estado completo | Servidor | M | M | 30 s para recibir la petición entera (`portal/serveix.py:737-764` (`class Entrada`)); cola de 128 (`portal/serveix.py:1165` (`request_queue_size = 128`)); 1 MiB y cuerpo que no se lee si lo supera (`portal/serveix.py:1108` (`int(mida) <= LIMIT`)); límite de escrituras; tabla acotada (`portal/serveix.py:211` (`ADRECES = 10_000`)) | `T-003`, `T-011`, `T-013` | M — sin tope de hilos; la descarga lenta no está cubierta; el cuerpo se lee antes de autenticar (`Q-056`) | R-015 (propuesto) |
| A-10 | D | El bloqueo o el límite dejan fuera a usuarios legítimos que comparten dirección | Disponibilidad | M | M | Solo bloquea credenciales no válidas; la correcta pasa (`portal/serveix.py:983-988` (`Qui té la credencial bona entra igualment`)); límite de escrituras configurable (`portal/serveix.py:717-724` (`def limits_de`)) | `T-003`, `T-013` | M — con una dirección compartida, la cuarta evaluación completa del minuto se frena (`Q-022`, `Q-070`) | R-029 (propuesto) |
| A-11 | R | Nadie puede demostrar quién hizo un cambio | AC-02 | M | A | Auditoría con actor, origen, momento y correlación (`portal/auditoria.py:44-59` (`CAMPS = (`)) | `T-002` | M — se sabe qué y cuándo, no quién (ADR-006) | R-011 |
| A-12 | T, R | Alguien con acceso al volumen altera o borra la auditoría | AC-05 | M | B | Cadena de huellas y verificación (`portal/auditoria.py:114-130` (`def comprova`)); copia de cada registro en el log (`portal/serveix.py:885-896` (`audit=True`)); no arranca sobre una cadena que no puede continuar (`portal/auditoria.py:149-154` (`no es pot continuar`)) | `T-002` | M — borrar el fichero entero no deja rastro salvo la última huella guardada fuera | R-017 (propuesto) |
| A-13 | I | Un error revela detalles internos | Servidor | B | B | Cuerpos fijos del catálogo; el detalle va solo al log (`portal/serveix.py:934-937` (`def error`), `portal/serveix.py:1151-1156` (`detall=detall_de(exc)`)); `Server` sin versión (`portal/serveix.py:769-770` (`sys_version = ''`)); `tests/test_observabilitat.py:213` (`test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller`) | `T-F04-03` | B — el defecto que describía la primera ejecución (texto del sistema en el `500`) ya no existe | R-027 (propuesto) |
| A-14 | I | Alguien introduce datos personales reales o de pacientes | AC-02 | A | M | Avisos de uso (`formulari/index.html:93` (`No incloguis dades identificatives de pacients`)); «vaciar» lo borra | Anterior a Kodex | A/M, el del resumen | R-005 |
| A-15 | E, D | Una entrada maliciosa hace que el motor ejecute algo o bloquee el navegador | AC-11 | M | B | Contrato de entrada, claves duplicadas y anidamiento (`motor_cedial/__main__.py:17` (`def no_duplicates`); `tests/test_cli.py:149` (`test_nesting_has_an_explicit_limit_and_brackets_inside_text_do_not_count`)); 5 MiB en el navegador (`motor/executor.mjs:10` (`MIDA_MAXIMA = 5 * 1024 * 1024`)); 120 s (`motor/expedient.js:25` (`ESPERA_MAXIMA = 120000`)); el servidor no interpreta lo guardado (RN-015) | Anterior a Kodex | B | R-027 (propuesto) |
| A-16 | S, T | Otra web hace que el navegador de un validador cambie el expediente (CSRF) o lo enmarca | AC-02 | M | B | `PUT` y `DELETE` desde otro origen exigen `OPTIONS`, que responde `501`, y ninguna respuesta lleva CORS (`tests/test_limits.py:418` (`test_no_answer_opens_the_service_to_pages_of_another_origin`)); `form-action 'none'`, `frame-ancestors 'none'` (`portal/serveix.py:150-151` (`frame-ancestors 'none'`)); `X-Frame-Options: DENY` | Anterior; prueba `T-003` | B. Inclusión de `/dades/expedient.js` desde otro sitio: `Q-094` | R-027 (propuesto) |
| A-17 | T, E | Un cambio llega a la rama desplegada sin revisión, o se modifica un workflow | AC-08 | A | A | La construcción no publica con un test en rojo (`tests/test_desplegament.py:43` (`test_the_site_is_built_only_after_the_whole_suite_passes`)); permisos mínimos (`.github/workflows/tests.yml:8-9` (`contents: read`)); CodeQL y gitleaks | Anterior; `T-F04-04` | A — depende de Q-018 y Q-019 | R-003, R-010 |
| A-18 | T | Un resultado guardado se presenta como calculado sin serlo | AC-01, AC-02 | M | M | La página solo acepta el resultado de su entrada (`motor/expedient.js:71-84` (`entrada_sha256 !== empremta`)); un expediente cargado se reevalúa (`motor/expedient.js:384` (`function llegeixDesat`)) | Anterior a Kodex | M — KPI-01 cuenta ficheros, no verifica que sean auténticos | R-001 |
| A-19 | T, I | Una copia se altera o se pierde; una copia manipulada escribe fuera de la lista | AC-07 | M | B | Comprobación completa antes de escribir, sin extraer al disco, solo rutas de la lista (`portal/copia.py:481` (`def copia_bona`); `tests/test_copia.py:306` (`test_an_altered_copy_is_refused_and_nothing_is_written`)) | `T-004` | M — quien altera la copia puede rehacer el manifiesto; sin cifrar | R-030 (propuesto) |
| A-20 | T | La prueba de humo destruye trabajo de los validadores | AC-02 | M | B | Solo lee sin `--escriu`; con él, un fichero y solo si no existe (`portal/fum.py:76` (`FITXER_DE_PROVA`), `portal/fum.py:482` (`def cicle`)) | `T-005` | B — el fichero es el aviso de formulario nuevo (`Q-057`, `Q-066`) | R-011 |
| A-21 | T | Inyección o crecimiento sin fin del log a través de lo que envía el cliente | AC-06 | B | M | Una línea JSON en ASCII (`portal/serveix.py:320-321` (`ensure_ascii=True`)); ruta sin consulta y de 200 caracteres, método de 16, detalle de 400 (`portal/serveix.py:897-899` (`self.ruta[:200]`), `portal/serveix.py:230` (`MAXIM_METODE, MAXIM_DETALL = 16, 400`)); `X-Correlation-ID` solo si cumple el patrón; `tests/test_observabilitat.py:592` (`test_what_the_client_sends_cannot_make_a_log_line_grow_without_bound`) | `T-F04-03`, `T-009` | B | R-027 (propuesto) |
| A-22 | T | Una fuente normativa queda obsoleta | AC-01 | A | M | Revisión semestral (`referencies/README.md:3` (`2027`)) | Fuera del software | El del resumen | R-006 |
| A-23 | D, T | El volumen no existe o se pierde | AC-02, AC-05 | M | A | `/salut` responde `503` si no se puede escribir (`portal/serveix.py:575-586` (`def s_hi_pot_escriure`)); copia y restauración (`T-004`); aviso en `portal/README.md:120 @ 5c089f8` (`sense volum`) | `T-009`, `T-004` | M — sin volumen verificado (`T-F09-05`) | R-012 |

**Amenazas de lo que construyó I01 (A-24 … A-32).** Están descritas en `docs/specs/incrementos/I01/diseno_tecnico.md:794-802 @ 5c089f8` (`A-24`, `A-32`) y se incorporan aquí en la revisión del incremento (`T-I01-10`). Riesgo propuesto para cada una, para que ninguna quede sin R: A-24 (`/metriques` revela actividad), R-016; A-25 (zip preparado), R-030; A-26 (credencial en la terminal o sin cifrar), R-016; A-27 (la tabla o la auditoría crecen sin fin), R-015; A-28 (restaurar sobre trabajo en curso), R-030; A-29 (la salud escribe en el volumen), R-015; A-30 (línea de log sin límite), R-027; A-31 (límite mal configurado), R-029; A-32 (conexiones no aceptadas sin medir), R-015.

## 6. Requisitos de seguridad

Cada uno es medible y tiene su verificación en la batería de `5c089f8`, salvo los que dependen del entorno desplegado.

| ID | Requisito | Criterio de aceptación | Verificación | Amenazas | RNF |
|---|---|---|---|---|---|
| RS-01 | El 100 % de las respuestas lleva las cabeceras de seguridad | Dada cualquier petición (200, 301, 401, 404, 501), la respuesta lleva CSP, `nosniff`, `no-cache` y `Server: CEDIAL` | `tests/test_desplegament.py:173` (`test_every_answer_forbids_loading_or_sending_anything_elsewhere`) | A-06, A-16 | RNF-004 |
| RS-02 | 0 ficheros guardados fuera de la lista o de más de 1 MiB | Un `PUT` ajeno, sin tamaño, de más de 1 MiB o no UTF-8 responde 404, 411, 413 o 400 y no guarda nada | `tests/test_desplegament.py:402` (`test_nothing_but_the_files_of_the_circuit_can_be_stored`), `tests/test_desplegament.py:449` (`test_a_file_is_text_of_limited_size`) | A-05, A-09 | RNF-004, RNF-010 |
| RS-03 | La contraseña tiene al menos 20 caracteres aleatorios, no está en el repositorio y se cambia cuando alguien deja de validar o hay sospecha | La configuración lo cumple y gitleaks no encuentra secretos | Lista de `T-F09-05`; `.github/workflows/qualitat.yml:62` (`gitleaks`) | A-01, A-02, A-03 | RNF-004 |
| RS-04 | 0 credenciales, cuerpos o consultas en el log y en la auditoría | Ninguna línea ni registro contiene la contraseña, la cabecera, el texto guardado ni la consulta | `tests/test_observabilitat.py:279` (`test_what_is_stored_and_the_password_never_reach_the_log`), `tests/test_auditoria.py:169` (`test_no_record_holds_what_was_stored_nor_any_credential`) | A-03, A-21 | RNF-005 |
| RS-05 | El 100 % de los errores lleva un código del catálogo y ningún detalle interno | Un fallo de escritura simulado responde `DAD-500` sin el texto del sistema; el log lleva el detalle | `tests/test_observabilitat.py:186` (`test_every_error_carries_the_same_code_in_the_answer_and_in_the_log`), `tests/test_observabilitat.py:213` (`test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller`) | A-13 | RNF-009 |
| RS-06 | El 100 % de las acciones sensibles deja un registro de auditoría y cualquier alteración se detecta | Un registro por escritura, borrado, vaciado y credencial fallida; alterar, quitar o mover uno hace terminar la verificación con 1 | `tests/test_auditoria.py:67` (`test_each_sensitive_action_leaves_who_what_when_and_on_what`), `tests/test_auditoria.py:128` (`test_a_record_changed_removed_or_moved_breaks_the_chain`) | A-04, A-11, A-12 | RNF-009 |
| RS-07 | Escrituras y credenciales fallidas limitadas por dirección | La escritura siguiente a la última permitida del minuto, y el intento con credencial no válida tras el décimo fallo en 5 minutos, reciben `429` con `Retry-After` | `tests/test_limits.py:60` (`test_the_write_after_the_last_allowed_is_refused_and_not_done`), `tests/test_limits.py:100` (`test_after_too_many_failed_attempts_a_wrong_credential_is_refused`) | A-02, A-09 | RNF-004 (sin requisito literal: `Q-026`, `Q-042`) |
| RS-08 | El estado solo cambia con `PUT` y `DELETE` y ninguna respuesta habilita otro origen | `POST`, `PATCH` y `OPTIONS` responden 501; ninguna respuesta lleva `Access-Control-Allow-Origin` | `tests/test_limits.py:418` (`test_no_answer_opens_the_service_to_pages_of_another_origin`) | A-16 | RNF-004 |
| RS-09 | 0 hallazgos críticos o altos sin excepción en análisis estático, dependencias y secretos | Los trabajos del CI terminan sin hallazgos de esa gravedad o con su excepción | `scripts/qualitat.py:289` (`def dependencies`), CodeQL, gitleaks; informe en `T-F07-02`. Ningún trabajo del CI se ha ejecutado para el código de I01 (`Q-044`) | A-08, A-17 | RNF-004 |
| RS-10 | El intérprete y el paquete del motor solo se publican y ejecutan si coinciden con sus huellas | Un archivo o fichero que no coincide no se copia ni se monta | `tests/test_motor_navegador.py:180` (`test_a_file_that_does_not_match_the_lock_is_refused_and_nothing_is_written`), `tests/test_motor_navegador.py:578` (`test_a_package_file_altered_on_the_way_is_refused_before_evaluating`) | A-07, A-08 | RNF-012 |
| RS-11 | Una restauración no escribe nada si la copia no coincide con su manifiesto o trae rutas ajenas | La restauración termina con 1 y las carpetas quedan como estaban | `tests/test_copia.py:306` (`test_an_altered_copy_is_refused_and_nothing_is_written`) | A-19 | RNF-011 |
| RS-12 | Ninguna petición retiene un hilo más de 30 s mientras llega | Una petición que llega gota a gota o a medias recibe `408` o se cierra antes de 35 s | `tests/test_limits.py:272` (`test_headers_that_arrive_drop_by_drop_do_not_hold_the_thread_past_the_limit`), `tests/test_limits.py:281` (`test_a_file_that_arrives_drop_by_drop_does_not_hold_the_thread_past_the_limit`) | A-09 | RNF-002 |
| RS-13 | El entorno de validación solo es accesible por HTTPS | `http://` no sirve el sitio o redirige a `https://` | `T-F09-05`; `portal/fum.py` avisa si la dirección no es `https` ni local (`portal/fum.py:325-333` (`def acces_obert`)) | A-03 | RNF-004 |
| RS-14 | Ningún valor cargado llega a una página sin escapar, y las páginas no cargan nada de otro origen | 0 inserciones sin escapar; 0 recursos externos | `tests/test_escapament_html.py:104-129` (`escapa`) | A-06 | RNF-004, RNF-005 |

## 7. Riesgos nuevos propuestos

Se proponen para el registro de riesgos del resumen (§15). No están aprobados: los incorpora, cambia o descarta el responsable (`Q-063`). R-014 … R-019 vienen de la primera ejecución; R-027 … R-030 son de esta, para que ninguna amenaza quede sin riesgo. **Numeración:** la segunda ejecución los había propuesto como R-020 … R-023, números que `docs/generada/seguridad/excepciones.md:69-75 @ 337288c` (`R-020 (nuevo)`, `R-026 (nuevo)`) ya propone, con otro significado, hasta R-026 (el registro del resumen §15 llega a R-013: `docs/RESUMEN_PROYECTO.md:445 @ 337288c` (`R-013`)). Esta tercera ejecución los pasa al siguiente número libre, R-027 … R-030; cuál prevalece lo decide el responsable en `Q-190` (junto con `Q-063` y `Q-170`).

| ID propuesto | Riesgo | Impacto | Prob. | Tratamiento propuesto | Amenazas |
|---|---|---|---|---|---|
| R-014 | La imagen la produce Railpack y no se puede inspeccionar desde el repositorio (ADR-003) | M | B | Verificar en `T-F09-05` el usuario del proceso y la versión de Python; prueba de humo tras cada despliegue | A-08 |
| R-015 | No hay un sistema que evalúe las alertas de forma continua, ni medida de lo que el proceso no ve (conexiones no aceptadas) (ADR-008) | M | M | Vigilancia programada en la fase 9 (`Q-024`); mientras tanto, revisión manual semanal | A-09, A-27, A-29, A-32 |
| R-016 | La credencial compartida es débil, se filtra o no se rota; el límite no impide la fuerza bruta | M | M | RS-03; alerta AL-09; rotación al cambiar el grupo de validadores | A-02, A-03, A-24, A-26 |
| R-017 | La auditoría se pierde entera (mismo volumen que los datos) | M | M | Guardar fuera la última huella tras cada verificación; volumen obligatorio | A-12 |
| R-018 | Una acción o imagen del CI cambia sin que cambie el repositorio | M | B | Fijadas por huella (`T-010`); quién las actualiza: `Q-078` | A-08 |
| R-019 | No hay prueba automática en un navegador real | M | M | Revisión manual en `T-F06-05` y en la UAT | — (calidad; §10 de `docs/specs/estrategia_testing.md`) |
| R-027 | Un defecto en lo que valida el servidor o escapan las páginas (rutas, tamaños, cabeceras, ficheros cargados, mensajes de error) permite escribir fuera de la lista, ejecutar código en otro navegador, revelar detalles o alterar el log | A | B | Las pruebas de RS-01, RS-02, RS-05, RS-08, RS-14; revisión de seguridad de cada incremento (`T-I01-07`) y del cierre (`T-F07-01`, `T-F07-05`) | A-05, A-06, A-13, A-15, A-16, A-21, A-30 |
| R-028 | El navegador ejecuta un motor distinto del revisado (servidor o construcción comprometidos) y sus resultados no son los del repositorio | A | B | Verificación de huellas en el navegador (RS-10); contraste con la línea de órdenes (OKR-02); prueba de humo de los ficheros del motor (`portal/fum.py:396` (`def motor`)) | A-07 |
| R-029 | El límite de peticiones frena el uso legítimo cuando todas las personas comparten dirección detrás del proxy, o se configura mal | M | M | Medir en el entorno qué dirección ve el proceso (`Q-022`); decidir el valor (`Q-070`); que el servicio diga el límite en vigor (`Q-086`) | A-10, A-31 |
| R-030 | Una copia del expediente se pierde, se altera o se restaura sobre trabajo en curso | M | B | Comprobación completa antes de restaurar (RS-11); `--substitueix` obligatorio; custodia por el administrador; procedimiento en `T-F09-04` | A-19, A-25, A-28 |

## 8. IA

- **En la aplicación:** no hay modelos ni llamadas a servicios de IA (resumen §11.2; `portal/serveix.py:25` (`cap altre servei`); RN-010). El análisis de inyección de instrucciones, fuga de datos, abuso de herramientas y manipulación de contexto es `N/A` propuesto.
- **En el desarrollo:** el código lo escribe un agente de IA a petición del responsable técnico (resumen §11.1). Riesgos: código plausible pero incorrecto, y cambios que nadie más revisa (R-010). Controles: test primero con evidencia en el log, auditorías independientes de Kodex y revisión del responsable. El agente no recibe credenciales ni datos reales.

## 9. Limitaciones aceptadas y lo que no se ha verificado

**Aceptadas mientras S-001 sea cierto:** sin identidades ni permisos (ADR-006); expediente y copias sin cifrar en reposo; sitio abierto si no se configuran las variables; una sola persona en todos los roles (R-010); rama principal sin proteger (R-003, Q-019). Todas, propuestas: las acepta o no el responsable.

**No verificado** (el entorno no está desplegado): que la plataforma termine HTTPS y no sirva HTTP; qué dirección ve el proceso detrás del proxy; el tiempo máximo del proxy; el usuario del proceso; la retención de los logs; la región. Se comprueba en `T-F09-05`.

**No hay prueba de penetración ni revisión externa:** corresponde a `T-F07-05`.
