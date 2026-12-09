# Arquitectura real — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 15–22 y 27
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Contexto

**Qué es.** Un proyecto «per construir un motor traçable per a software: qualificació i classificació MDR, vies reguladores aplicables i anàlisi separada d’AI Act» (`README.md:3`). Su estado declarado es «prototip executable no aprovat institucionalment» (`MANUAL-CEDIAL.md:4`): los resultados son propuestas y registros de revisión, y la decisión institucional queda fuera del cálculo (`MANUAL-CEDIAL.md:9`). El cálculo es determinista para la misma entrada, código y paquete de reglas; no consulta la web ni un modelo de IA y no trata un dato desconocido como un «no» (`MANUAL-CEDIAL.md:32-40`). Cada resultado se marca con `mode: prototip_no_aprovat` y `habilitat_per_dictamens: False` (`motor_cedial/m05.py:295-296`); M17 usa el modo `institucional_no_automatitzable` (`motor_cedial/m17.py:30`).

**Actores.**

| Actor | Papel | Fuente |
|---|---|---|
| Persona solicitante | Rellena el formulario y descarga un JSON de preparación | `index.html:60-62` |
| Persona revisora | Contrasta las declaraciones en el revisor, exporta entradas del motor y consulta el pipeline | `index.html:66-68`, `index.html:79-81` |
| Operador del motor | Ejecuta la CLI en un «Ordinador controlat, amb Python» con una copia del repositorio | `index.html:72-74` |
| Órgano institucional (CEDIAL) | Adopta la decisión; M17 solo registra una decisión ya adoptada | `MANUAL-CEDIAL.md:61`, `motor_cedial/m17.py:27-29` |
| Persona administradora del repositorio | Activa GitHub Pages para que el portal se publique | `portal/README.md:42` |
| GitHub Actions | Ejecuta la batería de pruebas y construye o publica el portal | `.github/workflows/tests.yml:36-37`, `.github/workflows/portal.yml:31-32` |

El manual enumera además «rols operatius recomanats» (`MANUAL-CEDIAL.md:551-561`); son una recomendación organizativa: el código no implementa usuarios ni permisos (véase «Límites»).

**Límites del sistema.**

- Dentro: 19 módulos M00–M18 invocables por la CLI (`motor_cedial/__main__.py:8`, `motor_cedial/__main__.py:76`), tres herramientas HTML locales y un portal estático que las enlaza (`MANUAL-CEDIAL.md:295`).
- Fuera por decisión de diseño: reglas, clases y flujos IVDR (`disseny/decisions/P-SCOPE-001-software-mdr-only.md:7`) y la decisión institucional (`MANUAL-CEDIAL.md:61`).
- No implementado: autenticación, permisos, cifrado, retención y registro de acceso; el manual los exige para «un desplegament real» (`MANUAL-CEDIAL.md:291`) y el formulario local declara que no los implementa (`formulari/README.md:9`). El motor no autentica revisores ni evidencias (`motor_cedial/m05.py:311`) y una huella no es una firma electrónica (`MANUAL-CEDIAL.md:549`).
- Base de datos, servicio en red, API remota y contenedores: «No encontrado en el código ni en specs». El manual solo los describe como posibilidad futura («Servei intern», «Contenidor o paquet instal·lable») (`MANUAL-CEDIAL.md:358-383`).

## 2. Componentes

| Componente | Ubicación | Responsabilidad | Fuente |
|---|---|---|---|
| CLI | `motor_cedial/__main__.py` | Lee la entrada JSON, importa el módulo pedido, escribe tres ficheros y muestra estado y huella | `motor_cedial/__main__.py:73-93` |
| Módulos M00–M18 | `motor_cedial/m00.py` … `motor_cedial/m18.py` | Cada uno expone `evaluate` (resultado) y `report` (informe Markdown), que la CLI invoca por nombre | `motor_cedial/__main__.py:18-22` |
| Utilidades comunes | `motor_cedial/m05.py` | Errores `InputError` y `PackageError`, JSON canónico, `digest` y validadores; los demás módulos los importan de aquí | `motor_cedial/m05.py:29-52`, `motor_cedial/m00.py:6` |
| Paquetes bloqueados | `motor_cedial/paquet-mXX.lock.json` | Inventario de ficheros con su SHA-256, que el módulo comprueba antes de calcular | `motor_cedial/paquet-m14.lock.json:6-19`, `motor_cedial/m05.py:115-123` |
| Contratos de entrada | `motor_cedial/contracte-*.md` | Describen los campos admitidos y forman parte del paquete bloqueado | `motor_cedial/contracte-m14.md:3`, `motor_cedial/m14.py:12` |
| Diseño | `disseny/` | Mapa, formularios JSON, tablas de decisión, casos y decisiones | `MANUAL-CEDIAL.md:73-74` |
| Base documental | `referencies/` | Fuentes, fichas, PDF locales y notas de verificación | `MANUAL-CEDIAL.md:72` |
| Formulario | `formulari/index.html` | Recoge declaraciones del solicitante; no calcula | `formulari/README.md:5-7` |
| Revisor | `revisor/index.html` y seis scripts | Supervisión humana entre formulario y motor; exporta entradas M04, M05 y M06 | `revisor/index.html:17-24`, `revisor/index.html:53-57`, `revisor/index.html:404` |
| Pipeline | `pipeline/index.html` | Identifica el módulo de un JSON y propone los pasos y comandos siguientes | `pipeline/index.html:15`, `pipeline/index.html:27` |
| Portal | `index.html`, `demo/index.html`, `portal/` | Página de entrada, visor de la demostración y constructor del sitio estático | `portal/README.md:7-11`, `portal/construeix.py:89-104` |
| Ejemplos y salidas | `exemples/`, `sortides/` | Entradas sintéticas y resultados publicados que las pruebas comparan con el motor | `MANUAL-CEDIAL.md:77-79`, `tests/test_exemples.py:25-30` |
| Pruebas | `tests/` | `unittest`; el JavaScript de las herramientas se ejecuta con `node` | `.github/workflows/tests.yml:32-37`, `tests/test_pipeline.py:38` |
| Generador de guía | `revisor/genera-guia.py` | Construye la ayuda del revisor desde cuestionarios y tablas versionados; imprime, no sobrescribe | `revisor/genera-guia.py:1`, `revisor/genera-guia.py:127-133` |
| Scripts de dictamen | `build_patient_discovery_dictamen.py`, `build_veuclin_cat_dictamen.py` | Generan documentos `.docx` con el módulo externo `docx`; no importan el motor | `build_patient_discovery_dictamen.py:4`, `build_patient_discovery_dictamen.py:779-780`, `build_veuclin_cat_dictamen.py:14` |

