# Informe de escaneos de seguridad y SBOM

> **Tarea:** `T-F07-02` · **Controles:** CT-46, CT-47 · **Documento n.º** de `docs/MATRIZ_DOCUMENTAL.md`: el que fija esa ruta.
> **Estado:** propuesta del agente, pendiente de la aprobación del responsable técnico. Nada de lo que sigue está aprobado.
> **Commit escaneado:** `5c089f8` (código congelado; el último cambio de código es `44207d0`). `git diff --stat 5c089f8 -- portal scripts revisor .github pyproject.toml motor motor_cedial formulari demo pipeline index.html` no mostró diferencias al terminar.
> **Segunda ejecución (2026-12-15):** corrige los hallazgos AU-08 y AU-10 de `docs/auditorias/T-F07-07.md` (`:127`, `:134`): el registro de excepciones existe y se enlaza (§7, §10), la hora de las ejecuciones es la del log (§2) y el recuento de inserciones de HTML es el comprobado (§3.4). No se ha vuelto a ejecutar ningún escáner: los resultados, las salidas y los tres escaneos sin ejecutar (CodeQL, `gitleaks`, ZAP; AU-03) siguen como estaban.
> **Fuentes:** el árbol de trabajo en ese commit, la salida literal de cada orden (más abajo), `docs/RESUMEN_PROYECTO.md` §14, el Estándar §7.5, §7.6 y §7.10, y los ficheros que cada afirmación cita.

## 1. Resumen

| Escaneo | ¿Ejecutado? | Resultado | Estado propuesto |
|---|---|---|---|
| SAST Python (`ruff`, reglas `S`) | Sí, en esta máquina | 0 hallazgos con la configuración del proyecto; 38 hallazgos sin excepciones, todos en `tests/`, más 1 supresión en `scripts/qualitat.py:79` (§3) | Hecho; falsos positivos justificados |
| SAST JavaScript / CodeQL | **No** (`.github/workflows/codeql.yml` existe; la rama no se ha subido) | Sin resultado | `PENDING` |
| SCA (`pip-audit` vía `scripts/qualitat.py dependencies`) | Sí | Sin vulnerabilidades conocidas en las 42 herramientas fijadas. La aplicación no tiene dependencias | Hecho, con el alcance de §4 |
| Licencias | Sí (`scripts/qualitat.py llicencies`) | 43 componentes, 43 con licencia admitida | Hecho |
| SBOM | Sí (`scripts/qualitat.py sbom`) | `docs/generada/sbom.json` vigente, 43 componentes, CycloneDX 1.5 | Hecho, con los límites de §5 |
| Secretos, árbol de trabajo | Sí, por patrones (no es un escáner de secretos) | 0 secretos; 9 coincidencias de patrón, todas valores de prueba, nombres de variable o texto (§6) | Hecho, con alcance limitado |
| Secretos, historial de git | Sí, por patrones, todas las ramas | 0 secretos; 10 coincidencias, mismas familias (§6) | Hecho, con alcance limitado |
| Secretos, `gitleaks` | **No** (el flujo `Qualitat` lo define; la herramienta no está en esta máquina) | Sin resultado | `PENDING` |
| DAST (OWASP ZAP) | **No** (definido en `.github/workflows/qualitat.yml:97-104`, no ejecutado) | Sin resultado | `PENDING` |
| Imágenes de contenedor | N/A propuesto (§8) | No hay imagen propia | `N/A` propuesto |
| Infraestructura como código | N/A propuesto (§8) | No hay Terraform, Docker, Compose ni Kubernetes | `N/A` propuesto |

**Vulnerabilidades críticas o altas detectadas por los escáneres ejecutados: 0.** No hay, por tanto, nada que corregir ni excepción que registrar. Eso no equivale a «sin vulnerabilidades»: el SAST es de un solo lenguaje, el SCA solo cubre las herramientas de desarrollo y los otros tres escaneos del control CT-46 (CodeQL, `gitleaks`, ZAP) no se han ejecutado.

**Estado propuesto de los controles:** CT-46 `PENDING` y CT-47 `PENDING` (con «Propuesto `PASS`» solo para la parte de SBOM, licencias y procedencia de CT-47; ver §9).

## 2. Entorno y herramientas

