# Arquitectura — Avaluador CEDIAL (tal como está construida)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (tarea `T-F08-04`, control `CT-61`).
> **Qué describe:** el código congelado, commit **`5c089f8`** (último cambio de código: `44207d0`). Toda cita `ruta:líneas` es `@ 5c089f8`. Las diferencias con `docs/specs/arquitectura.md` (leído con `git show 1e9e8da:docs/specs/arquitectura.md`) están en el §10.
> **Cambios de esta ejecución (nueva ejecución de `T-F08-04`, TP-1 de `docs/auditorias/T-F08-05.md`):** solo el §5 (su último punto y el del volumen), el §10 y el §11, rehechos contra la spec y el código de `1e9e8da`, y esta nota. El resto no se ha tocado y sigue siendo `@ 5c089f8`; el §2 tiene un defecto conocido (A-09, §10) que no se corrige aquí. **Ejecución siguiente:** corrige ese defecto del §2 y nada más.
> **Qué no dice:** nada de lo que sigue está desplegado ni se ha probado en GitHub Actions o en Sliplane: la rama `kodex/arranque-y-cierre` no se ha subido. El despliegue se describe desde `railpack.json` y los flujos de trabajo, no desde un entorno que funcione (`PENDING`, fase 9).
> **Lo no encontrado** se escribe «No encontrado en el código ni en specs».

## 1. Resumen

Una aplicación web completa sin base de datos. Hay dos mitades:

- **El navegador** carga páginas HTML/CSS/JavaScript sin framework. El motor de reglas (`motor_cedial/`, Python con solo biblioteca estándar, módulos M00-M18) se ejecuta allí con Pyodide 314.0.8 (Python 3.14.2) dentro de un hilo de trabajo, y produce lo mismo que `python -m motor_cedial` (RN-015, OKR-02).
- **El servidor** (`portal/serveix.py`, biblioteca estándar) sirve el sitio construido y guarda el expediente como ficheros en una lista cerrada de carpetas. No calcula nada y no importa `motor_cedial` (ADR-005).

Se construye con `portal/construeix.py` y se despliega con Railpack sobre Sliplane, sin Dockerfile (ADR-003). Un único entorno previsto: el «entorno de validación con datos ficticios» (ADR-009). Las reglas están pendientes de aprobación.

## 2. Diagrama de contexto

```mermaid
flowchart LR
  P["Personas con credencial compartida<br/>(USR-001…USR-010)"] -->|HTTP, navegador| S["Avaluador CEDIAL<br/>(un servicio)"]
  A["Administrador del despliegue<br/>(USR-008)"] -->|"Sliplane, variables, volumen"| S
  A -->|"python portal/copia.py · fum.py · auditoria.py"| S
  GH["GitHub (repositorio y Actions)"] -->|"código, Railpack"| SL["Sliplane (construye y ejecuta)"]
  SL --> S
  PY["Pyodide 314.0.8 (archivo con huella)"] -->|"obte_pyodide.py, en la construcción"| S
  S -.->|"no llama a ningún otro servicio"| X[("—")]
```

Integraciones externas (resumen §8). Ninguna se hace en tiempo de ejecución desde el servidor ni desde el navegador (`connect-src 'self'`, `portal/serveix.py:146`).

| ID | Qué es | Dónde está en el código | Comprobación |
|---|---|---|---|
| INT-004 | Pyodide, obtenido al construir | `portal/obte_pyodide.py:128-144`, huellas de `portal/pyodide.lock.json`; `railpack.json` (paso de construcción) | Tamaño y SHA-256 del archivo y de cada fichero; sin URL en ejecución |
| INT-003 | Sliplane construye desde GitHub con Railpack | `railpack.json` (`provider python`, versiones, `startCommand`) | No verificado: nada desplegado |
| INT-001 | GitHub: repositorio y Actions | `.github/workflows/` (5 ficheros, §8) | No ejecutado |
| — (parte de INT-003; el resumen no le da identificador) | Intermediario de la plataforma delante del servidor | `/salut` sin credencial (`portal/serveix.py:1019-1024`); `PORT` (`:708-714`); la dirección de cliente que ve el proceso | No verificado; ver `docs/generada/api.md` §2.5 |
| INT-002 | Fuentes normativas, consultadas a mano y registradas en `referencies/` | No está en el código: `referencies/` (`docs/specs/arquitectura.md:205`) | Fuera de la ejecución |