```mermaid
flowchart LR
  Sol(["Persona solicitante"])
  Rev(["Persona revisora"])
  Ope(["Operador con Python"])
  Org(["Órgano institucional CEDIAL"])
  subgraph NAV["Navegador · ficheros HTML sin servidor"]
    F["formulari/index.html"]
    R["revisor/index.html + scripts JS"]
    P["pipeline/index.html"]
  end
  subgraph PY["Copia local del repositorio · Python"]
    CLI["CLI motor_cedial/__main__.py"]
    MOD["Módulos m00.py … m18.py"]
    LOCK[("paquet-mXX.lock.json")]
    DIS["disseny/ · tablas, formularios JSON, decisiones"]
    REF["referencies/ · copias locales de fuentes"]
    OUT[("Carpeta de salida · entrada.json, resultat.json, informe.md")]
    PB["portal/construeix.py + expedient_demo.py"]
    SITE[("_site/ · index, herramientas y demo")]
  end
  Sol --> F
  F -- "JSON de preparación · descarga y carga manual" --> R
  Rev --> R
  R -- "entradas M04, M05, M06 · descarga manual" --> CLI
  Ope --> CLI
  Org -. "decisión ya adoptada, declarada en la entrada M17" .-> CLI
  CLI --> MOD
  MOD -- "comprueba SHA-256" --> LOCK
  LOCK --> DIS
  LOCK --> REF
  CLI --> OUT
  OUT -- "resultat.json · carga manual" --> P
  P -- "módulos siguientes y comando" --> Rev
  PB -- "ejecuta los 19 módulos" --> MOD
  PB -- "lista PUBLICAT + demo generada" --> SITE
```

Notas sobre el diagrama:

- Un módulo sigue siempre el mismo orden: `validate`, `load_package`, reglas y resultado (`motor_cedial/m05.py:127-130`). Las tablas de `disseny/` aportan los metadatos de cada regla (`motor_cedial/m05.py:124-125`); la lógica ejecutable está en el código Python (`disseny/decisions/P-M05-001-prototip.md:7`).
- Las herramientas no se llaman entre sí: intercambian ficheros JSON que la persona descarga y carga (`formulari/index.html:460`, `revisor/index.html:19`, `pipeline/index.html:16`). El formulario reutiliza dos scripts del revisor (`formulari/index.html:175-176`) y `revisor/criteris-rols.js` es una copia del catálogo de `disseny/` para abrir el revisor sin servidor (`revisor/README.md:9`).
- `disseny/mapa-motor.json` es un manifiesto de módulos «No executable» (`disseny/README.md:4`).

## 3. Despliegue

Cómo se ejecuta y se publica hoy:

1. **Motor, en local.** Desde la raíz del proyecto, con `python -m motor_cedial` (`motor_cedial/README.md:43-47`); requiere Python 3.9 o posterior y solo la biblioteca estándar, sin red ni cuenta externa (`MANUAL-CEDIAL.md:229`).
2. **Herramientas HTML, como fichero local.** `formulari/index.html` se abre directamente en un navegador (`MANUAL-CEDIAL.md:282`); revisor, pipeline y página de entrada son también ficheros HTML locales (`MANUAL-CEDIAL.md:295`).
3. **Portal estático.** `python portal/construeix.py` escribe el sitio en `_site/` (`portal/README.md:27-32`); copia byte a byte la lista cerrada `PUBLICAT` y genera `demo/` ejecutando el motor (`portal/construeix.py:30-43`, `portal/construeix.py:52-68`, `portal/construeix.py:98-103`). El código del motor, las fuentes, el diseño, las salidas y los tests no se publican (`portal/README.md:17`). El constructor se niega a escribir sobre el repositorio y solo reescribe carpetas que marcó él (`portal/construeix.py:71-80`, `portal/construeix.py:92-93`).
4. **Publicación en GitHub Pages.** El workflow «Portal» se dispara con push a `main`, pull request o manualmente (`.github/workflows/portal.yml:3-7`), construye con Python 3.12 (`.github/workflows/portal.yml:26-32`) y solo publica si no es un pull request, la rama es `main` y la API de GitHub devuelve `build_type` igual a `workflow` (`.github/workflows/portal.yml:35-47`); el job `publica` usa `deploy-pages` (`.github/workflows/portal.yml:54-68`). Si Pages no está activado, el workflow termina bien y deja un aviso (`portal/README.md:40`).
5. **Integración continua.** El workflow «Proves» ejecuta `python -m unittest discover -s tests -v` en cuatro combinaciones de sistema y Python (`.github/workflows/tests.yml:22-26`, `.github/workflows/tests.yml:36-37`).

