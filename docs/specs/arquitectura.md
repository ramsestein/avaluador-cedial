# Arquitectura — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, petición `P-001`).
> **Qué describe:** la arquitectura del sistema tal como existe y lo que falta por construir. Cada afirmación sobre lo existente cita `ruta:líneas`; lo que no existe todavía va marcado **«a construir»** con la tarea que lo construye.
> **Citas:** comprobadas el 2026-12-14 contra el commit `73e21de`. La tarea `T-F04-03` está modificando `portal/serveix.py` en paralelo: sus números de línea cambiarán cuando se integre.
> **Contrato:** `docs/RESUMEN_PROYECTO.md` v0.3 (borrador, puerta 1 no superada). Los identificadores `RF`, `RNF`, `RN`, `INT`, `USR`, `R`, `OKR` y `KPI` son los del resumen.

## 1. Qué es el sistema

Una aplicación web en catalán para tramitar un expediente de evaluación reguladora de software (MDR y AI Act) en diecinueve módulos, M00–M18 (RF-001 … RF-019). Tiene cuatro piezas:

1. **El motor de reglas** (`motor_cedial/`): Python con solo la biblioteca estándar; determinista (RN-001); se ejecuta por línea de órdenes (`motor_cedial/__main__.py:144-165`) y, sin modificar, dentro del navegador (ADR-005).
2. **Las páginas** (`formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`): HTML y JavaScript sin dependencias.
3. **El constructor** (`portal/construeix.py`): reúne en `_site/` una lista cerrada de ficheros, el paquete del motor con sus huellas y el intérprete Pyodide verificado.
4. **El servidor** (`portal/serveix.py`): sirve `_site/` y guarda el expediente en carpetas compartidas. No calcula nada ni llama a otros servicios (`portal/serveix.py:25`; RN-015).

No hay base de datos, cuentas por usuario ni modelos de IA (ADR-006; resumen §11.2).

## 2. Estructura del repositorio

La estructura no es la canónica de Kodex y se conserva. La correspondencia está en `docs/specs/adr/ADR-002_estructura_del_repositorio.md`.

## 3. Diagrama de contexto

```mermaid
flowchart LR
  subgraph Personas
    U1["Solicitante, revisor, regulador<br/>USR-001 · USR-002 · USR-003"]
    U10["Validador externo (jurista)<br/>USR-010"]
    U8["Administrador<br/>USR-008"]
    U4["Responsable técnico<br/>USR-004"]
  end
  APP["Avaluador CEDIAL<br/>entorno de validación"]
  GH["INT-001 GitHub<br/>repositorio y Actions"]
  SL["INT-003 Sliplane<br/>construcción (Railpack) y alojamiento"]
  PY["INT-004 Publicaciones de Pyodide<br/>(GitHub Releases)"]
  FN["INT-002 Fuentes normativas<br/>(consulta manual)"]

  U1 -- "HTTPS, navegador" --> APP
  U10 -- "HTTPS, navegador" --> APP
  U8 -- "métricas, copia, prueba de humo (a construir)" --> APP
  U8 -- "panel de la plataforma" --> SL
  U4 -- "git" --> GH
  U4 -. "lee y registra en referencies/" .-> FN
  GH -- "el código, en cada cambio de la rama desplegada" --> SL
  SL -- "construye, arranca y consulta /salut" --> APP
  SL -- "descarga del intérprete, solo al construir" --> PY
```

La aplicación en ejecución no inicia ninguna conexión hacia fuera: las tres integraciones técnicas son de construcción y de plataforma.

## 4. Diagrama de componentes

