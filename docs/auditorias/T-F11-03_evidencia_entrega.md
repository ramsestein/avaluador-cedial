# Auditoría de cierre y evidencia de entrega — T-F11-03

> **Estado:** propuesto, pendiente de la decisión del responsable técnico (`ramsestein`). Nada de lo que sigue está aprobado; la decisión final es suya.
> **Primera auditoría de esta tarea:** `git log --format=%h -- docs/auditorias/T-F11-03_evidencia_entrega.md` no devuelve ningún commit.
> **Es a la vez el dictamen y la evidencia de entrega** (documentos n.º 2, 3, 5, 11, 40, 93, 94 y 95 de `docs/MATRIZ_DOCUMENTAL.md`) y sigue la estructura de `docs/basic_specs/EJEMPLO_EVIDENCIAS_ENTREGA.md`.
> **Citas:** toda cita `ruta:líneas` sin commit explícito es `@ 66eecad`; detrás de «→» va el fragmento literal de esas líneas.
> **Ritmo del proyecto, dicho una vez:** el responsable eligió `docs/peticiones/P-001_20261214-2108.md:122` → «Todo seguido, apruebo al final». Por eso ninguna tarea está en `tareas/terminadas/` y ningún control está en `PASS`. Los criterios de abajo lo constatan donde Kodex lo pide y, por lo demás, auditan el contenido.

| Campo | Valor |
|---|---|
| Tarea | `T-F11-03` (cierra CT-79, CT-80, CT-81 y CT-82; puerta de cierre) |
| Commit de referencia | `66eecad` (rama `kodex/arranque-y-cierre`, solo local: `git branch -a` no muestra ninguna rama remota con ese nombre) |
| Último cambio de código | `ad6c3bd` (`T-017`). `git diff --stat ad6c3bd 66eecad -- . ':(exclude)docs' ':(exclude)tareas'` solo lista guías en Markdown y comentarios: `.env.example`, `GUIA-VALIDACIO.md`, `MANUAL-CEDIAL.md`, `README.md`, `disseny/README.md`, `motor/README.md` y `portal/README.md` (`T-015`, `T-018` y el README final) |
| Fecha | 2026-12-15 |
| Auditor | Claude Code (agente de IA), modelo Claude Opus 5.5 (`claude-opus-5-5`); subagente lanzado por el agente que coordina. No ha escrito nada de lo que audita |
| Método | Solo lectura: `git show`, `git log`, `git diff`, `git ls-tree`, `git branch -a` y dos guiones propios que solo leen, en la carpeta de trabajo de la tarea (`F11-03`, fuera del repositorio): `recuentos.py` (tablero, checklist, preguntas, matriz y logs; se ejecuta con `python -I recuentos.py <raíz> 66eecad`) y `citas.py` (las citas de este documento). No se ha ejecutado código del proyecto, ni la batería, ni ningún servidor, ni se ha consultado GitHub ni Sliplane |
| Dictamen propuesto | **`REJECTED`** (§9) |

## 1. Dictamen en pocas líneas

**`REJECTED` (propuesto).** El producto está construido; la batería y la puerta de calidad están en verde sobre el último código; los documentos de las once fases existen. Pero el proyecto no se puede cerrar con las reglas de Kodex (`AGENTS.md:157` → «el proyecto puede finalizar cuando todas las tareas están en»):

- 0 de 76 tareas en `tareas/terminadas/` (§3.1);
- 82 controles: 4 en `FAIL` y 78 en `PENDING` (§3.2);
- 199 de 199 preguntas en `ABIERTA` (§3.3);
- seis puertas con dictamen propuesto `REJECTED`: 1, 2, 3, 6, 7 y 9 (§5.5);
- falta lo que piden personas o sistemas que no están: UAT, prueba de penetración, segunda persona revisora, CI, despliegue y simulacro (§6 b).

Sí se cumplen, a falta de aprobación: la matriz documental (completa al versionar este dictamen, §3.4), la evidencia de entrega enlazada (§11) y el registro de los OKR y KPI (§4). Los logs cubren 74 de las 75 tareas ejecutadas (§3.5).

No es `CONDITIONAL` porque `docs/basic_specs/README.md:40` lo admite → «solo con acciones expresamente autorizadas y sin controles bloqueantes incumplidos», y aquí hay controles bloqueantes en `FAIL` (CT-01, CT-18, CT-21) y cinco riesgos altos de seguridad abiertos. La definición de `REJECTED` es literal: `docs/basic_specs/BIBLIOTECA_PROMPTS.md:753-754` → «Uno o más controles obligatorios están en FAIL o en PENDING por falta de evidencia». Las condiciones para pasar a `APPROVED` están en §9.

## 2. Resumen de la entrega

| Campo | Valor | Evidencia (@ `66eecad`) |
|---|---|---|
| Funcionalidad | Avaluador CEDIAL: aplicación web completa (formulario, revisor y expediente) con un motor determinista de diecinueve módulos que se ejecuta en el navegador, y un servidor que sirve el sitio y guarda el expediente en carpetas | `AGENTS.md:20` → «convierte una solicitud de evaluación de un software sanitario en un expediente estructurado y reproducible» |
| Versión | Ninguna: sin versión, etiqueta ni commit candidato fijados | `docs/PREGUNTAS.md:198` → «¿Qué commit exacto es el candidato del primer despliegue» |
| Commit | Código `ad6c3bd`; documentación `66eecad`; rama sin subir | `docs/generada/evidencia_staging.md:9` → «No hay entorno desplegado.» |
| Entorno validado | Ninguno desplegado. Solo local: Windows, Python 3.12.10 y Node v24.15.0 | `docs/logs/T-F11-02_20261215-0308.md:105` → «Python 3.12.10; node --version: v24.15.0» |
| Reglas del motor | Pendientes de aprobación jurídica e institucional; solo datos ficticios | `README.md:10` → «només s’hi treballa amb dades fictícies» |
| Fecha objetivo propuesta | 2027-01-31 para la versión de validación (propuesta sin confirmar) | `docs/RESUMEN_PROYECTO.md:55` → «2027-01-31 para la versión de validación» |

## 3. Criterios de aceptación de la tarea

