# Configuración de entornos

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 30
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

Los resultados de comandos se citan como «ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0».

## 1. Entornos que existen

| Entorno | Qué es | Dónde se define |
|---|---|---|
| Local | La máquina de quien ejecuta el motor, abre las herramientas HTML o lanza los tests | `MANUAL-CEDIAL.md:227-229`, `MANUAL-CEDIAL.md:295` |
| CI «Proves» | GitHub Actions: la batería de tests en cuatro combinaciones de sistema y Python | `.github/workflows/tests.yml:11-26` |
| CI «Portal» (job `construeix`) | GitHub Actions: construye el sitio estático | `.github/workflows/portal.yml:16-32` |
| GitHub Pages (entorno `github-pages`) | Sitio estático público donde se publica el portal | `.github/workflows/portal.yml:54-68` |

Entornos de staging, preproducción o producción del motor: «No encontrado en el código ni en specs». El manual declara que el proyecto no es todavía un producto en producción (`MANUAL-CEDIAL.md:9`) y describe un servicio interno solo como posibilidad futura (`MANUAL-CEDIAL.md:358-369`).

## 2. Entorno local

| Aspecto | Configuración | Fuente |
|---|---|---|
| Intérprete | Python 3.9 o posterior, biblioteca estándar; sin red ni cuenta externa | `MANUAL-CEDIAL.md:229` |
| `node` | Solo para los tests que ejecutan las herramientas HTML | `MANUAL-CEDIAL.md:303` |
| Navegador | Las herramientas se abren directamente, sin servidor ni red | `formulari/README.md:3`, `revisor/README.md:11` |
| Ficheros de configuración | Ninguno. Fichero `.env` o de configuración por entorno: «No encontrado en el código ni en specs» | — |
| Estado que guardan las herramientas | Un borrador en el `localStorage` del navegador de cada persona | `portal/README.md:23`, `formulari/index.html:456` |
| Salidas del motor | La carpeta que se pasa en `--sortida`, que es obligatoria | `motor_cedial/__main__.py:77` |
| Salida del portal | `_site/` por defecto, ignorada por git | `portal/construeix.py:109`, `.gitignore:12` |

Verificado en un único entorno local: la batería completa terminó con `Ran 195 tests in 99.416s` y `OK` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). La documentación indica `python3` para macOS y Linux (`portal/README.md:27`); esos sistemas no se han verificado localmente.

## 3. Entorno de CI «Proves»

| Aspecto | Configuración | Fuente |
|---|---|---|
| Disparadores | `push` a `main` y cualquier `pull_request` | `.github/workflows/tests.yml:3-6` |
| Permisos del token | Solo lectura de contenidos | `.github/workflows/tests.yml:8-9` |
| Matriz | `ubuntu-latest` + 3.12, `windows-latest` + 3.12, `ubuntu-24.04` + 3.9, `windows-latest` + 3.9 | `.github/workflows/tests.yml:22-26` |
| Por qué Windows | Comprueba que las huellas de los paquetes no dependen de los finales de línea; los ejecutores de Windows hacen el checkout con `core.autocrlf=true` | `.github/workflows/tests.yml:18-19` |
| Por qué `ubuntu-24.04` para 3.9 | 3.9 es la versión mínima documentada y `ubuntu-latest` ya no la proporciona | `.github/workflows/tests.yml:20-21` |
| Herramientas | `actions/checkout@v7`, `actions/setup-python@v7` con la versión de la matriz, `actions/setup-node@v7` con node 24 | `.github/workflows/tests.yml:28-35` |
| Comando | `python -m unittest discover -s tests -v` | `.github/workflows/tests.yml:36-37` |
| Variables de entorno y secretos | Ninguno definido en el workflow | `.github/workflows/tests.yml:1-37` |

Caché de dependencias, servicios auxiliares o contenedores en este workflow: «No encontrado en el código ni en specs».

## 4. Entorno de CI «Portal» (construcción)

| Aspecto | Configuración | Fuente |
|---|---|---|
| Disparadores | `push` a `main`, `pull_request` y ejecución manual (`workflow_dispatch`) | `.github/workflows/portal.yml:3-7` |
| Ejecutor e intérprete | `ubuntu-latest`, Python 3.12; ningún paso instala `node` | `.github/workflows/portal.yml:19`, `.github/workflows/portal.yml:25-52` |
| Comando | `python portal/construeix.py --sortida _site` | `.github/workflows/portal.yml:31-32` |
| Permisos | Por defecto, lectura de contenidos; el job añade lectura de Pages | `.github/workflows/portal.yml:9-10`, `.github/workflows/portal.yml:20-22` |
| Concurrencia | Un grupo por referencia, sin cancelar la ejecución en curso | `.github/workflows/portal.yml:12-14` |
| Variable `GH_TOKEN` | El token automático del workflow, para consultar con `gh api` si Pages está activado | `.github/workflows/portal.yml:38-41` |
| Identificador de versión | El constructor lee `GITHUB_SHA`, que aporta el ejecutor | `portal/construeix.py:110` |