```mermaid
flowchart TB
  subgraph NAV["Navegador de cada persona"]
    FORM["formulari/index.html<br/>declaraciones (RF-021)"]
    REV["revisor/index.html + *.js<br/>hechos; evalúa M04–M06 (RF-022)"]
    EXP["motor/index.html<br/>resto de módulos (RF-026)"]
    PIPE["pipeline/index.html<br/>siguiente paso (RF-023)"]
    DEMO["demo/index.html<br/>expediente sintético"]
    PONT["motor/pont.js · motor/expedient.js<br/>sesión, antecedentes, envío a las carpetas"]
    WORK["motor/treballador.mjs · executor.mjs<br/>hilo de trabajo"]
    PYO["Pyodide 314.0.8<br/>(Python 3.14.2)"]
    MOT["motor_cedial/ (el mismo código)<br/>M00–M18 + paquetes de reglas"]
    FORM --> PONT
    REV --> PONT
    EXP --> PONT
    PONT --> WORK --> PYO --> MOT
  end

  subgraph SRV["Proceso del servidor — portal/serveix.py"]
    PET["Peticio<br/>rutas, cabeceras, credencial"]
    LLOC["Sitio en memoria<br/>(carrega)"]
    MAG["Magatzem<br/>lista cerrada, escritura atómica"]
    REG["Registre: log JSON, correlación,<br/>códigos de error, salud<br/>(a construir, T-F04-03)"]
    MET["Métricas /metriques<br/>(a construir, T-001)"]
    AUD["Auditoría encadenada<br/>(a construir, T-002)"]
    LIM["Límite de peticiones<br/>(a construir, T-003)"]
    PET --> LLOC
    PET --> MAG
    PET -.-> REG
    PET -.-> MET
    PET -.-> AUD
    PET -.-> LIM
  end

  subgraph DISC["Carpeta de datos (volumen)"]
    CARP["formulari/ · revisio/ · M00/ … M18/"]
    AUDF[".auditoria/registre.jsonl<br/>(a construir, T-002)"]
  end

  subgraph CONS["Construcción (CI y Railpack)"]
    CON["portal/construeix.py"]
    OBT["portal/obte_pyodide.py<br/>+ pyodide.lock.json"]
    TST["tests/ (338 pruebas)"]
    QUA["scripts/qualitat.py · scripts/sbom.py"]
  end

  subgraph OPS["Órdenes de operación (a construir)"]
    COP["portal/copia.py (T-004)"]
    FUM["portal/fum.py (T-005)"]
    VER["portal/auditoria.py verifica (T-002)"]
  end

  CLI["python -m motor_cedial<br/>línea de órdenes (RF-020)"]

  NAV -- "GET sitio · GET/PUT/DELETE /dades/" --> PET
  MAG --> CARP
  AUD -.-> AUDF
  CON --> LLOC
  OBT --> CON
  COP -. "HTTP o carpeta" .-> PET
  FUM -. "HTTP" .-> PET
  VER -.-> AUDF
  CLI --> MOT
```

### Inventario de componentes

| Componente | Responsabilidad | Código | Estado |
|---|---|---|---|
| Motor | Evaluar un módulo: validar la entrada, verificar el paquete contra su `lock`, calcular, escribir resultado e informe | `motor_cedial/m00.py` … `m18.py`; entrada común en `motor_cedial/__main__.py:72-93`; huellas en `motor_cedial/m05.py:35-39` | Existente |
| Línea de órdenes | Ejecutar un módulo y conservar entrada, resultado e informe en una carpeta nueva | `motor_cedial/__main__.py:144-165` | Existente |
| Formulario | Recoger las declaraciones del solicitante; borrador en `localStorage` | `formulari/index.html` (el borrador, en `formulari/index.html:460-469`) | Existente |
| Revisor | Revisar hechos y exportar entradas M04, M05 y M06 | `revisor/index.html`, `revisor/*.js` (`portal/construeix.py:48-55`) | Existente |
| Página del expediente | Evaluar el resto de módulos incorporando antecedentes; guardar y cargar el expediente | `motor/index.html`, `motor/expedient.js`, `motor/pont.js` | Existente |
| Ejecutor en el navegador | Montar el paquete del motor verificando huellas y ejecutar `motor_cedial` en un hilo | `motor/treballador.mjs:10-43`, `motor/executor.mjs:79-130` | Existente |
| Pipeline | Orientar el siguiente paso a partir de un fichero del motor | `pipeline/index.html`; tabla de antecedentes en `revisor/antecedents.js:7` | Existente |
| Constructor | Escribir `_site/` con la lista cerrada, el manifiesto del motor y la demostración | `portal/construeix.py:44-71`, `:139-163`, `:213-242` | Existente |
| Obtención de Pyodide | Descargar y verificar el intérprete | `portal/obte_pyodide.py:65-125` | Existente |
| Servidor: sitio | Servir solo los ficheros construidos, con tipo exacto, cabeceras de seguridad, `ETag` y gzip | `portal/serveix.py:133-151`, `:311-342` | Existente |
| Servidor: carpetas | Leer, guardar, quitar y vaciar los ficheros del expediente | `portal/serveix.py:154-220`, `:344-397` | Existente |
| Servidor: acceso | Credencial única opcional, autenticación básica | `portal/serveix.py:223-233`, `:296-309` | Existente |
| Servidor: salud | `GET /salut` | `portal/serveix.py:313-314` | Existente; ampliación (503 si no se puede escribir) **a construir** en `T-F04-03` |
| Registro, correlación y códigos de error | Log JSON por petición, `X-Correlation-ID`, `X-Error-Code` | `portal/serveix.py` | **A construir** en `T-F04-03` (base). Tests ya escritos, en rojo: `tests/test_observabilitat.py` |
| Métricas | `GET /metriques` | `portal/serveix.py` | **A construir** en `T-001` (I01) |
| Auditoría | Registro encadenado de acciones sensibles y su verificación | `portal/serveix.py`, `portal/auditoria.py` | **A construir** en `T-002` (I01) |
| Límite de peticiones | Tope de escrituras y de autenticaciones fallidas por cliente | `portal/serveix.py` | **A construir** en `T-003` (I01) |
| Copia y restauración | `portal/copia.py` | — | **A construir** en `T-004` (I01) |
| Prueba de humo | `portal/fum.py` | — | **A construir** en `T-005` (I01). Mientras tanto, el job `servei` del CI comprueba el servicio arrancado con `curl` (`.github/workflows/qualitat.yml:86-89`) |
| Calidad | Linter, tipos, línea base del motor, duplicación, sintaxis de JavaScript, cobertura, dependencias, SBOM | `scripts/qualitat.py:212-222`, `scripts/sbom.py` | Existente (hecho en `T-F04-02`) |