| # | Criterio (`tareas/pendientes/T-F11-03_auditoria_de_cierre_y_evidencia_de_entrega.md:41-48`) | Estado | Evidencia |
|---|---|---|---|
| 1 | Todas las tareas están en `tareas/terminadas/` | `FAIL` (propuesto) | §3.1: 0 de 76. La propia condición de partida tampoco se cumple: `tareas/pendientes/T-F11-03_auditoria_de_cierre_y_evidencia_de_entrega.md:25` → «Tareas de las que depende, en `tareas/terminadas/`: T-F11-02.» (`T-F11-02` está en `tareas/revision/`) |
| 2 | Cada tarea tiene al menos un log con los campos del Estándar §4.9 | `FAIL` (propuesto, parcial) | §3.5: no hay tareas terminadas; de las 75 ejecutadas, 74 tienen un log con los campos de la muestra. `T-F09-04` no nombra el modelo en su único log |
| 3 | Ningún control del checklist está en `FAIL` o `PENDING` | `FAIL` (propuesto) | §3.2: 4 `FAIL`, 78 `PENDING`, 0 `PASS`, 0 `N/A` |
| 4 | Ninguna pregunta está `ABIERTA` | `FAIL` (propuesto) | §3.3: 199 de 199. `docs/PREGUNTAS.md:13` → «El proyecto no se cierra con preguntas» |
| 5 | Cada documento de la matriz existe en su ruta | `PENDING` — propuesto `PASS` | §3.4: 58 de 59 rutas en `66eecad`; la que falta es este dictamen. Con su commit, 59 de 59 y 95 de 95 documentos. Reserva: tres son planes sin resultados |
| 6 | Cada afirmación de la evidencia de entrega enlaza su evidencia | `PENDING` — propuesto `PASS` | §11: citas comprobadas con `citas.py`, 0 fallos. Es la salida del propio auditor: la confirma el responsable |
| 7 | La evidencia recoge cada OKR y KPI frente a su meta en el cierre | `PENDING` — propuesto `PASS` | §4: los 4 resultados clave y los 5 KPI con su meta y su valor; 7 de 9 sin medida, y se dice |
| 8 | El README final y la revisión final (`T-F11-02`) están terminados | `FAIL` (propuesto) | `T-F11-02` está en `tareas/revision/`. Los dos documentos existen y el README se siguió en dos clones limpios (§5.1), pero CT-78 está propuesto en `FAIL`: `docs/CHECKLIST_TECNICO.md:157` → «Propuesto `FAIL` hoy solo por el criterio 6» (correcciones de código sin tarea, `Q-218`) |

### 3.1. Tareas por carpeta

Orden: `git ls-tree -r --name-only 66eecad tareas/ | grep -c '^tareas/<carpeta>/T-'` (y `recuentos.py` §1, que da lo mismo).

| Carpeta | Tareas | Cuáles |
|---|---:|---|
| `tareas/terminadas/` | 0 | — |
| `tareas/revision/` | 73 | 45 de las 48 base, las 10 de `I01` (`T-I01-01` … `T-I01-10`) y las 18 de implementación y corrección (`T-001` … `T-018`) |
| `tareas/pendientes/` | 3 | `T-F06-06` (UAT) y `T-F07-05` (prueba de penetración), que necesitan personas, y esta tarea |
| **Total** | **76** | 48 base + 10 de `I01` + 18 `T-nnn`, las que lista la petición: `docs/peticiones/P-001_20261214-2108.md:31` → «Las 48 tareas base de Kodex» y `docs/peticiones/P-001_20261214-2108.md:72` → «Las guías del producto coinciden con el código» (`T-018`, la última creada) |

Tampoco se cumple el otro requisito de partida, la puerta 1: `docs/RESUMEN_PROYECTO.md:510` → «La puerta 1 queda **PROPUESTA, no superada**». Esta auditoría se ejecuta, como las demás, por el ritmo que decidió el responsable (`docs/peticiones/P-001_20261214-2108.md:124` → «a la espera de una única revisión del responsable al final»).

### 3.2. Controles del checklist por estado y por propuesta

Órdenes: `git show 66eecad:docs/CHECKLIST_TECNICO.md | grep -c '^| CT-[0-9]* | .* | <ESTADO> | '` para el estado; `recuentos.py` §2 para la propuesta, según cómo empieza la evidencia («Propuesto `PASS`», «Propuesto `FAIL`», «`N/A` propuesto»).

| Estado | Número | Controles |
|---|---:|---|
| `PASS` | 0 | — |
| `FAIL` | 4 | CT-01, CT-05, CT-18, CT-21 |
| `N/A` | 0 | — |
| `PENDING` | 78 | El resto |

| Propuesto | Número | Controles |
|---|---:|---|
| `PASS` | 27 | CT-02, CT-06, CT-07, CT-08, CT-09, CT-10, CT-11, CT-12, CT-20, CT-23, CT-24, CT-26, CT-29, CT-31, CT-32, CT-35, CT-36, CT-37, CT-42, CT-43, CT-44, CT-45, CT-47, CT-59, CT-60, CT-61, CT-73 |
| `FAIL` | 5 | CT-33, CT-41, CT-62, CT-77, CT-78 |
| `N/A` | 3 | CT-19, CT-54, CT-65 |
| Sin propuesta al principio | 47 | CT-01, CT-03, CT-04, CT-05, CT-13 … CT-18, CT-21, CT-22, CT-25, CT-27, CT-28, CT-30, CT-34, CT-38 … CT-40, CT-46, CT-48 … CT-53, CT-55 … CT-58, CT-63, CT-64, CT-66 … CT-72, CT-74 … CT-76, CT-79 … CT-82 |

- **El resumen rehecho en `66eecad` es correcto:** mismas cifras y mismas listas que este recuento (`docs/CHECKLIST_TECNICO.md:165` → «Recuento de la tabla de arriba (82 controles).»).
- **Aunque el responsable aprobara los 27 `PASS` y los 3 `N/A` propuestos,** quedarían 52 controles sin cerrar.
- **Las filas de CT-79 … CT-82 son las del diagnóstico de 2026-12-06 y están obsoletas:** `docs/CHECKLIST_TECNICO.md:158` → «ninguna tarea tiene log» (hay 144). La propuesta nueva está en §7 y en `checklist.json`; con ella, las propuestas quedarían en 29 `PASS`, 7 `FAIL`, 3 `N/A` y 43 sin propuesta.

### 3.3. Preguntas `ABIERTA`

Órdenes: `git show 66eecad:docs/PREGUNTAS.md | grep -c '^| Q-[0-9]* | .* | `ABIERTA` |'` → 199; `grep -c '^| Q-[0-9]* |'` → 199 filas; `grep -c '| `RESUELTA` |\|| `RETIRADA` |'` → 0. `recuentos.py` §3: de `Q-020` a `Q-218`, sin huecos ni repetidas.

- **`docs/PREGUNTAS.md`:** 199 `ABIERTA`, 0 `RESUELTA`, 0 `RETIRADA`. Solo `Q-030` tiene una respuesta parcial literal del responsable, y sigue `ABIERTA`: `docs/PREGUNTAS.md:29` → «Cubre S-002 (los datos son ficticios).»
- **`docs/RESUMEN_PROYECTO.md` §16 (`Q-001` … `Q-019`), que no han pasado al registro porque la puerta 1 no está superada:**
  - 5 resueltas, tres de ellas en parte: `Q-008` (`docs/RESUMEN_PROYECTO.md:468` → «Resuelta (2026-12-14).»), `Q-017` (`docs/RESUMEN_PROYECTO.md:477` → «Adoptado con la petición P-001»), `Q-002` (`docs/RESUMEN_PROYECTO.md:462` → «para los tres roles principales»), `Q-012` (`docs/RESUMEN_PROYECTO.md:472` → «en la parte de publicar») y `Q-013` (`docs/RESUMEN_PROYECTO.md:473` → «para los dos scripts»);
  - 12 con una propuesta del agente sin confirmar (`Q-001`, `Q-003` … `Q-007`, `Q-009` … `Q-011`, `Q-014` … `Q-016`; p. ej. `docs/RESUMEN_PROYECTO.md:461` → «pendiente de confirmar por el responsable»);
  - 2 abiertas: `Q-018` (`docs/RESUMEN_PROYECTO.md:478` → «Abierta.») y `Q-019` (`docs/RESUMEN_PROYECTO.md:479` → «Abierta. El agente no cambia nada en el repositorio.»).

### 3.4. Documentos de la matriz documental

