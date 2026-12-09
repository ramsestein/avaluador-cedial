# Despliegue

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 75–78
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

Los resultados de comandos se citan como «ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0». `<carpeta de salida>` es una carpeta nueva fuera del repositorio.

## 1. Resumen: qué se despliega de verdad

| Pieza | ¿Se despliega? | Fuente |
|---|---|---|
| Portal estático (página de entrada, tres herramientas HTML y un expediente de ejemplo) | Sí: a GitHub Pages, mediante el workflow «Portal», cuando se cumplen las condiciones del apartado 3 | `portal/README.md:38-42`, `.github/workflows/portal.yml:1` |
| Motor `motor_cedial` | No: el portal no despliega ningún servicio y el motor sigue ejecutándose en local | `MANUAL-CEDIAL.md:356`, `portal/README.md:13` |
| Servicio, API o base de datos | «No encontrado en el código ni en specs» | — |

El proyecto se declara prototipo y no producto en producción (`MANUAL-CEDIAL.md:9`), y ninguna orden activa aprobación o uso en producción (`motor_cedial/README.md:49`).

## 2. Construcción del sitio

El sitio lo construye `portal/construeix.py`. En CI se lanza como `python portal/construeix.py --sortida _site` (`.github/workflows/portal.yml:31-32`). La función `construeix()` hace, en este orden:

| Orden | Qué hace | Fuente |
|---|---|---|
| 1 | Se niega a escribir si la salida es el repositorio o una carpeta que lo contiene | `portal/construeix.py:91-93` |
| 2 | Genera la demostración ejecutando el motor sobre el expediente sintético, antes de tocar la salida | `portal/construeix.py:94`, `portal/construeix.py:52-68` |
| 3 | Vacía la carpeta de salida solo si la escribió este mismo programa | `portal/construeix.py:71-80`, `portal/construeix.py:95` |
| 4 | Escribe la marca `.portal-cedial` y un `.nojekyll` vacío | `portal/construeix.py:96-97` |
| 5 | Copia los ficheros de `PUBLICAT` | `portal/construeix.py:98-101` |
| 6 | Escribe los ficheros generados, en UTF-8 con LF | `portal/construeix.py:102-103`, `portal/construeix.py:83-86` |

- La demostración se calcula con el motor real en el momento de construir, de modo que corresponde al código publicado (`portal/README.md:13`).
- El identificador de versión es `--versio`, por defecto los siete primeros caracteres de `GITHUB_SHA` (`portal/construeix.py:110`); se guarda en `demo/dades.js` (`portal/construeix.py:63-67`) y el visor lo muestra como commit del motor (`demo/index.html:163`).

### 2.1 Lista cerrada de ficheros publicados

| Grupo | Ficheros | Fuente |
|---|---|---|
| Copiados del repositorio (12) | `index.html`, `demo/index.html`, `formulari/index.html`, `revisor/index.html`, `revisor/actors-rols.js`, `revisor/cataleg-fets.js`, `revisor/criteris-rols.js`, `revisor/guia-extraccio.js`, `revisor/identitat-m06.js`, `revisor/m06-cribratge.js`, `pipeline/index.html`, `exemples/formulari-peticionari-complet-sintetic.json` | `portal/construeix.py:30-43` |
| Generados (58) | `demo/MXX/entrada.json`, `demo/MXX/resultat.json` y `demo/MXX/informe.md` para M00–M18, más `demo/dades.js` | `portal/construeix.py:56-67` |
| Auxiliares (2) | `.portal-cedial`, `.nojekyll` | `portal/construeix.py:96-97` |

- No se publican el código del motor, las fuentes normativas, el diseño, las salidas ni los tests (`portal/README.md:17`).
- Un test falla si el sitio contiene cualquier otro fichero (`tests/test_portal.py:62-70`), si una copia no es idéntica byte a byte (`tests/test_portal.py:72-75`) o si una página carga algo de la red o enlaza fuera del sitio (`tests/test_portal.py:77-85`).
- Verificado: `python portal/construeix.py --sortida <carpeta de salida>/portal-sitio` imprimió `70 fitxers a <carpeta de salida>/portal-sitio` con código 0, y en disco había 72 ficheros que coinciden con los tres grupos («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).

## 3. Workflow «Portal» paso a paso

Definido en `.github/workflows/portal.yml:1-68`.

| Aspecto | Valor | Fuente |
|---|---|---|
| Disparadores | `push` a `main`, `pull_request`, ejecución manual (`workflow_dispatch`) | `.github/workflows/portal.yml:3-7` |
| Permisos por defecto | Lectura de contenidos | `.github/workflows/portal.yml:9-10` |
| Concurrencia | Un grupo por referencia; no cancela la ejecución en curso | `.github/workflows/portal.yml:12-14` |

Job `construeix` (`ubuntu-latest`; permisos: lectura de contenidos y de Pages; `.github/workflows/portal.yml:17-22`):

