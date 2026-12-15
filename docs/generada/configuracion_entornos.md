# Configuración de entornos — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-02`, petición `P-001`).
> **Código descrito:** commit `5c089f8` (último cambio de código: `44207d0`). Toda cita es `ruta:líneas @ 5c089f8`.
> Sustituye al documento del 2026-12-06 (commit `0e73312`), que describía el repositorio anterior.
> **Vocabulario:** el único entorno desplegado es el «entorno de validación con datos ficticios» (ADR-009, resumen §12). No hay producción. Las reglas del motor están pendientes de aprobación.
> **Actualización de `T-021` (`P-002`, 2026-12-15):** el entorno de validación ya existe en Sliplane (`docs/generada/despliegue.md`, nota de cabecera) y va **sin contraseña y sin volumen**, por decisión del responsable: «No pondremos contraseña ni disco persistente.» (`ramsestein`, 2026-12-15; `docs/peticiones/P-002_20261215-0501.md` §6). Lo que este documento propone para él (credencial definida y volumen para `CEDIAL_DADES`, §1 y §2) queda como configuración posible, no como la vigente.

## 1. Entornos

| Entorno | ¿Existe? | Dónde y cómo | Datos | Fuente |
|---|---|---|---|---|
| Local | Sí | `python portal/construeix.py` y `python portal/serveix.py` (http://127.0.0.1:8080/) | Ficticios | `portal/serveix.py:5-7 @ 5c089f8`; `AGENTS.md` §2; ADR-009 |
| Pruebas (CI) | Sí, definido; **no ejecutado todavía en GitHub** (la rama no se ha subido) | Cinco flujos de `.github/workflows/`; cuatro combinaciones de sistema y Python en `tests.yml` | Ficticios | `.github/workflows/tests.yml:22-27 @ 5c089f8`; `docs/generada/testing.md` |
| Validación | **Previsto, no desplegado** | Un servicio de Sliplane, una instancia, que construye desde GitHub con Railpack (`railpack.json`) y un volumen para `CEDIAL_DADES` | Ficticios | Resumen §12; ADR-009; `railpack.json:1-21 @ 5c089f8`; `portal/README.md:72-97 @ 5c089f8` |
| Producción | **N/A propuesto** | No existe mientras las reglas no estén aprobadas (resumen §12; ADR-009) | — | Resumen §12 |

Coincide con el resumen §12 (criterio de aceptación de la tarea): local, pruebas y validación sí; producción `N/A` propuesto. «Staging» del resumen es el entorno de validación.

Qué distingue a un entorno de otro en el código: solo variables de entorno. `CEDIAL_ENTORN` es una etiqueta que sale en cada línea del registro y en la métrica `cedial_info`; no cambia el comportamiento (`portal/serveix.py:534-545`, `:447-452 @ 5c089f8`). Valores previstos: `local`, `proves`, `validacio` (ADR-009); el código acepta cualquier texto no vacío.

**No ejecutado en Sliplane:** nadie ha creado todavía el servicio ni fijado sus variables. Lo que sigue sobre Sliplane es lo que el repositorio pide que se haga (`portal/README.md:88-95`), no algo observado. Cierra `T-F09-05`.

## 2. Variables de entorno

Diez variables, todas opcionales (`.env.example:1-3 @ 5c089f8`). Las leen `portal/serveix.py`, `portal/construeix.py`, `tests/test_motor_navegador.py`, `scripts/qualitat.py` y, por reutilizar `serveix.credencial`, `portal/copia.py`, `portal/fum.py` y `tests/performance/carrega.py`. No hay otras: búsqueda de `environ` y `getenv` en `portal/`, `scripts/`, `tests/` y `motor_cedial/` a ese commit.

| Variable | Qué hace | Valor por defecto | Quién la fija en Sliplane | Si el valor no es válido |
|---|---|---|---|---|
| `PORT` | Puerto donde escucha el servidor (`--port` manda sobre ella) | `8080` | La persona administradora del servicio, al crearlo: `8080` (`portal/README.md:92`) | No arranca: «La variable PORT ha de ser un número de port». Vale solo de 1 a 65535 en cifras planas, hasta 6 cifras (`portal/serveix.py:223`, `:708-714`). Línea JSON `ENG-001` por la salida de errores y código de salida 2 (`:1221-1228`) |
| `CEDIAL_USUARI` | Usuario que pide el sitio | Vacío: el sitio es abierto | Persona administradora (secreto del servicio); opcional (`portal/README.md:93`) | Con una sola de las dos variables no arranca (`ENG-001`). Un usuario con `:` tampoco (`portal/serveix.py:690-700`) |
| `CEDIAL_CONTRASENYA` | Contraseña que pide el sitio. **Es un secreto**: no se escribe en ningún fichero del repositorio | Vacía: el sitio es abierto | Persona administradora (secreto) | Igual que `CEDIAL_USUARI`: hacen falta las dos o ninguna |
| `CEDIAL_DADES` | Carpeta donde se guarda el expediente (`--dades` manda sobre ella) | `_dades/` junto al sitio | Persona administradora: la ruta donde monte el volumen (por ejemplo `/dades`); sin volumen el expediente se vacía en cada despliegue (`portal/README.md:94`, `:120`) | Si no existe y no se puede crear, o no se puede escribir en ella, no arranca: `ENG-001` con el motivo del sistema (`portal/serveix.py:551-567`, `:703-705`) |
| `CEDIAL_ESCRIPTURES_PER_MINUT` | Escrituras por minuto que cada dirección puede hacer antes de recibir `429` (`LIM-429`) | `300` (en el código, `LIMIT_ESCRIPTURES = (300, 60)`) | Persona administradora, si hace falta subirla: evaluar un expediente entero son unas 76 escrituras (`portal/README.md:95`; `.env.example:20-23`) | Debe ser un entero de 1 a 100000; con `0`, `100001`, texto o signos no arranca (`ENG-001`) (`portal/serveix.py:99`, `:208`, `:717-724`). Comprobado ejecutando `CEDIAL_ESCRIPTURES_PER_MINUT=0` y `=100001` |
| `CEDIAL_ENTORN` | Nombre del entorno en el registro y en `cedial_info` | `local` | Persona administradora: `validacio` (valor previsto en ADR-009; `.env.example:27`) | Cualquier texto no vacío vale; vacío o solo espacios equivale a no definirla. En la métrica los caracteres fuera de `A-Za-z0-9.+_-` se sustituyen por `_` (`portal/serveix.py:446`, `:541`) |
| `CEDIAL_VERSIO` | Nombre de la versión en el registro y en `cedial_info` | `lloc-` y 12 hexadecimales de una huella del sitio servido (`versio_del_lloc`); `desconeguda` solo en un arranque fallido | Persona administradora. **No se sabe** si Sliplane expone el commit; `Q-047` pregunta si se usa `CEDIAL_VERSIO` para ligar despliegue y commit | Cualquier texto; mismo saneado en la métrica (`portal/serveix.py:267-272`, `:542`, `:1224`) |
| `CEDIAL_NIVELL` | Nivel mínimo del registro: `DEBUG`, `INFO`, `WARN`, `ERROR` (acepta minúsculas) | `INFO` | Persona administradora; opcional | No arranca: «ha de ser una de: DEBUG, INFO, WARN, ERROR» (`ENG-001`) (`portal/serveix.py:167`, `:536-538`). Comprobado con `CEDIAL_NIVELL=XX` |
| `CEDIAL_EXIGEIX_PYODIDE` | Solo para pruebas: con `1`, la batería falla en lugar de saltarse las pruebas del motor en el navegador si faltan `node` o Pyodide | No definida: se saltan | No se fija en Sliplane como variable del servicio: `railpack.json` la antepone al ejecutar la batería de la construcción (`railpack.json:13`). Los flujos de CI la fijan en `.github/workflows/tests.yml:44`, `portal.yml:47` y `qualitat.yml:41` | Solo el texto exacto `1` la activa; cualquier otro valor equivale a no definirla (`tests/test_motor_navegador.py:37`, `:427-434`). `scripts/qualitat.py` la pasa a la cobertura con `0` si no está definida (`:276`) |
| `GITHUB_SHA` | Solo al construir el sitio: sus 7 primeros caracteres son la versión escrita en el sitio si no se da `--versio` | Vacía: la versión del sitio queda vacía | La define GitHub Actions por sí solo. **No se ha verificado** si Sliplane o Railpack la definen | Cualquier texto; no se valida (`portal/construeix.py:248-252`; `.env.example:37-40`) |

Observaciones:

- Una credencial se pasa a `portal/copia.py`, `portal/fum.py` y `tests/performance/carrega.py` por `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, nunca por la línea de órdenes ni dentro de la dirección; una dirección con credencial a dentro se rechaza (`portal/copia.py:307-329`, `portal/fum.py:167-177`, `tests/performance/carrega.py:412`, `:435`, `:487 @ 5c089f8`). El flujo `desplegament.yml` las toma de los secretos del repositorio (`.github/workflows/desplegament.yml:47-48`); los secretos los crea el responsable, nadie lo ha hecho.
- Un arranque fallido escribe una sola línea JSON con `error_code: ENG-001` por la salida de errores y sale con 2; el primer fallo que encuentra es el que se dice (`portal/serveix.py:1212-1228`). Orden de comprobación: puerto, límites, sitio y credencial, nivel del registro, carpeta de datos, auditoría.
- `CEDIAL_ENTORN`, `CEDIAL_VERSIO` y `CEDIAL_NIVELL` ya constan en `.env.example`; el diseño de `docs/specs/modelo_datos.md:163` los marcaba «a construir» y están construidos.
- Los valores que la plataforma ofrece por sí misma (qué `PORT` inyecta Sliplane, si lo hace) **No encontrado en el código ni en specs**.

### Valores propuestos para el entorno de validación

Propuesta, no verificada (ADR-009; `.env.example`; `portal/README.md:88-95`):

| Variable | Valor propuesto |
|---|---|
| `PORT` | `8080` |
| `CEDIAL_USUARI` / `CEDIAL_CONTRASENYA` | Ninguna, por decisión del 2026-12-15: el sitio es abierto. Lo avisa `portal/fum.py` y es una alerta propuesta (AL-14 de `docs/specs/observabilidad.md`). Si se ponen, las dos (secretos del servicio) |
| `CEDIAL_DADES` | Sin fijar, por decisión del 2026-12-15: no hay volumen y cada despliegue vacía el expediente. Con volumen, su ruta de montaje (por ejemplo `/dades`) |
| `CEDIAL_ENTORN` | `validacio` |
| `CEDIAL_VERSIO` | El commit desplegado, si la persona administradora lo puede fijar; si no, el valor automático |
| `CEDIAL_NIVELL` | `INFO` (por defecto) |
| `CEDIAL_ESCRIPTURES_PER_MINUT` | `300` salvo que varias personas validen a la vez detrás de una misma dirección (`Q-119`) |

## 3. Qué hay en el repositorio sobre configuración

| Fichero | Contenido | Cita |
|---|---|---|
| `.env.example` | Las diez variables, todas comentadas, sin valores secretos | `.env.example:1-40` |
| `.gitignore` | Ignora `.env`, `.env.*` (salvo el ejemplo), `_site/`, `_dades/`, `.pyodide/`, `_qualitat/` y las cachés de las herramientas | `.gitignore` |
| `railpack.json` | Versiones (Python 3.12, Node 24), pasos de construcción y orden de arranque | `railpack.json:1-21` |
| `pyproject.toml` | Configuración de `ruff`, `mypy` y `coverage`; solo herramientas de desarrollo | `pyproject.toml:1-92` |
| `requirements-dev.in` / `.txt` | Herramientas de calidad fijadas con huellas; la aplicación no depende de ellas | `requirements-dev.in:1-8` |
| `portal/pyodide.lock.json` | Versión (314.0.8), origen, tamaño y huella de Pyodide y de cada fichero que se usa | `portal/pyodide.lock.json:1-10` |
| `.gitattributes` | Finales de línea LF en todos los sistemas, porque los paquetes del motor fijan huellas de bytes | `.gitattributes:1-5` |
| `infra/` | **No existe** en el repositorio: no hay `Dockerfile` ni `docker-compose` por decisión (ADR-003); un test falla si aparece alguno (`tests/test_desplegament.py:69-80`) |

Sin base de datos (ADR-006): el expediente son ficheros en la lista cerrada de carpetas de `serveix.CARPETES` (`portal/serveix.py:93-115`); no hay cadena de conexión ni migraciones.

## 4. Valores fijos del servidor que no se configuran

No son variables de entorno: están en el código y cambiar uno exige cambiar el código.

| Valor | Constante | Cita |
|---|---|---|
| Tamaño máximo de cada fichero del expediente: 1 MiB | `LIMIT` | `portal/serveix.py:108` |
| Intentos con credencial no esperada: 10 cada 300 s por dirección | `LIMIT_ENTRADES` | `portal/serveix.py:209` |
| Direcciones recordadas por los límites: 10000 | `ADRECES` | `portal/serveix.py:211` |
| Tiempo máximo total de una petición recibida: 30 s | `TEMPS_CONNEXIO` | `portal/serveix.py:214`, `:737-764` |
| Cola de conexiones en escucha: 128 | `Servidor.request_queue_size` | `portal/serveix.py:1165` |
| Memoria de la comprobación de escritura de `/salut`: 5 s | `MEMORIA_SALUT` | `portal/serveix.py:226` |
| Dirección de escucha por defecto: `127.0.0.1` (en Sliplane, `--adreca 0.0.0.0`) | `--adreca` | `portal/serveix.py:1205-1209`; `railpack.json:19` |

## 5. Secretos

Ninguna variable con valor real figura en el repositorio (`.env.example` solo trae líneas comentadas). Las dos credenciales se fijan en la plataforma (Sliplane → Environment) o en un `.env` local ignorado por Git (`.env.example:1-3`). El servidor guarda la credencial en memoria y no la escribe en el registro, la auditoría ni las métricas (`portal/serveix.py:1171-1172`; `tests/test_observabilitat.py:279`).

## 6. Lo que queda `PENDING`

| Qué | De quién depende | Cómo se cierra |
|---|---|---|
| Valores reales de las variables en Sliplane y qué inyecta la plataforma (`PORT`, commit) | Responsable de operación (`ramsestein`) | `T-F09-05`: crear el servicio, fijar las variables de §2, capturar la pantalla de variables sin secretos |
| `Q-047`: ligar el despliegue a un commit | Responsable técnico | Decidir si se fija `CEDIAL_VERSIO` |
| `Q-119`: valor de `CEDIAL_ESCRIPTURES_PER_MINUT` en validación | Responsable funcional (cuántos validadores a la vez y si comparten dirección) | Responder; fijarla en Sliplane |