Si GitHub Pages está activado y el portal está publicado en este momento: no verificable desde el repositorio; `portal/README.md` usa un marcador de posición para la organización en la URL (`portal/README.md:3`). Un sitio de Pages sería público aunque el repositorio sea privado (`portal/README.md:21`).

Entornos diferenciados (desarrollo, preproducción, producción), infraestructura como código, imágenes de contenedor y promoción entre entornos: «No encontrado en el código ni en specs». El manual los plantea en condicional: fase inicial recomendada de uso local (`MANUAL-CEDIAL.md:343-354`) y una pipeline institucional que «hauria de fer» ocho pasos (`MANUAL-CEDIAL.md:385-398`).

```mermaid
flowchart TB
  subgraph LOCAL["Equipo local"]
    CLON["Clon del repositorio"]
    PYT["Python 3.9 o posterior · python -m motor_cedial"]
    NAV["Navegador · HTML abiertos como fichero"]
    SAL[("Carpeta de salida nueva")]
    BLD["python portal/construeix.py"]
    LSITE[("_site/ local")]
    CLON --> PYT --> SAL
    CLON --> NAV
    CLON --> BLD --> LSITE
  end
  subgraph GH["GitHub"]
    REM["Repositorio remoto"]
    subgraph ACT["GitHub Actions"]
      T["Workflow Proves · unittest · Ubuntu y Windows · Python 3.9 y 3.12 · node 24"]
      B["Workflow Portal · job construeix · Python 3.12"]
      PUB["Workflow Portal · job publica · deploy-pages"]
    end
    PAGES[("GitHub Pages · sitio estático")]
  end
  CLON -- "push o pull request" --> REM
  REM --> T
  REM --> B
  B -- "solo en main y con Pages en origen GitHub Actions" --> PUB
  PUB --> PAGES
  VIS(["Visitante con navegador"]) --> PAGES
```

## 4. Integraciones externas

- **En ejecución: ninguna.** `evaluate` se declara sin red, reloj implícito, texto generado ni efectos laterales (`motor_cedial/m05.py:128`) y las pruebas lo comprueban sustituyendo `socket.socket` por un fallo (`tests/test_m05.py:72`). Las pruebas del portal rechazan enlaces a otros hosts y llamadas `fetch(` o `XMLHttpRequest` en las páginas (`tests/test_portal.py:77-81`).
- **Fuentes normativas.** Son copias locales cuyas huellas entran en el paquete bloqueado (`motor_cedial/m05.py:114`); las fuentes web son material de revisión y el motor no debe depender de consultas web en ejecución (`AGENTS.md:7`).
- **En construcción y publicación.** Acciones de GitHub (`checkout`, `setup-python`, `setup-node`, `upload-pages-artifact`, `deploy-pages`) (`.github/workflows/tests.yml:28-35`, `.github/workflows/portal.yml:50`, `.github/workflows/portal.yml:68`), la API de GitHub mediante `gh api` (`.github/workflows/portal.yml:41`) y GitHub Pages como alojamiento.
- **Navegador.** El formulario usa `localStorage` para el borrador (`formulari/index.html:455-456`); en el revisor y el pipeline no hay ninguna referencia a `localStorage` (búsqueda textual; no hay línea citable).
- Bases de datos, colas, proveedores de identidad, correo, API de terceros, telemetría: «No encontrado en el código ni en specs».

## 5. Flujos críticos

### 5.1 Formulario → revisor → motor → pipeline

1. El formulario exporta `<expedient>-preparacio.json` con `format: cedial-formulari-preparacio-1.0` y `estat: declaracions_pendents_de_revisio` (`formulari/index.html:435`, `formulari/index.html:460`).
2. El revisor carga ese JSON y convierte cada respuesta en un hecho en estado `declarat`, pendiente de contraste (`revisor/index.html:292-293`); la persona revisora registra valor, estado, evidencias y justificación (`revisor/index.html:36`).
3. El revisor exporta el registro de supervisión y las entradas ejecutables de M05, M06 y M04 (`revisor/index.html:336-337`, `revisor/index.html:346-347`). La de M06 exige haber cargado una entrada `M06-2.0` que ya incluya la entrada M05 y su huella (`revisor/index.html:302-303`).
4. La CLI ejecuta el módulo, escribe `entrada.json`, `resultat.json` e `informe.md` en una carpeta nueva e imprime la huella del resultado (`motor_cedial/__main__.py:81-89`).
5. El pipeline carga un resultado o una entrada, muestra los módulos siguientes, qué antecedentes debe incorporar su entrada y el comando (`pipeline/index.html:56-69`, `pipeline/index.html:84-91`). No ejecuta Python ni fabrica entradas (`pipeline/index.html:27`, `pipeline/index.html:90`).
6. Para el resto de módulos, la entrada se prepara según el contrato correspondiente (`revisor/README.md:20`); el único código del repositorio que construye la cadena completa de entradas es la demostración del portal (`portal/expedient_demo.py:104-119`).

