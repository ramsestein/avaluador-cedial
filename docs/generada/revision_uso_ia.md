# Revisión del uso de IA — Avaluador CEDIAL

> **Tarea:** `T-F07-04` · **Control:** CT-49 · **Documento n.º 72** de `docs/MATRIZ_DOCUMENTAL.md`.
> **Estado:** propuesto, pendiente de aprobación del responsable. Ningún resultado de este documento está aprobado.
> **Describe:** `ramsestein/avaluador-cedial`, rama `kodex/arranque-y-cierre`, commit `0b6f481`, leído el 2026-12-14. Los logs que entraron después se leyeron en `a9442c3` y en `5c9c498`.
> **Segunda ejecución (2026-12-15):** corrige el hallazgo AU-07 de `docs/auditorias/T-F07-07.md` (`:126`, `:86`). La primera ejecución dijo «27 de 27 logs con Claude Mythos 5.2»; hoy hay **82 logs** y no todos registran ese modelo. §4.5 recuenta **todos** los logs de `docs/logs/` por el modelo que declaran y §4.6 los commits por su firma `Co-Authored-By`; el resto del documento (§4.1 a §4.4 y §5) sigue siendo la foto del primer corte de 27 logs, y lo dice. El resumen §11.1 solo nombra Claude Mythos 5.2 (`docs/RESUMEN_PROYECTO.md:355`); si los otros dos modelos se admiten no lo decido yo: lo pregunta `Q-175`.
> **Citas:** `ruta:líneas`, leídas con `git show` en `0b6f481`. Las que llevan «@» y otro commit se leyeron en ese commit. Un guion las comprobó antes de cerrar; el recuento está en el log de la tarea.
> **Sustituye** entero al borrador anterior de este fichero, que describía otro repositorio (`docs/generada/revision_uso_ia.md:4` @ `0e73312`).
> **Quién la escribe:** un agente de IA, con la misma herramienta y el mismo modelo que se revisan. No es una revisión independiente (hallazgo IA-09).

## 1. Resultado

| Criterio de la tarea | Estado propuesto | En una frase |
|---|---|---|
| Las herramientas registradas en los logs coinciden con las autorizadas en el resumen §11.1 | `PENDING` | De los 82 logs de hoy, 38 registran solo Claude Mythos 5.2, el modelo que nombra el resumen §11.1; 26 registran Claude Sonnet 5.5, 11 Claude Opus 5.5, 3 Claude Mythos 5.2 y Claude Opus 5.5 y 4 no nombran ningún modelo (§4.5). Los dos modelos que §11.1 no nombra aparecen en 40 logs (IA-10; `Q-175`). Y §11.1 es una propuesta sin confirmar (Q-010, Q-029): no hay todavía una autorización contra la que cerrar el criterio. Además, el trabajo anterior a `P-001` se hizo con otro modelo y no tiene logs (IA-04) |
| Si aplica §11.2: cada riesgo listado tiene control con evidencia en el código | `N/A` propuesto | La aplicación no incorpora ningún modelo de IA ni llama a ningún servicio: comprobado en el código (§6). El resumen §11.2 no lista ningún riesgo |
| El plan de evaluación del modelo se ha ejecutado y su resultado está enlazado | `N/A` propuesto | No hay modelo que evaluar (§6). No existe ni hace falta un plan de evaluación |

**CT-49:** `PENDING`. Se propone `N/A` para la parte del control que habla de modelos dentro de la aplicación. La parte de las herramientas de desarrollo no puede pasar a `PASS` mientras el responsable no confirme el resumen §11.1, decida si añade los otros dos modelos (`Q-175`) y responda a Q-029.

## 2. Alcance y método