| Paso | Condición | Qué hace | Fuente |
|---|---|---|---|
| Checkout | Siempre | `actions/checkout@v7` | `.github/workflows/portal.yml:26` |
| Python | Siempre | `actions/setup-python@v7` con 3.12 | `.github/workflows/portal.yml:27-29` |
| «Construeix el lloc» | Siempre | Construye el sitio en `_site` | `.github/workflows/portal.yml:31-32` |
| «Comprova si GitHub Pages està activat» | Solo si el evento no es `pull_request` y la referencia es `refs/heads/main` | Consulta con `gh api` el `build_type` de Pages; si es `workflow` escribe `publica=true`; si no, `publica=false` y un aviso | `.github/workflows/portal.yml:35-47` |
| «Prepara l’artefacte de GitHub Pages» | Solo si `publica` es `true` | `actions/upload-pages-artifact@v5` con la carpeta `_site` | `.github/workflows/portal.yml:48-52` |

Job `publica`:

| Aspecto | Valor | Fuente |
|---|---|---|
| Dependencia y condición | Necesita `construeix` y solo corre si su salida `publica` es `true` | `.github/workflows/portal.yml:56-57` |
| Permisos | Escritura en Pages e `id-token` | `.github/workflows/portal.yml:59-61` |
| Entorno | `github-pages`, con la URL que devuelve el paso de publicación | `.github/workflows/portal.yml:62-64` |
| Paso único | `actions/deploy-pages@v5` | `.github/workflows/portal.yml:65-68` |

Condiciones para que se publique (todas a la vez):

1. El evento no es un `pull_request` y la referencia es `main` (`.github/workflows/portal.yml:37`).
2. GitHub Pages está activado con el origen «GitHub Actions» (`.github/workflows/portal.yml:33-34`, `.github/workflows/portal.yml:41-43`).
3. La construcción del mismo job ha terminado bien (`.github/workflows/portal.yml:31-32`).

Consecuencias: en un *pull request* el sitio solo se construye, para comprobar que se puede construir (`portal/README.md:40`); en `main` sin Pages activado, el workflow termina bien y deja un aviso (`.github/workflows/portal.yml:44-46`); la ejecución manual está sujeta a la misma condición de referencia (`.github/workflows/portal.yml:37`).

## 4. Secuencia de despliegue tal como está implementada

| Orden | Acción | Quién | Fuente |
|---|---|---|---|
| 1 | Tener presentes los avisos previos: el sitio es público aunque el repositorio sea privado; el formulario de ejemplo es ficticio pero sitúa el piloto en un hospital real y conviene revisarlo; no introducir datos identificativos de pacientes | Responsable del repositorio | `portal/README.md:19-23` |
| 2 | Activar Pages (una vez): Settings → Pages → Build and deployment → Source → «GitHub Actions» | Persona administradora | `portal/README.md:42` |
| 3 | Hacer `push` a `main`, o lanzar el workflow a mano desde Actions → Portal → Run workflow | Quien tenga permiso | `portal/README.md:42`, `.github/workflows/portal.yml:3-7` |
| 4 | El job `construeix` construye el sitio y comprueba si procede publicar | Automático | `.github/workflows/portal.yml:25-52` |
| 5 | El job `publica` despliega el artefacto en Pages | Automático | `.github/workflows/portal.yml:54-68` |
| 6 | Verificación posterior a la publicación | «No encontrado en el código ni en specs» | — |

## 5. Estado en el commit descrito

- En el clon local, `git log origin/main -- .github/workflows/portal.yml portal/` no devuelve ningún commit, y `git log -- .github/workflows/portal.yml portal/` devuelve solo `4de2ff5`: el workflow y el constructor existen en la rama `feat/portal-web`, no en `origin/main` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). Como solo se publica desde `main` (`.github/workflows/portal.yml:37`), con estas referencias el workflow aún no ha podido publicar.
- `git tag -l` no devuelve ninguna etiqueta («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). Versionado de entregas: «No encontrado en el código ni en specs».
- La URL del sitio solo consta como patrón con la organización sin concretar (`portal/README.md:3`). URL real: «No encontrado en el código ni en specs».
- No verificado: si Pages está activado, si el workflow se ha ejecutado alguna vez y si existe un sitio publicado (no se ha consultado GitHub).

## 6. CD, staging, pruebas de humo, aprobación manual, contenedores y rollback

