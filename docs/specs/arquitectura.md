# Arquitectura — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, segunda ejecución; petición `P-001`).
> **Commit de referencia:** `5c089f8` (código congelado; el último cambio de código es `44207d0`). Toda cita `ruta:líneas` de este documento se refiere a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian); el nombre entre paréntesis que la sigue es el símbolo o el texto que contienen esas líneas.
> **Qué describe:** el sistema tal como es en `5c089f8`. Lo que añadió el incremento I01 se nombra con su tarea (`T-001` … `T-014`); su diseño está en `docs/specs/incrementos/I01/diseno_tecnico.md` y aquí no se repite. Lo que no existe en el commit se escribe **«no existe en `5c089f8`»**, con la fase que lo trata.
> **Contrato:** `docs/RESUMEN_PROYECTO.md` v0.3, borrador; la puerta 1 no está superada (resumen §17). Los identificadores `RF`, `RNF`, `RN`, `INT`, `USR`, `R`, `OKR` y `KPI` son los del resumen.

## 1. Qué es el sistema

Una aplicación web en catalán para tramitar un expediente de evaluación reguladora de software (MDR y AI Act) en diecinueve módulos, M00–M18 (RF-001 … RF-019). Tiene cuatro piezas:

1. **El motor de reglas** (`motor_cedial/`): Python con solo la biblioteca estándar y determinista (RN-001). Se ejecuta por línea de órdenes (`motor_cedial/__main__.py:144-164` (`def main`)) y, sin modificar, dentro del navegador con Pyodide (ADR-005).
2. **Las páginas** (`formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/`): HTML y JavaScript sin dependencias.
3. **El constructor** (`portal/construeix.py`): reúne en `_site/` una lista cerrada de ficheros (`portal/construeix.py:44-61` (`PUBLICAT`)), el paquete del motor con sus huellas y el intérprete Pyodide verificado.
4. **El servidor** (`portal/serveix.py`): sirve `_site/` y guarda el expediente en carpetas compartidas. No calcula nada ni llama a otros servicios (`portal/serveix.py:25` (`El servidor no executa res ni consulta cap altre servei`); RN-015).

Alrededor del servidor hay tres órdenes de operación, todas de I01: verificar la auditoría (`portal/auditoria.py`, `T-002`), copiar y restaurar el expediente (`portal/copia.py`, `T-004`) y la prueba de humo de un despliegue (`portal/fum.py`, `T-005`).

No hay base de datos, cuentas por usuario ni modelos de IA (ADR-006; resumen §11.2).

## 2. Estructura del repositorio

No es la canónica de Kodex y se conserva. La correspondencia está en `docs/specs/adr/ADR-002_estructura_del_repositorio.md`.

## 3. Diagrama de contexto

```mermaid
flowchart LR
  subgraph Personas
    U1["Solicitante, revisor, regulador<br/>USR-001 · USR-002 · USR-003"]
    U10["Validador externo (jurista)<br/>USR-010"]
    U8["Administrador<br/>USR-008"]
    U4["Responsable técnico<br/>USR-004"]
  end
  APP["Avaluador CEDIAL<br/>entorno de validación con datos ficticios"]
  GH["INT-001 GitHub<br/>repositorio y Actions"]
  SL["INT-003 Sliplane<br/>construcción (Railpack) y alojamiento"]
  PY["INT-004 Publicaciones de Pyodide<br/>(GitHub Releases)"]
  FN["INT-002 Fuentes normativas<br/>(consulta manual)"]

  U1 -- "HTTPS, navegador" --> APP
  U10 -- "HTTPS, navegador" --> APP
  U8 -- "métricas, copia, prueba de humo" --> APP
  U8 -- "panel de la plataforma" --> SL
  U4 -- "git" --> GH
  U4 -. "lee y registra en referencies/" .-> FN
  GH -- "el código, en cada cambio de la rama desplegada" --> SL
  GH -- "workflow manual: prueba de humo" --> APP
  SL -- "construye, arranca y consulta /salut" --> APP
  SL -- "descarga del intérprete, solo al construir" --> PY
```

La aplicación en ejecución no inicia ninguna conexión hacia fuera: las integraciones técnicas son de construcción y de plataforma. La flecha de GitHub a la aplicación es el workflow `Verifica el desplegament`, que se lanza a mano y ejecuta `portal/fum.py` contra una dirección (`.github/workflows/desplegament.yml:10-11` (`workflow_dispatch`), `.github/workflows/desplegament.yml:52` (`python portal/fum.py`)).