- **Qué se contrasta:** el campo «Herramienta, modelo y versión» y el apartado 2, «Instrucciones recibidas», de todos los logs de `docs/logs/`, con lo que dice `docs/RESUMEN_PROYECTO.md:349-365`.
- **Qué se comprueba en el código:** que ni el motor, ni el servidor, ni las páginas usan un modelo de IA o un servicio externo.
- **Normas:** Estándar §4.8 (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:412-425`), §4.9 (`:427-440`) y §7.9 (`:938-950`).
- **Cómo:** solo lectura. `git show`, `git ls-tree`, `git grep` y `git log` sobre el commit, y un guion que analiza las importaciones de Python y cuenta los logs y las firmas de los commits. Los comandos y su salida están en el log de la tarea.
- **Qué no se ha hecho:** no se ha ejecutado la aplicación ni su batería de pruebas, y no se ha consultado nada fuera del repositorio. Las condiciones del proveedor de la herramienta no están en el repositorio y no se han comprobado (§7).
- **Límite del método:** el repositorio solo muestra lo que alguien dejó escrito. Un log o un commit sin marca no prueba que no se usara otra herramienta.

## 3. Lo que autoriza el resumen §11

Todo el bloque es una **propuesta del agente pendiente de confirmar**. El resumen es un borrador y su puerta 1 no está superada (`docs/RESUMEN_PROYECTO.md:4`); el control C-11 figura como `PENDING` (`docs/RESUMEN_PROYECTO.md:365`, `:501`).

| Campo del resumen §11.1 | Qué dice | Cita |
|---|---|---|
| Herramientas y modelos autorizados | Claude Code (Anthropic), con el modelo Claude Mythos 5.2, lanzada por el responsable técnico. Se propone que conste como la herramienta autorizada (Q-010). Reconoce que antes de `P-001` ya se habían usado agentes de IA | `docs/RESUMEN_PROYECTO.md:355` |
| Proveedor, ubicación, retención y entrenamiento | Proveedor, Anthropic. Lo demás, «según las condiciones del plan contratado por el responsable; no verificado por el agente» | `docs/RESUMEN_PROYECTO.md:356` |
| Quién autoriza | Se propone el responsable del proyecto, `ramsestein`, que lo autorizó de hecho al encargar `P-001` | `docs/RESUMEN_PROYECTO.md:357` |
| Datos que puede recibir | El contenido del repositorio, que es público, y los ejemplos sintéticos | `docs/RESUMEN_PROYECTO.md:358` |
| Datos que no puede recibir | Expedientes reales, datos de pacientes, credenciales ni secretos, incluidos los valores de `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` | `docs/RESUMEN_PROYECTO.md:359` |
| §11.2, IA dentro de la aplicación | «`N/A` propuesto: la aplicación no incorpora modelos» | `docs/RESUMEN_PROYECTO.md:363` |

Qué falta para que sea una autorización:

- **Q-010** (`docs/RESUMEN_PROYECTO.md:470`): herramientas autorizadas, quién lo autoriza y qué datos pueden recibir. Tiene una propuesta sin confirmar.
- **Q-029** (`docs/PREGUNTAS.md:28`): dónde procesa los datos la herramienta, cuánto los retiene y si los usa para entrenar. Bloquea la puerta 1 (C-11).
- La petición recoge la misma propuesta para Q-010 (`docs/peticiones/P-001_20261214-2108.md:79`) y la herramienta con la que se lanzó: «Claude Code (aplicación de escritorio) · Claude Mythos 5.2 (`claude-mythos-5-2`)» (`docs/peticiones/P-001_20261214-2108.md:12`).

## 4. Lo que registran los logs

### 4.1. Herramienta y modelo, log por log

Primer corte, 27 logs (todos los de §4.5 marcados con «*»): 19 en `0b6f481`, el de `T-I01-04`, que entró en `a9442c3`, y siete más, que entraron mientras se escribía este documento y se leyeron en `5c9c498`. La columna «Línea» es la del campo «Herramienta, modelo y versión».

| Log | Línea | Herramienta y modelo registrados | Quién ejecuta | ¿Es la de §11.1? |
|---|---|---|---|---|
| `docs/logs/T-F00-01_20261214-2132.md` | `:18` | Claude Code (aplicación de escritorio) · Claude Mythos 5.2 | Sesión principal | Sí |
| `docs/logs/T-F04-01_20261214-2134.md` | `:18` | Ídem | Sesión principal | Sí |
| `docs/logs/T-F04-02_20261214-2136.md` | `:18` | Ídem | Sesión principal | Sí |
| `docs/logs/T-F04-03_20261214-2149.md` | `:19` | Ídem | Sesión principal | Sí |
| `docs/logs/T-F04-04_20261214-2154.md` | `:19` | Ídem | Sesión principal | Sí |
| `docs/logs/T-F04-05_20261214-2155.md` | `:17` | Ídem | Sesión principal | Sí |
| `docs/logs/T-F04-06_20261214-2201.md` | `:19` | Ídem | Sesión principal | Sí |
| `docs/logs/T-F02-01_20261214-2201.md` | `:32` | Claude Code (subagente) · Claude Mythos 5.2 | Subagente | Sí |
| `docs/logs/T-F03-01_20261214-2203.md` | `:20` | Claude Code (subagente) · Claude Mythos 5.2 | Subagente | Sí |
| `docs/logs/T-I01-01_20261214-2213.md` | `:20` | Claude Code (subagente) · Claude Mythos 5.2 | Subagente | Sí |
| `docs/logs/T-F01-01_20261214-2221.md` | `:22` | Claude Code · Claude Mythos 5.2 (subagente auditor independiente: no ha redactado el resumen) | Subagente auditor | Sí |
| `docs/logs/T-I01-02_20261214-2222.md` | `:21` | Claude Code (subagente) · Claude Mythos 5.2 | Subagente | Sí |
| `docs/logs/T-F04-07_20261214-2225.md` | `:25` | Claude Code · Claude Mythos 5.2 (subagente auditor independiente) | Subagente auditor | Sí |
| `docs/logs/T-I01-03_20261214-2229.md` | `:20` | Claude Code (subagente) · Claude Mythos 5.2 | Subagente | Sí |
| `docs/logs/T-001_20261214-2257.md` | `:21` | Claude Code (aplicación de escritorio) · Claude Mythos 5.2 | Sesión principal | Sí |
| `docs/logs/T-002_20261214-2257.md` | `:23` | Ídem | Sesión principal | Sí |
| `docs/logs/T-003_20261214-2257.md` | `:23` | Ídem | Sesión principal | Sí |
| `docs/logs/T-009_20261214-2257.md` | `:23` | Ídem | Sesión principal | Sí |
| `docs/logs/T-008_20261214-2258.md` | `:22` | Ídem, y añade: las pruebas las escribió un agente auxiliar del mismo modelo, sin permiso para cambiar nada en git | Sesión principal con un agente auxiliar | Sí |
| `docs/logs/T-I01-04_20261214-2303.md` @ `a9442c3` | `:25` @ `a9442c3` | Claude Code (agente de IA), modelo Claude Mythos 5.2 (subagente auditor independiente) | Subagente auditor | Sí |
| `docs/logs/T-006_20261214-2315.md` @ `5c9c498` | `:26` @ `5c9c498` | Claude Code (agente de IA), modelo Claude Mythos 5.2 | Agente lanzado por quien coordina; lo dice el cuerpo del log, no el campo | Sí |
| `docs/logs/T-F02-02_20261214-2316.md` @ `5c9c498` | `:25` @ `5c9c498` | Claude Code (agente de IA), modelo Claude Mythos 5.2 (subagente auditor independiente) | Subagente auditor | Sí |
| `docs/logs/T-F03-02_20261214-2317.md` @ `5c9c498` | `:25` @ `5c9c498` | Ídem | Subagente auditor | Sí |
| `docs/logs/T-011_20261214-2318.md` @ `5c9c498` | `:21` @ `5c9c498` | Claude Code (aplicación de escritorio) · Claude Mythos 5.2 | Sesión principal | Sí |
| `docs/logs/T-005_20261214-2326.md` @ `5c9c498` | `:22` @ `5c9c498` | Claude Code (agente de IA), modelo Claude Mythos 5.2 | Agente lanzado por quien coordina; lo dice el cuerpo del log, no el campo | Sí |
| `docs/logs/T-007_20261214-2332.md` @ `5c9c498` | `:23` @ `5c9c498` | Ídem | Ídem | Sí |
| `docs/logs/T-004_20261214-2333.md` @ `5c9c498` | `:23` @ `5c9c498` | Ídem | Ídem | Sí |

Recuento **del primer corte**: 27 de 27 logs registran Claude Code con Claude Mythos 5.2, que es lo que nombra el resumen §11.1; ninguno registra otra herramienta ni otro modelo. En los 27, el responsable técnico que lanzó la tarea es `ramsestein`. **Esa cifra ya no vale para el conjunto:** con los logs que han entrado después son 82 y no todos registran ese modelo (§4.5).

**Después del corte entraron tres logs más**, leídos en `75224f2`. No están en la tabla ni en los recuentos de este documento. Dos registran lo mismo que los demás: `docs/logs/T-010_20261214-2337.md:27` @ `75224f2` y `docs/logs/T-013_20261214-2345.md:21` @ `75224f2`. El tercero, la segunda ejecución de `T-005`, no sigue la plantilla. No tiene el campo «Herramienta, modelo y versión» sino «Ejecutada por», donde nombra Claude Code y el identificador del modelo, `claude-mythos-5-2`, y dice que no usó agentes auxiliares (`docs/logs/T-005_20261214-2346.md:8` @ `75224f2`). Y no copia la instrucción literal del responsable: la resume (`docs/logs/T-005_20261214-2346.md:23` @ `75224f2`).

### 4.2. Lo que el campo no registra

- **Ningún log da la versión de la herramienta ni el identificador del modelo.** El campo se llama «Herramienta, modelo y versión» y en los 27 logs del primer corte falta la tercera parte. En los 82 de hoy sigue faltando: siete logs lo dicen expresamente (`Versión de la herramienta: no disponible para el agente`, p. ej. `docs/logs/T-F07-01_20261215-0051.md:20`) y el resto no lo menciona. El Estándar §4.9 pide registrarla «cuando estén disponibles» (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:432`). El identificador del modelo solo consta en la petición (`docs/peticiones/P-001_20261214-2108.md:12`). La versión de la aplicación de escritorio: No encontrado en el código ni en specs.
- **Ningún log dice con qué cuenta o plan del proveedor se trabajó.** Tampoco el resumen (`docs/RESUMEN_PROYECTO.md:356`).