Orden: `recuentos.py` §4. Toma cada ruta entre comillas invertidas de la columna «Dónde queda» de `docs/MATRIZ_DOCUMENTAL.md`. Sustituye `Inn` por `I01` (`T-Inn-04` → `T-I01-04`; `incrementos/Inn/` → `incrementos/I01/`, como dice `docs/MATRIZ_DOCUMENTAL.md:3` → «es el número de cada incremento»). Después busca cada ruta en `git ls-tree -r 66eecad`; una ruta acabada en `/` cuenta si la carpeta tiene ficheros.

| Medida | En `66eecad` | Al versionar este dictamen |
|---|---:|---:|
| Documentos de la matriz (`docs/MATRIZ_DOCUMENTAL.md:7` → «Documentos exigibles») | 95 | 95 |
| Rutas únicas | 59 | 59 |
| Rutas que existen | 58 | 59 |
| Documentos con todas sus rutas | 87 | 95 |

- **La única ruta que falta es la salida de esta tarea,** `docs/auditorias/T-F11-03_evidencia_entrega.md`. Los ocho documentos incompletos (n.º 2, 3, 5, 11, 40, 93, 94 y 95) solo la esperan a ella. La falta que señaló `T-F08-05` ya no existe (`docs/CHECKLIST_TECNICO.md:126` → «faltan 6 de las 59 rutas»).
- **Reserva: existir no es tener resultados.** Tres documentos son el plan y la plantilla, sin resultados:
  - `docs/generada/informe_uat.md:4` → «Nadie ha ejecutado la UAT.»
  - `docs/generada/informe_pentest.md:4` → «Nadie ha hecho la prueba.»
  - `docs/generada/evidencia_staging.md:4` → «Todo está en `PENDING`.»

  Lo mismo pasa con la prueba de rollback, la restauración en el entorno y el simulacro. Eso lo llevan sus controles (CT-40, CT-50, CT-66 … CT-69, CT-72), no CT-80, que pide la existencia.

### 3.5. Logs por tarea con los campos del Estándar §4.9

Orden: `recuentos.py` §5. Lista `docs/logs/` con `git ls-tree`, lee cada log con `git show` y busca once campos con expresiones regulares.

- **144 logs.** Todos se llaman `<ID>_<AAAAMMDD-HHMM>.md` y todos los ID tienen fichero de tarea.
- **75 de 76 tareas tienen al menos un log.** La que no lo tiene es esta, cuyo log se escribe con este dictamen. Las dos que esperan a personas sí lo tienen.
- **Logs por tarea:**

  | Logs | Tareas |
  |---:|---:|
  | 1 | 37 |
  | 2 | 20 |
  | 3 | 12 |
  | 4 | 1 |
  | 5 | 3 |
  | 6 | 2 |

| Campo comprobado | Punto del Estándar §4.9 | Logs que lo tienen |
|---|---|---:|
| C1 fila `Tarea` o título `# LOG — T-…` | Identificador de la tarea | 144 / 144 |
| C2 fecha y hora | Fecha | 144 / 144 |
| C3a fila `Herramienta, modelo y versión` o `Ejecutada por` | Herramienta | 144 / 144 |
| C3b esa fila nombra el modelo (Opus, Sonnet, Mythos o `claude-…`) | Modelo y versión | 140 / 144 |
| C4 instrucción recibida y petición `P-00n` | Contexto e instrucciones | 144 / 144 |
| C5 ficheros modificados | Ficheros y dependencias | 143 / 144 |
| C6 comandos y resultado | Comandos y resultados reales | 143 / 144 |
| C7 decisiones (apartado o «**Decisión**») | Decisiones y supuestos | 137 / 144 |
| C8 apartado de riesgos y pendientes | Hallazgos, riesgos y pendientes | 136 / 144 |
| C9 commit | Relación con el commit | 144 / 144 |
| C10 «Qué tienes que revisar» (`AGENTS.md` §4) | Hallazgos para el responsable | 144 / 144 |

- **130 de 144 logs tienen los once campos,** y 70 de las 75 tareas ejecutadas tienen al menos un log completo.
- **Las otras cinco se han revisado a mano:**
  - `T-014`, `T-F05-01`, `T-F05-02` y `T-F09-01` usan el formato corto de las primeras ejecuciones: las decisiones, las limitaciones y lo pendiente están dentro de «Qué tienes que revisar», sin apartado propio. Cuentan como completas en el contenido.
  - **`T-F09-04` no nombra el modelo en su único log:** `docs/logs/T-F09-04_20261215-0044.md:19` → «Claude Code (agente de IA), subagente lanzado por el agente que coordina». Ya lo señaló la revisión del uso de IA (`docs/generada/revision_uso_ia.md:144` → «Cuatro logs sin modelo.»); las otras tres tareas de esos cuatro logs tienen otro log que sí lo nombra.

  Cómo se corrige depende de `Q-217` (`docs/PREGUNTAS.md:216` → «Logs corregidos después de versionarlos.»).
- **El último punto de §4.9** (la relación entre requisito, commit, Pull Request, despliegue y evidencia de operación) **solo puede llegar al commit:** no hay Pull Request ni despliegue (CT-77).

## 4. OKR y KPI frente a su meta en el cierre

Todos son propuesta sin confirmar: `docs/RESUMEN_PROYECTO.md:92` → «a confirmar por el responsable (Q-003)»; `docs/RESUMEN_PROYECTO.md:103` → «Ninguno se ha medido todavía.»

| Indicador | Meta y plazo propuestos | Valor en el cierre | Frente a la meta | Evidencia (@ `66eecad`) |
|---|---|---|---|---|
| OKR-01.1 Módulos evaluados de punta a punta en el entorno desplegado | 19 de 19, 2027-01-31 (partida: `docs/RESUMEN_PROYECTO.md:96` → «0 de 19 (el entorno no está desplegado)») | Sin medida en el entorno. En local: la prueba de humo y 19 módulos evaluados a mano con contraseña en Chromium (`docs/generada/incrementos/I01/revision_incremento.md:113` → «a mano, en Chromium, 19 módulos con contraseña») | No medido | `docs/generada/trazabilidad_completa.md:202` → «UAT ESC-04: 19 de 19 sin ayuda técnica» (pendiente) |
| OKR-01.2 Juristas que completan el circuito | Al menos 3, 2027-03-31 (`docs/RESUMEN_PROYECTO.md:97` → «juristas que completan el circuito y registran sus observaciones») | 0 | No medido: sin UAT | `docs/generada/trazabilidad_completa.md:203` → «ninguna sesión de UAT (sin actas)» |
| OKR-01.3 Observaciones jurídicas con decisión | 100 %, 2027-06-30 (`docs/RESUMEN_PROYECTO.md:98` → «observaciones jurídicas registradas que tienen una decisión») | Sin observaciones; registro sin definir (`Q-038`) | No medido | `docs/generada/trazabilidad_completa.md:204` → «sin observaciones registradas; dónde se registran» |
| OKR-02.1 Navegador y línea de órdenes idénticos byte a byte | `docs/RESUMEN_PROYECTO.md:99` → «Mantener el 100 %», en cada versión | 100 % en local para `ad6c3bd`: `tests/test_motor_navegador.py:495` y `:533` están en la batería de 547 pruebas en verde con el intérprete exigido (§5.3) | Cumplida en local (propuesto); sin medida en el entorno ni en otro navegador | `docs/generada/trazabilidad_completa.md:205` → «el 100 % lo da la batería, no hay medida en el entorno» |
| KPI-01 Módulos evaluables en el entorno desplegado | 19 de 19, en cada despliegue (`docs/RESUMEN_PROYECTO.md:107` → «No medido (entorno sin desplegar)») | Sin medida | No medido | `docs/generada/trazabilidad_completa.md:206` → «no medido, entorno sin desplegar» |
| KPI-02 Concordancia con la decisión humana en un piloto | ≥ 90 % y 0 discrepancias sin explicar (`docs/RESUMEN_PROYECTO.md:108` → «No medido (piloto sin hacer)») | Sin medida; ninguna tarea lo construye (`Q-037`) | No medido | `docs/generada/trazabilidad_completa.md:207` → «el piloto no existe» |
| KPI-03 Disponibilidad del entorno | `docs/RESUMEN_PROYECTO.md:109` → «≥ 99 % mensual en horario laboral» | Sin medida: no hay servicio | No medido | `docs/generada/trazabilidad_completa.md:208` → «no medido; solo se mide con el entorno» |
| KPI-04 Evaluar los 19 módulos en el navegador | `docs/RESUMEN_PROYECTO.md:110` → «≤ 120 s», en cada versión | Aproximación local bajo `node`: 0,757 s y 0,777 s (`docs/logs/T-F06-04_20261215-0110.md:60` → «expedient: 0,777 s para 19 de 19»). Navegador y entorno, sin medir (`Q-069`, `Q-071`) | Cumplida solo en la aproximación local (propuesto) | `docs/generada/informe_rendimiento.md:10` → «0,757 s frente a 120 s» |
| KPI-05 Observaciones jurídicas críticas abiertas | `docs/RESUMEN_PROYECTO.md:111` → «0 al cierre de la validación» | 0, porque la validación no ha empezado; registro propuesto sin confirmar | No medido (la validación no existe) | `docs/generada/trazabilidad_completa.md:210` → «sin observaciones; registro propuesto sin confirmar» |