### 5.2 Cadena de módulos con antecedentes y huellas SHA-256

- **Huella.** `digest` es el SHA-256 del JSON canónico (claves ordenadas, separadores compactos, sin `NaN`) (`motor_cedial/m05.py:35-39`). Cada resultado incluye `reproduccio` con la huella de la entrada, la del paquet y la del fichero fuente del módulo (`motor_cedial/m05.py:307-309`); por eso un cambio de código altera las huellas de los resultados y obliga a recalcular las de los ejemplos (`tests/actualitza_exemples.py:7-9`).
- **Antecedentes.** El módulo descendiente recibe la *entrada* del antecedente, la vuelve a evaluar y rechaza una huella que no coincida:

| Módulo | Antecedentes que recalcula | Campos de la entrada | Comprobación |
|---|---|---|---|
| M06 | M05 | `entrada_m05`, `resultat_m05_sha256` | `motor_cedial/m06.py:157-158` |
| M07 | M06 (y, por él, M05) | `entrada_m06`, `resultat_m06_sha256` | `motor_cedial/m07.py:83-84` |
| M09 | M08 | `entrada_m08`, `resultat_m08_sha256` | `motor_cedial/m09.py:88-89` |
| M10 | M09 | `entrada_m09`, `resultat_m09_sha256` | `motor_cedial/m10.py:32` |
| M11 | M07, M09, M10 | `sha_m07`, `sha_m09`, `sha_m10` | `motor_cedial/m11.py:96-100` |
| M12 | M09, M10 | `sha_m09`, `sha_m10` | `motor_cedial/m12.py:95-98` |
| M13 | M08, M09, M10 | `sha_m08`, `sha_m09`, `sha_m10` | `motor_cedial/m13.py:92-95` |
| M15 | M14 | `entrada_m14`, `resultat_m14_sha256` | `motor_cedial/m15.py:94-95` |
| M16 | M15 (y, por él, M14) | `entrada_m15`, `resultat_m15_sha256` | `motor_cedial/m16.py:40-41` |

El pipeline mantiene la misma tabla de antecedentes y campos de huella (`pipeline/index.html:40`).

- **Sin recálculo de antecedentes.** M00–M04, M05, M08, M14, M17 y M18 solo importan utilidades de `m05` (`motor_cedial/m00.py:6`, `motor_cedial/m04.py:5`, `motor_cedial/m08.py:7`, `motor_cedial/m14.py:4`, `motor_cedial/m17.py:4`, `motor_cedial/m18.py:4`). M14 recibe `resultats_parcials` como un objeto del que solo comprueba el tipo (`motor_cedial/m14.py:27`); M18 recibe `decisio_m17` como objeto declarado (`motor_cedial/m18.py:30`); M07 declara que no lee el resultado de M04 (`motor_cedial/m07.py:187`).
- **Controles añadidos a la huella.** La fecha del descendiente no puede preceder a la del antecedente (`motor_cedial/m06.py:78`, `motor_cedial/m07.py:47`) y unidad y expediente deben coincidir (`motor_cedial/m07.py:110-111`, `motor_cedial/m15.py:98-99`).
- **Propagación de estados.** Un antecedente pendiente o en revisión detiene al descendiente sin convertirse en negativo (`motor_cedial/m07.py:117-120`, `motor_cedial/m10.py:39-41`).
- **Integridad del paquete.** En cada evaluación `load_package` compara el inventario del lock y el SHA-256 de los bytes de cada fichero, y lanza `PackageError` si algo cambió (`motor_cedial/m05.py:115-123`). El lock de un descendiente incluye el lock del antecedente (`motor_cedial/m06.py:51`, `motor_cedial/m07.py:23`, `motor_cedial/m15.py:17`, `motor_cedial/m16.py:13`) y M00 fija los locks M05–M13 (`motor_cedial/m00.py:10`, `motor_cedial/m00.py:16`). `.gitattributes` fuerza finales de línea LF porque las huellas son de bytes (`.gitattributes:1-3`).
- **Puerta de gobernanza.** M14 solo resuelve con un paquete registrado en su tabla bloqueada y una matriz no vacía (`motor_cedial/m14.py:32-43`); la tabla actual no registra reglas ni paquetes (`disseny/M14-obligacions/taules-decisio.json:1`). En consecuencia M15 queda sin matriz que verificar (`motor_cedial/m15.py:100-102`) y M16 no prepara propuesta (`motor_cedial/m16.py:49-56`). M18 abre tareas y no recalcula (`motor_cedial/m18.py:42-48`).

### 5.3 Demostración del portal