## 3. Componentes

```mermaid
flowchart TB
  subgraph Navegador
    PG["Páginas: portal, formulari, revisor,<br/>pipeline, motor, demo"]
    EXP["motor/expedient.js<br/>(sesión y cliente de las carpetas)"]
    PONT["motor/pont.js<br/>(barra del circuito, puente formulario/revisor)"]
    W["motor/treballador.mjs (Web Worker)"]
    EX["motor/executor.mjs"]
    PYO["Pyodide + motor_cedial/ (M00-M18)"]
    PG --> EXP
    PG --> PONT
    EXP -->|"mensajes"| W
    W --> EX --> PYO
  end
  subgraph Servidor["Servidor (portal/serveix.py)"]
    PET["Peticio (HTTP)"]
    LL["Entrada · Limit · Registre · Metriques"]
    MAG["Magatzem (carpetes)"]
    AUD["portal/auditoria.py"]
    SITE["Sitio en memoria (_site)"]
    PET --> LL
    PET --> SITE
    PET --> MAG
    PET --> AUD
  end
  DISK[("Carpeta de datos<br/>formulari/ revisio/ M00…M18/ .auditoria/")]
  MAG --> DISK
  AUD --> DISK
  EXP -->|"PUT/DELETE/GET /dades/…"| PET
  PG -->|"GET sitio, motor, paquet, pyodide"| PET
  CP["portal/copia.py"] -->|"API HTTP o carpeta"| PET
  CP -.-> DISK
  FUM["portal/fum.py"] -->|"HTTP"| PET
```

| Componente | Responsabilidad | Código |
|---|---|---|
| Portal y páginas | Circuito de uso y acceso a cada herramienta | `index.html`, `formulari/index.html`, `revisor/index.html`, `pipeline/index.html`, `motor/index.html`, `demo/index.html` |
| Motor | 19 módulos deterministas, sin red; resultado con huellas de reproducción | `motor_cedial/` (M00-M18, `paquet-mNN.lock.json`, `__main__.py`) |
| Motor en el navegador | Monta Pyodide, comprueba huellas, ejecuta `main` de `__main__.py` | `motor/treballador.mjs:29-43`, `motor/executor.mjs:64-130` |
| Sesión del expediente | Guarda lo evaluado, antecedentes y estados; habla con el servidor | `motor/expedient.js` |
| Puente | Barra del circuito, formulario → revisor, revisor → evaluar | `motor/pont.js` |
| Revisor | Hechos, evidencias, dependencias (`antecedents.js`) | `revisor/` |
| Servidor | Sitio, expediente, límites, registro, métricas, auditoría | `portal/serveix.py` |
| Auditoría | Cadena de registros con huellas | `portal/auditoria.py` |
| Copia | Guardar, comprobar y restaurar el expediente | `portal/copia.py` |
| Prueba de humo | 9 comprobaciones sobre un despliegue | `portal/fum.py:62-72` |
| Construcción | Genera `_site/` con motor, paquete e intérprete | `portal/construeix.py:213-242` |
| Pyodide | Obtiene y verifica el intérprete | `portal/obte_pyodide.py` |
| Calidad | `scripts/qualitat.py` y herramientas de desarrollo | `scripts/qualitat.py`, `requirements-dev.txt` |

Dependencias entre capas: el servidor y el motor no se importan entre sí; los dos comparten solo ficheros (los de `_site/motor/paquet/` son copias de `motor_cedial/`, `portal/construeix.py:75-90`). Comprobado: 30 ficheros `.py` de `portal/`, `motor_cedial/` y `revisor/` no importan nada fuera de la biblioteca estándar y del propio proyecto (ADR-007).

## 4. Pila tecnológica

| Capa | Tecnología | Fuente |
|---|---|---|
| Páginas | HTML, CSS y JavaScript sin framework ni compilación | `AGENTS.md` §2; ADR-007, ADR-010 |
| Motor | Python, biblioteca estándar; 3.9 o posterior en local, 3.14.2 en Pyodide | `AGENTS.md` §2; `portal/pyodide.lock.json` |
| Intérprete del navegador | Pyodide 314.0.8 (MPL-2.0), con huellas | `portal/pyodide.lock.json` |
| Servidor | `http.server.ThreadingHTTPServer`, un hilo por conexión, cola de 128 | `portal/serveix.py:1161-1190` |
| Datos | Ficheros de texto en carpetas; sin base de datos | ADR-006 |
| Construcción y despliegue | Railpack (Python 3.12, Node 24) en Sliplane; sin Dockerfile | `railpack.json`; ADR-003 |
| Pruebas | `unittest`; Node ejecuta el JavaScript y el motor dentro de Pyodide | `AGENTS.md` §2 |
| Calidad | `ruff`, `mypy`, `coverage`, `pylint`, `pip-audit` con huellas | `requirements-dev.txt` |
| CI | GitHub Actions | §8 |