## 4. Diagrama de componentes

```mermaid
flowchart TB
  subgraph NAV["Navegador de cada persona"]
    FORM["formulari/index.html<br/>declaraciones (RF-021)"]
    REV["revisor/index.html + *.js<br/>hechos; evalúa M04–M06 (RF-022)"]
    EXP["motor/index.html<br/>resto de módulos (RF-026)"]
    PIPE["pipeline/index.html<br/>siguiente paso (RF-023)"]
    PONT["motor/pont.js · motor/expedient.js<br/>sesión, antecedentes, envío a las carpetas"]
    WORK["motor/treballador.mjs · executor.mjs<br/>hilo de trabajo"]
    PYO["Pyodide 314.0.8"]
    MOT["motor_cedial/ (el mismo código)<br/>M00–M18 + paquetes de reglas"]
    FORM --> PONT
    REV --> PONT
    EXP --> PONT
    PONT --> WORK --> PYO --> MOT
  end

  subgraph SRV["Proceso del servidor — portal/serveix.py"]
    SERV["Servidor<br/>un hilo por conexión, cola de 128"]
    ENT["Entrada<br/>30 s para recibir la petición"]
    PET["Peticio<br/>rutas, cabeceras, credencial"]
    LLOC["Sitio en memoria (carrega)"]
    MAG["Magatzem<br/>lista cerrada, escritura atómica"]
    REG["Registre<br/>log JSON, ERRORS"]
    MET["Metriques<br/>/metriques (T-001)"]
    AUD["Auditoria<br/>registro encadenado (T-002)"]
    LIM["Limit<br/>escrituras y credenciales (T-003)"]
    SERV --> ENT --> PET
    PET --> LLOC
    PET --> MAG
    PET --> REG
    PET --> MET
    PET --> AUD
    PET --> LIM
  end

  subgraph DISC["Carpeta de datos (volumen)"]
    CARP["formulari/ · revisio/ · M00/ … M18/"]
    AUDF[".auditoria/registre.jsonl"]
  end

  subgraph CONS["Construcción (CI y Railpack)"]
    CON["portal/construeix.py"]
    OBT["portal/obte_pyodide.py<br/>+ pyodide.lock.json"]
    TST["tests/"]
    QUA["scripts/qualitat.py · scripts/sbom.py"]
  end

  subgraph OPS["Órdenes de operación (I01)"]
    COP["portal/copia.py (T-004)"]
    FUM["portal/fum.py (T-005)"]
    VER["portal/auditoria.py verifica (T-002)"]
  end

  CLI["python -m motor_cedial<br/>línea de órdenes (RF-020)"]

  NAV -- "GET sitio · GET/PUT/DELETE /dades/" --> SERV
  MAG --> CARP
  AUD --> AUDF
  CON --> LLOC
  OBT --> CON
  COP -. "HTTP o carpeta" .-> SERV
  FUM -. "HTTP" .-> SERV
  VER -.-> AUDF
  CLI --> MOT
```

### Inventario de componentes