`portal/expedient_demo.py` ejecuta los 19 módulos en orden y construye cada entrada con la entrada y la huella de sus antecedentes en el momento de ejecutar (`portal/expedient_demo.py:104-119`, `portal/expedient_demo.py:147-150`); `tests/test_portal.py` fija el estado y la conclusión esperados de cada módulo (`tests/test_portal.py:14-23`).

## 6. Stack tecnológico

| Componente | Tecnología | Versión | Fuente |
|---|---|---|---|
| Motor y CLI | Python, solo biblioteca estándar (`argparse`, `importlib`, `json`, `hashlib`, `pathlib`) | 3.9 o posterior; la CI usa 3.9 y 3.12 | `MANUAL-CEDIAL.md:229`, `motor_cedial/__main__.py:1-5`, `.github/workflows/tests.yml:23-26` |
| Paquete `motor_cedial` | Python | `__version__` 0.1.0 | `motor_cedial/__init__.py:2` |
| Formulario | HTML, CSS y JavaScript en línea, más dos scripts locales del revisor | «Versió 0.1.0 · 20/09/2026» | `formulari/index.html:175-178`, `formulari/index.html:173` |
| Revisor | HTML y JavaScript (seis scripts locales) | Herramienta: «No encontrado en el código ni en specs»; guía de extracción 2.0.0 | `revisor/index.html:53-57`, `revisor/genera-guia.py:125` |
| Pipeline | HTML y JavaScript en línea | «No encontrado en el código ni en specs» | `pipeline/index.html:31-33` |
| Constructor del portal | Python, biblioteca estándar | Identificador = commit corto tomado de `GITHUB_SHA` | `portal/construeix.py:15-20`, `portal/construeix.py:110` |
| Persistencia | Ficheros JSON y Markdown; borrador en `localStorage` | — | `motor_cedial/__main__.py:83-85`, `formulari/index.html:455-456` |
| Pruebas | `unittest` y `node` | node 24 | `.github/workflows/tests.yml:33-37` |
| CI/CD | GitHub Actions: `checkout@v7`, `setup-python@v7`, `setup-node@v7`, `upload-pages-artifact@v5`, `deploy-pages@v5` | las indicadas | `.github/workflows/tests.yml:28-33`, `.github/workflows/portal.yml:50`, `.github/workflows/portal.yml:68` |
| Alojamiento del portal | GitHub Pages (condicional) | — | `.github/workflows/portal.yml:33-34` |
| Scripts de dictamen | Python con el módulo `docx` (ajeno a la biblioteca estándar) y `table_geometry` cargado desde fuera del repositorio | «No encontrado en el código ni en specs» | `build_patient_discovery_dictamen.py:4`, `build_patient_discovery_dictamen.py:17-22` |
| Diagramas de diseño | Mermaid en Markdown | — | `disseny/mapa-general-motor-cedial.md:17-18` |

Versión de cada módulo (constante `VERSION`): 0.1.0 en M00, M01, M02, M03, M08, M09, M10, M11, M13, M17 y M18 (`motor_cedial/m00.py:9`, `motor_cedial/m01.py:8`, `motor_cedial/m02.py:8`, `motor_cedial/m03.py:8`, `motor_cedial/m08.py:10`, `motor_cedial/m09.py:11`, `motor_cedial/m10.py:8`, `motor_cedial/m11.py:11`, `motor_cedial/m13.py:11`, `motor_cedial/m17.py:6`, `motor_cedial/m18.py:6`); 0.1.1 en M12 (`motor_cedial/m12.py:11`); 0.2.0 en M05, M06, M07, M14, M15 y M16 (`motor_cedial/m05.py:10`, `motor_cedial/m06.py:11`, `motor_cedial/m07.py:10`, `motor_cedial/m14.py:6`, `motor_cedial/m15.py:9`, `motor_cedial/m16.py:8`); 0.3.0 en M04 (`motor_cedial/m04.py:8`).

Manifiesto de dependencias (requirements, pyproject, package.json), gestor de paquetes, base de datos y contenedores: «No encontrado en el código ni en specs».

## 7. Escalabilidad y capacidad

Estrategia de escalabilidad, objetivos de capacidad, volúmenes esperados y pruebas de carga: «No encontrado en el código ni en specs». Lo que el código permite afirmar:

- Cada invocación de la CLI es un proceso que evalúa una entrada con un módulo y escribe en una carpeta que no puede existir (`motor_cedial/__main__.py:79-85`); la evaluación no mantiene estado global mutable (`motor_cedial/m05.py:128`).
- El coste crece con la profundidad de la cadena: M11 evalúa M07, M09 y M10 (`motor_cedial/m11.py:96-98`) y cada uno vuelve a evaluar los suyos (`motor_cedial/m07.py:83`, `motor_cedial/m06.py:157`, `motor_cedial/m10.py:32`, `motor_cedial/m09.py:88`). Cada evaluación relee y vuelve a calcular el SHA-256 de los ficheros del paquete, incluidas las fuentes de `referencies/` (`motor_cedial/m05.py:114`, `motor_cedial/m05.py:118-123`). Caché de resultados o de huellas: «No encontrado en el código ni en specs».
- Las entradas son anidadas: una entrada M07 contiene la entrada M06, que contiene la entrada M05 (`motor_cedial/m07.py:46`, `motor_cedial/m06.py:77`).
- Las herramientas HTML trabajan en el navegador de cada persona y el portal no despliega ningún servicio (`MANUAL-CEDIAL.md:356`).
- La separación en «Worker determinista», repositorios y «Cua de revisió» es solo una recomendación para un servicio interno futuro (`MANUAL-CEDIAL.md:360-367`).