Pruebas: 545 pruebas en verde en `44207d0` y `scripts/qualitat.py` todo en verde (cobertura global 95,0 %, `portal/serveix.py` 98,1 %), cifras del encargo de esta tarea, no vueltas a medir aquí.

## 5. Vista de despliegue

```mermaid
flowchart LR
  DEV["Repositorio GitHub"] -->|"push a la rama principal"| SLB["Sliplane: construcción con Railpack"]
  subgraph Construcción
    B1["python portal/obte_pyodide.py"] --> B2["Batería de pruebas (CEDIAL_EXIGEIX_PYODIDE=1)"] --> B3["python portal/construeix.py --sortida _site"]
  end
  SLB --> B1
  B3 --> RUN["Contenedor Sliplane:<br/>python portal/serveix.py --adreca 0.0.0.0"]
  VOL[("Volumen: carpeta de datos (CEDIAL_DADES)")] --- RUN
  RUN -->|"PORT"| NET["Intermediario HTTPS de Sliplane"] --> USR["Navegador"]
```

- `railpack.json`: `provider python`, Python 3.12, Node 24; pasos de construcción `python portal/obte_pyodide.py`, la batería con `CEDIAL_EXIGEIX_PYODIDE=1` y `python portal/construeix.py --sortida _site`; `startCommand` `python portal/serveix.py --adreca 0.0.0.0`. Si la batería falla, no hay despliegue (ADR-003).
- Sin volumen, el expediente y la auditoría se pierden en cada despliegue (`.env.example:16-18`). Comprobar que el volumen existe: plantilla de evidencia en `docs/generada/evidencia_staging.md:28`, en `PENDING` (`T-F09-05`).
- Variables: `docs/generada/modelo_datos.md` §9 y `.env.example`. No hay secretos en el repositorio.
- Entornos: uno solo previsto (ADR-009). No hay producción.
- El servidor se niega a arrancar si no puede escribir en la carpeta de datos, o si la cadena de auditoría está rota (`portal/serveix.py:1217-1221`).
- Rollback, reinicio y recuperación: copia y restauración con `portal/copia.py`. El procedimiento está en documentos generados: `docs/generada/rollback.md` (cuándo decidirlo, qué se restaura, procedimiento técnico en su §5; `T-F09-03`), `docs/generada/backups_y_restauracion.md` (`T-F09-04`), `docs/generada/manual_operacion.md` §6 (recuperación de un contenedor caído) y `docs/generada/runbooks/`. Ninguno se ha probado en un despliegue: no lo hay (`docs/generada/rollback.md:8` → «Nunca se ha desplegado»). `Q-118` queda respondida por estos hechos.

## 6. Flujos críticos

### 6.1. Evaluar un módulo en el navegador (RF-026, RN-015)

```mermaid
sequenceDiagram
  participant U as Persona
  participant P as Página (expedient.js)
  participant W as Hilo (treballador.mjs)
  participant S as Servidor
  U->>P: Evalúa M0x (o «Avalua tots…»)
  P->>W: avalua {modul, entrada}
  W->>S: GET motor/paquet.json, paquet/*, pyodide/* (una vez)
  W->>W: comprueba huellas, monta Pyodide, ejecuta main()
  W-->>P: resultat {codi, stdout, fitxers}
  P->>P: comprueba que el resultado es el de su entrada
  P->>S: PUT /dades/Mnn/entrada.json, resultat.json, informe.md, resum.txt
  S->>S: auditoría, escritura atómica
  S-->>P: 200 desat
```