En resumen, ningún indicador tiene medida en el entorno, porque no hay entorno. OKR-02.1 se sostiene en local con la batería y KPI-04 tiene una aproximación local; los otros siete no tienen medida. Coincide con la revisión del incremento: `docs/generada/incrementos/I01/revision_incremento.md:124` → «I01 no mueve ninguna meta, porque todas son del entorno desplegado».

## 5. Evidencia de entrega

### 5.1. Producto y README

| Entregable | Ubicación | Evidencia (@ `66eecad`) |
|---|---|---|
| Páginas de la aplicación | `index.html`, `formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/` | `README.md:61` → «Les pàgines de l’aplicació» |
| Motor M00–M18 | `motor_cedial/` | `README.md:62` → «El motor determinista (M00–M18)» |
| Servidor, copia, prueba de humo | `portal/` (`portal/serveix.py`, `portal/copia.py`, `portal/fum.py`) | `README.md:63` → «Construcció del lloc, servidor, còpia de l’expedient» |
| Despliegue | `railpack.json` (sin Dockerfile, ADR-003) | `README.md:70` → «Com construeix i arrenca Sliplane el servei» |
| README final | `README.md`: instalar y ejecutar, configurar, comprobar, operar, carpetas, documentos y limitaciones | `README.md:24-26` → «python portal/serveix.py»; `README.md:130` → «Limitacions i riscos coneguts»; `README.md:84` → «Evidència de lliurament» |
| README seguido en un clon limpio | Dos veces, todo en verde; ningún fichero nuevo; 58 enlaces relativos sin romper | `docs/logs/T-F11-02_20261215-0308.md:144` → «fitxers nous no ignorats al clon després de tot»; `docs/logs/T-F11-02_20261215-0308.md:161` → «58 enlaces relativos, 0 rotos» |
| Revisión final | `docs/generada/revision_final.md`: 19 incoherencias; las de código, sin tarea | `docs/generada/revision_final.md:11` → «19 filas»; `docs/generada/revision_final.md:12` → «No se ha creado ninguna tarea de corrección de código» |
| Guías del producto | `MANUAL-CEDIAL.md`, `GUIA-VALIDACIO.md`, `portal/README.md` (corregidas por `T-015` y `T-018`) | `docs/generada/revision_final.md:14` → «pasa las 547 pruebas y la puerta completa» |

### 5.2. Requisitos y trazabilidad

| Requisito | Situación | Evidencia (@ `66eecad`) |
|---|---|---|
| 31 RF, 12 RNF, 10 HU, 31 CA, 4 resultados clave y 5 KPI | Todos con fila en la matriz | `docs/generada/trazabilidad_completa.md:13` → «los 2 OKR (4 resultados clave) y los 5 KPI del resumen tienen fila» |
| RF y CA hasta la prueba | Cadena requisito → tarea → commits → prueba completa | `docs/generada/trazabilidad_completa.md:14` → «los 31 RF·CA tienen tarea, commits y al menos una prueba» |
| Despliegue y operación | Vacíos en todas las filas (CT-77 propuesto `FAIL` parcial) | `docs/generada/trazabilidad_completa.md:15` → «vacíos en el 100 % de las filas» |
| E2E de los flujos críticos | Sin prueba en un navegador real (CT-33) | `docs/CHECKLIST_TECNICO.md:82` → «Propuesto `FAIL` parcial» |

### 5.3. Validación realizada: batería y puerta

Lo funcional se demuestra con ejecuciones ya registradas sobre el último código (`ad6c3bd`). Lo que cambia después solo son guías, y la segunda comprobación en clon limpio ya las incluía.

| Control | Resultado | Evidencia (@ `66eecad`) |
|---|---|---|
| Batería completa sobre el último código, con el intérprete del navegador exigido | 547 pruebas, OK, sin omitidas | `docs/logs/T-017_20261215-0238.md:90` → «CEDIAL_EXIGEIX_PYODIDE=1 python scripts/qualitat.py»; `docs/logs/T-017_20261215-0238.md:94` → «ad6c3bd»; `docs/logs/T-017_20261215-0238.md:117` → «Ran 547 tests in 150.321s»; `docs/logs/T-017_20261215-0238.md:119` → «OK» |
| Puerta `scripts/qualitat.py`: lint, tipos, motor, duplicación, JavaScript, cobertura, dependencias, licencias, SBOM | Las nueve etapas «bé»; código 0 | `docs/logs/T-017_20261215-0238.md:98` → «== lint: bé»; `docs/logs/T-017_20261215-0238.md:101` → «== tipus: bé»; `docs/logs/T-017_20261215-0238.md:108` → «== motor: bé»; `docs/logs/T-017_20261215-0238.md:111` → «== duplicacio: bé»; `docs/logs/T-017_20261215-0238.md:114` → «== js: bé»; `docs/logs/T-017_20261215-0238.md:162` → «== cobertura: bé»; `docs/logs/T-017_20261215-0238.md:165` → «== dependencies: bé»; `docs/logs/T-017_20261215-0238.md:168` → «== llicencies: bé»; `docs/logs/T-017_20261215-0238.md:171` → «== sbom: bé»; `docs/logs/T-017_20261215-0238.md:172` → «codi=0» |
| Cobertura global | 95,0 % (mínimo 80 %) | `docs/logs/T-017_20261215-0238.md:151` → «global: 95.0 % (mínim 80 %)» |
| Batería y puerta en un clon limpio de `0ea273a` con el README final y las guías de `T-018` | 547 OK, 95,0 %, código 0 | `docs/logs/T-F11-02_20261215-0308.md:103` → «commit: 0ea273a»; `docs/logs/T-F11-02_20261215-0308.md:128` → «Ran 547 tests in 128.939s»; `docs/logs/T-F11-02_20261215-0308.md:139` → «global: 95.0 % (mínim 80 %)» |
| Batería anterior, sobre `a077c62` (`T-016`) | 546 pruebas | `docs/logs/T-016_20261215-0158.md:107` → «Ran 546 tests» |
| CI en GitHub | No existe: la rama no se ha subido | `docs/PREGUNTAS.md:43` → «Resultado del CI.» |
| Escaneos en CI (CodeQL, `gitleaks`, ZAP) | No ejecutados | `docs/CHECKLIST_TECNICO.md:100` → «que existen como flujos y no se han ejecutado» |
| Rendimiento | Solo en local; el entorno no se ha medido | `docs/generada/informe_rendimiento.md:8` → «no se ha medido» |
| Seguridad | Cinco hallazgos altos abiertos | `docs/generada/revision_seguridad.md:205` → «(HS-01, HS-02, HS-05, HS-06, HS-15)» |
| Defectos | 127 registrados, 98 abiertos, 13 altos abiertos, 0 críticos según la escala propuesta | `docs/generada/registro_defectos.md:5` → «127 defectos, 29 corregidos y 98 abiertos.»; `docs/generada/registro_defectos.md:62` → «ninguno de los 127 defectos registrados es crítico» (`DEF-271` lo decide `Q-196`) |
| Salud y prueba de humo en el entorno | No hay entorno | `docs/generada/evidencia_staging.md:9` → «No hay entorno desplegado.» |
| UAT y prueba de penetración | No hechas | `docs/generada/informe_uat.md:4` → «Nadie ha ejecutado la UAT.»; `docs/generada/informe_pentest.md:4` → «Nadie ha hecho la prueba.» |