## 5. Diagrama de despliegue

```mermaid
flowchart TB
  subgraph GHUB["GitHub — INT-001"]
    REPO["Repositorio público"]
    CI["Actions: tests.yml · qualitat.yml · codeql.yml · portal.yml"]
    REPO --> CI
  end

  subgraph SLIP["Sliplane — INT-003 (aún sin desplegar: T-F09-05)"]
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
    ENV["Variables: PORT, CEDIAL_USUARI, CEDIAL_CONTRASENYA,<br/>CEDIAL_DADES, CEDIAL_ENTORN, CEDIAL_VERSIO, CEDIAL_NIVELL"]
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
| Construcción | Python 3.12 y node 24; tres órdenes: obtener Pyodide, batería con `CEDIAL_EXIGEIX_PYODIDE=1`, construir `_site` | `railpack.json:4-7`, `railpack.json:10-15` |
| Arranque | `python portal/serveix.py --adreca 0.0.0.0`; el puerto es el de `PORT` o 8080 | `railpack.json:19`, `portal/serveix.py:241-247` |
| Salud | Ruta `/salut`, que la plataforma consulta | `portal/README.md:91` |
| Datos | Carpeta de `CEDIAL_DADES` o `_dades/` junto al proyecto; sin volumen se vacía en cada despliegue | `portal/serveix.py:60-61`, `portal/serveix.py:236-238`, `portal/README.md:119` |
| Parada | `SIGTERM` detiene el servidor | `portal/serveix.py:438-439` |
| HTTPS | Lo termina la plataforma; el proceso habla HTTP | `portal/README.md:70-98`. **No verificado**: el entorno no está desplegado |
| Entornos | Local, pruebas (CI) y validación; sin producción | ADR-009 |
| Contenedor | Sin `Dockerfile`; la imagen la produce Railpack | ADR-003 |

La región de alojamiento, el usuario con el que corre el proceso y el comportamiento del proxy (cabeceras que añade, tiempo máximo de espera, dirección de cliente que ve el proceso) **no se han encontrado en el código ni en las specs**: se comprueban en `T-F09-05`.

## 6. Integraciones externas

| ID | Sistema | Protocolo y formato | Cuándo se usa | Autenticación | Qué pasa si falla |
|---|---|---|---|---|---|
| INT-001 | GitHub: repositorio y Actions | git sobre HTTPS; workflows YAML | En cada cambio | La del propietario del repositorio; los workflows declaran permisos mínimos (`.github/workflows/tests.yml:8-9`, `.github/workflows/codeql.yml:13-14`) | Sin GitHub no se integra ni se despliega nada nuevo. La aplicación ya desplegada sigue funcionando |
| INT-002 | Fuentes normativas | Documentos consultados a mano y registrados en `referencies/` | Fuera de la ejecución | — | No afecta a la ejecución. Una fuente obsoleta es el riesgo R-006 |
| INT-003 | Sliplane | Construcción desde GitHub con Railpack; servicio HTTP; salud en `/salut` | En cada despliegue y mientras el servicio está en marcha | Cuenta del administrador (USR-008); las variables con la credencial se guardan en la plataforma | Si falla la construcción (un test en rojo, por ejemplo), no se publica la versión nueva y sigue la anterior (`tests/test_desplegament.py:42`). Si cae el servicio, la aplicación no está disponible: no hay alternativa (RTO de un día laborable, resumen §13) |
| INT-004 | Pyodide | HTTPS; un archivo `tar.bz2` verificado por tamaño y SHA-256, y cada fichero extraído también (`portal/obte_pyodide.py:65-83`) | Solo en la construcción | Ninguna | La orden termina con código 2 y no se construye (`portal/obte_pyodide.py:128-144`). **No hay reintento ni tiempo máximo en la descarga** (no encontrado en el código): un fallo de red hace fallar la construcción y se relanza a mano. Alternativa sin red: `--arxiu` con un archivo ya descargado |

## 7. Flujos críticos

### 7.1. Tramitar un expediente en el navegador (RF-026, RF-027)

```mermaid
sequenceDiagram
  participant P as Página (navegador)
  participant W as Hilo del motor (Pyodide)
  participant S as Servidor
  participant C as Carpetas
  P->>S: GET /motor/index.html, /dades/expedient.js
  S->>C: lee todos los ficheros de la lista
  S-->>P: estado del expediente (cedial-carpetes-1.0)
  P->>S: GET /motor/paquet.json y ficheros del motor
  P->>W: prepara (verifica cada huella)
  P->>W: avalua(módulo, entrada con antecedentes)
  W-->>P: resultat.json, informe.md, líneas de salida
  P->>P: comprueba que el resultado corresponde a la entrada
  P->>S: PUT /dades/M07/entrada.json, resultat.json, informe.md, resum.txt
  S->>C: escribe cada fichero entero o no lo toca
  S-->>P: 200 «desat»