### 4.3. Apartado 2, «Instrucciones recibidas»

- **Los 27 logs citan la petición `P-001` y copian la misma instrucción literal del responsable**, la de `docs/peticiones/P-001_20261214-2108.md:19`. Ejemplos: `docs/logs/T-F00-01_20261214-2132.md:28`, `docs/logs/T-F04-03_20261214-2149.md:29`, `docs/logs/T-001_20261214-2257.md:31`, `docs/logs/T-I01-04_20261214-2303.md:37` @ `a9442c3`, `docs/logs/T-004_20261214-2333.md:33` @ `5c9c498`.
- **Veintiséis recogen además la decisión sobre el ritmo**, «Todo seguido, apruebo al final» (`docs/peticiones/P-001_20261214-2108.md:109`). El de `T-F04-05` no la recoge.
- **Los logs de subagente añaden las indicaciones de quien coordina:** `docs/logs/T-F02-01_20261214-2201.md:47`, `docs/logs/T-F03-01_20261214-2203.md:33`, `docs/logs/T-I01-01_20261214-2213.md:33`, `docs/logs/T-I01-02_20261214-2222.md:34`, `docs/logs/T-I01-03_20261214-2229.md:33`.
- **Los cinco logs de auditoría dicen que la ejecución la lanzó el agente coordinador y no el responsable directamente**, y copian las restricciones recibidas: `docs/logs/T-F01-01_20261214-2221.md:39`, `docs/logs/T-F04-07_20261214-2225.md:40-46`, `docs/logs/T-I01-04_20261214-2303.md:42-45` @ `a9442c3`, `docs/logs/T-F02-02_20261214-2316.md:42-46` @ `5c9c498`, `docs/logs/T-F03-02_20261214-2317.md:42-46` @ `5c9c498`.
- **Cuatro logs de tareas de código dicen en el cuerpo, y no en el campo, que los ejecutó un agente lanzado por quien coordina.** Dos lo dicen con esas palabras: `docs/logs/T-004_20261214-2333.md:38` @ `5c9c498`, `docs/logs/T-005_20261214-2326.md:37` @ `5c9c498`. Los otros dos dicen que el agente no escribe en git y que los commits los hace quien lanzó la ejecución: `docs/logs/T-006_20261214-2315.md:241` @ `5c9c498`, `docs/logs/T-007_20261214-2332.md:275` @ `5c9c498`. Los cuatro copian las indicaciones recibidas.
- **Una instrucción literal sin fuente registrada.** El log de `T-F04-05` copia una segunda instrucción del responsable, sobre no probar Docker, y dice que está «recogida en `P-001` §2» (`docs/logs/T-F04-05_20261214-2155.md:30-34`). El apartado 2 de la petición solo contiene la petición (`docs/peticiones/P-001_20261214-2108.md:16-20`). Esa decisión está en el apartado 3, en estilo indirecto y sin el texto literal (`docs/peticiones/P-001_20261214-2108.md:27`). Hallazgo IA-08.
- **El log de `T-008` declara un agente auxiliar y no copia qué se le pidió** (`docs/logs/T-008_20261214-2258.md:22`, `:29-35`).

### 4.4. Lo que añade el historial de git

Los logs solo cubren el trabajo hecho desde `P-001`. Las firmas de coautoría de los commits dicen algo más. Recuento sobre los 74 commits alcanzables desde `0b6f481`:

| Firma de coautoría del commit | Commits | Fechas |
|---|---|---|
| Claude Mythos 5.2 | 61 | 2026-12-05 a 2026-12-14 |
| Claude Opus 5.5 | 6: `9f1aed7`, `19b09bd`, `b350c8d`, `95d8400`, `5ffe580`, `b702451` | 2026-12-05 |
| Sin firma | 7: `94bed4d`, `a09a123`, `e475ceb`, `5f0dbd9` y tres commits de integración (`bba3021`, `85252f1`, `a9e62ef`) | 2026-10-05 a 2026-12-05 |

- Los 37 commits posteriores a `12c2ff5`, el punto de partida de `P-001` (`docs/peticiones/P-001_20261214-2108.md:25`), llevan todos la firma de Claude Mythos 5.2. También los 21 que van de `0b6f481` a `5c9c498`.
- **Antes de `P-001` se usó otro modelo**, Claude Opus 5.5, en seis commits. El resumen §11.1 no lo nombra: solo dice que «ya se habían usado agentes de IA» (`docs/RESUMEN_PROYECTO.md:355`).
- **El repositorio ignora carpetas de otra herramienta de agente:** `.gitignore:8`, `.gitignore:21-22`. Qué herramienta era y con qué modelo se usó: No encontrado en el código ni en specs.
- Ese trabajo anterior no tiene peticiones, tareas ni logs (`docs/peticiones/P-001_20261214-2108.md:14`; `docs/RESUMEN_PROYECTO.md:73`).

### 4.5. Recuento de todos los logs, por el modelo que declaran (segunda ejecución)

**Método.** Se tomaron los logs de `docs/logs/` con hora en el nombre hasta el 2026-12-15 01:28 (82: los de `HEAD` `e7644e2` y los dos de `T-F07-01` y `T-F07-03` de las 01:28, todavía sin commit) y, en cada uno, la fila de la tabla de §1 «Herramienta, modelo y versión» o, en los logs que no siguen la plantilla, «Ejecutada por»: la primera de las 60 primeras líneas. Se clasificó por los nombres de modelo que esa fila contiene (`Claude Mythos 5.2` o `claude-mythos-5-2`, `Claude Opus 5.5`, `Claude Sonnet 5.5`). Guion de solo lectura en la carpeta de trabajo, fuera del repositorio. Los logs de esta misma corrección y los que entren después no cuentan. Cada cita es `docs/logs/<nombre>.md:<línea de la fila>`; el «*» marca los 27 del primer corte.