| Dato | Valor |
|---|---|
| Fecha y hora de las ejecuciones | 2026-12-15, de las 00:35 a las 00:50 (+09:00): `docs/logs/T-F07-02_20261215-0050.md:18` → «2026-12-15 00:35 / 00:50 (+09:00)». La primera versión de este informe decía «01:10», hora imposible: su commit, `554c329`, es de las 00:52:45 (`git log -1 --format=%ad --date=iso 554c329`) |
| Sistema | Windows 11, Git Bash |
| Python | 3.12.10 (el del entorno virtual de desarrollo) |
| `ruff` | 0.17.7 (fijado en `requirements-dev.in:4`) |
| `pip-audit` | 2.10.1 (fijado en `requirements-dev.in:8`) |
| `git` | 2.56.1 |
| `node` | 24.15.0 |
| Árbol de trabajo | Sin cambios en ficheros de código respecto de `5c089f8` (`git status --short` solo mostraba documentos de otros agentes) |
| Datos de cobertura | No se midió cobertura en esta tarea |
| Red | `pip-audit` consulta su base de vulnerabilidades por red; el resto es local |

Las herramientas son las del proyecto, instaladas con `requirements-dev.txt` (sección 11 de `docs/generada/reglas_desarrollo.md`). Los comandos usan `<venv>` para la carpeta de herramientas.

## 3. SAST de Python: `ruff` con las reglas `S`

La configuración del proyecto selecciona `S` (bandit) junto con otras reglas (`pyproject.toml:27`) y la ejecuta `python scripts/qualitat.py lint` (`scripts/qualitat.py:114-115`). Excepciones configuradas: `tests/*.py` ignora `S101`, `S311`, `S603` y `S607` (`pyproject.toml:46`); `extend-exclude` deja fuera `_site`, `_dades`, `sortides`, `exemples`, `disseny` y `referencies` (`pyproject.toml:9`); el motor no ignora ninguna regla `S` (`pyproject.toml:40`).

### 3.1. Con la configuración del proyecto

```text
$ <venv>/ruff --version
ruff 0.17.7
$ <venv>/ruff check --select S --statistics .
$ <venv>/ruff check .
All checks passed!
$ python scripts/qualitat.py lint
== lint
All checks passed!
320 files already formatted
== lint: bé
```

La primera orden no escribe nada porque no hay hallazgos (código de salida 0).

### 3.2. Sin excepciones (para listar lo exceptuado)

```text
$ <venv>/ruff check --isolated --select S --target-version py39 \
    --extend-exclude _site,_dades,sortides,exemples,disseny,referencies --statistics .
24	S603	subprocess-without-shell-equals-true
12	S607	start-process-with-partial-path
 1	S101	assert
 1	S311	suspicious-non-cryptographic-random-usage
Found 38 errors.
$ <venv>/ruff check --isolated --select S --ignore-noqa --target-version py39 \
    --extend-exclude _site,_dades,sortides,exemples,disseny,referencies --output-format concise . | tail -1
Found 39 errors.
$ <venv>/ruff check --isolated --select S --target-version py39 motor_cedial portal scripts revisor
(sin salida; código 0)
```

Los 38 hallazgos están **todos en `tests/`** (17 ficheros de prueba de los 50 que hay en el árbol); el hallazgo número 39 aparece solo al ignorar la supresión `# noqa: S603` de `scripts/qualitat.py:79`. Fuera de `tests/` y de esa línea: **0 hallazgos en `motor_cedial/`, `portal/`, `scripts/` y `revisor/`**.

### 3.3. Tratamiento de lo exceptuado (falsos positivos)

