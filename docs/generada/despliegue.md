# Despliegue

> **Tarea:** `T-F09-02` · **Control:** CT-64 · **Documentos n.º 75–78** de `docs/MATRIZ_DOCUMENTAL.md`.
> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`ramsestein`).
> **Describe:** el código del commit `5c089f8` (último cambio de código: `44207d0`). Las citas `ruta:líneas` son de ese commit.
> **Sustituye** al borrador del 2026-12-06, que describía el repositorio anterior (portal estático en GitHub Pages) y no es válido.
> **Vocabulario:** el despliegue es el «entorno de validación con datos ficticios». No hay producción (ADR-009).
> **Actualización de `T-021` (`P-002`, 2026-12-15).** Dos hechos nuevos cambian lo que sigue:
>
> - **El servicio ya existe** y servía `main` @ `12c2ff5` el 2026-12-15: se compararon byte a byte los 202 ficheros del sitio (`docs/peticiones/P-002_20261215-0501.md` §3). El §0 describe el estado anterior.
> - **Va sin contraseña y sin volumen**, por decisión del responsable: «No pondremos contraseña ni disco persistente.» (`ramsestein`, 2026-12-15; `docs/peticiones/P-002_20261215-0501.md` §6). En este entorno no se aplican los pasos 1, 5 y 6 de §5.1. Consecuencias:
>   - el sitio está abierto a quien tenga la dirección (`portal/README.md:101-107 @ 5c089f8`);
>   - el expediente se vacía en cada despliegue (`portal/README.md:120 @ 5c089f8`). Antes de desplegar hay que copiarlo (§5.2, paso 2) y después restaurarlo ([runbook](runbooks/restaurar_expediente.md)).
>
> El resto del documento, con contraseña y volumen, describe una configuración que sigue siendo posible.

## 0. Lo primero: nunca se ha desplegado

**El servicio no existe todavía en Sliplane.** Nadie ha creado el servicio, ni ha fijado variables, ni ha creado el volumen, ni ha ejecutado la prueba de humo contra una dirección real. La rama `kodex/arranque-y-cierre` no se ha subido a GitHub y el responsable indicó «No toques el repo» (`docs/RESUMEN_PROYECTO.md` §3 y R-003; `Q-019`). Por eso:

- Todo lo que sigue es el procedimiento **escrito a partir del código y del README**, no un procedimiento probado en Sliplane. El criterio «los comandos documentados se han probado en staging» de `T-F09-02` queda en `PENDING` (§8).
- Lo que dice cómo se comporta Sliplane (la interfaz, qué hace si falla una construcción, qué ofrece para volver atrás) viene de `portal/README.md:70-124` y de los ADR; **no se ha comprobado** en la plataforma.
- Los comandos de Python sí existen en el código (`portal/serveix.py`, `portal/fum.py`, `portal/copia.py`) y se han ejecutado en local; el resultado está en `docs/generada/backups_y_restauracion.md` §4 y en los logs de `T-004` y `T-005`.

## 1. Cómo se despliega de verdad

| Aspecto | Qué hay | Fuente (@ 5c089f8) |
|---|---|---|
| Quién despliega | Sliplane, no GitHub Actions. No hay un pipeline de CD propio | `docs/logs/T-F09-01_20261214-2349.md` («Qué tienes que revisar»); `.github/workflows/desplegament.yml:1-9` |
| De dónde construye | Directamente del repositorio de GitHub, de la rama principal (`main`) | `portal/README.md:72`, `portal/README.md:88` |
| Cómo construye | Con Railpack, siguiendo `railpack.json`; **sin `Dockerfile`** (ADR-003). Un test falla si aparece uno | `railpack.json:1-21`; `docs/specs/adr/ADR-003_despliegue_railpack_sin_dockerfile.md:12`; `portal/README.md:99` |
| Versiones | Python 3.12 y Node 24, las mismas con las que se pasa la batería | `railpack.json:4-7` |
| Qué se ejecuta al construir | 1) `python portal/obte_pyodide.py` (descarga el intérprete del navegador y lo verifica); 2) la batería entera con `CEDIAL_EXIGEIX_PYODIDE=1`; 3) `python portal/construeix.py --sortida _site` | `railpack.json:10-15` |
| Qué pasa si una prueba falla | La construcción falla y, según el README, Sliplane deja en marcha la versión anterior. **No verificado en Sliplane** | `portal/README.md:80` |
| Cómo arranca | `python portal/serveix.py --adreca 0.0.0.0`; escucha en el puerto de la variable `PORT` (8080 por defecto) | `railpack.json:18-20`; `portal/serveix.py:708-714` |
| Cuándo se redespliega | Con cada `push` a la rama principal (se puede desactivar en el servicio) | `portal/README.md:97` |
| Entornos | Local, pruebas (CI) y **un solo** entorno desplegado, «Validación»; producción `N/A` | `docs/specs/adr/ADR-009_un_unico_entorno_desplegado_validacion.md:27-37` |
| Instancias | Una sola: el cerrojo de escritura y la carpeta son del proceso | `docs/specs/adr/ADR-006_expediente_en_carpetas_compartidas.md:34` |