```

- La página solo acepta un resultado cuya `entrada_sha256` coincide con la entrada evaluada (`motor/expedient.js:71-84`).
- Cada cambio se envía fichero a fichero y en orden (`motor/expedient.js:207-255`).
- Al reevaluar un módulo, los que dependían de su resultado quedan marcados como desfasados (`motor/expedient.js:291-327`).

### 7.2. Integridad de un cálculo (RF-025, RN-005, RN-013)

1. El módulo carga su paquete de reglas y compara cada fichero con el `lock`; si no coincide, `PackageError` y no hay resultado (`motor_cedial/m05.py:105-125`).
2. Si la entrada declara un antecedente, el motor lo recalcula y rechaza una huella que no coincide (RN-013).
3. El resultado lleva `entrada_sha256`, `paquet_sha256` y `motor_sha256` (`motor_cedial/m00.py:50`).
4. La línea de órdenes no sobrescribe una carpeta de salida (`motor_cedial/__main__.py:154`) y termina con código 2 ante una entrada inválida (`motor_cedial/__main__.py:162-164`).

### 7.3. Construcción y despliegue (RF-024, RF-028)

`railpack.json:10-15`: obtener y verificar Pyodide → ejecutar la batería completa → construir `_site`. El servidor lee el sitio a memoria al arrancar (`portal/serveix.py:133-151`) y no arranca, con código 2, si falta el sitio, si solo hay una de las dos variables de acceso o si no puede escribir en la carpeta de datos (`portal/serveix.py:415-437`; `tests/test_desplegament.py:565`, `:585`, `:603`).

## 8. Autenticación y autorización

| Aspecto | Diseño | Fuente |
|---|---|---|
| Autenticación | Opcional. Con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, autenticación básica HTTP con una única credencial compartida; sin ellas, acceso abierto a quien tenga la dirección. Si solo está una de las dos variables, el servidor no arranca | `portal/serveix.py:223-233`; `tests/test_desplegament.py:585` |
| Comparación | En tiempo constante (`hmac.compare_digest`) | `portal/serveix.py:304-309` |
| Qué queda protegido | Todo (sitio y carpetas) salvo `/salut` | `portal/serveix.py:313-314`, `:372-373`; `tests/test_desplegament.py:244`, `:508` |
| Autorización | No hay perfiles ni permisos: quien entra puede leer, cambiar y vaciar el expediente. La lista cerrada limita **qué** se puede escribir, no **quién** | `portal/serveix.py:172-177`; ADR-006 |
| Transporte | HTTPS en la plataforma. La autenticación básica viaja en cada petición: sin HTTPS la credencial quedaría expuesta | INT-003; a verificar en `T-F09-05` |
| Sesiones | No hay sesiones, cookies ni tokens: el navegador reenvía la credencial | `portal/serveix.py:296-309` |
| Fuerza bruta | **A construir** en `T-003`: tras 10 autenticaciones fallidas en 5 minutos desde una dirección, `429` | `docs/specs/api/README.md` §6 |
| Órdenes de operación | La credencial se pasa por las variables `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, nunca en la línea de órdenes | RF-031; **a construir** en `T-004` y `T-005` |