| Regla | Dónde | Decisión propuesta | Justificación |
|---|---|---|---|
| `S603`, `S607` (24 + 12) | `tests/performance/carrega.py:438,835,941`; `tests/test_accessibilitat.py:980`; `tests/test_cli.py:58`; `tests/test_copia.py:872`; `tests/test_escapament_html.py:93-94`; `tests/test_exemples.py:37,71`; `tests/test_formulari_respostes.py:93-94`; `tests/test_formulari_revisor.py:99-100`; `tests/test_guia_revisor.py:74`; `tests/test_m06.py:268-275`; `tests/test_m07.py:224-227`; `tests/test_motor_navegador.py:477-478`; `tests/test_pipeline.py:77-78`; `tests/test_portal.py:254-255`; `tests/test_revisor_actors.py:38-39,74-75`; `tests/test_revisor_antecedents.py:212-213,226`; `tests/test_revisor_exportacions.py:171-172` | Falso positivo aceptado (excepción ya escrita) | Lanzan `node`, `python` o `git` con una lista de argumentos fija, sin `shell=True` y sin datos de fuera. Se ejecutan solo en desarrollo y en CI (`pyproject.toml:44`) |
| `S101` | `tests/test_revisor_antecedents.py:477` | Falso positivo aceptado | Un `assert` en una prueba |
| `S311` | `tests/test_revisor_antecedents.py:267` | Falso positivo aceptado | Atzar de una prueba; no protege nada (`pyproject.toml:45`) |
| `S603` | `scripts/qualitat.py:79` (`# noqa: S603`) | Falso positivo aceptado | `executa` recibe siempre listas construidas por `eina()` (`sys.executable -m <herramienta>`) o `git ls-files` / `node --check` (`scripts/qualitat.py:82-83,230,238`); sin `shell=True` ni entrada externa. La supresión tiene el motivo al lado, como pide `reglas_desarrollo.md` §6 |

### 3.4. Límites del SAST

- **Falsos negativos que se conocen.** `portal/obte_pyodide.py:77` y `:114` pasan `urllib.request.urlopen` como valor por defecto de un parámetro, no como llamada, y `ruff` no lo marca (`S310`). Revisado a mano: la dirección debe empezar por `https://github.com/pyodide/pyodide/releases/download/` (`portal/obte_pyodide.py:30,80-81`) y el archivo se verifica por tamaño y huella antes de abrirlo (`portal/obte_pyodide.py:88-92`). No hay temporizador en esa llamada: ver el hallazgo H-12 de `docs/generada/revision_codigo.md`.
- **Solo Python.** El JavaScript de las páginas (19 scripts, `python scripts/qualitat.py js`) solo pasa `node --check` (sintaxis). No hay SAST de JavaScript ejecutado: lo haría CodeQL (§3.5). Como comprobación manual, la búsqueda de sumideros peligrosos (`eval`, `new Function`, `document.write`: 0; `innerHTML`/`insertAdjacentHTML`/`outerHTML`: 21 líneas con 27 apariciones en las páginas y sus scripts —`demo/index.html` 3, `formulari/index.html` 3, `pipeline/index.html` 8, `revisor/index.html` 4 y `revisor/actors-rols.js` 3; no hay ninguna `outerHTML`—, recuento con `git grep` en `5c089f8`; la interpolación de cada una se revisó en `docs/generada/revision_codigo.md` §4.3, H-19, y en `docs/auditorias/T-F07-07.md` §3.2) no sustituye a un análisis.
- `ruff` con `S` es un subconjunto de `bandit`; no es un SAST de flujo de datos.

### 3.5. CodeQL: no ejecutado

`.github/workflows/codeql.yml` está definido (Python y JavaScript/TypeScript, `queries: security-extended`, a cada pull request, a cada `push` a `main` y cada lunes; `.github/workflows/codeql.yml:6-11,27,34`). **No se ha ejecutado**: la rama `kodex/arranque-y-cierre` no se ha subido a GitHub y el responsable dijo «No toques el repo». Además, los flujos que sí han corrido en GitHub (`gh api repos/<repositorio>/actions/runs`, solo lectura, 2026-12-15) son cuatro, todos sobre `main`: «Proves» y «Portal» en `646882d` (Proves en `failure`, Portal en `success`) y en `12c2ff5` (los dos en `success`). `main` no tiene todavía el flujo `CodeQL` (`git ls-tree --name-only 12c2ff5 .github/workflows/` lista solo `portal.yml` y `tests.yml`). Resultado de CodeQL: **No encontrado en el código ni en specs**, y no hay artefacto. **Qué hace falta para cerrarlo:** subir la rama, abrir la pull request del grupo y leer la pestaña «Security → Code scanning».

## 4. SCA: dependencias

**La aplicación no tiene dependencias**: el motor y el servidor usan solo la biblioteca estándar (`portal/serveix.py:11`; `docs/generada/reglas_desarrollo.md` §11) y las páginas no cargan nada de fuera (CSP `default-src 'self'`, `portal/serveix.py:142`). El único componente de terceros que se distribuye es Pyodide, fijado por versión, tamaño y huella (`portal/pyodide.lock.json`). Las herramientas de desarrollo están en `requirements-dev.in` y se fijan con huellas en `requirements-dev.txt` (42 paquetes, `pip install --require-hashes`).