| Componente | Responsabilidad | Código en `5c089f8` | Origen |
|---|---|---|---|
| Motor | Validar la entrada, verificar el paquete contra su `lock`, calcular, escribir resultado e informe | `motor_cedial/m00.py` … `m18.py`; entrada común en `motor_cedial/__main__.py:78` (`def evaluate_input`); verificación del paquete en `motor_cedial/m05.py:109-123` (`PackageError`) | Anterior a Kodex |
| Línea de órdenes | Ejecutar un módulo y conservar entrada, resultado e informe en una carpeta nueva | `motor_cedial/__main__.py:144-164` (`def main`) | Anterior a Kodex |
| Formulario | Recoger las declaraciones; borrador en `localStorage` | `formulari/index.html:461` (`localStorage.setItem`) | Anterior a Kodex |
| Revisor | Revisar hechos y exportar entradas M04, M05 y M06 | `revisor/index.html` y los `revisor/*.js` de `portal/construeix.py:44-61` (`PUBLICAT`) | Anterior a Kodex |
| Página del expediente | Evaluar el resto de módulos con antecedentes; guardar y recuperar el expediente | `motor/index.html`, `motor/expedient.js`, `motor/pont.js` | Anterior a Kodex |
| Ejecutor en el navegador | Montar el paquete verificando huellas y ejecutar `motor_cedial` en un hilo; pide los ficheros con la credencial de la página | `motor/treballador.mjs:10-18` (`credentials: 'same-origin'`), `motor/executor.mjs` | Anterior a Kodex; la credencial, `T-014` |
| Pipeline | Orientar el siguiente paso a partir de un fichero del motor | `pipeline/index.html`; antecedentes en `revisor/antecedents.js` | Anterior a Kodex |
| Constructor | Escribir `_site/` con la lista cerrada, el manifiesto del motor y el expediente sintético | `portal/construeix.py:139` (`def lloc_motor`), `portal/construeix.py:213` (`def construeix`) | Anterior a Kodex |
| Obtención de Pyodide | Descargar y verificar el intérprete | `portal/obte_pyodide.py:65` (`def verifica`), `portal/obte_pyodide.py:114` (`def obte`) | Anterior a Kodex |
| Servidor: aceptación | Un hilo por conexión, cola de escucha de 128, tiempo máximo por conexión | `portal/serveix.py:1161-1165` (`class Servidor`, `request_queue_size = 128`) | Cola: `T-013` |
| Servidor: recepción | 30 s como máximo para recibir la petición entera | `portal/serveix.py:737` (`class Entrada`), `portal/serveix.py:214` (`TEMPS_CONNEXIO = 30`) | `T-003`, `T-011` |
| Servidor: sitio | Servir solo los ficheros construidos, con tipo exacto, cabeceras de seguridad, `ETag` y gzip | `portal/serveix.py:246` (`def carrega`), `portal/serveix.py:1026-1063` (`def respon`) | Anterior a Kodex |
| Servidor: carpetas | Leer, guardar, quitar y vaciar los ficheros del expediente | `portal/serveix.py:548` (`class Magatzem`), `portal/serveix.py:1065` (`def carpetes`), `portal/serveix.py:1097` (`def canvia`) | Anterior a Kodex |
| Servidor: acceso | Credencial única opcional, autenticación básica | `portal/serveix.py:690` (`def credencial`), `portal/serveix.py:1000-1011` (`def autoritzada`) | Anterior a Kodex |
| Servidor: salud | `GET /salut`; `503` si no se puede escribir | `portal/serveix.py:1019-1024` (`def salut`), `portal/serveix.py:575` (`def s_hi_pot_escriure`) | `T-F04-03`; escritura: `T-009` |
| Registro y códigos de error | Una línea JSON por petición, `X-Correlation-ID`, `X-Error-Code`, catálogo `ERRORS` | `portal/serveix.py:287` (`class Registre`), `portal/serveix.py:175-196` (`ERRORS = {`) | `T-F04-03`; topes de campos: `T-009` |
| Métricas | `GET /metriques` en formato de texto de Prometheus | `portal/serveix.py:402` (`class Metriques`), `portal/serveix.py:1013` (`def publica_metriques`) | `T-001` |
| Auditoría | Registro encadenado de acciones sensibles; verificación | `portal/auditoria.py:163` (`class Auditoria`), `portal/serveix.py:953` (`def audita`) | `T-002` |
| Límite de peticiones | Escrituras y credenciales no válidas por dirección | `portal/serveix.py:357` (`class Limit`), `portal/serveix.py:974` (`def limita`) | `T-003`; configurable: `T-013` |
| Copia y restauración | Copia del expediente con manifiesto de huellas; restauración comprobada | `portal/copia.py:527` (`def desa`), `portal/copia.py:547` (`def restaura`) | `T-004` |
| Prueba de humo | Comprobar un despliegue desde fuera | `portal/fum.py:522` (`def comprovacions`) | `T-005` |
| Calidad | Linter, tipos, línea base del motor, duplicación, JavaScript, cobertura, dependencias, licencias, SBOM | `scripts/qualitat.py:379` (`def main`), `scripts/sbom.py` | `T-F04-02`; `T-010` |

## 5. Diagrama de despliegue