Es un control de acceso de entorno de validación con datos ficticios. No cumple el control de acceso por roles del Estándar §7.2 y no sirve para datos reales (ADR-006; S-001).

## 9. Resiliencia

| Aspecto | Diseño | Estado |
|---|---|---|
| Dependencias críticas en ejecución | El proceso y la carpeta de datos. Ninguna llamada saliente | Existente (`portal/serveix.py:25`) |
| Tiempo máximo en el servidor | **No encontrado en el código:** `Peticio` no fija tiempo máximo por conexión, de modo que un cliente lento puede retener un hilo. El proxy de la plataforma está delante, con un tiempo máximo que no se ha verificado. Amenaza A-09 del modelo de amenazas; se propone fijar `timeout = 30` s en `Peticio` | **A construir** en `T-003` |
| Tiempo máximo en el navegador | Una evaluación de más de 120 s se detiene y el hilo se descarta; el siguiente «prepara» crea uno nuevo | Existente (`motor/expedient.js:25`, `:471`, `:414-419`) |
| Reintentos | El navegador no reintenta un guardado fallido: la sesión de la página continúa, el fallo se muestra y la persona decide (`motor/expedient.js:175-195`, `:207-222`). El motor se puede volver a cargar con un botón (`motor/index.html:98`, `:608`) | Existente |
| Idempotencia | `PUT` sustituye el fichero entero y `DELETE` quita o vacía: repetir la misma petición deja el mismo estado. No hay operaciones que acumulen | Existente (`portal/serveix.py:186-201`) |
| Atomicidad | Escritura a un fichero provisional y sustitución con `os.replace`, bajo un cerrojo: nunca queda un fichero a medias | Existente (`portal/serveix.py:186-191`; RNF-010) |
| Cortacircuitos | `N/A`: no hay llamadas a otros servicios que cortar | — |
| Degradación | Sin servidor de carpetas (sitio servido por otro servidor), las páginas guardan el expediente en la pestaña (`motor/expedient.js:260-282`; `portal/construeix.py:82-86`). Sin motor (`--sense-motor`), el sitio ofrece el circuito con la línea de órdenes (`portal/construeix.py:245-276`). Si la carpeta de datos deja de poder escribirse, las lecturas siguen y las escrituras responden 500; `/salut` pasará a responder 503 | Existente; el 503, **a construir** en `T-F04-03` |
| Sobrecarga | Tope de 1 MiB por fichero (`portal/serveix.py:70`). Límite de peticiones por cliente | Existente; el límite, **a construir** en `T-003` |
| Arranque | Falla pronto y con código 2 si la configuración no es válida | Existente (`portal/serveix.py:415-437`) |
| Recuperación | RTO de un día laborable; RPO sin máximo (datos ficticios, regenerables). Copia y restauración del expediente | Resumen §13; **a construir** en `T-004`; procedimiento en `T-F09-04` |

## 10. Escalabilidad y capacidad

Volumen previsto (resumen §3.2): hasta 10 personas, 5 a la vez, 20 evaluaciones completas al día, en horario laboral.