```text
$ python scripts/qualitat.py dependencies
== dependencies
No known vulnerabilities found
== dependencies: bé
$ <venv>/python -m pip_audit --version
pip-audit 2.10.1
```

La orden que ejecuta es `python -m pip_audit --require-hashes --disable-pip -r requirements-dev.txt` (`scripts/qualitat.py:289-290`).

| Vulnerabilidad | Severidad | Decisión de tratamiento | Estado |
|---|---|---|---|
| Ninguna conocida en `requirements-dev.txt` | — | — | — |

**Límites (importantes):**
- `pip-audit` cubre las **herramientas de desarrollo y de CI**, que no se despliegan. No cubre Pyodide 314.0.8 (que sí se distribuye): ninguna herramienta del proyecto comprueba sus avisos de seguridad. **No encontrado en el código ni en specs.** Se propone la pregunta `Q-145`.
- No cubre el intérprete de Python ni Node con que Sliplane construye y ejecuta (`railpack.json:5-6` pide `3.12` y `24`, versión menor o mayor, no exacta), ni las acciones de GitHub Actions, que se fijan por huella de commit (`reglas_desarrollo.md` §11) pero ningún escáner las revisa; no hay `.github/dependabot.yml` (`Q-078`).
- La base de datos de vulnerabilidades se consultó por red el 2026-12-15: el resultado es de ese día.

## 5. Licencias y SBOM

```text
$ python scripts/qualitat.py llicencies
== llicencies
  components: 43; amb llicència admesa: 43
== llicencies: bé
$ python scripts/qualitat.py sbom
== sbom
L’inventari de components és vigent.
== sbom: bé
```

### 5.1. Licencias

La comprobación (`scripts/qualitat.py:324-348`) lee la licencia declarada por cada herramienta instalada y la compara con una lista (`scripts/qualitat.py:299-300`: `Apache-2.0`, `BSD*`, `ISC`, `MIT`, `MPL-2.0`, `PSF-2.0` para lo que se distribuye; además `GPL-2.0-or-later` y `LGPL-2.1-or-later` solo para herramientas). Resultado, agrupado (de `_qualitat/llicencies.json`, que no se versiona):

| Licencia declarada (normalizada) | Componentes | Se distribuye |
|---|---|---|
| MIT | 20 | No (herramientas) |
| Apache-2.0 (incluye `packaging`, `Apache-2.0 OR BSD-2-Clause`) | 11 | No |
| BSD-2-Clause / BSD-3-Clause / BSD | 5 | No |
| MPL-2.0 | `pyodide` (1) | **Sí** (es lo único que se distribuye) |
| MPL-2.0 | `certifi`, `pathspec` (2) | No |
| PSF-2.0 | `typing-extensions`, `defusedxml` (2) | No |
| `GPL-2.0-or-later` | `pylint` | No: solo detecta bloques repetidos en desarrollo (`requirements-dev.in:7`) |
| `LGPL-2.1-or-later` | `astroid` (dependencia de `pylint`) | No |

**Compatibilidad con `docs/RESUMEN_PROYECTO.md` §14:** el resumen dice «ninguna licencia de pago en el software: Python, Pyodide (MPL-2.0: `portal/pyodide.lock.json:5`) y las herramientas de desarrollo son libres». La comprobación lo confirma para los 43 componentes. Lo único que se distribuye es Pyodide (MPL-2.0, copyleft de ficheros); las dos licencias de copyleft más fuertes (`pylint`, `astroid`) están en herramientas que no forman parte de lo desplegado. **Cuestión abierta:** el repositorio no tiene fichero de licencia (`git ls-files | grep -iE "licen|NOTICE"` no devuelve nada) y el resumen §14 lo reconoce («todos los derechos quedan reservados aunque sea público», Q-011). Pyodide es MPL-2.0 y se redistribuye en `_site/motor/pyodide/`; la obligación de entregar el aviso de licencia del componente no está resuelta: **No encontrado en el código ni en specs.** Se propone `Q-146`.

### 5.2. SBOM