## 8. Resiliencia

| Aspecto | Qué hay hoy | Fuente |
|---|---|---|
| Timeouts | «No encontrado en el código ni en specs» (no hay llamadas de red en ejecución) | `motor_cedial/m05.py:128` |
| Reintentos y circuit breakers | «No encontrado en el código ni en specs» | — |
| Fallo cerrado de la CLI | Errores de entrada, de paquete, de E/S, de codificación o de JSON terminan con mensaje en stderr y código 2 | `motor_cedial/__main__.py:90-92` |
| Sin escrituras parciales | La evaluación ocurre antes de crear la carpeta; una carpeta existente no se sobrescribe; una entrada inválida no deja carpeta | `motor_cedial/__main__.py:81-82`, `tests/test_cli.py:39-50` |
| Integridad | Paquete alterado o inventario incompleto detienen el módulo | `motor_cedial/m05.py:116-123` |
| Entrada ambigua | Claves JSON duplicadas se rechazan | `motor_cedial/__main__.py:10-16` |
| Degradación funcional | Un hecho ausente, desconocido o declarado deja `pendent_informacio`; uno contradictorio, `revisio_experta`; no hay valores negativos por defecto | `motor_cedial/m05.py:139-148`, `motor_cedial/m05.py:281-286` |
| Formulario | Si `localStorage` falla, avisa y sigue funcionando; valida el formato antes de vaciar el formulario al importar | `formulari/index.html:456`, `formulari/index.html:464`, `formulari/index.html:438-441` |
| Revisor y pipeline | Una carga fallida limpia la sesión (revisor) o restablece la pantalla (pipeline) | `revisor/index.html:290-292`, `pipeline/index.html:94` |
| Constructor del portal | Genera la demo antes de tocar la salida; no borra carpetas ajenas | `portal/construeix.py:76-79`, `portal/construeix.py:94` |
| Workflows | Matriz de pruebas sin `fail-fast`; publicaciones del mismo ref sin cancelación mutua; sin Pages activado, termina bien con aviso | `.github/workflows/tests.yml:16`, `.github/workflows/portal.yml:12-14`, `.github/workflows/portal.yml:44-46` |

**Dependencias críticas.** El intérprete de Python (`MANUAL-CEDIAL.md:229`); todos los ficheros inventariados en cada lock, porque su ausencia o cambio detiene el módulo (`motor_cedial/m05.py:119-123`); los finales de línea LF (`.gitattributes:1-3`); `node` solo para las pruebas (`.github/workflows/tests.yml:32`); GitHub Actions y Pages solo para publicar el portal (`.github/workflows/portal.yml:33-34`).

Copias de seguridad, prueba de restauración, monitorización, alertas y gestión de incidentes: «No encontrado en el código ni en specs»; el manual los lista como requisitos previos a un despliegue institucional (`MANUAL-CEDIAL.md:536-547`).

## 9. Decisiones de arquitectura vigentes

Índice de `disseny/decisions/*.md`. La columna «Paquete» indica el módulo cuyo `load_package` exige el fichero (si cambia, el módulo se detiene). El manual precisa que las decisiones son registros, no configuración leída por el motor (`MANUAL-CEDIAL.md:493`).