| Elemento | Situación | Fuente |
|---|---|---|
| CD | Solo para el portal estático: publicación automática en cada `push` a `main` si Pages está activado. CD del motor: «No encontrado en el código ni en specs» | `.github/workflows/portal.yml:3-5`, `.github/workflows/portal.yml:54-68` |
| Staging o preproducción | «No encontrado en el código ni en specs». Lo único previo a publicar es que cada *pull request* construye el sitio sin publicarlo | `portal/README.md:40` |
| Promoción entre entornos | «No encontrado en el código ni en specs» | — |
| Tests antes de publicar | El workflow «Portal» no ejecuta la batería; los tests corren en el workflow «Proves», sin dependencia declarada entre ambos | `.github/workflows/portal.yml:25-52`, `.github/workflows/tests.yml:36-37` |
| Pruebas de humo tras desplegar | «No encontrado en el código ni en specs» | — |
| Aprobación manual | «No encontrado en el código ni en specs» como paso del workflow. Las intervenciones humanas son la activación de Pages por una persona administradora y el lanzamiento manual opcional. Reglas de protección del entorno `github-pages`: «No encontrado en el código ni en specs» | `portal/README.md:42`, `.github/workflows/portal.yml:62-64` |
| Contenedores (imágenes, arranque, parada, puertos, volúmenes) | «No encontrado en el código ni en specs» | — |
| Rollback | «No encontrado en el código ni en specs» | — |
| Trazabilidad de lo publicado | El commit (siete caracteres) queda en `demo/dades.js` y lo muestra el visor | `portal/construeix.py:110`, `demo/index.html:163` |
| Servidores, dominios, infraestructura como código | «No encontrado en el código ni en specs» | — |
| Monitorización del sitio publicado | «No encontrado en el código ni en specs» | — |

## 7. Opciones futuras que describe el manual (no existen)

El apartado 9 del manual está redactado en condicional desde el título, «Com es podria desplegar» (`MANUAL-CEDIAL.md:341`). Se cita aquí como propuesta, no como algo implantado.

| Apartado del manual | Qué propone | Estado en el repositorio |
|---|---|---|
| 9.1 Uso local controlado | Primera implantación offline o en máquina controlada: repositorio versionado, Python fijado, copia local de fuentes y paquetes, carpetas de salida con permisos restringidos, revisión humana (`MANUAL-CEDIAL.md:343-354`) | Recomendación. Lo que existe es la ejecución local de la CLI |
| 9.1 Portal estático | Compartir la página de entrada, las herramientas y un ejemplo desde GitHub Pages sin desplegar ningún servicio (`MANUAL-CEDIAL.md:356`) | Existe: apartados 2 a 4 |
| 9.2 Servicio interno | Cuando el procedimiento esté aprobado: interfaz de captura, repositorio de expedientes, worker determinista, repositorio de resultados, cola de revisión y panel de gobernanza (`MANUAL-CEDIAL.md:358-369`) | No existe |
| 9.3 Contenedor o paquete instalable | Empaquetar versión de Python, código, diseño, referencias, locks, casos de prueba e identificador de compilación en una imagen inmutable (`MANUAL-CEDIAL.md:371-383`) | No existe |
| 9.4 CI/CD y promoción entre entornos | Una pipeline institucional de ocho pasos, con revisión y aprobación jurídica o institucional y publicación de paquetes por estados (`MANUAL-CEDIAL.md:385-398`) | No existe como tal; de esos pasos, en CI solo está la ejecución de las pruebas (`.github/workflows/tests.yml:36-37`) |

El manual añade que antes de un despliegue institucional habría que incorporar autenticación, cifrado, registro de accesos, retención y copias de seguridad (`MANUAL-CEDIAL.md:534-547`), y sitúa el estudio de un despliegue como servicio en el último punto de su hoja de ruta (`MANUAL-CEDIAL.md:603-614`).

## 8. Qué se ha verificado y qué no

| Comprobación | Estado | Resultado o motivo |
|---|---|---|
| Construcción del sitio en una carpeta nueva fuera del repo | verificado | 70 ficheros contados y 2 auxiliares, código 0 («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0») |
| Tests del portal (`tests/test_portal.py`, 7 tests) | verificado | Pasaron dentro de la batería completa, `Ran 195 tests in 99.416s`, `OK` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0») |
| Construcción por defecto en `_site/` | no verificado | Escribiría dentro del repositorio |
| Servir o abrir el sitio construido | no verificado | La tarea no permite arrancar servidores ni se ha abierto navegador |
| Ejecución del workflow, publicación y URL | no verificado | No se ha consultado ni modificado nada en GitHub |
| Si el artefacto de Pages incluye los dos ficheros auxiliares ocultos | no verificado | Depende de la acción de subida, que no se ha ejecutado |

## 9. Discordancias detectadas

No se resuelven aquí; solo se anotan.

1. **Publicación descrita frente a estado de las ramas.** `portal/README.md:40` describe que el workflow publica en `main`; en el clon local `origin/main` no contiene ni `.github/workflows/portal.yml` ni `portal/` («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»).
2. **«Solo la lista cerrada» frente a los ficheros en disco.** `portal/README.md:17` y la cabecera de `portal/construeix.py:8-13` dicen que el sitio contiene solo `PUBLICAT` y la demostración; el constructor escribe además `.portal-cedial` y `.nojekyll` (`portal/construeix.py:96-97`) e imprime 70 ficheros cuando en disco hay 72 («ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0»). El test sí los contempla (`tests/test_portal.py:64`).
3. **Salvaguarda por test frente a workflow de publicación.** `portal/README.md:17` presenta `tests/test_portal.py` como la garantía de que no se publica ningún otro fichero; el workflow que publica no ejecuta ese test (`.github/workflows/portal.yml:25-52`). Si el resultado de «Proves» condiciona la fusión en `main`: «No encontrado en el código ni en specs».