`docs/generada/sbom.json` (CycloneDX 1.5, generado por `scripts/sbom.py`, `scripts/sbom.py:77-99`) es determinista, sin fecha ni número de serie, y se compara en cada ejecución (`--comprova`, hoy «vigente»). Contiene 43 componentes: Pyodide (`scope: required`, versión, huella SHA-256, licencia `MPL-2.0`, origen) y 42 herramientas (`scope: excluded`, `purl` y una huella SHA-256 cada una). El CI lo guarda como artefacto de 90 días junto con `_qualitat/` (`.github/workflows/qualitat.yml:43-52`): **el artefacto de CI no existe todavía** (el flujo no ha corrido).

**Procedencia:** Pyodide se descarga de `https://github.com/pyodide/pyodide/releases/download/314.0.8/…` y se verifica por tamaño y huella, archivo y ficheros uno a uno (`portal/obte_pyodide.py:12-13,88-92,108-109`; `portal/pyodide.lock.json`). El lugar donde se construye el sitio publica además una atestación de procedencia (`.github/workflows/portal.yml:108-127`), que no cubre lo que construye Sliplane (`Q-047`; no ejecutado).

**Lo que el SBOM no dice, y está escrito en él** (`cedial:no_inclou`, `scripts/sbom.py:34-38`): el intérprete de Python y Node de la plataforma, las acciones del CI, la imagen de ZAP, el sistema operativo. **Y lo que no dice y no está escrito:**
- Las licencias de las 42 herramientas **no constan en el SBOM** (solo la de Pyodide, `scripts/sbom.py:51`); la revisión de licencias se hace aparte, sobre las herramientas instaladas, y solo queda en `_qualitat/` (no versionado). El control CT-47 pide «SBOM, licencias y procedencia revisados»: las tres cosas existen, pero no en un mismo documento. Propuesta de corrección: `Q-147`.
- No hay relaciones de dependencia (`dependencies`) entre componentes.
- De cada herramienta hay una sola huella de las que se fijan (`cedial:abast`).
- Pyodide incorpora CPython, bibliotecas y el compilador; su SBOM interno no se publica aquí.
- La comprobación `llicencies` toma el nombre y la versión de `requirements-dev.txt` pero la licencia de lo **instalado** en la máquina que la ejecuta (`scripts/qualitat.py:333`): si lo instalado difiere de lo fijado, la licencia que se mira no es la de lo fijado. En esta ejecución el entorno se instaló con `requirements-dev.txt`, pero no se ha comprobado versión a versión.

## 6. Secretos

No hay `gitleaks`, `trufflehog` ni `detect-secrets` en esta máquina (`which` no los encuentra). El flujo `Qualitat` define `gitleaks/gitleaks-action@e0c47f4…` con `fetch-depth: 0` (`.github/workflows/qualitat.yml:54-65`), **no ejecutado**. Lo que sigue es una búsqueda por patrones hecha para este informe y **no sustituye a un escáner**. No se publica ningún valor: solo fichero, línea y tipo.

Patrones (guion `cerca_secrets.py`, en la carpeta de trabajo de la tarea, fuera del repositorio): claves AWS (`AKIA`/`ASIA`), tokens de GitHub (`ghp_`, `gho_`, `ghs_`, `ghu_`, `ghr_`, `github_pat_`), de Slack (`xox…`), claves `sk-…`, `AIza…`, bloques `-----BEGIN … PRIVATE KEY-----`, JWT, cabeceras `Authorization: Bearer|Basic` con valor literal, direcciones con credenciales (`://usuario:clave@`) y asignaciones de `password|contrasenya|secret|token|api_key|private_key` a una cadena literal de 6 o más caracteres.

### 6.1. Árbol de trabajo

```text
$ git grep -nIlE '<patrones fuertes>' HEAD -- .          # claves, tokens, JWT, bloques de clave privada
HEAD:disseny/M11-alt-risc-producte/README.md
$ python cerca_secrets.py arbre
-- total arbre: 9 coincidencias
$ git ls-files | grep -E '(^|/)\.env'
.env.example
$ git check-ignore -v .env
.gitignore:26:.env	.env
```

Tratamiento de cada coincidencia:

| Fichero:línea | Tipo | Veredicto | Justificación |
|---|---|---|---|
| `disseny/M11-alt-risc-producte/README.md:12` | patrón `sk-` | **Falso positivo** | Coincide con el final de la palabra «ri**sk-**ai-regulated-products» dentro de un nombre de fuente; sin `\b` el patrón fuerte la toma por una clave (con `\b`, 0). Hay 1 línea y 1 commit (`e475ceb`) |
| `portal/serveix.py:91` | asignación de contraseña con literal | **Falso positivo** | Son los nombres de las variables de entorno (`CEDIAL_USUARI`, `CEDIAL_CONTRASENYA`), no valores |
| `tests/servidor_de_prova.py:14` | idem | Valor de prueba ficticio | Usuario y frase fijos de prueba; no son de ningún sistema real. Observación fuera del alcance de la revisión de código (`tests/`): la norma de los agentes pide que las credenciales de prueba se generen dentro de la prueba y estas son fijas; son ficticias |
| `tests/test_desplegament.py:97`, `:274` | idem | Valor de prueba ficticio | Ídem |
| `tests/test_fum.py:217` | idem | Valor de prueba | Usuario con sufijo aleatorio y contraseña generada con `secrets.token_urlsafe` en la propia prueba |
| `tests/test_fum.py:689` | idem | Valor de prueba | Un usuario inexistente a propósito |
| `tests/performance/carrega.py:434` | idem | Valor de prueba | Usuario fijo; contraseña generada con `secrets.token_urlsafe` |
| `docs/auditorias/T-F04-07.md:35` | idem | Texto | Descripción de la búsqueda de una auditoría |
| `docs/logs/T-007_20261214-2332.md:148` | dirección con credenciales | Texto, marcador | Una orden de ejemplo con marcadores en lugar de valores |

`.env.example` es el único fichero `.env*` versionado y no contiene valores de secretos (todas las variables de credenciales están comentadas y vacías, `.env.example:13-14`). `.env` está ignorado (`.gitignore:26`).

Búsqueda adicional de datos personales (rutas locales de usuario y direcciones de correo, fuera de `docs/` y `tareas/`): 0 coincidencias. En `docs/basic_specs/documentos_validacion_pruebas/03_pruebas_e2e.md:13` hay un correo de ejemplo con un dominio ficticio (`correo.com`), parte de la norma de Kodex, que no se toca.

### 6.2. Historial de git

```text
$ git log --all -G'<patrones fuertes>' --format='%h %s'
e475ceb Initial project upload                  # el mismo falso positivo «risk-ai-…» de disseny/M11-…/README.md:12
$ git log --all --name-only --format= | sort -u | grep -E '(^|/)\.env'
.env.example
$ python cerca_secrets.py historial      # git log --all -p -U0 --format='@@C %h' (líneas añadidas, 127 commits)
-- total historial (línies afegides, totes les branques): 10 coincidències úniques
```

Las 10 coincidencias del historial son las mismas familias que las del árbol, en su posición original: `portal/serveix.py:55` (nombre de variable, `646882d`), `tests/test_desplegament.py:78` y `:221` (`646882d`), `tests/servidor_de_prova.py:13` (`c5676e1`), `tests/test_observabilitat.py:43` (`73e21de`), `tests/test_fum.py:217` y `:689` (`68103c6`), `tests/performance/carrega.py:434` (`b70896c`), `docs/auditorias/T-F04-07.md:35` (`09e66d3`) y `docs/logs/T-007_20261214-2332.md:148` (`1b599be`). Todas son valores de prueba ficticios, nombres de variable o texto. **Ningún fichero `.env` ha sido nunca añadido** (solo `.env.example`).

**Límites:** el historial se recorrió con `git log -p`, que **no muestra el diff de los commits de fusión**; el contenido de esos commits ya está en sus padres. Los ficheros binarios (`marca/clinic-barcelona.png`, Pyodide, que no se versiona) no se miran. La búsqueda es por patrones conocidos y no detecta secretos de otra forma (una contraseña corta, una clave sin prefijo). No es un escaneo de entropía.

**No es un secreto, pero sí un dato en el historial público:** el resumen registra que dos scripts antiguos con nombres de personas y el texto de un borrador de dictamen siguen en los commits anteriores a `646882d` (R-013, `docs/RESUMEN_PROYECTO.md:445`; Q-013). Este informe no los ha buscado; sigue pendiente la decisión sobre reescribir el historial.

## 7. Tratamiento de hallazgos de los escáneres