## 2. Estrategia de despliegue (Checklist §13, Estándar §9.3)

El Estándar §9.3 pide elegir entre rolling, blue-green y canary. **Ninguna de las tres se aplica, y se propone no aplicarlas:** el despliegue es un **reemplazo directo de una sola instancia** (se construye la versión nueva y la sustituye).

- Blue-green y canary necesitan dos versiones sirviendo a la vez. Aquí hay una sola instancia, porque el expediente es una carpeta con un cerrojo del proceso (ADR-006, «Una sola instancia») y un único volumen.
- Un rolling con una sola instancia es lo mismo que un reemplazo.
- Con un volumen, el servicio no se despliega sin interrupción: la aplicación deja de responder unos momentos mientras cambia de versión (`portal/README.md:120`). Por eso las ventanas de mantenimiento propuestas son fuera del horario de servicio (lunes a viernes, 8:00 a 18:00, hora de Barcelona; `docs/RESUMEN_PROYECTO.md` §13).
- Lo que sustituye al ensayo previo es: la batería completa en la construcción (`railpack.json:13`), el CI de GitHub, la prueba de humo inmediata (§6) y la vuelta atrás (`docs/generada/rollback.md`). ADR-009 reconoce que un fallo que pase las pruebas lo verían los validadores (`ADR-009:47`).

## 3. Quién aprueba

No hay producción, así que no hay «aprobación de producción». Lo que hay es:

- **Qué llega a Sliplane:** lo que se integra en la rama principal, después de que el responsable apruebe el Pull Request (`.github/workflows/desplegament.yml:1-6`). El responsable técnico (`ramsestein`) es quien aprueba y quien tiene la cuenta de Sliplane (USR-008, `docs/RESUMEN_PROYECTO.md:132`).
- **Esa aprobación no la garantiza ninguna herramienta:** la rama principal no está protegida (CT-21, `FAIL`), y quien pueda escribir en ella dispara un despliegue sin Pull Request ni CI. Para garantizarla hay que proteger `main` y exigir los controles, o desactivar el redespliegue automático de Sliplane y desplegar a mano (`docs/logs/T-F09-01_20261214-2349.md`). Ambas cosas son ajustes que tocan el repositorio y la plataforma: no se han hecho.

## 4. Variables de entorno y secretos

Se fijan en Sliplane, en el servicio (`.env.example` lo dice: «los valores reales se ponen a la plataforma de despliegue»; `.env.example:1-3`). Ninguna es obligatoria para arrancar, pero sin las dos de la credencial **el sitio queda abierto a quien tenga la dirección** (`portal/README.md:101-107`).

| Variable | Qué hace | Valor propuesto | Secreto | Fuente (@ 5c089f8) |
|---|---|---|---|---|
| `PORT` | Puerto donde escucha | `8080` | No | `portal/README.md:92`; `portal/serveix.py:708-714` |
| `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` | Credencial única compartida. Calen las dos o ninguna; si falta una, el servidor no arranca; el usuario no puede llevar dos puntos | En el entorno de validación, ninguna (decisión del 2026-12-15). Si se ponen, las fija el responsable; la contraseña la genera él y no pasa por el repositorio | **Sí** | `portal/serveix.py:690-700` |
| `CEDIAL_DADES` | Carpeta del expediente; con volumen, la ruta donde se monta | En el entorno de validación, sin fijar: no hay volumen (decisión del 2026-12-15). Con volumen, `/dades` (ejemplo del README) | No | `portal/serveix.py:703-705`; `portal/README.md:94`, `portal/README.md:120` |
| `CEDIAL_ESCRIPTURES_PER_MINUT` | Escrituras por minuto y dirección antes de un `429`; de 1 a 100 000; por defecto 300. Una evaluación completa son unas 76 | Subirla si varias personas comparten dirección detrás del proxy (`Q-022`, `Q-070`, `Q-086`) | No | `portal/serveix.py:717-724`; `portal/README.md:95` |
| `CEDIAL_ENTORN` | Nombre del entorno en el log y en `/metriques`; por defecto `local` | `validacio` | No | `portal/serveix.py:534-543`; `ADR-009:33` |
| `CEDIAL_VERSIO` | Nombre de la versión en el log y en `/metriques`; por defecto `lloc-<huella de 12 caracteres>` del sitio construido | Ver §8 (riesgo 3) | No | `portal/serveix.py:267-272`, `portal/serveix.py:534-543` |
| `CEDIAL_NIVELL` | Nivel mínimo del log: `DEBUG`, `INFO`, `WARN`, `ERROR`; por defecto `INFO` | `INFO` | No | `portal/serveix.py:167`, `portal/serveix.py:534-543` |