```mermaid
flowchart TB
  subgraph GHUB["GitHub — INT-001"]
    REPO["Repositorio público"]
    CI["Actions: Proves · Qualitat · CodeQL · Portal<br/>+ Verifica el desplegament (manual)"]
    REPO --> CI
  end

  subgraph SLIP["Sliplane — INT-003 (sin desplegar: T-F09-05)"]
    BUILD["Construcción con Railpack (railpack.json)<br/>1. obte_pyodide.py  2. batería de tests  3. construeix.py"]
    subgraph SVC["Servicio «validación» — una instancia"]
      PROXY["Proxy de la plataforma<br/>HTTPS"]
      PROC["python portal/serveix.py --adreca 0.0.0.0<br/>escucha en PORT"]
      SITE["_site/ (dentro de la imagen)"]
      VOL[("Volumen<br/>CEDIAL_DADES")]
      PROXY -- "HTTP" --> PROC
      PROC --> SITE
      PROC --> VOL
    end
    ENV["Variables: PORT, CEDIAL_USUARI, CEDIAL_CONTRASENYA, CEDIAL_DADES,<br/>CEDIAL_ESCRIPTURES_PER_MINUT, CEDIAL_ENTORN, CEDIAL_VERSIO, CEDIAL_NIVELL"]
    BUILD --> SVC
    ENV --> PROC
  end

  PYR["GitHub Releases de Pyodide — INT-004"]
  NAVG["Navegadores de los validadores"]

  REPO -- "aplicación de GitHub de Sliplane" --> BUILD
  BUILD -- "HTTPS, solo al construir" --> PYR
  NAVG -- "HTTPS" --> PROXY
  PROXY -. "comprobación de salud: GET /salut" .-> PROC
```

| Elemento | Detalle | Fuente |
|---|---|---|
| Construcción | Python 3.12 y node 24; obtener Pyodide, batería con `CEDIAL_EXIGEIX_PYODIDE=1`, construir `_site` | `railpack.json:4-7` (`"python": "3.12"`), `railpack.json:9-15` (`CEDIAL_EXIGEIX_PYODIDE=1`) |
| Arranque | `python portal/serveix.py --adreca 0.0.0.0`; puerto de `PORT` o 8080 | `railpack.json:19` (`startCommand`), `portal/serveix.py:708-714` (`def port_de`) |
| Variables | Las ocho del diagrama; ninguna obligatoria. `CEDIAL_ESCRIPTURES_PER_MINUT`, entero de 1 a 100 000 (`T-013`) | `.env.example`; `portal/serveix.py:98-99` (`CEDIAL_ESCRIPTURES_PER_MINUT`, `MAXIM_ESCRIPTURES = 100_000`), `portal/serveix.py:717-724` (`def limits_de`) |
| Salud | `/salut`, que la plataforma consulta | `portal/README.md:91` (`/salut`) |
| Datos | Carpeta de `CEDIAL_DADES` o `_dades/` junto al proyecto; sin volumen se vacía en cada despliegue | `portal/serveix.py:703-705` (`def carpeta_dades`), `portal/README.md:120 @ 5c089f8` (`sense volum`) |
| Parada | `SIGTERM` detiene el servidor | `portal/serveix.py:1230` (`SIGTERM`) |
| HTTPS | Lo termina la plataforma; el proceso habla HTTP | `portal/README.md:97 @ 5c089f8` (`amb HTTPS`). **No verificado**: el entorno no está desplegado |
| Entornos | Local, pruebas (CI) y validación; sin producción | ADR-009 |
| Contenedor | Sin `Dockerfile`; la imagen la produce Railpack | ADR-003 |

La región, el usuario con el que corre el proceso y el comportamiento del proxy (cabeceras que añade, tiempo máximo, dirección de cliente que ve el proceso) **no se han encontrado en el código ni en las specs**: se comprueban en `T-F09-05` (`Q-022`).

## 6. Integraciones externas

| ID | Sistema | Protocolo y formato | Cuándo se usa | Autenticación | Qué pasa si falla |
|---|---|---|---|---|---|
| INT-001 | GitHub: repositorio y Actions | git sobre HTTPS; cinco workflows YAML | En cada cambio; `Verifica el desplegament`, a mano | La del propietario; los workflows declaran permisos mínimos (`.github/workflows/tests.yml:8-9` (`contents: read`)) | Sin GitHub no se integra ni se despliega nada nuevo; la aplicación desplegada sigue funcionando. Ningún workflow se ha ejecutado para el código de I01 (`Q-044`) |
| INT-002 | Fuentes normativas | Documentos consultados a mano y registrados en `referencies/` | Fuera de la ejecución | — | No afecta a la ejecución. Una fuente obsoleta es R-006 |
| INT-003 | Sliplane | Construcción desde GitHub con Railpack; servicio HTTP; salud en `/salut` | En cada despliegue y mientras el servicio está en marcha | Cuenta del administrador (USR-008); la credencial, en las variables de la plataforma | Si falla la construcción (un test en rojo), no se publica la versión nueva (`tests/test_desplegament.py:43` (`test_the_site_is_built_only_after_the_whole_suite_passes`)). Si cae el servicio, no hay alternativa (RTO de un día laborable, resumen §13) |
| INT-004 | Pyodide | HTTPS; un `tar.bz2` verificado por tamaño y SHA-256, y cada fichero extraído también | Solo al construir | Ninguna | La orden falla y no se construye (`portal/obte_pyodide.py:128` (`def main`)). Sin reintento ni tiempo máximo propio en la descarga (`portal/obte_pyodide.py:77` (`def descarrega`)): se relanza a mano. Sin red: `--arxiu` con un archivo descargado |