| Modelo declarado en el log | Logs |
|---|---|
| Claude Mythos 5.2 solo | **38** (27 del primer corte y 11 posteriores) |
| Claude Sonnet 5.5 | **26** |
| Claude Opus 5.5 solo | **11** |
| Claude Mythos 5.2 y Claude Opus 5.5 | **3** (`T-F05-01`, `T-F05-02`, `T-I01-05`: lo empezó un subagente Mythos y lo terminó quien coordina, Opus) |
| Ningún modelo nombrado | **4** (`T-F09-02`, `T-F09-03`, `T-F09-04` y `T-F09-05` de las 00:44) |
| **Total** | **82** |

- **Claude Mythos 5.2 solo: 38.** `T-001_20261214-2257:21`*, `T-002_20261214-2257:23`*, `T-003_20261214-2257:23`*, `T-004_20261214-2333:29`*, `T-005_20261214-2326:28`*, `T-005_20261214-2346:8`, `T-006_20261214-2315:26`*, `T-007_20261214-2332:28`*, `T-008_20261214-2258:22`*, `T-009_20261214-2257:23`*, `T-010_20261214-2337:27`, `T-011_20261214-2318:21`*, `T-012_20261214-2359:27`, `T-013_20261214-2345:21`, `T-014_20261215-0023:7`, `T-F00-01_20261214-2132:18`*, `T-F01-01_20261214-2221:22`*, `T-F02-01_20261214-2201:32`*, `T-F02-02_20261214-2316:27`*, `T-F03-01_20261214-2203:20`*, `T-F03-02_20261214-2317:26`*, `T-F04-01_20261214-2134:18`*, `T-F04-02_20261214-2136:18`*, `T-F04-03_20261214-2149:19`*, `T-F04-04_20261214-2154:19`*, `T-F04-05_20261214-2155:17`*, `T-F04-06_20261214-2201:19`*, `T-F04-07_20261214-2225:25`*, `T-F06-06_20261214-2347:21`, `T-F07-04_20261214-2347:22`, `T-F07-05_20261214-2347:24`, `T-F09-01_20261214-2349:7`, `T-I01-01_20261214-2213:20`*, `T-I01-02_20261214-2222:21`*, `T-I01-02_20261215-0005:25`, `T-I01-03_20261214-2229:20`*, `T-I01-03_20261215-0005:24`, `T-I01-04_20261214-2303:27`*
- **Claude Sonnet 5.5: 26.** `T-F06-01_20261215-0100:20`, `T-F06-02_20261215-0100:20`, `T-F06-03_20261215-0100:20`, `T-F06-04_20261215-0046:24`, `T-F06-05_20261215-0046:22`, `T-F07-01_20261215-0051:20`, `T-F07-01_20261215-0128:19`, `T-F07-02_20261215-0050:19`, `T-F07-03_20261215-0051:20`, `T-F07-03_20261215-0128:19`, `T-F07-06_20261215-0050:19`, `T-F08-01_20261215-0049:18`, `T-F08-02_20261215-0048:19`, `T-F08-03_20261215-0049:19`, `T-F08-03_20261215-0117:16`, `T-F08-04_20261215-0049:17`, `T-F09-05_20261215-0117:16`, `T-F10-01_20261215-0049:19`, `T-F10-01_20261215-0117:18`, `T-F10-02_20261215-0049:19`, `T-F10-03_20261215-0049:19`, `T-I01-02_20261215-0111:23`, `T-I01-03_20261215-0111:24`, `T-I01-06_20261215-0051:20`, `T-I01-07_20261215-0051:19`, `T-I01-08_20261215-0051:20`
- **Claude Opus 5.5 solo: 11.** `T-015_20261215-0101:17`, `T-F02-01_20261215-0113:23`, `T-F03-01_20261215-0113:22`, `T-F06-04_20261215-0110:17`, `T-F07-07_20261215-0113:23`, `T-F09-02_20261215-0119:17`, `T-F09-03_20261215-0119:17`, `T-F10-02_20261215-0119:17`, `T-F10-03_20261215-0119:17`, `T-F10-04_20261215-0110:19`, `T-I01-04_20261215-0052:23`
- **Claude Mythos 5.2 (el subagente) y Claude Opus 5.5 (quien lo terminó): 3.** `T-F05-01_20261215-0030:7`, `T-F05-02_20261215-0030:7`, `T-I01-05_20261215-0030:7`
- **ningún modelo nombrado: 4.** `T-F09-02_20261215-0044:19`, `T-F09-03_20261215-0044:19`, `T-F09-04_20261215-0044:19`, `T-F09-05_20261215-0044:18`

Lo que dicen los números:

- **El resumen §11.1 nombra un solo modelo y los logs nombran tres.** De 82, 38 registran solo el modelo que nombra §11.1. 40 registran Claude Sonnet 5.5 o Claude Opus 5.5 (26 + 11 + 3), que §11.1 no nombra; 4 no registran ninguno. Por modelo mencionado: 41 logs mencionan Claude Mythos 5.2, 26 Claude Sonnet 5.5 y 14 Claude Opus 5.5.
- **Una corrección que ya constaba.** La nota de integración (§ final) dice que el log de `T-014` registra Claude Mythos 5.2 por error: lo hizo Claude Opus 5.5 (`docs/logs/T-014_20261215-0023.md:7` → «claude-mythos-5-2»). Con esa corrección, Mythos solo son 37 y Opus solo 12. No se ha editado el log: los anteriores no se editan. Es lo único que consta; no se ha podido comprobar si otro log tiene el mismo defecto.
- **Los 26 logs de Claude Sonnet 5.5 son de subagentes lanzados por el agente que coordina** y empiezan el 2026-12-15 (`docs/logs/T-F06-04_20261215-0046.md:24` es el primero por hora; ninguno es anterior). Ni uno de ellos aparece en las firmas de los commits (§4.6).
- **Agentes lanzados por otro agente.** 57 de los 82 logs lo dicen en el propio campo («subagente», «agente que coordina» o «lanzado por»); a ellos se suman los cuatro de §5 (`T-004`, `T-005`, `T-006`, `T-007`) que solo lo dicen en el cuerpo, de modo que son al menos 61.
- **Cuatro logs sin modelo.** `docs/logs/T-F09-02_20261215-0044.md:19` → «Claude Code (agente de IA), subagente lanzado por el agente que coordina», sin modelo; igual `docs/logs/T-F09-03_20261215-0044.md:19`, `docs/logs/T-F09-04_20261215-0044.md:19` y `docs/logs/T-F09-05_20261215-0044.md:18`. Lo registrado en esos logs es lo que es (`Q-096`); `T-F09-05` tiene además otra ejecución posterior, `docs/logs/T-F09-05_20261215-0117.md:16`, que nombra Claude Sonnet 5.5.