## 5. Entorno GitHub Pages

| Aspecto | Configuración | Fuente |
|---|---|---|
| Nombre del entorno | `github-pages`, con la URL que devuelve el paso de publicación | `.github/workflows/portal.yml:62-64` |
| Activación | Una persona administradora debe elegir «GitHub Actions» en Settings → Pages → Build and deployment → Source | `portal/README.md:42` |
| Mientras no esté activado | El workflow termina bien y deja un aviso | `portal/README.md:40`, `.github/workflows/portal.yml:44-46` |
| Desde dónde se publica | Solo desde `main` y nunca en un `pull_request` | `.github/workflows/portal.yml:37` |
| Permisos del job que publica | Escritura en Pages y `id-token` | `.github/workflows/portal.yml:59-61` |
| Visibilidad | El sitio es público aunque el repositorio sea privado; en un repositorio privado Pages requiere un plan de pago | `portal/README.md:21` |
| Qué se ejecuta | Todo corre en el navegador de quien visita; ninguna página envía datos a un servidor; el motor no se ejecuta en el portal | `portal/README.md:13` |
| URL del sitio | Solo un patrón con la organización sin concretar | `portal/README.md:3` |

- URL real del sitio, dominio propio y reglas de protección del entorno `github-pages` (revisores, esperas): «No encontrado en el código ni en specs».
- No verificado: si GitHub Pages está activado en el repositorio (no se ha consultado GitHub).
- En el clon local, `git log origin/main -- .github/workflows/portal.yml` no devuelve ningún commit y `git log -- .github/workflows/portal.yml` devuelve solo `4de2ff5`: el workflow del portal existe en la rama `feat/portal-web` y no en `origin/main` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).

## 6. Variables de entorno y secretos

Búsqueda de `os.environ`, `getenv`, `process.env`, `secrets.`, `GITHUB_`, `GH_TOKEN` y `PYTHONUTF8` en los ficheros `.py`, `.yml`, `.js`, `.html` y `.md` versionados: solo aparecen las de la tabla («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).

| Variable | Dónde se usa | Quién la define | ¿Hay que configurarla? |
|---|---|---|---|
| `GITHUB_SHA` | Valor por defecto de `--versio` (siete primeros caracteres) | El ejecutor de GitHub Actions | No. Sin ella la versión queda vacía (`portal/construeix.py:110`); así ocurrió en la construcción local |
| `GH_TOKEN` | Paso que consulta la configuración de Pages | El workflow, a partir de `github.token` | No (`.github/workflows/portal.yml:38-39`) |
| `GITHUB_REPOSITORY` | Ruta de la consulta `gh api` | El ejecutor | No (`.github/workflows/portal.yml:41`) |
| `GITHUB_OUTPUT` | Salida `publica` del job | El ejecutor | No (`.github/workflows/portal.yml:43-45`) |
| `PYTHONUTF8` | El test de la CLI la fija a `1` al lanzar el subproceso | El propio test | No (`tests/test_cli.py:15-17`) |

- **Secretos del repositorio:** ningún workflow referencia `secrets.`; el único token es el automático (`.github/workflows/portal.yml:39`).
- **Secretos de aplicación** (claves de API, credenciales, cadenas de conexión): «No encontrado en el código ni en specs». El motor no necesita red ni cuenta externa (`MANUAL-CEDIAL.md:229`).
- **`.env.example`:** «No encontrado en el código ni en specs». `.gitignore` tampoco contiene una regla para `.env` (`.gitignore:1-20`).
- **Gestor de secretos:** «No encontrado en el código ni en specs». La autenticación, el cifrado y el registro de accesos figuran en el manual como cosas que habría que añadir antes de un despliegue institucional (`MANUAL-CEDIAL.md:534-547`).

## 7. Configuración de git

### 7.1 Finales de línea y huellas

`.gitattributes` impone LF a todos los ficheros de texto en todos los sistemas (`.gitattributes:3`) y marca como binarios `pdf`, `png`, `jpg`, `xlsx` y `docx` (`.gitattributes:5-9`). El propio fichero da el motivo: los paquetes del motor fijan huellas SHA-256 de los bytes de los ficheros (`.gitattributes:1-2`). En el código:

- Cada `paquet-mXX.lock.json` guarda el SHA-256 de cada fichero del paquete; el motor lo recalcula con `read_bytes()` y se detiene si no coincide (`motor_cedial/m05.py:118-123`, `MANUAL-CEDIAL.md:49`).
- Cada resultado incluye `motor_sha256`, el SHA-256 de los bytes del fichero del módulo (`motor_cedial/m05.py:307-309`), y los módulos siguientes deben declarar la huella del resultado antecedente (`MANUAL-CEDIAL.md:278`).
- La CLI, el constructor del portal y el actualizador de ejemplos escriben siempre con `newline='\n'` (`motor_cedial/__main__.py:69-71`, `portal/construeix.py:83-86`, `tests/actualitza_exemples.py:87-90`).
- Los tests comparan texto y bytes exactos: las salidas publicadas con lo que calcula el motor (`tests/test_exemples.py:25-30`) y los ficheros del portal con sus originales (`tests/test_portal.py:72-75`).
- La matriz de CI incluye Windows para comprobar precisamente esto (`.github/workflows/tests.yml:18-19`).