### 5.4. Documentos por fase

Todas las rutas existen en `66eecad` (comprobado por `citas.py`, §11).

| Fase | Documentos | Dictamen de la puerta |
|---|---|---|
| F00 Repositorio | `docs/generada/repositorio.md` | Sin auditoría propia; CT-01 en `FAIL` |
| F01 Resumen | `docs/RESUMEN_PROYECTO.md` | `docs/auditorias/T-F01-01.md` |
| F02 Diseño base | `docs/specs/arquitectura.md`, `docs/specs/modelo_datos.md`, `docs/specs/api/openapi.yaml`, `docs/specs/adr/`, `docs/specs/seguridad/modelo_amenazas.md`, `docs/specs/observabilidad.md`, `docs/specs/estrategia_testing.md` | `docs/auditorias/T-F02-02.md` |
| F03 Mapa | `docs/specs/mapa_incrementos.md` | `docs/auditorias/T-F03-02.md` |
| F04 Preparación | `docs/generada/reglas_desarrollo.md`, `README.md`, `AGENTS.md`, `.github/workflows/` | `docs/auditorias/T-F04-07.md` |
| I01 | `docs/specs/incrementos/I01/alcance.md`, `docs/specs/incrementos/I01/diseno_funcional.md`, `docs/specs/incrementos/I01/diseno_tecnico.md`, `docs/generada/plan_implementacion.md`, `docs/generada/incrementos/I01/informe_limpieza.md`, `docs/generada/incrementos/I01/informe_tests.md`, `docs/generada/incrementos/I01/revision_seguridad.md`, `docs/generada/incrementos/I01/documentacion.md`, `docs/generada/incrementos/I01/revision_incremento.md` | `docs/auditorias/T-I01-04.md`, `docs/auditorias/T-I01-09.md` |
| F05 Implementación | `docs/generada/informe_limpieza.md`, `docs/generada/informe_simplificacion.md` | `docs/auditorias/T-F05-03.md` |
| F06 Testing | `docs/generada/matriz_trazabilidad_tests.md`, `docs/generada/informe_calidad.md`, `docs/generada/registro_defectos.md`, `docs/generada/informe_rendimiento.md`, `docs/generada/informe_accesibilidad_compatibilidad.md`, `docs/generada/informe_uat.md` | `docs/auditorias/T-F06-07.md` |
| F07 Seguridad | `docs/generada/revision_seguridad.md`, `docs/generada/seguridad/modelo_amenazas_actualizado.md`, `docs/generada/informe_escaneos.md`, `docs/generada/sbom.json`, `docs/generada/seguridad/excepciones.md`, `docs/generada/revision_uso_ia.md`, `docs/generada/informe_pentest.md`, `docs/generada/revision_codigo.md` | `docs/auditorias/T-F07-07.md` |
| F08 Documentación | `docs/generada/api.md`, `docs/generada/modelo_datos.md`, `docs/generada/configuracion_entornos.md`, `docs/generada/instalacion_y_ejecucion.md`, `docs/generada/testing.md`, `docs/generada/arquitectura.md`, `docs/generada/diseno_funcional.md`, `docs/generada/observabilidad/` | `docs/auditorias/T-F08-05.md` |
| F09 Despliegue | `docs/generada/despliegue.md`, `docs/generada/rollback.md`, `docs/generada/backups_y_restauracion.md`, `docs/generada/evidencia_staging.md` | `docs/auditorias/T-F09-06_checklist_produccion.md` |
| F10 Operación | `docs/generada/manual_operacion.md`, `docs/generada/runbooks/`, `docs/generada/respuesta_incidentes.md`, `docs/generada/operacion_continua.md` | `docs/auditorias/T-F10-04.md` |
| F11 Cierre | `docs/generada/trazabilidad_completa.md`, `docs/generada/revision_final.md`, `README.md` | Este dictamen |

### 5.5. Dictámenes de cada puerta de control

| Puerta | Auditoría | Dictamen propuesto | Evidencia (@ `66eecad`) | Observación |
|---|---|---|---|---|
| 1 Resumen | `T-F01-01` | `REJECTED` | `docs/auditorias/T-F01-01.md:11` → «REJECTED» | Puerta 1 no superada |
| 2 Diseño base | `T-F02-02` | `REJECTED` | `docs/auditorias/T-F02-02.md:13` → «REJECTED» | — |
| 3 Mapa | `T-F03-02` | `REJECTED` | `docs/auditorias/T-F03-02.md:13` → «REJECTED» | Debe repetirse: `docs/CHECKLIST_TECNICO.md:43` → «T-F03-02 debe repetirse sobre esta versión.» |
| 4 Preparación | `T-F04-07` | `CONDITIONAL` | `docs/auditorias/T-F04-07.md:11` → «CONDITIONAL» | — |
| I01 Diseño y plan | `T-I01-04` | `CONDITIONAL` | `docs/auditorias/T-I01-04.md:17` → «CONDITIONAL» | La cuarta ejecución del diseño y el plan sigue sin auditar (`docs/CHECKLIST_TECNICO.md:64` → «La cuarta ejecución del diseño y el plan») |
| I01 Incremento | `T-I01-09` | `CONDITIONAL` | `docs/auditorias/T-I01-09.md:17` → «CONDITIONAL» | Falta la decisión de `T-I01-10` (`docs/CHECKLIST_TECNICO.md:66` → «Falta la decisión del responsable en `T-I01-10`») |
| 5 Implementación | `T-F05-03` | `CONDITIONAL` | `docs/auditorias/T-F05-03.md:17` → «CONDITIONAL» | — |
| 6 Testing | `T-F06-07` | `REJECTED` | `docs/auditorias/T-F06-07.md:13` → «REJECTED» | UAT sin hacer |
| 7 Seguridad | `T-F07-07` | `REJECTED` | `docs/auditorias/T-F07-07.md:14` → «REJECTED» | Cinco altos abiertos |
| 8 Documentación | `T-F08-05` | `CONDITIONAL` | `docs/auditorias/T-F08-05.md:19` → «CONDITIONAL» | Las correcciones de B-2 y B-3 son posteriores y no se han vuelto a auditar |
| 9 Preparación para producción | `T-F09-06` | `REJECTED` | `docs/auditorias/T-F09-06_checklist_produccion.md:11` → «REJECTED» | No hay producción (ADR-009); se evaluó el entorno de validación |
| 10 Operación | `T-F10-04` | `CONDITIONAL` | `docs/auditorias/T-F10-04.md:14` → «CONDITIONAL» | Sin simulacro ni restauración en el entorno |
| 11 Cierre | `T-F11-03` | `REJECTED` | Este dictamen, §9 | — |