| ID | Escáner | Hallazgo | Severidad propuesta | Decisión | Estado |
|---|---|---|---|---|---|
| E-01 | `ruff S` | 38 hallazgos de `S101/S311/S603/S607` en `tests/` y 1 supresión en `scripts/qualitat.py:79` | Informativa | Falso positivo aceptado (§3.3) | Cerrado, a confirmar por el responsable |
| E-02 | `pip-audit` | Sin hallazgos | — | — | — |
| E-03 | licencias | Sin licencias rechazadas | — | — | — |
| E-04 | patrones de secretos | 19 coincidencias (9 en el árbol, 10 en el historial, mismas familias), 0 secretos | Informativa | Falsos positivos y valores de prueba (§6) | Cerrado, a confirmar |
| E-05 | revisión manual de `obte_pyodide.py` | `urlopen` sin temporizador (falso negativo de `ruff`) | Baja | Tarea de corrección propuesta (H-12 de `revision_codigo.md`) | Abierto |

**No hay vulnerabilidades críticas ni altas, ni excepciones de riesgo vigentes.** El registro de excepciones de seguridad existe: `docs/generada/seguridad/excepciones.md` (`T-F07-03`; ruta de `docs/MATRIZ_DOCUMENTAL.md:80`; Q-025 pregunta si debe ser otra). Todas sus filas son propuestas y ninguna está aprobada (`docs/generada/seguridad/excepciones.md:4` → «Ninguna excepción está aprobada»), de modo que «vigente» sigue siendo «ninguna». Se escribió sin leer este informe (`docs/generada/seguridad/excepciones.md:6` → «No he leído `docs/generada/informe_escaneos.md`»), y por eso los hallazgos de esta tabla se asignan aquí a sus filas (citas @ `b1ab940`; la segunda ejecución de `T-F07-03` puede cambiar los números de línea, no los identificadores):

| Hallazgo | Fila del registro | Qué dice la fila |
|---|---|---|
| E-01 (`ruff S` en `tests/`, supresión de `scripts/qualitat.py:79`) | EX-T02 (`excepciones.md:41`) y EX-T03 (`:42`) | Reglas `S101`, `S311`, `S603` y `S607` desactivadas en las pruebas; 12 `# noqa`, ninguno `nosec`, `type: ignore` ni `pragma`. Coincide con §3.3 |
| Carpetas que `ruff` no mira (§3, `pyproject.toml:9`) | EX-T04 (`excepciones.md:43`) | `_site`, `_dades`, `sortides`, `exemples`, `disseny`, `referencies` |
| E-04 (patrones de secretos) | EX-12 (`excepciones.md:31`) para los nombres de dos personas en el historial público (R-013), que este informe no buscó (§6.2); el resto son falsos positivos y valores de prueba, sin fila | EX-12 no es dispensable sin decisión expresa (`excepciones.md:53`) |
| E-05 (`urlopen` sin temporizador) | EX-T09 (`docs/generada/seguridad/excepciones.md:53 @ f90107a`) | Excepción propuesta, `PENDING`, con la corrección de H-12 de `docs/generada/revision_codigo.md` (un `timeout`); antes decía «sin excepción» porque EX-T09 no existía |
| Pyodide, Python y Node de la plataforma sin escáner (§4, `Q-145`) | EX-T06 (`excepciones.md:45`), con HS-12 y R-023 (`:66`) | Versiones no exactas y componentes sin escaneo |
| CodeQL y `gitleaks` sin ejecutar (§3.5, §6) | EX-T04 (`excepciones.md:43`) y EX-T07 (`:46`) los citan como control compensatorio «no ejecutado»; R-025 (`:68`) | Ningún análisis del CI se ha ejecutado |
| ZAP sin ejecutar y sin bloquear (§1, §10) | EX-T05 (`excepciones.md:44`), `Q-144` | `fail_action: false`; «Avisos de ZAP registrados aquí: ninguno» |

El registro no tiene filas de resultados de escáneres de CI (`docs/generada/seguridad/excepciones.md:83`) porque ninguno se ha ejecutado; cuando se ejecuten, sus avisos entran en este informe y en ese registro (`excepciones.md:5`, `:78`).

## 8. Contenedores e infraestructura