En GitHub, para que el flujo «Verifica el desplegament» funcione contra un servicio con contraseña, hacen falta dos **secretos del repositorio** con los mismos nombres, `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` (`.github/workflows/desplegament.yml:39-41`, `.github/workflows/desplegament.yml:47-48`). Con el servicio abierto no hacen falta. No se han creado.

## 5. Procedimiento (pasos para una persona sin conocimientos técnicos especiales)

Quien lo hace necesita: ser administradora del repositorio en GitHub, tener la cuenta de Sliplane, y (para los pasos de copia y de comprobación desde su ordenador) Python 3.9 o superior y una copia del repositorio.

### 5.1. La primera vez: crear el servicio

1. **Decide la contraseña** de acceso, si se va a poner, y guárdala en tu gestor de contraseñas. En el entorno de validación no se pone (decisión del 2026-12-15). No la escribas en ningún fichero del repositorio.
2. En GitHub, comprueba que `main` contiene `railpack.json` y que el repositorio **no** tiene ningún fichero `Dockerfile`: si lo hubiera, Sliplane lo usaría y no pasaría las pruebas (`portal/README.md:99`).
3. En Sliplane, da acceso al repositorio a la aplicación de GitHub de Sliplane («Repository Access») (`portal/README.md:84`).
4. Crea el servicio a partir del repositorio con estos valores (`portal/README.md:86-95`): rama `main`; *Dockerfile Path* **vacío**; *Expose Service* activado, HTTP; *Health check route* `/salut`; variable `PORT` = `8080`.
5. **Volumen (opcional; el entorno de validación no lo tiene).** Si se añade, anota la ruta donde se monta (por ejemplo `/dades`) y fija `CEDIAL_DADES` con esa ruta. Sin volumen, cada despliegue vacía el expediente (`portal/README.md:120`).
6. Fija `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` si se pone contraseña (el entorno de validación no la tiene), `CEDIAL_ENTORN=validacio` y, si hace falta, `CEDIAL_ESCRIPTURES_PER_MINUT` (tabla de §4).
7. Lanza la construcción. Mira el registro de Sliplane: debe terminar las pruebas y arrancar. Si falla una prueba, el servicio no se publica: no insistas, avisa al responsable técnico.
8. Cuando el servicio esté en marcha, **anota la dirección** (`https://NOMBRE-DEL-SERVICIO.sliplane.app`, `portal/README.md:97`) y pasa a §6.

### 5.2. Cada actualización

Fuera del horario de servicio (§2):

1. **Confirma la aprobación, sin integrar todavía:** el Pull Request está aprobado por el responsable técnico y **aún no** está integrado en `main`, porque integrar ya despliega (`portal/README.md:97`). Anota el identificador de su último commit (los 7 primeros caracteres).
2. **Haz una copia del expediente** (obligatorio antes de cada despliegue, `ADR-009:48`): `python portal/copia.py desa --origen https://NOMBRE-DEL-SERVICIO.sliplane.app --sortida copia-AAAAMMDD.zip`, con la credencial en las variables de tu terminal (`docs/generada/backups_y_restauracion.md` §3). Comprueba que acaba con `Còpia desada` y guarda el fichero fuera del repositorio.
3. **Mira qué versión hay ahora** (la «versión estable anterior»): anota el commit actual del servicio, para saber a cuál volver (`docs/generada/rollback.md` §3).
4. **Integra el Pull Request en `main`** (lo hace el responsable técnico) y deja que Sliplane construya y despliegue: es automático con cada integración; si has desactivado el despliegue automático (`Q-104`), lánzalo a mano desde Sliplane.
5. Espera a que Sliplane diga que el servicio está en marcha y pasa a §6. **No des el despliegue por bueno sin hacer §6.**