En total, 7 `REJECTED` (con este), 6 `CONDITIONAL` y ningún `APPROVED`; ningún dictamen está aprobado.

### 5.6. Decisiones del responsable registradas

| Decisión | Literal o forma | Evidencia (@ `66eecad`) |
|---|---|---|
| Roles | Responsable del proyecto, funcional y técnico | `docs/peticiones/P-001_20261214-2108.md:119` → «Yo soy los tres» |
| Repositorio | No cambiar visibilidad ni protección (deja CT-01 y CT-21 en `FAIL`) | `docs/peticiones/P-001_20261214-2108.md:120` → «No toques el repo» |
| Preguntas bloqueantes del resumen | Las propone el agente y él las revisa | `docs/peticiones/P-001_20261214-2108.md:121` → «Propón tú y yo reviso» |
| Ritmo | Todas las tareas seguidas y una sola aprobación al final | `docs/peticiones/P-001_20261214-2108.md:122` → «Todo seguido, apruebo al final» |
| Despliegue en Sliplane con Railpack, sin Dockerfile; expediente en carpetas del servidor; datos ficticios | En estilo indirecto (`Q-030` pide la confirmación literal) | `docs/peticiones/P-001_20261214-2108.md:27` → «construido por Railpack» |
| S-002: datos ficticios | Confirmado | `docs/RESUMEN_PROYECTO.md:460` → «Confirmado por el responsable el 2026-12-14» |
| `Q-008`, `Q-017` resueltas; `Q-002`, `Q-012`, `Q-013` resueltas en parte | Véase §3.3 | `docs/RESUMEN_PROYECTO.md:468`, `:477`, `:462`, `:472`, `:473` |

**No hay ninguna otra decisión registrada:**
- ninguna pregunta del registro está `RESUELTA` (§3.3);
- ninguna tarea está aprobada (§3.1);
- la decisión de I01 está en blanco: `docs/generada/incrementos/I01/revision_incremento.md:3` → «La decisión no está tomada.»;
- ninguna excepción está aprobada: `docs/generada/seguridad/excepciones.md:4` → «Ninguna excepción está aprobada.»;
- ningún ADR está decidido: `docs/CHECKLIST_TECNICO.md:33` → «Falta la decisión del responsable sobre cada ADR».

### 5.7. Riesgos residuales y limitaciones conocidas

| Riesgo | Situación en el cierre | Evidencia (@ `66eecad`) |
|---|---|---|
| R-002 Reglas del motor sin aprobar | Abierto; solo datos ficticios, el motor marca cada resultado como no aprobado | `docs/RESUMEN_PROYECTO.md:434` → «Que las reglas del motor no estén aprobadas jurídica ni institucionalmente»; `README.md:132` → «Les regles estan pendents d’aprovació.» |
| Cinco hallazgos altos de seguridad | HS-01, HS-02, HS-05, HS-06, HS-15 abiertos, sin excepción aprobada | `docs/generada/revision_seguridad.md:205` → «(HS-01, HS-02, HS-05, HS-06, HS-15)»; `README.md:135` → «Riscos de seguretat alts oberts» |
| R-010 Una sola persona en todos los roles | Sin segunda persona revisora en los 18 cambios sensibles ni suplente | `docs/RESUMEN_PROYECTO.md:442` → «Que una sola persona ocupe todos los roles»; `docs/CHECKLIST_TECNICO.md:105` → «No hay Pull Request aprobado ni revisión de otra persona en los 18 cambios sensibles»; `docs/PREGUNTAS.md:128` → «¿Quién sustituye a ramsestein si no está disponible» |
| Repositorio público y `main` sin proteger | CT-01 y CT-21 en `FAIL` | `docs/CHECKLIST_TECNICO.md:15` → «no se creó desde la plantilla»; `docs/CHECKLIST_TECNICO.md:55` → «La rama principal no está protegida» |
| El CI no bloquea la integración | CT-18 en `FAIL` | `docs/CHECKLIST_TECNICO.md:52` → «un CI en rojo no bloquea la integración» |
| Defectos abiertos | 98, de ellos 13 altos; `DEF-271` podría ser crítico | `docs/generada/registro_defectos.md:5` → «Altos abiertos: 13.»; `docs/PREGUNTAS.md:195` → «El registro de defectos usa ahora la escala común» |
| Rendimiento | El p95 de RNF-001 no es estable en local y el entorno no se ha medido | `docs/PREGUNTAS.md:109` → «no se cumple de forma estable» |
| Vigilancia | Sin evaluación continua de las alertas; riesgos de operación sin aceptar | `docs/PREGUNTAS.md:23` → «Quién vigila.»; `docs/PREGUNTAS.md:169` → «acepta el responsable del proyecto, con fecha, los riesgos residuales de la operación» |
| Resumen con incoherencias | CT-05 en `FAIL` | `docs/CHECKLIST_TECNICO.md:24` → «Incumplido en parte.» |
| Diferencias de código conocidas sin tarea | TC-1 … TC-3, TC-4, «demo» | `docs/PREGUNTAS.md:217` → «propone tres correcciones de código que no cambian comportamiento» |

**Limitaciones conocidas:** no hay despliegue, CI, UAT ni prueba de penetración (§5.3). El README lo dice a quien lo lee: `README.md:134` → «la prova d’acceptació amb usuaris, la prova de penetració i la verificació del desplegament real encara no s’han fet»; `README.md:141` → «El tancament de Kodex no està aprovat.»

### 5.8. Validación del despliegue

No hay ninguna: el servicio no existe en Sliplane (`docs/generada/evidencia_staging.md:9` → «No hay entorno desplegado.»). La plantilla para rellenarla con salida literal existe (`docs/generada/evidencia_staging.md`). Quién despliega y la firma lo decide `Q-109` (`docs/PREGUNTAS.md:108` → «¿Quién despliega y firma la evidencia del entorno de validación»).

## 6. Lo que falta para cerrar, por responsable

### (a) Lo que solo pide decisiones de `ramsestein`