| Paso | Dónde |
|---|---|
| Cola de evaluaciones y tiempo máximo de 120 s | `motor/expedient.js:25`, `:413-477` |
| Entrada máxima 5 MiB, montaje con huellas, `main` de `__main__.py` | `motor/executor.mjs:10`, `:64-130` |
| Hilo: mensajes `prepara`/`avalua` | `motor/treballador.mjs:29-43` |
| Un resultado se acepta solo si lo calculó el motor para esa entrada (huella canónica) | `motor/expedient.js:71-84` |
| Envío fichero a fichero, en orden, solo lo que cambia | `motor/expedient.js:175-231` |

### 6.2. Guardar, compartir y vigencia del expediente (RF-027, RN-013, RN-014)

La página recoge el estado inicial con `GET /dades/expedient.js` y lo envía con `PUT`/`DELETE` (`motor/expedient.js:260-282`). El estado de cada módulo (`avaluat`, `desfasat`, `a_punt`, `falten`) se calcula con la tabla de antecedentes de `revisor/antecedents.js:7` (`motor/expedient.js:286-327`).

### 6.3. Formulario → revisor → módulos (RF-021, RF-022)

El formulario exporta `formulari.json` (`format: cedial-formulari-preparacio-1.0`, `formulari/index.html:440`) y «Continua al revisor» lo envía al expediente con la marca `pendent-de-revisio.txt` (`motor/pont.js:111-118`); el revisor lo recoge, quita la marca y guarda `revisio/revisio.json` a los 1,5 s de cada cambio (`motor/pont.js:226-232`, `:405-413`). Desde el revisor se evalúan M04, M05 y M06 y se monta la entrada de M06 desde M05 (RN-013).

### 6.4. Autenticar y limitar

Orden en el servidor: lectura del cuerpo, 405 de `/salut` y `/metriques`, credencial (`Basic`, tiempo constante), límite de escrituras, ruta, validación, auditoría y escritura (`portal/serveix.py:1097-1158`; detalle en `docs/generada/api.md` §3.5). Intentos erróneos: 10 cada 300 s por dirección.

### 6.5. Auditar (RF-029)

Cada `PUT`/`DELETE` anota un registro encadenado por SHA-256 antes de actuar; si no puede anotarlo, no actúa (`AUD-500`). Verifica `python portal/auditoria.py verifica <carpeta>`. Cada registro también va al registro del servicio con `audit: true` (`portal/serveix.py:953-972`).

### 6.6. Construir el sitio

`construeix` copia las páginas listadas en `PUBLICAT` (`portal/construeix.py:44-61`), el motor (`MOTOR_PAGINA`, `PONT`, `AFEGITS`, `:65-90`), prepara `motor/paquet.json` con la huella de cada fichero y copia Pyodide verificado (`lloc_motor`, `:139-163`), genera `demo/` ejecutando el motor sobre un expediente sintético (`fitxers_demo`, `:166-192`), y escribe `_site/`. `--sense-motor` omite el motor y el intérprete.

### 6.7. Operación

Métricas (`/metriques`), salud (`/salut`), registro JSON por petición y auditoría; copia y restauración (`portal/copia.py`); prueba de humo `portal/fum.py` (9 comprobaciones; 0 si ninguna falla, 1 si alguna, 2 si está mal invocada), que también lanza a mano el flujo `Verifica el desplegament`.

## 7. Resiliencia y seguridad (lo implementado)

| Tema | Implementación | Fuente |
|---|---|---|
| Escritura sin corrupción | Provisional + `os.replace` bajo cerrojo | `portal/serveix.py:632-644` |
| Acción sin rastro | No se hace si no se puede auditar | `portal/serveix.py:1134-1145` |
| Abuso | 300 escrituras/min y 10 intentos/300 s por dirección, en memoria | `portal/serveix.py:208-211` |
| Peticiones lentas | 30 s por petición completa | `portal/serveix.py:214`, `:737-764` |
| Cabeceras y CSP | `default-src 'self'`; sin conexiones externas | `portal/serveix.py:140-162` |
| Reintentos | `copia.py` repite un `429` hasta 5 veces | `portal/copia.py:99-100` |
| Evaluación atascada | A los 120 s se descarta el hilo y se crea otro | `motor/expedient.js:471` |
| Integridad del motor | Huella de cada fichero del paquete y del intérprete antes de ejecutar | `motor/executor.mjs:64-99` |
| Instancia única | El estado de límites y métricas es de un proceso | RNF-003 |

Sin autorización por usuario: una sola credencial compartida (ADR-006). Sin cifrado en reposo del expediente (No encontrado). El modelo de amenazas está en `docs/specs/`.