| ID | Título | Estado (si consta) | Qué decide | Paquete |
|---|---|---|---|---|
| P-M00-001 | Context immutable per a cada avaluació (`disseny/decisions/P-M00-001-context.md:1`) | «prototip no aprovat» (`disseny/decisions/P-M00-001-context.md:3`) | Cada resultado conserva fecha, expediente y huellas de paquetes; M00 no actualiza fuentes ni locks (`disseny/decisions/P-M00-001-context.md:6`) | M00 (`motor_cedial/m00.py:16`) |
| P-M01-001 | Delimitació abans de classificació (`disseny/decisions/P-M01-001-admissio.md:1`) | «proposta pendent d’aprovació» (`disseny/decisions/P-M01-001-admissio.md:3`) | Sin unidad, fase y responsables no se clasifica; M01 no admite ni rechaza institucionalmente (`disseny/decisions/P-M01-001-admissio.md:6-8`) | — |
| P-M04-001 | Revisió estructurada d’actors i rols · 0.3.0 (`disseny/decisions/P-M04-001-rols.md:1`) | propuesta pendiente de aprobación jurídica e institucional (`disseny/decisions/P-M04-001-rols.md:3`) | El revisor asigna roles por régimen con evidencia; ninguna actividad determina un rol automáticamente (`disseny/decisions/P-M04-001-rols.md:5`) | M04 (`motor_cedial/m04.py:18`) |
| P-M05-001 | Traducció executable del mòdul M05 (`disseny/decisions/P-M05-001-prototip.md:1`) | decisión técnica de prototipo, pendiente de validación (`disseny/decisions/P-M05-001-prototip.md:3`) | Resultados marcados como no aprobados; solo hechos verificados; sin negativos por defecto; una calificación previa no evita recalcular (`disseny/decisions/P-M05-001-prototip.md:11-14`) | M05 (`motor_cedial/m05.py:112`) |
| P-M06-001 | Classificació MDR amb candidates i tancament explícit (`disseny/decisions/P-M06-001-classificacio.md:1`) | propuesta pendiente de revisión (`disseny/decisions/P-M06-001-classificacio.md:3`) | M06 solo propone clase tras recalcular M05, comprobar identidad y revisar el cribado completo (`disseny/decisions/P-M06-001-classificacio.md:7`) | M06 (`motor_cedial/m06.py:47`) |
| P-M06-002 | Implementació MDR executable (`disseny/decisions/P-M06-002-implementacio.md:1`) | «prototip no aprovat» (`disseny/decisions/P-M06-002-implementacio.md:3`) | La entrada M05 incorporada se recalcula y se contrasta con la huella esperada (`disseny/decisions/P-M06-002-implementacio.md:5`) | M06 (`motor_cedial/m06.py:48`) |
| P-M06-003 | Cribratge MDR derivat per a software mèdic (`disseny/decisions/P-M06-003-cribratge-derivat.md:1`) | propuesta pendiente de aprobación (`disseny/decisions/P-M06-003-cribratge-derivat.md:3`) | El cribado de las 22 reglas (24 claves) se deriva de los hechos revisados con estado `derivat` (`disseny/decisions/P-M06-003-cribratge-derivat.md:7-9`) | M06 (`motor_cedial/m06.py:49`) |
| P-M07-001 | Via reguladora MDR · 0.2.0 (`disseny/decisions/P-M07-001-via.md:1`) | decisión de diseño del prototipo, pendiente de aprobación (`disseny/decisions/P-M07-001-via.md:3`) | Separa calificación, clase, vía, riesgo IA y obligaciones; M07 recalcula el antecedente y valida huella, identidad y expediente (`disseny/decisions/P-M07-001-via.md:5`) | M07 (`motor_cedial/m07.py:21`) |
| P-M08-001 | Sistema d’IA · 0.1.0 (`disseny/decisions/P-M08-001-sistema-ia.md:1`) | decisión de diseño del prototipo, pendiente de aprobación (`disseny/decisions/P-M08-001-sistema-ia.md:3`) | Lectura acotada de la definición de sistema de IA por arquitectura y funcionalidad de la unidad (`disseny/decisions/P-M08-001-sistema-ia.md:5`) | M08 (`motor_cedial/m08.py:30`) |
| P-M09-001 | Àmbit AI Act · 0.1.0 (`disseny/decisions/P-M09-001-ambit.md:1`) | decisión de diseño del prototipo, pendiente de aprobación (`disseny/decisions/P-M09-001-ambit.md:3`) | M09 aplica el ámbito tras recalcular M08; un M08 pendiente se propaga sin convertirse en exclusión (`disseny/decisions/P-M09-001-ambit.md:5`) | M09 (`motor_cedial/m09.py:31`) |
| P-M13-001 | Disparadors abans que obligacions (`disseny/decisions/P-M13-001-disparadors.md:1`) | «prototip no aprovat» (`disseny/decisions/P-M13-001-disparadors.md:3`) | M13 devuelve solo disparadores de revisión, nunca obligaciones (`disseny/decisions/P-M13-001-disparadors.md:9`) | M13 (`motor_cedial/m13.py:26`) |
| P-M14-001 | Paquet d’obligacions abans de composició (`disseny/decisions/P-M14-001-paquet-obligacions.md:1`) | «proposta pendent d’aprovació» (`disseny/decisions/P-M14-001-paquet-obligacions.md:3`) | Ningún motor afirmará obligaciones sin un paquete versionado y aprobado (`disseny/decisions/P-M14-001-paquet-obligacions.md:9`) | — |
| P-M15-001 | Evidència no és conformitat (`disseny/decisions/P-M15-001-evidencies.md:1`) | «proposta pendent d’aprovació» (`disseny/decisions/P-M15-001-evidencies.md:3`) | Separa documento aportado, evidencia revisada, criterio satisfecho y conclusión institucional (`disseny/decisions/P-M15-001-evidencies.md:6`) | — |
| P-M16-001 | La proposta no és el dictamen (`disseny/decisions/P-M16-001-proposta.md:1`) | «proposta pendent d’aprovació» (`disseny/decisions/P-M16-001-proposta.md:3`) | M16 solo genera una propuesta reproducible; no la convierte en decisión institucional (`disseny/decisions/P-M16-001-proposta.md:6`) | — |
| P-SCOPE-001 | Eina de software amb cobertura MDR (`disseny/decisions/P-SCOPE-001-software-mdr-only.md:1`) | decisión de diseño pendiente de aprobación (`disseny/decisions/P-SCOPE-001-software-mdr-only.md:3`) | M05–M07 solo cubren software dentro del MDR; no implementan IVDR (`disseny/decisions/P-SCOPE-001-software-mdr-only.md:7`) | M04, M05, M06, M07 (`motor_cedial/m04.py:18`, `motor_cedial/m05.py:113`, `motor_cedial/m06.py:50`, `motor_cedial/m07.py:22`) |