### 5.3. Parar el servicio

El servidor atiende la señal de parada de la plataforma (`SIGTERM`) y se cierra de forma ordenada (`portal/serveix.py:1229-1230`). El botón o la orden concretos para parar o borrar el servicio en Sliplane: «No encontrado en el código ni en specs». El volumen y lo que contiene: no hay constancia de qué ocurre con él al borrar el servicio. Antes de borrar nada, haz una copia (§5.2, paso 2).

### 5.4. Limpieza

Nada que limpiar en el repositorio ni en el servicio: las construcciones intermedias son de Railpack. La limpieza del volumen y de las imágenes antiguas en Sliplane: «No encontrado en el código ni en specs».

## 6. Comprobación posterior (obligatoria tras cada despliegue)

Dos formas equivalentes, la misma prueba (`portal/fum.py`, RF-031). Elige una.

**A. Desde GitHub, sin instalar nada** (el flujo «Verifica el desplegament», `.github/workflows/desplegament.yml`):

1. En GitHub: pestaña **Actions** → **Verifica el desplegament** → **Run workflow**, en la rama principal.
2. Rellena `adreca` con la dirección del servicio y nada más (`https://nombre-del-servicio...`, `.github/workflows/desplegament.yml:13-16`).
3. `escriu`: márcalo si quieres probar también guardar, leer y quitar un fichero (usa el fichero `formulari/pendent-de-revisio.txt` y solo si no existe; `portal/fum.py:21-27`, `portal/fum.py:75-76`). `moduls`: pon cuántos módulos deben tener resultado (de 0 a 19; `.github/workflows/desplegament.yml:17-24`).
4. El flujo es manual y no se ha ejecutado nunca. Que aparezca en Actions es comportamiento de GitHub: no verificado aquí.

**B. Desde tu ordenador:**

```sh
# Con credencial, en tu terminal (nunca en la dirección ni en un fichero):
#   PowerShell:  $env:CEDIAL_USUARI='...'; $env:CEDIAL_CONTRASENYA='...'
#   macOS/Linux: export CEDIAL_USUARI='...'; export CEDIAL_CONTRASENYA='...'
python portal/fum.py https://NOMBRE-DEL-SERVICIO.sliplane.app
python portal/fum.py https://NOMBRE-DEL-SERVICIO.sliplane.app --escriu --exigeix-moduls 20   # prueba completa: expediente sintético (M00–M18) y M19
```

**Cómo leer el resultado** (`portal/fum.py:1-30`, `portal/fum.py:568-602`): cada comprobación escribe una línea `BÉ`, `AVÍS`, `OMESA` o `FALLA`. Acaba con 0 si no falla ninguna, con 1 si falla alguna y con 2 si la dirección o las variables están mal. Las nueve comprobaciones: salud, acceso, página principal, cabeceras de seguridad, carpetas del expediente, ficheros del motor, módulos evaluados, ciclo desa–lee–quita (solo con `--escriu`) y métricas. **Un `FALLA` significa que el despliegue no se da por bueno: pasa a `docs/generada/rollback.md`.**

Además, a mano y en un navegador (`portal/README.md:97`): abre la dirección, entra, abre «Obre l’expedient», evalúa un módulo y comprueba que dice «Motor a punt» y que, al recargar, el módulo sigue evaluado. Esto es lo que ve la persona validadora; con contraseña, es la comprobación de `T-014` (`motor/treballador.mjs:15`, `motor/index.html:381`).

## 7. Secuencia del Checklist §13 aplicada a este proyecto