| # | Qué | Dónde está la pregunta o el documento |
|---|---|---|
| a1 | Aprobar o devolver las 73 tareas en revisión, las dos que esperan a personas cuando se hagan y esta. Cómo se hace la revisión única del final | `docs/PREGUNTAS.md:212` → «se aprueban en bloque» (`Q-213`, solo I01); `Q-219` (todo el tablero) |
| a2 | Responder las 199 preguntas `ABIERTA` (o retirarlas con su motivo) y confirmar o corregir las 12 propuestas y las 2 abiertas de `Q-001` … `Q-019` | §3.3 |
| a3 | La puerta 1: 16 controles C-nn con `PASS` propuesto; dictamen `T-F01-01` `REJECTED` | `docs/RESUMEN_PROYECTO.md:510` → «no superada»; `docs/PREGUNTAS.md:27` → «Riesgos sin tratamiento.» (`Q-028` … `Q-030`) |
| a4 | La decisión de I01 (adoptar, ajustar o descartar) y si hay un `I02` | `docs/generada/incrementos/I01/revision_incremento.md:140` → «Decisión (adoptar / ajustar / descartar)»; `docs/PREGUNTAS.md:213` → «se abren con una petición nueva y un incremento I02» |
| a5 | Las excepciones propuestas: 28 excepciones de seguridad, los `N/A` de CT-19, CT-54 y CT-65, los diez ADR (con las excepciones de ADR-002, ADR-003, ADR-004 y ADR-010) y la aceptación fechada de los riesgos residuales | `docs/CHECKLIST_TECNICO.md:102` → «con 28 excepciones»; `docs/PREGUNTAS.md:180` → «propone fecha de caducidad para las siete que no la tenían»; `docs/PREGUNTAS.md:142` → «aprueba sus propias excepciones»; `docs/PREGUNTAS.md:189` → «están propuestos dos veces con significados distintos» |
| a6 | El repositorio: hacerlo privado y proteger `main`, o aprobar la excepción (CT-01, CT-21), y si se desactiva el despliegue automático | `docs/RESUMEN_PROYECTO.md:479` → «Abierta. El agente no cambia nada en el repositorio.»; `docs/PREGUNTAS.md:103` → «¿Se desactiva el despliegue automático de Sliplane» |
| a7 | Qué se hace con las correcciones de código sin tarea | `Q-218`, `Q-206` (`docs/PREGUNTAS.md:205` → «El identificador del expediente de ejemplo»), `Q-207` (`docs/PREGUNTAS.md:206` → «despliega el sitio en GitHub Pages»), `Q-141`, `Q-162`, `Q-214` |
| a8 | La fecha del cierre frente a la entrega propuesta del 2027-01-31 | `Q-220` |

### (b) Lo que pide personas o sistemas que no están

| # | Qué | Quién | Pregunta o documento |
|---|---|---|---|
| b1 | UAT con al menos tres juristas y conformidad del responsable funcional (`T-F06-06`). Da OKR-01.2, OKR-01.3 y KPI-05 | Responsable funcional y juristas | `docs/PREGUNTAS.md:37` → «Registro de las observaciones de los juristas.»; `docs/PREGUNTAS.md:87` → «se da por cumplido con esa sesión» |
| b2 | Prueba de penetración o revisión especializada (`T-F07-05`, CT-50) | Persona o equipo independiente | `docs/generada/informe_pentest.md:4` → «Nadie ha hecho la prueba.» |
| b3 | Segunda persona revisora de los 18 cambios sensibles (CT-51, HS-06), o riesgo R-010 aceptado | Una persona más | `docs/RESUMEN_PROYECTO.md:478` → «Abierta.» (`Q-018`) |
| b4 | CI en GitHub: subir la rama, abrir la Pull Request y que corran los cinco flujos, con CodeQL, `gitleaks` y ZAP (CT-18, CT-22, CT-46) | `ramsestein` con GitHub | `docs/PREGUNTAS.md:43` → «Resultado del CI.»; `docs/generada/trazabilidad_completa.md:222` → «abrir la Pull Request; que corran los cinco flujos» |
| b5 | Despliegue en Sliplane con volumen y credencial; evidencia con salida literal; prueba de humo con 19 módulos; medida de KPI-01, KPI-03 y KPI-04 (`T-F09-05`, CT-68, CT-69, CT-75) | `ramsestein` con Sliplane | `docs/PREGUNTAS.md:102` → «¿Quién y cuándo crea el servicio en Sliplane»; `docs/PREGUNTAS.md:192` → «Qué cuenta como»; `docs/PREGUNTAS.md:70` → «Medida del entorno desplegado.» |
| b6 | Simulacro de incidente, restauración y rollback en el entorno (CT-66, CT-67, CT-72) | `ramsestein` tras desplegar | `docs/CHECKLIST_TECNICO.md:150` → «C-1 simulacro y C-2 restauración y órdenes en el entorno» |
| b7 | Validación jurídica externa de las reglas (OKR-01) y personas para seguridad y operación | Juristas externos; responsable del proyecto | `docs/RESUMEN_PROYECTO.md:434` → «Que las reglas del motor no estén aprobadas jurídica ni institucionalmente» |

### (c) Lo que pide más trabajo documental o de código

| # | Qué | Tarea o pregunta que lo cubre |
|---|---|---|
| c1 | TC-1, TC-2 y TC-3: tres textos del código con prueba en rojo. Cada cambio de código invalida las tareas del cierre que lo leen y obliga a repetir la batería y la puerta | `Q-218` (`docs/PREGUNTAS.md:217`); `AGENTS.md:133` → «cualquier cambio de código invalida las tareas del cierre que lo leen» |
| c2 | TC-4 (trabajo `publica`), identificador y ruta «demo», CP-01 y CP-02, S-01 … S-06, la prueba del `411`, el comentario de `TEMPS_CONNEXIO` y las cuatro tareas de pruebas | `Q-207`, `Q-206`, `Q-141` (`docs/PREGUNTAS.md:140` → «propone dos correcciones pequeñas»), `Q-162` (`docs/PREGUNTAS.md:161` → «¿Se abren las cuatro tareas propuestas»), `Q-214` |
| c3 | Una nueva versión del resumen que resuelva CT-05 (la hacen sus responsables) | `Q-031`, `Q-032`, `Q-035`, `Q-036`, `Q-039` |
| c4 | Repetir las auditorías desfasadas: `T-F03-02` sobre la tercera ejecución del mapa, `T-I01-04` sobre la cuarta ejecución del diseño y el plan, `T-F08-05` sobre las correcciones de B-2 y B-3 | §5.5 |
| c5 | Regenerar la trazabilidad completa cuando haya Pull Request, despliegue y operación (CT-77) | `docs/PREGUNTAS.md:202` → «¿Quién la regenera, con qué guion y contra qué commit» (`Q-203`) |
| c6 | La numeración duplicada de riesgos (R-020 … R-023) y los hallazgos N-01 y N-03 de `T-F10-04` | `Q-190`; `docs/CHECKLIST_TECNICO.md:150` → «corregir antes de aprobar T-F09-02» |
| c7 | El modelo del log de `T-F09-04` (CT-79) | `Q-217`, `Q-175` (`docs/PREGUNTAS.md:174` → «modelos que el resumen §11.1 no nombra») |
| c8 | Poner al día las filas de CT-79 … CT-82 con la propuesta de esta auditoría | Lo hace el agente que coordina, con `checklist.json` |
| c9 | Repetir `T-F11-03` sobre el commit final, cuando lo anterior esté hecho | Esta tarea |

## 7. Controles CT-79 … CT-82 (propuesta; esta auditoría no edita el checklist)