| Recurso | Carga prevista | Capacidad del diseño | Límite conocido |
|---|---|---|---|
| Cálculo | 20 expedientes × 19 módulos al día | Se ejecuta en el navegador de cada persona: no consume servidor | El equipo de cada persona (RNF-001: ≤ 120 s el expediente completo) |
| Peticiones al servidor | Una evaluación completa guarda 4 ficheros por módulo: 76 escrituras, más las lecturas del sitio. Con 5 personas a la vez, del orden de decenas de peticiones por minuto | Un hilo por petición (`portal/serveix.py:400-408`); el sitio se sirve desde memoria con `ETag` y gzip (`portal/serveix.py:328-342`) | RNF-001 y RNF-003: p95 ≤ 500 ms y 0 errores con 20 clientes concurrentes. **Sin medir**: se mide en `T-007` |
| Estado del expediente | `GET /dades/expedient.js` lee todos los ficheros en cada petición (`portal/serveix.py:203-220`) | Como máximo 79 ficheros de 1 MiB: 79 MiB en el peor caso teórico; un expediente sintético real es mucho menor. **Tamaño real sin medir** | Es la operación más cara del servidor; se mide en `T-007` |
| Disco | 79 ficheros de texto más la auditoría (un registro de unos cientos de bytes por escritura) | Un volumen pequeño | La auditoría no rota: crece mientras dure la validación (`docs/specs/observabilidad.md` §7) |
| Instancias | Una | El cerrojo, las métricas y el límite de peticiones son del proceso | No se escala a varias instancias (RNF-003; fuera del alcance) |

Estrategia: escalado vertical dentro del plan de Sliplane si la prueba de carga lo pide; el escalado horizontal exigiría sacar el expediente del proceso (otra arquitectura, otro ADR).

## 11. Stack tecnológico

| Capa | Tecnología | Versión | Restricción del resumen (§12) |
|---|---|---|---|
| Motor y servidor | Python, solo biblioteca estándar | 3.9 o posterior; 3.12 en el despliegue (`railpack.json:4-7`); 3.9 y 3.12 en el CI (`.github/workflows/tests.yml:22-26`) | «Python 3.9 o posterior con solo la biblioteca estándar, también el servidor» |
| Motor en el navegador | Pyodide | 314.0.8 (Python 3.14.2), MPL-2.0 (`portal/pyodide.lock.json`) | «Pyodide 314.0.8 … servido desde el propio sitio» |
| Interfaz | HTML, CSS y JavaScript sin dependencias | Navegadores: las dos últimas versiones de Chrome y Edge (RNF-007) | «HTML y JavaScript sin dependencias» |
| Pruebas | `unittest`; `node` para ejecutar el JavaScript | node 24 | «`node` solo para ejecutar tests» |
| Calidad | `ruff`, `mypy`, `coverage`, `pylint`, `pip-audit`; gitleaks, CodeQL, OWASP ZAP en el CI | Fijadas en `requirements-dev.txt` | «solo en el CI y en local, nunca en ejecución» (ADR-007) |
| Despliegue | Railpack en Sliplane; GitHub Actions | `railpack.json` | «Sliplane … sin `Dockerfile`» (ADR-003) |
| Persistencia | Ficheros de texto en un volumen | — | Sin base de datos (ADR-006) |

## 12. Qué es base y qué es incremento

| Pieza | Dónde se construye o se verifica |
|---|---|
| Estructura, dependencias de desarrollo, linter, tipos, cobertura, línea base del motor, SBOM | Base: `T-F04-01`, `T-F04-02` (hechas, en revisión) |
| Log JSON, `correlation_id` y `trace_id`, códigos de error, salud ampliada | Base: `T-F04-03` (en curso) |
| Integración continua | Base: `T-F04-04` |
| RF-001 … RF-028 (todo lo ya construido) | Incremento I01: se audita y se verifica, no se reescribe (ADR-001) |
| Métricas, auditoría, límite de peticiones (RF-029) | Incremento I01: `T-001`, `T-002`, `T-003` |
| Copia y restauración (RF-030) | Incremento I01: `T-004` |
| Prueba de humo (RF-031) | Incremento I01: `T-005` |
| Accesibilidad, rendimiento y cobertura del motor (RNF-006, RNF-001, RNF-008) | Incremento I01: `T-006`, `T-007`, `T-008` |
| Despliegue del entorno, vigilancia, runbooks | Fases 9 y 10 |

## 13. Decisiones de arquitectura (ADR)

Todas en estado «propuesto, pendiente de aprobación del responsable técnico».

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

Las decisiones de diseño regulador del motor (qué regla aplica y por qué) están en `disseny/decisions/`, con formato propio y anteriores a Kodex: no son decisiones de arquitectura del software y no se convierten en ADR.

## 14. Documentos relacionados

- Modelo de datos: `docs/specs/modelo_datos.md`
- API: `docs/specs/api/openapi.yaml`, `docs/specs/api/README.md`
- Amenazas: `docs/specs/seguridad/modelo_amenazas.md`
- Observabilidad: `docs/specs/observabilidad.md`
- Pruebas: `docs/specs/estrategia_testing.md`
- Incrementos: `docs/specs/mapa_incrementos.md`