### 4.6. Lo que dicen las firmas de los commits, a `e7644e2` (segunda ejecución)

Recuento sobre los 170 commits alcanzables desde `e7644e2` (`git log e7644e2 --format='%(trailers:key=Co-Authored-By,valueonly)'`):

| Firma de coautoría del commit | Commits | Fechas |
|---|---|---|
| Claude Mythos 5.2 | 103 | 2026-12-05 a 2026-12-15 (hasta las 00:24) |
| Claude Opus 5.5 | 60: 6 del 2026-12-05 y 54 desde las 00:26 del 2026-12-15 (`f99fa11`) | 2026-12-05 y 2026-12-15 |
| Claude Sonnet 5.5 | **0** | — |
| Sin firma | 7 (los mismos del primer corte) | 2026-10-05 a 2026-12-05 |

- **Desde `P-001` (`12c2ff5`):** 133 commits, 79 con la firma de Claude Mythos 5.2 y 54 con la de Claude Opus 5.5.
- **Ningún commit nombra Claude Sonnet 5.5**, aunque 26 logs lo declaran: los commits los hace, por lo que se ve en el historial, quien coordina (cada subagente se declara «lanzado por el agente que coordina», p. ej. `docs/logs/T-F07-01_20261215-0051.md:20`; que no hace commits es lo que indica la tarea que lo lanza, no se ha comprobado en el log), y la firma es la del modelo que hace el commit, no la del que escribió el contenido. El modelo del subagente solo consta en su log. Lo pregunta `Q-182`.
- **La firma «Claude Mythos 5.2» tiene nueve commits que son de Claude Opus 5.5**, `916ce60` … `8c04dbe`, de las 00:19 a las 00:24 del 2026-12-15 (`git log 916ce60^..8c04dbe`: 9 commits, los 9 con la firma Mythos), por el error que dice la nota de integración. No se ha reescrito el historial. Corregidos esos nueve, las firmas serían 94 Mythos y 69 Opus; es una cuenta con lo que dice la nota, no una medida independiente.

## 5. Agentes auxiliares

**En el primer corte de 27 logs** (los de hoy, en §4.5), quince son de un agente lanzado por otro agente, o declaran uno. Once lo dicen en el propio campo y cuatro solo en el cuerpo del log:

| Forma | Logs | Qué consta |
|---|---|---|
| Subagente que ejecuta la tarea entera | `T-F02-01`, `T-F03-01`, `T-I01-01`, `T-I01-02`, `T-I01-03` | Mismo modelo. No registran preguntas ni mueven tareas: lo hace quien coordina (`docs/logs/T-F02-01_20261214-2201.md:176`, `:206`; `docs/logs/T-I01-03_20261214-2229.md:146`) |
| Subagente auditor | `T-F01-01`, `T-F04-07`, `T-I01-04`, `T-F02-02`, `T-F03-02` | Mismo modelo. Sin permiso para ejecutar el código ni para cambiar nada en git (`docs/logs/T-F04-07_20261214-2225.md:43-44`) |
| Agente que ejecuta una tarea de código y no lo dice en el campo | `T-004`, `T-005`, `T-006`, `T-007` | Mismo modelo. Git solo para leer: los commits los hace quien coordina (`docs/logs/T-004_20261214-2333.md:26` @ `5c9c498`; `docs/logs/T-005_20261214-2326.md:254` @ `5c9c498`) |
| Agente auxiliar dentro de una tarea | `T-008` | Mismo modelo, sin permiso para cambiar nada en git. La sesión principal declara qué parte no repitió (`docs/logs/T-008_20261214-2258.md:10`) |

- **En el primer corte, todos usan la misma herramienta y el mismo modelo que la sesión principal; hoy ya no es así:** hay subagentes con Claude Sonnet 5.5 y quien coordina pasó a Claude Opus 5.5 (§4.5). Sigue sin aparecer ningún otro proveedor ni otra herramienta.
- **El resumen §11.1 no dice nada de agentes auxiliares** (`docs/RESUMEN_PROYECTO.md:355-359`). Sí dice que el responsable técnico es la única persona que trabaja con el agente (`docs/RESUMEN_PROYECTO.md:73`). Los subagentes reciben sus instrucciones de otro agente, no del responsable. Hallazgo IA-03.
- **Varios agentes escribieron a la vez en el mismo repositorio.** Lo declaran dos logs de auditoría (`docs/logs/T-F04-07_20261214-2225.md:171`; `docs/logs/T-I01-04_20261214-2303.md:28` @ `a9442c3`).
- **Este documento también lo escribe un subagente**, lanzado por el agente coordinador. La primera ejecución, con Claude Code y Claude Mythos 5.2 (`docs/logs/T-F07-04_20261214-2347.md:22`); la segunda, con Claude Code y Claude Sonnet 5.5. Lo registra el log de cada ejecución.

## 6. IA dentro de la aplicación: no hay

**Resultado de la comprobación: la aplicación no incorpora ningún modelo de IA en ejecución.** El motor es determinista y solo usa la biblioteca estándar; el servidor no llama a ningún servicio; las páginas solo piden ficheros a su propio sitio.

| Qué se comprobó | Resultado | Evidencia |
|---|---|---|
| Importaciones de todo el Python que no es de pruebas (30 ficheros: 21 de `motor_cedial/`, 6 de `portal/`, 2 de `scripts/` y `revisor/genera-guia.py`) | 0 importaciones que no sean de la biblioteca estándar o del propio proyecto | Guion de análisis, en el log. Declarado también en `motor_cedial/README.md:5`, `portal/serveix.py:11` y `pyproject.toml:1` |
| Nombres de proveedores, SDK y bibliotecas de modelos en el código y la configuración | 1 línea, y es una negación: «No online or generative decisions» | `motor_cedial/m07.py:1` |
| Ficheros que podrían ser pesos de un modelo | 0 de 581 | Búsqueda por extensión, en el log |
| El motor no consulta la red ni un modelo | Declarado y probado | RN-010 (`docs/RESUMEN_PROYECTO.md:232`); `MANUAL-CEDIAL.md:34-35`, `MANUAL-CEDIAL.md:607`. Catorce módulos, de M00 a M13, tienen una prueba que hace fallar cualquier conexión durante la evaluación: por ejemplo `tests/test_m00.py:16`, `tests/test_m05.py:100`, `tests/test_m13.py:76` |
| El servidor no llama a ningún otro servicio | Sus importaciones son de la biblioteca estándar, más el módulo de auditoría del proyecto. No importa ningún cliente HTTP | `portal/serveix.py:25`, `portal/serveix.py:53-74`, `portal/serveix.py:80` |
| Las páginas no cargan ni envían nada a otro origen | La política de seguridad de contenido fija `default-src 'self'` y `connect-src 'self'`, y va en todas las respuestas | `portal/serveix.py:134-147`, `portal/serveix.py:149-156`; prueba `tests/test_desplegament.py:172` |
| Llamadas de red de las páginas | Cuatro, todas al propio sitio | `motor/expedient.js:181`, `motor/index.html:381`, `motor/pont.js:149`, `motor/treballador.mjs:14`. El hilo del motor rechaza cualquier dirección de fuera del sitio (`motor/treballador.mjs:9-17`). Pruebas: `tests/test_motor_navegador.py:324`, `tests/test_portal.py:164`, `tests/test_formulari.py:66` |
| El intérprete de Python del navegador | Se sirve desde el propio sitio; quien visita la aplicación no hace peticiones a terceros | `motor/treballador.mjs:22`; `motor/README.md:99` |
| Dependencias | La aplicación no tiene. Las cinco herramientas de desarrollo son un analizador, un comprobador de tipos, una de cobertura, una de duplicación y una de auditoría de dependencias: ninguna es un modelo | `requirements-dev.in:1`, `requirements-dev.in:4-8` |
| Lo que se publica | Una lista cerrada de ficheros del repositorio; nada más | `portal/construeix.py:21`, `portal/construeix.py:44-61` |