## 7. Flujos críticos

### 7.1. Tramitar un expediente en el navegador (RF-026, RF-027)

```mermaid
sequenceDiagram
  participant P as Página (navegador)
  participant W as Hilo del motor (Pyodide)
  participant S as Servidor
  participant C as Carpetas
  P->>S: GET /motor/index.html, /dades/expedient.js
  S->>C: lee los ficheros de la lista
  S-->>P: estado del expediente (cedial-carpetes-1.0)
  P->>S: GET /motor/paquet.json y ficheros del motor (con la credencial)
  P->>W: prepara (verifica cada huella)
  P->>W: avalua(módulo, entrada con antecedentes)
  W-->>P: resultat.json, informe.md, líneas de salida
  P->>P: comprueba que el resultado es el de la entrada
  P->>S: PUT /dades/M07/entrada.json, resultat.json, informe.md, resum.txt
  S->>S: límite de escrituras; registro de auditoría
  S->>C: escribe cada fichero entero o no lo toca
  S-->>P: 200 «desat»
```

- La página solo acepta un resultado cuya `entrada_sha256` coincide con la entrada evaluada (`motor/expedient.js:71-84` (`entrada_sha256 !== empremta`)).
- Los cambios se envían fichero a fichero y en orden, en una cola (`motor/expedient.js:207-215` (`cua = cua.then`)).
- Al reevaluar un módulo, los que dependían de su resultado quedan desfasados (`motor/expedient.js:291-324` (`function vigencia`)).

### 7.2. Integridad de un cálculo (RF-025, RN-005, RN-013)

1. El módulo compara cada fichero de su paquete con el `lock`; si no coincide, `PackageError` y no hay resultado (`motor_cedial/m05.py:109-123` (`El paquet ha canviat`)).
2. Si la entrada declara un antecedente, el motor lo recalcula y rechaza una huella que no coincide (RN-013).
3. El resultado lleva `motor_sha256`, la huella del fichero fuente del módulo (`motor_cedial/m00.py:50` (`motor_sha256`)).
4. La línea de órdenes termina con código 2 ante una entrada inválida (`motor_cedial/__main__.py:162-164` (`return 2`)).

### 7.3. Construcción y arranque (RF-024, RF-028)

`railpack.json:9-15` (`obte_pyodide.py`): obtener y verificar Pyodide → batería completa → construir `_site`. El servidor lee el sitio a memoria al arrancar (`portal/serveix.py:246` (`def carrega`)) y no arranca, con código 2 y el código `ENG-001`, si falta el sitio, si solo hay una de las dos variables de acceso, si el límite configurado no es válido, si no puede escribir en la carpeta de datos o si la auditoría no se puede continuar (`portal/serveix.py:1221-1228` (`NO_ENGEGA`); `tests/test_desplegament.py:568` (`test_it_does_not_start_if_the_folders_cannot_be_written`), `tests/test_desplegament.py:589` (`test_one_variable_alone_does_not_leave_the_site_open`), `tests/test_desplegament.py:607` (`test_it_does_not_start_without_a_built_site`)).

## 8. Autenticación y autorización