- **Imágenes de contenedor:** `N/A` propuesto. El proyecto no construye ninguna imagen: Sliplane construye desde GitHub con Railpack (`railpack.json`, ADR-003) y `AGENTS.md` §17 prohíbe añadir un Dockerfile o un docker-compose. `git ls-files | grep -iE "dockerfile|docker-compose"` solo encuentra documentos de `docs/` y la ADR-003. La imagen de ZAP del flujo `Qualitat` es de una herramienta del CI, está fijada por su huella `sha256` (`.github/workflows/qualitat.yml:101`) y no se ha escaneado. La imagen base con la que Railpack construye en Sliplane no es del proyecto y su contenido no se conoce: **No encontrado en el código ni en specs.**
- **Infraestructura como código:** `N/A` propuesto. No hay ficheros de Terraform, Helm, Kubernetes ni Compose (`git ls-files | grep -iE "\.tf$|helm|kubernetes|docker-compose"`: vacío). La configuración de despliegue es `railpack.json`, de 21 líneas, y los cinco flujos de `.github/workflows/`. **No se ha ejecutado ningún linter de flujos** (`actionlint`, `zizmor`): la revisión manual de los flujos está en `docs/generada/revision_codigo.md` §4.4.
- **Por qué `N/A` y no `PASS`:** la aprobación de un `N/A` corresponde al responsable del proyecto. Mientras Sliplane construya con Railpack, la imagen no es del proyecto; si se pasara a un Dockerfile, el control volvería a aplicar.

## 9. Criterios de aceptación de la tarea y estado propuesto

| Criterio | Evidencia | Estado propuesto |
|---|---|---|
| Se indica herramienta, versión, commit y ejecución de cada escaneo | §2 y cada orden con su salida; CodeQL, `gitleaks` y ZAP, no ejecutados y dicho | `PENDING` (falta ejecutar tres escaneos en CI) |
| Cada vulnerabilidad tiene severidad, decisión y estado; no hay críticas o altas sin corrección o excepción | §7: ninguna crítica o alta | Propuesto `PASS` para lo ejecutado; no concluye mientras falten los tres escaneos |
| Los falsos positivos están justificados | §3.3 y §6.1 | Propuesto `PASS` |
| Las licencias son compatibles con el resumen §14 | §5.1, 43 de 43; queda la cuestión del fichero de licencia del proyecto | Propuesto `PASS` para los componentes; cuestión `Q-146` |

**CT-46** (SAST, DAST, SCA, secretos, imágenes e IaC ejecutados; sin críticas ni altas sin excepción): `PENDING`. SAST de Python, SCA y secretos por patrones: hechos. Faltan CodeQL (SAST de JavaScript y de Python en profundidad), `gitleaks` y ZAP, que existen como flujos y no se han ejecutado; imágenes e IaC, `N/A` propuesto.
**CT-47** (SBOM, licencias y procedencia revisados): `PENDING`. Propuesto `PASS` para SBOM, licencias de los 43 componentes y procedencia de Pyodide; quedan el artefacto de CI y las dos cuestiones de §5.

## 10. Qué tiene que hacer quién para cerrarlo

| Quién | Qué |
|---|---|
| Responsable técnico | Subir `kodex/arranque-y-cierre` y abrir la pull request del grupo (Q-044); leer el resultado de `CodeQL`, de `gitleaks` (job `secrets`) y de ZAP (artefacto `zap-<commit>`), y pasarlos a este informe; aprobar o rechazar los `N/A` de §8 |
| Responsable de seguridad | Decidir si ZAP debe bloquear (hoy `fail_action: false`, `.github/workflows/qualitat.yml:103`; el Estándar §7.6 exige bloquear ante críticas o altas) y decidir, fila por fila, las excepciones de `docs/generada/seguridad/excepciones.md` que traten lo de este informe (EX-T02 a EX-T07, EX-12; `excepciones.md:75`), y resolver Q-025 (ruta del registro) |
| Responsable técnico | Decidir la licencia del proyecto y el aviso de Pyodide (`Q-146`) |

## 11. Citas y verificación

Las citas de código `ruta:líneas` de este informe son del commit `5c089f8`; las de documentos (`docs/…`, `portal/README.md`), de `b1ab940`; las de logs, del árbol de trabajo. Se comprobaron con un guion que lee cada fichero con `git show <commit>:<ruta>` y verifica que el número de línea existe. En la segunda ejecución el guion revisó 676 citas de los cuatro informes corregidos (676 correctas, 0 fallidas); el resultado está en el log de la tarea. El guion comprueba que la línea existe, no que diga lo que se afirma; eso se leyó a mano.