Dos matices, para que la conclusión no diga más de lo que se ha comprobado:

- **Hay dos puntos del código que no son de pruebas y que pueden abrir una conexión o lanzar un proceso, y ninguno es de la aplicación en marcha.** `portal/obte_pyodide.py:23`, `:77` descarga el intérprete al construir el sitio, solo desde las publicaciones de su proyecto (`portal/obte_pyodide.py:29-30`, `:80-81`). `scripts/qualitat.py:28`, `:65` lanza las herramientas de calidad en desarrollo.
- **Cinco módulos, de M14 a M18, no tienen la prueba que bloquea la red.** Sus importaciones son igualmente de la biblioteca estándar (primera fila de la tabla). Es una diferencia de cobertura de pruebas, no un indicio de uso de red.

Lo que la aplicación sí tiene que ver con la IA, y no cambia la conclusión:

- **Evalúa software que puede ser un sistema de IA.** Varios módulos analizan el AI Act (`docs/RESUMEN_PROYECTO.md:87`). Es la materia que se evalúa, no una técnica que la aplicación use.
- **El diseño prevé, fuera de lo construido, que un modelo pueda proponer extracciones de documentos**, con la condición de que solo los datos confirmados alimenten decisiones (`disseny/mapa-general-motor-cedial.md:310`). El manual describe una guía de trabajo para el agente o la persona revisora, que no hace falta para calcular (`MANUAL-CEDIAL.md:557`). Ninguna de las dos cosas está en el código ni en el sitio que se publica. **Si alguna se construye, el resumen §11.2 deja de ser `N/A`** y este documento hay que rehacerlo.

### 6.1. `N/A` propuesto para el resumen §11.2

**`N/A` propuesto.** Justificación: no hay ningún modelo, ninguna llamada a un servicio de IA ni ninguna dependencia que lo traiga (tabla de §6). No hay, por tanto, instrucciones de modelo que proteger, salidas de modelo que validar, coste por uso ni comportamiento alternativo que definir. Coincide con lo que propone el resumen (`docs/RESUMEN_PROYECTO.md:363`), con el modelo de amenazas (`docs/specs/seguridad/modelo_amenazas.md:150`) y con la clasificación propuesta frente al AI Act (`docs/RESUMEN_PROYECTO.md:342`).

### 6.2. `N/A` propuesto para el plan de evaluación del modelo

**`N/A` propuesto.** Justificación: el criterio pide ejecutar el plan de evaluación del modelo, y no hay modelo. Lo que sí se evalúa es el motor determinista, con su batería de pruebas y con la comparación byte a byte entre el navegador y la línea de órdenes (OKR-02.1, `docs/RESUMEN_PROYECTO.md:99`). Eso pertenece a las tareas de pruebas, no a esta.

## 7. Datos que ha recibido la herramienta

La herramienta lee lo que hay en la carpeta de trabajo y lo que el responsable le escribe. Con eso:

| Dato | ¿Lo ha recibido? | ¿Lo permite §11.1 (propuesta)? | Evidencia |
|---|---|---|---|
| Código, documentación, reglas y ejemplos del repositorio | Sí | Sí: es público | Repositorio público por decisión del responsable (`docs/RESUMEN_PROYECTO.md:53`; `docs/peticiones/P-001_20261214-2108.md:25`). Información clasificada como pública (`docs/RESUMEN_PROYECTO.md:331`) |
| Ejemplos y datos de prueba | Sí | Sí: son sintéticos | S-002, confirmado por el responsable: «son todo datos ficticios» (`docs/RESUMEN_PROYECTO.md:460`; `docs/RESUMEN_PROYECTO.md:327`). La petición recoge la misma decisión (`docs/peticiones/P-001_20261214-2108.md:27`) |
| Las peticiones del responsable, con su texto literal | Sí | No lo dice | `docs/peticiones/P-001_20261214-2108.md:19`. Sin secretos ni datos personales, según la propia petición (`docs/peticiones/P-001_20261214-2108.md:115`) |
| El historial de git, incluidos dos guiones eliminados del árbol, uno con los nombres de dos profesionales | Accesible: el historial es público | No lo distingue: habla del «contenido del repositorio» | `docs/generada/repositorio.md:106`; R-013 (`docs/RESUMEN_PROYECTO.md:445`); Q-013 (`docs/RESUMEN_PROYECTO.md:473`). Hallazgo IA-05 |
| Configuración del repositorio en GitHub, leída con la API | Sí, en solo lectura | No lo dice | `docs/logs/T-F00-01_20261214-2132.md:56-63`; `docs/logs/T-F04-06_20261214-2201.md:62`; `docs/generada/repositorio.md:4` |
| La credencial de la cuenta de GitHub del responsable | El agente la **usa**: no tiene una identidad propia con menos permisos. Que haya recibido su valor: No encontrado en el código ni en specs | No: «credenciales ni secretos» | `docs/generada/repositorio.md:17`; `docs/logs/T-F00-01_20261214-2132.md:81`. Hallazgo IA-06 |
| Paquetes de las herramientas de desarrollo (42), instalados con `pip` y con huellas fijadas | Sí | No lo dice | `docs/logs/T-F04-01_20261214-2134.md:58` |
| Valores reales de `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` | No constan: el entorno de validación no está desplegado | No | `docs/RESUMEN_PROYECTO.md:384`. El fichero de ejemplo no lleva valores (`.env.example:10-13`) y las pruebas inventan los suyos (`docs/specs/estrategia_testing.md:108`) |
| Expedientes reales o datos de pacientes | No constan en el repositorio | No | `docs/RESUMEN_PROYECTO.md:327-328`. Un log deja escrito el límite: «Sin verificar: que no haya datos reales en el resto del historial» (`docs/logs/T-F00-01_20261214-2132.md:8`) |