| Aspecto | Diseño | Fuente |
|---|---|---|
| Autenticación | Opcional. Con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, autenticación básica HTTP con una credencial compartida; sin ellas, acceso abierto a quien tenga la dirección. Con solo una de las dos, el servidor no arranca | `portal/serveix.py:690-700` (`def credencial`) |
| Comparación | En tiempo constante | `portal/serveix.py:1006` (`hmac.compare_digest`) |
| Qué queda protegido | Todo salvo `/salut`, también `/metriques` | `portal/serveix.py:1013-1017` (`def publica_metriques`); `tests/test_desplegament.py:247` (`test_with_a_password_nothing_is_served_without_it`), `tests/test_desplegament.py:511` (`test_with_a_password_the_folders_are_closed_too`) |
| Autorización | No hay perfiles ni permisos: quien entra puede leer, cambiar y vaciar el expediente. La lista cerrada limita **qué** se puede escribir, no **quién** | `portal/serveix.py:111-115` (`CARPETES = {`); ADR-006 |
| Transporte | HTTPS en la plataforma; la autenticación básica viaja en cada petición | INT-003; a verificar en `T-F09-05` |
| Sesiones | No hay sesiones, cookies ni tokens: el navegador reenvía la credencial; el hilo del motor la usa porque pide con `same-origin` | `motor/treballador.mjs:15` (`credentials: 'same-origin'`) (`T-014`) |
| Fuerza bruta | Tras 10 credenciales no válidas en 5 minutos desde una dirección, `429` con `LIM-429`; la credencial correcta pasa igualmente | `portal/serveix.py:209` (`LIMIT_ENTRADES = (10, 300)`), `portal/serveix.py:974-981` (`def limita`) (`T-003`; diseño en I01 §5.3) |
| Órdenes de operación | La credencial va en las variables `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, nunca en la línea de órdenes ni en la dirección | `portal/copia.py:33` (`CEDIAL_USUARI`), `portal/fum.py:167` (`def credencial_de`) (`T-004`, `T-005`) |

Es un control de acceso de entorno de validación con datos ficticios. No cumple el control de acceso por roles del Estándar §7.2 y no sirve para datos reales (ADR-006; S-001).

## 9. Resiliencia

| Aspecto | Diseño | Fuente |
|---|---|---|
| Dependencias en ejecución | El proceso y la carpeta de datos. Ninguna llamada saliente | `portal/serveix.py:25` (`cap altre servei`) |
| Tiempo máximo en el servidor | 30 s para recibir la petición entera (línea, cabeceras y cuerpo). Pasado ese tiempo: si ya llegó la primera línea (cabeceras o cuerpo a medias), `408` con `PET-408`; si no llegó ni esa, la conexión se cierra sin respuesta, aunque queda una línea `WARN` de la operación `peticio` en el registro, sin `status`. No cubre la descarga lenta de la respuesta (I01 §5.11). Qué significan los 30 s: `Q-052` | `portal/serveix.py:214-216` (`TEMPS_CONNEXIO = 30`), `portal/serveix.py:737-764` (`class Entrada`), `portal/serveix.py:817-819` (`send_error(408)`), `portal/serveix.py:858-860` (`def log_message`), `tests/test_limits.py:241-246` (`test_a_connection_that_says_nothing_is_closed_without_an_answer`) (`T-003`, `T-011`) |
| Cola de escucha | 128 conexiones pendientes | `portal/serveix.py:1165` (`request_queue_size = 128`) (`T-013`) |
| Tiempo máximo en el navegador | Una evaluación de más de 120 s se detiene y el hilo se descarta | `motor/expedient.js:25` (`ESPERA_MAXIMA = 120000`), `motor/expedient.js:466-473` (`L’avaluació ha trigat massa`) |
| Reintentos | El navegador no reintenta un guardado fallido: se muestra y la persona decide. El motor se vuelve a cargar con un botón. La copia reintenta un `429` hasta cinco veces esperando `Retry-After` | `motor/expedient.js:175` (`async function enviaAlServidor`), `motor/index.html:98` (`Torna a carregar el motor`), `portal/copia.py:95-99` (`INTENTS = 5`) |
| Idempotencia | `PUT` sustituye el fichero entero y `DELETE` quita o vacía: repetir la petición deja el mismo estado | `portal/serveix.py:632-658` (`def desa`, `def treu`, `def buida`) |
| Atomicidad | Fichero provisional y `os.replace`, bajo un cerrojo | `portal/serveix.py:632-644` (`os.replace`) (RNF-010) |
| Cortacircuitos | `N/A` propuesto: no hay llamadas a otros servicios | — |
| Degradación | Sin servidor de carpetas, las páginas guardan el expediente en la pestaña. Sin motor (`--sense-motor`), el sitio ofrece el circuito con la línea de órdenes. Sin escritura en la carpeta de datos, las lecturas siguen, las escrituras responden `500` y `/salut`, `503` | `motor/expedient.js:260-273` (`sessionStorage`), `portal/construeix.py:82-86` (`SENSE_CARPETES`), `portal/serveix.py:1019-1024` (`SAL-503`) |
| Sobrecarga | 1 MiB por fichero; 300 escrituras por minuto y dirección, configurable; tabla de direcciones acotada a 10 000 | `portal/serveix.py:108` (`LIMIT = 1024 * 1024`), `portal/serveix.py:208-211` (`LIMIT_ESCRIPTURES = (300, 60)`, `ADRECES = 10_000`) |
| Arranque | Falla pronto, con código 2, si la configuración no es válida | `portal/serveix.py:1221-1228` (`return 2`) |
| Recuperación | RTO de un día laborable; RPO sin máximo (datos ficticios). Copia y restauración del expediente | Resumen §13; `portal/copia.py` (`T-004`); procedimiento: `T-F09-04` |

## 10. Escalabilidad y capacidad

Volumen previsto (resumen §3.2): hasta 10 personas, 5 a la vez, 20 evaluaciones completas al día, en horario laboral.

| Recurso | Carga prevista | Capacidad del diseño | Medido |
|---|---|---|---|
| Cálculo | 20 expedientes × 20 módulos al día | En el navegador de cada persona: no consume servidor | Bajo `node`, sin navegador: expediente completo en 0,538 s (`docs/logs/T-007_20261214-2332.md:9` (`0,538 s`)); el navegador no se ha medido (`Q-069`) |
| Peticiones | Una evaluación completa son 76 escrituras más las lecturas | Un hilo por conexión, cola de 128; el sitio, desde memoria con `ETag` y gzip | En local, 20 clientes: p95 del total 227,5 ms (`docs/logs/T-007_20261214-2332.md:83-84` (`227,5 ms`)). El entorno desplegado no se ha medido (`Q-040`, `Q-071`) |
| Límite de escrituras | 300 por minuto y dirección | Con todas las personas detrás de una dirección, la cuarta evaluación completa del mismo minuto ya se frena | `docs/logs/T-007_20261214-2332.md:11` (`76 escrituras`); decisión: `Q-070`, `Q-022`, `Q-026` |
| Estado del expediente | `GET /dades/expedient.js` lee todos los ficheros en cada petición | Como máximo 87 ficheros de 1 MiB | Es la operación más cara («estat» en la medida de `T-007`) |
| Disco | 87 ficheros de texto y la auditoría | Un volumen pequeño | La auditoría no rota (§9 de `docs/specs/observabilidad.md`) |
| Instancias | Una | El cerrojo, las métricas y el límite son del proceso | No se escala a varias instancias |

Estrategia: escalado vertical dentro del plan de Sliplane si la medida en el entorno lo pide; el horizontal exigiría sacar el expediente del proceso (otra arquitectura, otro ADR).

## 11. Stack tecnológico

| Capa | Tecnología | Versión | Restricción del resumen (§12) |
|---|---|---|---|
| Motor y servidor | Python, solo biblioteca estándar | 3.9 o posterior; 3.12 en el despliegue; 3.9 y 3.12 en el CI (`.github/workflows/tests.yml:23-27` (`python: '3.9'`)) | Python 3.9+ con biblioteca estándar, también el servidor (ADR-007) |
| Motor en el navegador | Pyodide | 314.0.8 (`portal/pyodide.lock.json`) | Servido desde el propio sitio (ADR-005) |
| Interfaz | HTML, CSS y JavaScript sin dependencias | Chrome y Edge actuales (RNF-007) | Sin dependencias (ADR-010) |
| Pruebas | `unittest`; `node` para el JavaScript | node 24 | `node` solo para tests |
| Calidad | `ruff`, `mypy`, `coverage`, `pylint`, `pip-audit`; gitleaks y CodeQL en el CI | Fijadas en `requirements-dev.txt` | Solo en CI y en local (ADR-007) |
| Despliegue | Railpack en Sliplane; GitHub Actions | `railpack.json` | Sin `Dockerfile` (ADR-003) |
| Persistencia | Ficheros de texto en un volumen | — | Sin base de datos (ADR-006) |

## 12. Qué es base y qué es incremento

| Pieza | Dónde se construye o verifica | Estado del tablero en `5c089f8` |
|---|---|---|
| Estructura, herramientas de desarrollo, linter, tipos, cobertura, línea base del motor, SBOM | Base: `T-F04-01`, `T-F04-02` | `tareas/revision/` |
| Log JSON, `correlation_id`, `trace_id`, códigos de error, salud | Base: `T-F04-03` | `tareas/revision/` |
| Integración continua | Base: `T-F04-04` | `tareas/revision/` |
| RF-001 … RF-028 (lo ya construido) | I01: se audita y se verifica, no se reescribe (ADR-001); verificación en `T-I01-06` | `tareas/pendientes/` |
| Métricas, auditoría, límite (RF-029 y lo que no tiene requisito: `Q-026`, `Q-042`) | I01: `T-001`, `T-002`, `T-003` | `tareas/revision/` |
| Copia y restauración (RF-030), prueba de humo (RF-031) | I01: `T-004`, `T-005` | `tareas/revision/` |
| Accesibilidad, rendimiento, cobertura del motor (RNF-006, RNF-001, RNF-008) | I01: `T-006`, `T-007`, `T-008`, `T-012` | `tareas/revision/` |
| Correcciones: endurecimiento, calidad, tiempo máximo, cola y límite configurable, credencial del motor | I01: `T-009`, `T-010`, `T-011`, `T-013`, `T-014` | `tareas/revision/` |
| Despliegue del entorno, vigilancia, runbooks | Fases 9 y 10 | `tareas/pendientes/` |

El código de `T-001` … `T-003` se escribió antes del mapa de incrementos y de la auditoría de diseño y plan de I01 (`Q-027`). Esta base lo describe porque existe (`Q-062`); no lo aprueba.

## 13. Decisiones de arquitectura (ADR)

Todas «propuesto, pendiente de aprobación del responsable técnico».

| ADR | Decisión | Requisitos y controles |
|---|---|---|
| [ADR-001](adr/ADR-001_adopcion_kodex_sobre_base_existente.md) | Kodex rige desde `P-001`; la base heredada se audita una vez en I01 | Q-001; CT-01, CT-30 |
| [ADR-002](adr/ADR-002_estructura_del_repositorio.md) | Se conserva la estructura del repositorio | Q-014; CT-15 |
| [ADR-003](adr/ADR-003_despliegue_railpack_sin_dockerfile.md) | Railpack en Sliplane, sin `Dockerfile` | INT-003; CT-19 (`N/A` propuesto) |
| [ADR-004](adr/ADR-004_motor_inmutable_sin_version_nueva.md) | El texto del motor no cambia sin versión nueva | RN-001, RN-013, RNF-008 |
| [ADR-005](adr/ADR-005_motor_en_el_navegador.md) | El motor se ejecuta en el navegador | RF-026, RN-010, RN-015 |
| [ADR-006](adr/ADR-006_expediente_en_carpetas_compartidas.md) | Expediente en carpetas compartidas, sin base de datos ni cuentas | RF-027, RN-014; CT-65 (`N/A` propuesto) |
| [ADR-007](adr/ADR-007_solo_biblioteca_estandar_en_ejecucion.md) | Solo biblioteca estándar en ejecución | Resumen §12 |
| [ADR-008](adr/ADR-008_observabilidad_en_un_solo_proceso.md) | Observabilidad dentro del proceso, sin trazas distribuidas | RF-029, RNF-009; CT-54 (`N/A` propuesto) |
| [ADR-009](adr/ADR-009_un_unico_entorno_desplegado_validacion.md) | Un único entorno desplegado, «Validación» | Resumen §12 y §13 |
| [ADR-010](adr/ADR-010_javascript_sin_linter_ni_tipos.md) | JavaScript sin linter ni tipos propios | Resumen §12; CT-16 |

Ninguna pieza de I01 cambia una de estas decisiones (diseño de I01 §1.3; `Q-054`, `Q-085`); por eso esta ejecución no propone ADR nuevos. Las decisiones de diseño regulador del motor están en `disseny/decisions/`, con formato propio y anteriores a Kodex: no son decisiones de arquitectura del software.

## 14. Documentos relacionados

Modelo de datos (`docs/specs/modelo_datos.md`), API (`docs/specs/api/openapi.yaml`, `docs/specs/api/README.md`), amenazas (`docs/specs/seguridad/modelo_amenazas.md`), observabilidad (`docs/specs/observabilidad.md`), pruebas (`docs/specs/estrategia_testing.md`), incrementos (`docs/specs/mapa_incrementos.md`) y diseño de I01 (`docs/specs/incrementos/I01/diseno_tecnico.md`).