| Control | Estado | Propuesta y evidencia |
|---|---|---|
| CT-79 Cada tarea ejecutada tiene su log con los campos de trazabilidad del uso de IA | `PENDING` | Propuesto `FAIL` parcial. Hay 144 logs y las 75 tareas ejecutadas tienen al menos uno. Muestra de once campos del Estándar §4.9 comprobada con guion en los 144: 130 completos. Tras revisar a mano los cuatro de formato corto, 74 de 75 tareas tienen un log completo; `T-F09-04` no nombra el modelo (`docs/logs/T-F09-04_20261215-0044.md:19`). El eslabón Pull Request y despliegue está vacío en todos (CT-77). Pasa a propuesto `PASS` cuando se registre ese modelo por la vía que decida `Q-217`. La fila actual («No hay `docs/logs/`») está obsoleta. §3.5 |
| CT-80 Existe cada documento de la matriz documental | `PENDING` | Propuesto `PASS`. 95 documentos y 59 rutas únicas, con `Inn` resuelto a `I01`. En `66eecad` existen 58: falta este dictamen, que existe al versionarse (59 de 59; 95 de 95). Reserva: existir no es estar aprobado, y `informe_uat.md`, `informe_pentest.md` y `evidencia_staging.md` son planes sin resultados (CT-40, CT-50, CT-68, CT-69). §3.4 |
| CT-81 Evidencia de entrega con cada afirmación enlazada | `PENDING` | Propuesto `PASS`. `docs/auditorias/T-F11-03_evidencia_entrega.md`, con las citas comprobadas por guion y 0 fallos (§11). Lo que no existe (CI, despliegue, UAT, prueba de penetración) se declara con el enlace a su plantilla. Es la salida del propio auditor: la confirma el responsable |
| CT-82 Todas las tareas en `tareas/terminadas/` y ningún control en `FAIL` o `PENDING` | `PENDING` | Propuesto `FAIL`. 0 de 76 tareas en `tareas/terminadas/` (73 en revisión y 3 pendientes); el checklist tiene 4 `FAIL` y 78 `PENDING`; las 199 preguntas están `ABIERTA`. Dictamen propuesto `REJECTED`. §3.1–§3.3 |

## 8. Preguntas propuestas

Se han buscado antes en `docs/PREGUNTAS.md` (hasta `Q-218`) y en `docs/RESUMEN_PROYECTO.md` §16. `Q-213` solo trata las tareas de I01; ninguna pregunta trata la fecha del cierre.

- **`Q-219`** (Responsable técnico). La revisión única del final (`docs/peticiones/P-001_20261214-2108.md:124`) cae sobre 75 tareas, y seis puertas tienen dictamen propuesto `REJECTED`. `AGENTS.md` §4 exige que las dependencias de cada tarea estén en `tareas/terminadas/` y la puerta 1 superada. ¿Cómo se revisa?
  - ¿Por puertas y en orden (1 → 11), devolviendo a `tareas/pendientes/` lo que dependa de una puerta que no se apruebe?
  - ¿En bloque, con los dictámenes y las preguntas a la vista?
  - ¿O una a una?

  Generaliza `Q-213` a todo el tablero. Bloquea: CT-82 y el cierre (`T-F11-03`).
- **`Q-220`** (Responsable del proyecto). Kodex no cierra sin UAT, prueba de penetración y despliegue, y el plazo propuesto para los juristas de OKR-01.2 es el 2027-03-31. La entrega propuesta de la versión de validación es el 2027-01-31 (`Q-004`). ¿Qué se hace?
  - ¿Se replanifica el cierre de Kodex para después de la UAT y de la prueba de penetración, y `T-F11-03` se repite entonces?
  - ¿O se entrega la versión de validación con el cierre pendiente y este dictamen `REJECTED` a la vista?

  Bloquea: CT-82, CT-40, CT-50 y la fecha de cierre.

## 9. Dictamen propuesto y condiciones

**`REJECTED` (propuesto).** Los criterios 1, 3, 4 y 8 están en `FAIL` y el 2 en `FAIL` parcial; solo el 5, el 6 y el 7 tienen propuesta `PASS`. Los controles obligatorios siguen en `FAIL` o en `PENDING` (`docs/basic_specs/BIBLIOTECA_PROMPTS.md:753-754` → «Uno o más controles obligatorios están en FAIL o en PENDING por falta de evidencia»).

Pasa a `APPROVED` cuando se cumplan todas estas condiciones; a `CONDITIONAL`, solo si el responsable autoriza por escrito las que queden y ninguna es un control bloqueante:

1. **C-1 (a3).** Puerta 1 superada: los 16 controles C-nn confirmados y `Q-001` … `Q-019` y `Q-028` … `Q-030` respondidas.
2. **C-2 (a1).** Cada tarea aprobada o devuelta y repetida, hasta que las 76 estén en `tareas/terminadas/`, con la forma que decida `Q-219`.
3. **C-3 (a2).** Ninguna pregunta `ABIERTA` en `docs/PREGUNTAS.md`.
4. **C-4 (a4).** La decisión de I01 registrada en `docs/generada/incrementos/I01/revision_incremento.md` §6 y `Q-213` y `Q-214` respondidas.
5. **C-5 (a5).** Las 28 excepciones, los `N/A`, los diez ADR y los riesgos residuales aprobados o rechazados, con fecha.
6. **C-6 (a6).** CT-01 y CT-21: repositorio privado y `main` protegida, o la excepción aprobada.
7. **C-7 (b4).** Rama subida, Pull Request abierta y los cinco flujos en verde, CodeQL, `gitleaks` y ZAP incluidos (CT-18, CT-22, CT-46).
8. **C-8 (b5).** Entorno de validación desplegado, `docs/generada/evidencia_staging.md` con salida literal y KPI-01, KPI-03 y KPI-04 medidos.
9. **C-9 (b1, b2).** UAT con conformidad registrada; prueba de penetración hecha; los cinco altos de seguridad corregidos o con excepción aprobada.
10. **C-10 (b3, b6).** Segunda persona revisora, o R-010 aceptado. Simulacro, restauración y rollback hechos en el entorno.
11. **C-11 (c1 … c7).** Las correcciones de código que se decidan, hechas con prueba en rojo, y repetidas la batería, la puerta y las tareas del cierre invalidadas. Las auditorías desfasadas, repetidas. La trazabilidad, regenerada. El log de `T-F09-04`, completado.
12. **C-12 (c9).** Esta auditoría repetida sobre el commit final, con todos los controles en `PASS` o `N/A` aprobado.

## 10. Aprobación final

| Rol | Nombre | Fecha | Decisión |
|---|---|---|---|
| Responsable técnico | `ramsestein` | | APPROVED / REJECTED / CONDITIONAL |

La entrega queda aprobada solo cuando el responsable haya revisado las evidencias enlazadas, la validación funcional esté completa y la preparación para producción esté comprobada con la checklist.

## 11. Citas comprobadas

`citas.py` (carpeta de trabajo `F11-03`) comprueba cada cita `ruta:líneas` de este documento con `git show 66eecad:<ruta>`: que el fichero existe, que las líneas existen y que el fragmento que va detrás de «→» está en ellas, con los espacios normalizados. Comprueba también que cada ruta sola existe en `git ls-tree -r 66eecad`. Resultado: **186 citas `ruta:líneas`, 186 correctas y 0 fallidas (179 con fragmento literal); 109 rutas solas, las 109 existen.** Se probó también el guion con un fichero de citas falsas: detectó las cuatro.