## 8. Lo que no se puede verificar desde el repositorio

| Qué | Por qué | Quién puede responder |
|---|---|---|
| Dónde procesa los datos el proveedor de la herramienta, cuánto los retiene y si los usa para entrenar | Depende del plan contratado por el responsable. El resumen lo deja como «no verificado por el agente» (`docs/RESUMEN_PROYECTO.md:356`) | El responsable del proyecto: Q-029 (`docs/PREGUNTAS.md:28`) |
| Con qué cuenta y con qué plan se ha trabajado, y su coste | No está en ningún fichero. El resumen lo cuenta entre los servicios de pago, sin importe (`docs/RESUMEN_PROYECTO.md:416`) | El responsable del proyecto: Q-029, Q-011 |
| La versión de la herramienta usada en cada tarea | Ningún log la registra (§4.2) | El responsable técnico, que puede verla en su equipo |
| Qué permisos tenía la herramienta sobre el equipo (ficheros, comandos, red) | La configuración de permisos de la herramienta no está en el repositorio | El responsable técnico |
| Qué herramienta y qué modelo se usaron antes de `P-001`, más allá de lo que dicen las firmas de los commits | Ese trabajo no tiene logs (§4.4) | El responsable del proyecto |
| Que nadie haya usado otra herramienta de IA sin dejar rastro | El repositorio solo muestra lo que se escribió en él | El responsable del proyecto |

## 9. Controles del Estándar, uno a uno

Controles de §4.8 y §7.9 que se aplican al uso de IA **durante el desarrollo**. Los de §7.9 que solo se aplican cuando la aplicación usa modelos son `N/A` propuesto (§6.1).