Verificado: `git ls-files --eol` mostró 327 ficheros de texto con LF en índice y copia de trabajo y 15 sin atributo de texto; el clon tenía `core.autocrlf=false`; los 195 tests, incluidos los de integridad de paquetes, pasaron en Windows («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). No verificado: un clon con `core.autocrlf=true`.

### 7.2 Ficheros ignorados relevantes

| Patrón | Qué deja fuera | Fuente |
|---|---|---|
| `__pycache__/`, `*.py[cod]` | Bytecode de Python | `.gitignore:2-3` |
| `tmp/`, `*-build/`, `output/` | Artefactos temporales y generados | `.gitignore:6-11` |
| `_site/` | Salida por defecto del constructor del portal | `.gitignore:12` |
| `presentations-output/`, `*.pptx` | Presentaciones generadas | `.gitignore:13-15` |
| `.codex/`, `.agents/`, `.aws/` | Metadatos locales y de editor | `.gitignore:17-20` |

`sortides/` no está ignorada: sus once carpetas de demostración están versionadas y un test las compara con el motor (`tests/actualitza_exemples.py:30-43`, `tests/test_exemples.py:21-30`).

### 7.3 Otros elementos de git

Hooks, `pre-commit`, `.editorconfig`, `CODEOWNERS` y reglas de protección de ramas definidas en ficheros: «No encontrado en el código ni en specs».

## 8. Separación entre entornos

- **Mismo código en todos.** No hay perfiles ni indicadores por entorno; la única variable de entorno que lee el código Python de la aplicación es `GITHUB_SHA` (`portal/construeix.py:110`).
- **Qué llega al sitio público.** Solo la lista cerrada `PUBLICAT` y la demostración generada; no se publican el código del motor, las fuentes, el diseño, las salidas ni los tests (`portal/README.md:17`, `portal/construeix.py:8-13`).
- **Quién puede publicar.** Solo el job `publica`, que tiene permiso de escritura en Pages (`.github/workflows/portal.yml:59-61`) y se ejecuta únicamente si el job anterior marcó `publica` (`.github/workflows/portal.yml:57`); los *pull requests* solo construyen (`portal/README.md:40`).
- **CI de pruebas sin permisos de escritura** (`.github/workflows/tests.yml:8-9`).
- **Datos.** No hay base de datos ni servicio: el borrador de cada persona queda en su navegador (`portal/README.md:23`) y los ejemplos del repositorio son sintéticos (`README.md:38`). Bases de datos o datos de prueba separados por entorno: «No encontrado en el código ni en specs».
- **El motor no se despliega.** El portal no despliega ningún servicio y el motor sigue ejecutándose en local (`MANUAL-CEDIAL.md:356`).

## 9. Lo que el estándar pide y el repositorio no tiene

| Elemento | Situación |
|---|---|
| `.env.example` versionado | «No encontrado en el código ni en specs» |
| Variables distintas por entorno (desarrollo, pruebas, producción) | «No encontrado en el código ni en specs» |
| Entorno de staging o preproducción | «No encontrado en el código ni en specs» |
| Entorno de producción del motor | «No encontrado en el código ni en specs»; el manual lo plantea como opción futura (`MANUAL-CEDIAL.md:358-398`) |
| Versión de Python fijada | «No encontrado en el código ni en specs»; el manual la recomienda para una primera implantación local controlada (`MANUAL-CEDIAL.md:343-348`) |
| Contenedores | «No encontrado en el código ni en specs»; opción futura (`MANUAL-CEDIAL.md:371-383`) |
| Logs centralizados, monitorización y copias de seguridad | «No encontrado en el código ni en specs»; las copias de seguridad figuran como requisito previo a un despliegue institucional (`MANUAL-CEDIAL.md:536-544`) |

## 10. Discordancias detectadas

No se resuelven aquí; solo se anotan.

1. **`node` no figura entre los requisitos del manual.** El apartado de requisitos cita solo Python y la biblioteca estándar (`MANUAL-CEDIAL.md:227-229`), pero el entorno de CI instala node 24 porque los tests del revisor y del pipeline lo necesitan (`.github/workflows/tests.yml:32-35`).
2. **Publicación descrita frente a estado de las ramas.** `portal/README.md:40` describe que el workflow publica en `main`; en el clon local `origin/main` no contiene `.github/workflows/portal.yml` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). En el commit descrito el entorno GitHub Pages está definido en la rama, no en `main`.
3. **Carpeta de salida propuesta y no ignorada.** Los ejemplos de la documentación escriben en `sortides/MXX/` (`motor_cedial/README.md:46`), carpeta que git no ignora (`.gitignore:1-20`) y que un test recorre (`tests/test_exemples.py:21-23`). Deducido de la lectura; no verificado por ejecución.