## 8. Integración y entrega continuas

Cinco flujos en `.github/workflows/`, sin ejecutar en GitHub:

| Fichero | Nombre | Qué hace |
|---|---|---|
| `tests.yml` | Proves | Batería de pruebas |
| `qualitat.yml` | Qualitat | Trabajos de calidad, de secretos y de servicio con ZAP |
| `codeql.yml` | CodeQL | Análisis de seguridad |
| `portal.yml` | Portal | Construye el sitio, lo publica en GitHub Pages si está activado, y atestigua su procedencia |
| `desplegament.yml` | Verifica el desplegament | `workflow_dispatch`: lanza `portal/fum.py` contra el despliegue |

## 9. ADR: estado y cumplimiento

Todos los ADR están «Propuesto, pendiente de aprobación» (`docs/specs/adr/`). La columna de cumplimiento dice si el código se ajusta a lo que el ADR propone.

| ADR | Decisión | Estado | ¿Lo cumple el código? | Evidencia |
|---|---|---|---|---|
| 001 | Proceso Kodex y revisión de las especificaciones | Propuesto | No verificable desde el código | — |
| 002 | Conservar la estructura del repositorio | Propuesto | Sí | `AGENTS.md` §17; carpetas `motor_cedial/`, `disseny/` intactas |
| 003 | Despliegue con Railpack, sin Dockerfile | Propuesto | Sí en el repositorio; despliegue sin verificar | Ningún Dockerfile ni compose fuera de `docs/`; `railpack.json` |
| 004 | El texto del motor no se toca | Propuesto | Sí | Último commit que toca `motor_cedial/*.py`: `646882d`; línea base de complejidad en `qualitat.py` |
| 005 | El servidor no calcula | Propuesto | Sí | 0 apariciones de `motor_cedial` en `portal/serveix.py` |
| 006 | Expediente en carpetas, una credencial compartida | Propuesto | Sí | `portal/serveix.py:109-115`, `:690-700` |
| 007 | Solo biblioteca estándar | Propuesto | Sí | 0 importaciones ajenas en 30 ficheros `.py` de `portal/`, `motor_cedial/` y `revisor/` |
| 008 | Observabilidad sin plataforma externa | Propuesto | Sí | Registro JSON, `/metriques`, `/salut`, auditoría; `traceparent` solo se lee, no se emite |
| 009 | Un único entorno de validación con datos ficticios | Propuesto | Parcial | Un solo `railpack.json`; entorno no desplegado |
| 010 | JavaScript sin compilación, comprobado con Node | Propuesto | Sí | `qualitat.py js` revisa 19 ficheros |

## 10. Diferencias con `docs/specs/arquitectura.md` @ `1e9e8da`

> **Sección rehecha en la nueva ejecución de `T-F08-04` (TP-1 de `docs/auditorias/T-F08-05.md` §6).** La versión anterior comparaba con la spec de `5c089f8`, antes de su reescritura. Esta compara con `git show 1e9e8da:docs/specs/arquitectura.md`. El código y los flujos de trabajo citados son los mismos en `5c089f8` y en `1e9e8da` (`git diff 5c089f8 1e9e8da -- portal/serveix.py portal/copia.py portal/fum.py portal/construeix.py motor .github railpack.json` no devuelve nada). Todas son propuestas a la persona que decide.

### 10.1. Diferencias que siguen

| N.º | Spec (`@ 1e9e8da`) | Código o documento (`@ 1e9e8da`) | Efecto | Pregunta |
|---|---|---|---|---|
| A-06 | `docs/specs/arquitectura.md:157` → «Actions: Proves · Qualitat · CodeQL · Portal»; ninguna spec de arquitectura, de ADR ni de incremento nombra GitHub Pages (`git grep -i pages 1e9e8da -- docs/specs/adr docs/specs/arquitectura.md docs/specs/incrementos`: 0 coincidencias) | `.github/workflows/portal.yml:85-100` → «Publica a GitHub Pages» (`actions/deploy-pages`), solo si Pages está activado con origen «GitHub Actions»; atestigua además la procedencia del sitio | Hay un segundo destino público del sitio que el diseño no recoge y que ADR-009 (un único entorno desplegado) no prevé | `Q-207` |
| A-09 | `docs/specs/arquitectura.md:204-207` → «INT-001 \| GitHub: repositorio y Actions», INT-002 fuentes normativas, INT-003 Sliplane, INT-004 Pyodide; son los del resumen (`docs/RESUMEN_PROYECTO.md:314-317`) | `docs/generada/arquitectura.md:34-37` (§2 de este documento) → «INT-001 \| Pyodide, obtenido al construir»: numera INT-001 Pyodide, INT-002 Sliplane, INT-003 GitHub Actions e INT-004 un intermediario que el resumen no tiene | Los identificadores del §2 no son los del resumen; los identificadores no se reutilizan ni se renumeran (`docs/RESUMEN_PROYECTO.md:21`). **Corregida** en la ejecución de las 02:53 de `T-F08-04` (sobre `dcd9d42`): el §2 usa los identificadores del resumen, en su orden de la tabla de este documento, y el intermediario queda sin identificador propio, dentro de INT-003 | — |