Ninguna decisión consta como aprobada. En `disseny/decisions/` no hay registro para M02, M03, M10, M11, M12, M17 ni M18 (comprobado por listado del directorio; no hay línea citable). El mapa general mantiene además una agenda de decisiones abiertas DR-001 a DR-008 que «no [són] decisions aprovades» (`disseny/mapa-general-motor-cedial.md:314-325`).

## 10. Discordancias detectadas

Se describen sin resolver; en todos los casos este documento refleja lo que hace el código.

1. **M03 «en diseño» frente a M03 ejecutable.** `disseny/README.md:12` dice que M03 «continua sent disseny de revisió»; el código tiene un M03 ejecutable (`motor_cedial/m03.py:59-76`) y la CLI lo admite (`motor_cedial/__main__.py:8`).
2. **M04 «inexistente» o manual frente a M04 ejecutable.** `disseny/decisions/P-M07-001-via.md:9` habla de los roles «mentre M04 no existeixi» y `disseny/mapa-general-motor-cedial.md:349` dice que M04 «encara necessita revisió manual documentada»; M04 existe como módulo (`motor_cedial/m04.py:69-88`). M07 sigue sin leer su resultado (`motor_cedial/m07.py:187`).
3. **M15 y M16 «ejecutables solo después de…» frente a módulos ya ejecutables.** `disseny/decisions/P-M15-001-evidencies.md:10` dice que M15 «serà executable només després de disposar d’un M14 aprovat» y `disseny/decisions/P-M16-001-proposta.md:8` que antes de ejecutar M16 hay que aprobar varios elementos; ambos módulos se ejecutan hoy y devuelven un estado pendiente (`motor_cedial/m15.py:92-102`, `motor_cedial/m16.py:38-56`).
4. **Dependencias del mapa frente a antecedentes verificados por el código.** El mapa declara que M07 depende de M04, M05 y M06 (`disseny/mapa-general-motor-cedial.md:119`), M09 de M04 y M08 (`disseny/mapa-general-motor-cedial.md:135`), M13 de M04, M08, M09 y M10 (`disseny/mapa-general-motor-cedial.md:167`), M14 de M04, M07, M10, M11, M12 y M13 (`disseny/mapa-general-motor-cedial.md:175`) y M16 de M15 y M10 (`disseny/mapa-general-motor-cedial.md:191`); el manual dibuja «M07 + M11 + M12 + M13 → M14» (`MANUAL-CEDIAL.md:98`). El código solo recalcula y verifica por huella M06 en M07 (`motor_cedial/m07.py:6`), M08 en M09 (`motor_cedial/m09.py:7`), M08, M09 y M10 en M13 (`motor_cedial/m13.py:7`) y M15 en M16 (`motor_cedial/m16.py:5`); M14 no importa ningún módulo antecedente (`motor_cedial/m14.py:4`) y acepta `resultats_parcials` sin recalcularlo (`motor_cedial/m14.py:27`). El mapa define sus flechas como «dependències d’informació» (`disseny/mapa-general-motor-cedial.md:48`).
5. **Vocabulario de estados.** El mapa enumera cinco estados por módulo (`disseny/mapa-general-motor-cedial.md:251`); el código usa además `fora_abast` (`motor_cedial/m05.py:206`), `sistema_ia` y `no_sistema_ia` (`motor_cedial/m08.py:128-136`), `proposta_preparada` (`motor_cedial/m16.py:56`), `registre_preparat` (`motor_cedial/m17.py:29`) y `reavaluacio_requerida` o `seguiment_actiu` (`motor_cedial/m18.py:48`).
6. **Alcance y versión en los README.** `motor_cedial/README.md:1` titula «M05–M18 executables, versió 0.1.0» y `disseny/README.md:7` habla de «prototips executables M05–M18»; la CLI ofrece M00–M18 (`motor_cedial/__main__.py:8`) y las versiones de módulo van de 0.1.0 a 0.3.0 (`motor_cedial/m04.py:8`, `motor_cedial/m05.py:10`).
7. **Estructura del repositorio en el manual.** La tabla de carpetas de `MANUAL-CEDIAL.md:70-79` no incluye `revisor/`, `pipeline/`, `portal/` ni `demo/`, que existen y el propio manual menciona después (`MANUAL-CEDIAL.md:295`).
8. **«Solo biblioteca estándar» frente a scripts con dependencia externa.** El manual afirma que el prototipo funciona con la biblioteca estándar (`MANUAL-CEDIAL.md:229`); en la raíz hay dos scripts que importan `docx` (`build_patient_discovery_dictamen.py:4`, `build_veuclin_cat_dictamen.py:4`), cargan `table_geometry` desde una ruta absoluta ajena al repositorio y escriben en rutas absolutas de una máquina concreta (`build_patient_discovery_dictamen.py:13-22`). Ningún documento del repositorio los menciona (búsqueda textual; no hay línea citable).
9. **Formulario «en un único fichero».** `formulari/README.md:3` dice que el formulario «és un únic fitxer»; la página carga dos scripts de la carpeta del revisor (`formulari/index.html:175-176`).
10. **Borrador en el navegador.** `portal/README.md:23` dice que «les eines desen l’esborrany només al navegador»; en el código solo el formulario usa `localStorage` (`formulari/index.html:455-456`); en el revisor y el pipeline no hay ninguna referencia (búsqueda textual; no hay línea citable).