| # | Paso del Checklist §13 | En este proyecto | Dónde |
|---|---|---|---|
| 1 | Confirmar aprobación | Pull Request aprobado por el responsable y todavía sin integrar en `main` (integrar despliega); no la exige ninguna herramienta (CT-21) | §3, §5.2 paso 1 |
| 2 | Verificar versión y artefacto | Commit de `main`. No hay artefacto propio: Sliplane construye y sirve; no queda ligado a un commit (riesgo 3) | §8 |
| 3 | Comprobar estado de la infraestructura | Servicio, volumen y variables en el panel de Sliplane; recursos y límites: «No encontrado en el código ni en specs» | §5.1, `docs/generada/evidencia_staging.md` §3 |
| 4 | Verificar backups | `portal/copia.py desa` antes de cada despliegue | §5.2 paso 2 |
| 5 | Ejecutar migraciones | `N/A` propuesto: no hay base de datos ni migraciones (ADR-006) | `docs/generada/rollback.md` §4 |
| 6 | Desplegar | Automático al integrar en `main`, o manual desde Sliplane | §5.2 paso 4 |
| 7 | Health checks | `GET /salut` (la plataforma lo consulta) y la comprobación 1 de la prueba de humo | §6 |
| 8 | Smoke tests | `portal/fum.py` o el flujo «Verifica el desplegament» | §6 |
| 9 | Logs y métricas | Log JSON en la salida del servicio (visible en Sliplane) y `GET /metriques` (la prueba de humo comprueba que dice versión y entorno) | `docs/generada/evidencia_staging.md` §4 |
| 10 | Confirmar disponibilidad | Navegador: «Motor a punt» y, con volumen, expediente persistente | §6 |
| 11 | Comunicar resultado | A las personas validadoras y al responsable: «No encontrado en el código ni en specs» (no hay canal definido; `Q-125`) | — |

`GET /salut` responde `200 ok` si el proceso atiende y puede escribir en las carpetas del expediente, y `503` si no puede (`portal/serveix.py:1019-1024`); responde también sin credencial (`portal/serveix.py:30-32`).

## 8. Riesgos conocidos

1. **Rama principal sin proteger (CT-21).** Quien escriba en `main` despliega sin revisión ni CI. El responsable dijo «No toques el repo». Mitigación posible: proteger `main` o desactivar el despliegue automático (§3).
2. **Sliplane no espera al CI de GitHub.** Construye en cuanto hay un `push` a `main`. Su construcción pasa la batería (`railpack.json:13`) pero no las herramientas de calidad (`scripts/qualitat.py`: lint, tipos, cobertura, dependencias, licencias) ni el CodeQL (`docs/logs/T-F09-01_20261214-2349.md`).
3. **Lo desplegado no queda ligado a un commit (`Q-047`).** Sin `CEDIAL_VERSIO`, la versión que dicen el log y `/metriques` es una huella del sitio construido (`lloc-…`), no un commit (`portal/serveix.py:267-272`). Se puede fijar `CEDIAL_VERSIO` a mano al desplegar, pero es manual y puede no coincidir con lo construido. Nada lo comprueba.
4. **La imagen la produce un tercero.** Usuario que ejecuta el proceso, imagen mínima y recursos no se pueden verificar desde el repositorio (ADR-003, `Consecuencias`; `R-014`); se anotan al desplegar (`docs/generada/evidencia_staging.md`).
5. **La construcción necesita internet.** `portal/obte_pyodide.py` descarga el intérprete en cada construcción (INT-004, `docs/RESUMEN_PROYECTO.md:317`): si la descarga falla, la construcción falla.
6. **Un servicio con volumen se interrumpe al desplegar** (§2), y una sola contraseña compartida no identifica a las personas (ADR-006, `Consecuencias`).
7. **Entorno abierto y sin volumen (decisión del 2026-12-15).** Cualquiera con la dirección lee, cambia y vacía el expediente, y cada despliegue lo vacía. Solo admite datos ficticios; lo que haya que conservar se copia antes de desplegar (§5.2, paso 2).
8. **Primer despliegue sin versión anterior:** si el primero falla, no hay a qué volver (`docs/generada/rollback.md` §3).

## 9. Estado de los criterios de `T-F09-02` (propuesto)

| Criterio | Estado | Evidencia |
|---|---|---|
| La secuencia sigue el Checklist §13 | `PENDING` (propuesto `PASS` en el papel) | §7 recorre los once pasos |
| La estrategia está justificada | `PENDING` (propuesto `PASS`) | §2 |
| Se indica quién aprueba el despliegue a producción | `PENDING` | §3: no hay producción (ADR-009); aprueba `ramsestein` el Pull Request, sin protección técnica (CT-21) |
| Los comandos documentados existen y se han probado en staging | `PENDING` | Existen (§1, §6); **no se han probado en staging porque no hay entorno desplegado**. Los ejecuta `ramsestein` al crear el servicio (§5.1) |

Preguntas relacionadas: `Q-019`, `Q-044`, `Q-047`, `Q-086`, `Q-022`; propuestas aquí: `Q-103` (quién y cuándo crea el servicio en Sliplane y fija las variables, y quién custodia la contraseña) y `Q-104` (si se desactiva el despliegue automático hasta proteger `main`).