### 10.2. Diferencias de la versión anterior que ya no existen

- **A-01** («a construir»): `git grep -i "a construir" 1e9e8da -- docs/specs/arquitectura.md` devuelve 0 coincidencias; la spec inventaría `Registre`, `Metriques`, `Auditoria`, `Limit`, copia y prueba de humo con su tarea (`docs/specs/arquitectura.md:143-148`).
- **A-02** (tiempo por conexión): `docs/specs/arquitectura.md:268` → «30 s para recibir la petición entera».
- **A-03** (338 pruebas): la spec ya no da cifra de pruebas (0 coincidencias de «338», «545» y «546»). La cifra de 545 pruebas del §4 de este documento es otra cosa: la matriz cuenta 545 y hay 546 (`docs/auditorias/T-F08-05.md` N-3; `Q-201`; la resuelve `T-F11-01`). No se ha tocado.
- **A-04** (cuatro flujos de trabajo): `docs/specs/arquitectura.md:157` → «+ Verifica el desplegament (manual)»; `:204` → «cinco workflows YAML».
- **A-05** (`request_queue_size`): `docs/specs/arquitectura.md:137` → «cola de escucha de 128» y `:269`.
- **A-07** (`copia.py` sin reintentos): `docs/specs/arquitectura.md:271` → «La copia reintenta un `429` hasta cinco veces».
- **A-08** (citas de línea): un guion comprobó 304 citas con símbolo de `docs/specs/arquitectura.md`, `docs/specs/modelo_datos.md` y `docs/specs/api/` contra `1e9e8da`: 0 fallos. Otras 56 no llevan símbolo y no se comprobaron.

La spec tiene ahora su propio diagrama de despliegue (`docs/specs/arquitectura.md:151-184`); lo que decía el §11 de este documento, que no existía, ya no es cierto. Detalle de la comparación en el §5.1 del log de esta ejecución (`docs/logs/T-F08-04_20261215-0251.md`).

### 10.3. Coincide con el código

Sitio en memoria, una sola instancia, expediente en lista cerrada, motor en el navegador, ningún Dockerfile, métricas de `docs/specs/observabilidad.md`, Python 3.12 y Node 24 en Railpack, las ocho variables de entorno y los diez ADR «propuestos».

## 11. No encontrado en el código ni en specs

- Verificación del despliegue (intermediario, dirección de cliente, volumen, tiempo de respuesta): no hay despliegue. Existe la plantilla de evidencia, con todo en `PENDING` (`docs/generada/evidencia_staging.md:28` → «Volumen montado y valor de `CEDIAL_DADES`»).
- Rendimiento medido en el entorno desplegado. Lo medido es local (`docs/generada/informe_rendimiento.md:8` → «Es una medida local en Windows»; `T-007`, `docs/logs/T-007_20261214-2332.md`).
- Prueba del procedimiento de rollback y de recuperación en un despliegue: el procedimiento está escrito (`docs/generada/rollback.md`, §5) pero nunca se ha desplegado, así que nunca se ha ensayado (`docs/generada/rollback.md:8` → «Nunca se ha desplegado»).
- Cifrado en reposo.

## 12. Estado propuesto

`CT-61` (arquitectura): `PENDING` con «Propuesto `PASS`»: contexto, componentes y despliegue salen de lo implementado, cada integración y flujo crítico está localizado en el código, los ADR llevan estado y cumplimiento, y las discordancias están listadas. Lo aprueba el responsable técnico; el despliegue queda sin verificar.