| Control | Qué consta | Estado propuesto |
|---|---|---|
| Usar solo herramientas, modelos y extensiones autorizados (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:416`, `:942`) | Hoy los logs registran una sola herramienta (Claude Code) y tres modelos, y §11.1 nombra uno (§4.5): 38 de 82 logs registran solo el de §11.1, 40 nombran Claude Sonnet 5.5 o Claude Opus 5.5 y 4 no nombran ninguno. La autorización es una propuesta sin confirmar | `PENDING` (Q-010, `Q-175`) |
| Mínimo privilegio; limitar permisos de agentes (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:417`, `:944`) | Los subagentes de auditoría y el auxiliar de `T-008` trabajaron sin permiso para cambiar git. La sesión principal usa la credencial de administrador del responsable en GitHub | `PENDING` (IA-06) |
| No enviar secretos, credenciales ni datos personales a proveedores no autorizados (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:418`, `:943`) | No constan secretos ni datos de pacientes en lo que la herramienta ha leído. Constan dos nombres de personas en el historial público | `PENDING` (IA-05) |
| Revisar retención, entrenamiento, ubicación y acceso del proveedor (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:419`, `:942`) | Sin revisar | `PENDING` (Q-029) |
| Analizar las dependencias y el código sugerido antes de incorporarlos (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:420`); revisar lo generado con controles independientes (`:945`) | Hay batería de pruebas, análisis estático y auditorías hechas por subagentes. No hay revisión de otra persona: CT-51 está en `FAIL` (`docs/CHECKLIST_TECNICO.md:105`) | `PENDING` (Q-018) |
| Registrar herramienta, modelo y versión (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:432`) | Herramienta y modelo, en 78 de los 82 logs; los otros 4 no nombran modelo. Versión, en ninguno (§4.5) | `PENDING` (IA-02) |
| La IA no aprueba excepciones, permisos, despliegues ni decisiones de seguridad (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:425`, `:950`) | Ninguna tarea está en `tareas/terminadas/` y los estados son propuestas a la espera del responsable (`docs/peticiones/P-001_20261214-2108.md:111`) | Propuesto `PASS`, a confirmar |
| Proteger instrucciones del modelo, controlar inyección, fuga y abuso de herramientas (`docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:946`); validar las salidas del modelo (`:947`); límites de coste y comportamiento alternativo (`:948`); evaluar el modelo con casos adversariales (`:949`) | La aplicación no usa modelos (§6) | `N/A` propuesto |

## 10. Hallazgos

Ninguno es un fallo de la aplicación. Son huecos entre lo que se ha hecho y lo que consta como autorizado.

| ID | Hallazgo | Evidencia | Qué lo cierra |
|---|---|---|---|
| IA-01 | El resumen §11.1 es una propuesta sin confirmar: no hay todavía una autorización firme contra la que comparar los logs | `docs/RESUMEN_PROYECTO.md:4`, `:355-359` | Respuesta del responsable a Q-010 |
| IA-02 | Ningún log registra la versión de la herramienta ni el identificador del modelo, y cuatro (`T-F09-02` a `T-F09-05`, 00:44) ni siquiera nombran el modelo | §4.2, §4.5 | `Q-096` |
| IA-03 | Quince de 27 logs del primer corte (en los 82 de hoy, al menos 61; §4.5) son de agentes lanzados por otro agente o declaran un agente auxiliar, y cuatro de ellos no lo dicen en el campo. El resumen no dice si eso está autorizado, y el auxiliar de `T-008` no tiene registradas sus instrucciones | §5 | `Q-097` |
| IA-04 | Antes de `P-001` se usó otro modelo (seis commits firmados por Claude Opus 5.5) y otra herramienta de agente que el repositorio ignora. No hay logs ni autorización registrada de ese uso | §4.4 | `Q-095` |
| IA-05 | El historial público, que la herramienta puede leer, conserva los nombres de dos profesionales. El resumen permite «el contenido del repositorio» sin distinguir el historial | `docs/generada/repositorio.md:106`; R-013 | Decisión sobre Q-013 y `Q-095` |
| IA-06 | El agente trabaja con la credencial de administrador de la cuenta del responsable en GitHub. Hasta ahora solo la ha usado para leer | `docs/generada/repositorio.md:17`; `docs/logs/T-F00-01_20261214-2132.md:56-63` | Decisión del responsable de seguridad; relacionado con Q-019 |
| IA-07 | Las condiciones del proveedor no se pueden comprobar desde el repositorio | §8 | Respuesta a Q-029 |
| IA-08 | Un log atribuye a `P-001` §2 una instrucción literal que la petición no contiene | `docs/logs/T-F04-05_20261214-2155.md:30-34` | `Q-098` |
| IA-10 | Hay logs hechos con Claude Sonnet 5.5 (26) y con Claude Opus 5.5 (14, de ellos 3 compartidos con Mythos) y 4 sin modelo, y el resumen §11.1 solo nombra Claude Mythos 5.2. Ningún commit lleva la firma de Claude Sonnet 5.5; nueve commits firmados como Mythos son de Opus (§4.6) | `docs/RESUMEN_PROYECTO.md:355`; §4.5, §4.6 | Respuesta del responsable a `Q-175` y `Q-182` |
| IA-09 | Esta revisión la hace la herramienta revisada. No hay una segunda persona que la contraste | R-010 (`docs/RESUMEN_PROYECTO.md:442`); Q-018 | Revisión del responsable; auditoría de la fase |

## 11. Qué falta y de quién depende

| Qué falta | Quién | Bloquea |
|---|---|---|
| Confirmar o corregir el resumen §11.1: herramienta, modelo, quién autoriza y qué datos puede recibir | Responsable del proyecto (Q-010) | Primer criterio de la tarea; CT-49; C-11 |
| Decir dónde procesa los datos la herramienta, cuánto los retiene y si entrena con ellos | Responsable del proyecto (Q-029) | CT-49; C-11 |
| Decidir si el uso anterior a `P-001` (otro modelo, otra herramienta) se añade al resumen §11.1 | Responsable del proyecto (`Q-095`) | Primer criterio de la tarea |
| Decidir si los logs deben llevar la versión de la herramienta y el identificador del modelo | Responsable técnico (`Q-096`) | Nada; mejora la trazabilidad |
| Decidir si el uso de subagentes consta como autorizado y qué debe registrar cada uno | Responsable del proyecto (`Q-097`) | Nada; afecta a cómo se leen los logs |
| Aclarar la instrucción literal del log de `T-F04-05` | Responsable técnico (`Q-098`) | Nada |
| Confirmar los dos `N/A` propuestos (§6.1, §6.2) | Responsable del proyecto | Segundo y tercer criterio de la tarea |
| Decidir si Claude Sonnet 5.5 y Claude Opus 5.5 se añaden al resumen §11.1 como modelos autorizados, con qué datos pueden recibir, y si se repite `T-F07-04` con todos los logs | Responsable del proyecto (`Q-175`; Q-095 trata solo el uso anterior a `P-001`) | CT-49; criterio 3 de `T-F07-07` |
| Repetir esta revisión al cierre, con los logs que falten | Quien ejecute la tarea | Esta segunda ejecución recontó 82 logs a las 01:28 del 2026-12-15; cada log nuevo (incluidos los de esta corrección) queda fuera. Hay que repetirla al cierre |

## 12. Preguntas propuestas

Las registra quien coordina, con su número definitivo. Antes se comprobó que no repiten ninguna de Q-001 a Q-075, las registradas hasta el commit `a415f0d`. En la segunda ejecución se ha vuelto a mirar `docs/PREGUNTAS.md` (hasta `Q-178`): `Q-175` (registrada por `T-F07-07`) ya pregunta si se añaden Claude Sonnet 5.5 y Claude Opus 5.5 al resumen §11.1, y no se repite aquí.

| Clave | Pregunta | Bloquea | Responsable |
|---|---|---|---|
| `Q-095` | Antes de `P-001` se usaron otro modelo (seis commits firmados por Claude Opus 5.5) y otra herramienta de agente (el repositorio ignora sus carpetas), sin logs. ¿Se añaden al resumen §11.1 como uso anterior autorizado, con qué herramienta y qué datos recibieron? ¿El historial de git, con los dos nombres de R-013, cuenta como «contenido del repositorio» que la herramienta puede recibir? | Primer criterio de `T-F07-04`; CT-49 | Responsable del proyecto |
| `Q-096` | Ningún log registra la versión de la herramienta ni el identificador del modelo. ¿Se exige en los logs a partir de ahora, y se anota la de los ya escritos en un solo sitio? | Nada | Responsable técnico |
| `Q-097` | Quince de 27 logs son de agentes lanzados por otro agente, y cuatro no lo dicen en el campo «Herramienta, modelo y versión». ¿Consta como uso autorizado en el resumen §11.1? ¿Debe el campo decirlo siempre, y debe cada log copiar las instrucciones que recibió el subagente o el auxiliar, como ya hacen los de auditoría? | Nada; CT-49 | Responsable del proyecto |
| `Q-182` | La firma `Co-Authored-By` de un commit nombra el modelo de quien hace el commit (quien coordina), no el del subagente que escribió el contenido: ningún commit nombra Claude Sonnet 5.5 aunque 26 logs lo declaran, y nueve commits firmados como Mythos son de Opus. ¿Se exige que el commit nombre también el modelo del subagente (o que el log lo diga siempre en el campo «Herramienta, modelo y versión»), y se anota en un solo sitio la corrección de los nueve commits y del log de `T-014`? | Nada; CT-49 | Responsable técnico |
| `Q-098` | El log de `T-F04-05` cita como «recogida en `P-001` §2» una instrucción literal que la petición no contiene. ¿Se añade ese texto literal a la petición, o se deja constancia de que el log lo cita de memoria de la sesión? | Nada | Responsable técnico |

## Nota de integración (2026-12-15)

Añadida por quien integró esta revisión, después de cerrarla; la revisión se repite al cierre del proyecto:

- **Cambio de modelo durante la sesión.** El 2026-12-15, mientras se integraba `T-012`, el agente que coordina pasó de Claude Mythos 5.2 a **Claude Opus 5.5**, porque se agotó el uso disponible del primero; los subagentes que aún usaban Claude Mythos 5.2 se detuvieron por el mismo motivo (uno, el de la limpieza `T-I01-05`/`T-F05-01`/`T-F05-02`, a medias). Los commits `916ce60` … `8c04dbe` y el log de `T-014` dicen Claude Mythos 5.2 por error: los hizo Claude Opus 5.5. A partir de entonces los commits y los logs dicen Claude Opus 5.5. No se ha reescrito el historial, porque cambiaría los hashes que citan los logs.
- **Subagentes con Claude Sonnet 5.5 (añadido en la segunda ejecución).** La nota anterior solo nombra Claude Opus 5.5. Desde las 00:46 del 2026-12-15 hay además 26 logs de subagentes que registran Claude Sonnet 5.5 (§4.5), un modelo que el resumen §11.1 tampoco nombra (`Q-175`).
- **Herramienta del navegador.** Para `T-014` el agente usó el navegador integrado de la aplicación de escritorio contra un servicio local con un usuario y una contraseña de prueba generados para la comprobación; no se envió nada a otro servidor.
