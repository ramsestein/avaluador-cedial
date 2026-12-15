# Revisión del incremento I01 y propuesta de decisión

> **Estado:** propuesto, pendiente de la decisión del responsable técnico (`ramsestein`). **La decisión no está tomada.** Este documento propone «adoptar y pasar al cierre del producto»; la tabla de la decisión (§6) está en blanco para que la rellene él. Nada de lo que sigue está aprobado.
> **Lo escribe:** `T-I01-10` (petición `P-001`), control `CT-27`. Documento n.º 39 de `docs/MATRIZ_DOCUMENTAL.md`.
> **Commit de referencia:** `595167c` (rama `kodex/arranque-y-cierre`, solo local). Toda cita `ruta:líneas @ commit` se ha leído con `git show <commit>:<ruta>` y se ha comprobado con un guion (§11).
> **Último cambio de código:** `ad6c3bd` (`T-017`). Antes, `a077c62` (`T-016`); el código estaba congelado desde `44207d0` (`docs/generada/incrementos/I01/informe_tests.md:6 @ 595167c` → «el último cambio de código es `ad6c3bd`»).
> **Ritmo:** el responsable eligió «Todo seguido, apruebo al final» (`docs/specs/incrementos/I01/alcance.md:152 @ 595167c` → «Todo seguido, apruebo al final»). Por eso las fases de cierre (5 a 10) se han ejecutado sin que I01 esté cerrado, y `tareas/terminadas/` está vacía.
> **Fuentes:** `docs/specs/incrementos/I01/alcance.md`, `docs/auditorias/T-I01-09.md`, `docs/specs/mapa_incrementos.md`, `docs/RESUMEN_PROYECTO.md`, y para las pruebas y los KPI, `docs/generada/incrementos/I01/informe_tests.md`, `docs/generada/trazabilidad_completa.md` §6 y §8 y los logs citados.

## 1. Resumen y propuesta

- **Qué se ha hecho:** las diecisiete tareas de implementación del alcance (`T-001` … `T-017`) están ejecutadas y en `tareas/revision/`; ninguna está aprobada (`docs/specs/incrementos/I01/alcance.md:80 @ 595167c` → «las diecisiete, ejecutadas y en `tareas/revision/`»).
- **Qué dice la auditoría vigente:** dictamen propuesto `CONDITIONAL` (`docs/auditorias/T-I01-09.md:17 @ be63c13` → «**`CONDITIONAL`** (§9)»). De los catorce criterios de éxito, doce tienen «Propuesto `PASS`» (dos con reserva y uno solo en local), uno no tiene propuesta (el 7, rendimiento estable) y uno no está auditado todavía (el 14, `T-017`) (§3).
- **Qué no se ha podido medir:** nada de lo que depende del entorno desplegado. No hay despliegue, ni CI, ni UAT; por tanto ningún OKR ni KPI de meta tiene medida (§4).
- **Qué se propone** (el responsable decide; §6): **adoptar I01 y pasar al cierre del producto.** Razones: I01 es el único incremento del mapa y ningún trabajo posterior depende de un incremento nuevo (`docs/specs/mapa_incrementos.md:14 @ 595167c` → «Un incremento posterior solo nacería de una petición nueva»); lo que falta (§9) es de personas y de entorno, no de más código de I01.
- **Reservas de la propuesta:** «adoptar» no cierra las condiciones bloqueantes del dictamen (§3.3); lo que se adopta es el incremento tal como está, con esas condiciones y las preguntas abiertas a la vista. Si el responsable prefiere «ajustar», §6 dice qué entraría.

## 2. Lo esperado

El alcance de I01 (`docs/specs/incrementos/I01/alcance.md`) fija el resultado esperado y catorce criterios de éxito medibles:

- **Resultado esperado:** `docs/specs/incrementos/I01/alcance.md:112 @ 595167c` → «Al cerrar I01, la aplicación completa tiene cada requisito funcional enlazado con su diseño, su test y su resultado». El administrador (USR-008) puede saber qué pasa en el servidor, guardar y restaurar el expediente y comprobar un despliegue con una orden (HU-010).
- **Alcance:** verificar RF-001 … RF-028 y construir RF-029 … RF-031 y las carencias de calidad, con diecisiete tareas: las ocho del primer plan (`T-001` … `T-008`) y nueve de corrección (`T-009` … `T-017`) (`docs/specs/incrementos/I01/alcance.md:12 @ 595167c` → «con diecisiete tareas de implementación»). El log, la correlación, los códigos de error y la salud ampliada son base (`T-F04-03`), no de I01 (`docs/specs/incrementos/I01/alcance.md:14 @ 595167c` → «no son tareas de I01»).
- **Lo que I01 no puede demostrar:** `docs/specs/incrementos/I01/alcance.md:133 @ 595167c` → «La medida de KPI-04 en un navegador real es de `T-F06-04` (`Q-069`)»; «19 de 19 en el entorno desplegado» se demuestra solo contra un servidor local.

## 3. Resultado frente a lo esperado

### 3.1. Qué auditoría es la vigente

`docs/auditorias/T-I01-09.md` tiene **dos versiones en el historial**, y la que está en el árbol (`be63c13`, la última que cambió el fichero) no sustituye a la primera en todo:

| Versión | Commit | Qué cubre | Qué conserva |
|---|---|---|---|
| Primera auditoría | `081190e` | Las quince tareas `T-001` … `T-015` sobre `e7644e2`; los criterios 1 a 12; hallazgos H-01 … H-08; condiciones C-1 … C-8 | — |
| **Vigente en el árbol: segunda, repetición acotada a `T-016`** | `be63c13` | `T-016` y el criterio 13; resuelve H-04; añade H-09, H-10 y las condiciones C-9 y C-10 | Todo lo demás, citado por `081190e` (`docs/auditorias/T-I01-09.md:3 @ be63c13` → «**Lo que no toca `T-016` no se vuelve a auditar: se conserva tal como lo dejó el dictamen de `081190e`**») |
| En curso: tercera, acotada a `T-017` | sin commit | `T-017` y el criterio 14 | — |

**Esa auditoría se está repitiendo ahora, acotada por `T-017`.** La versión vigente lo avisa: `docs/auditorias/T-I01-09.md:5 @ be63c13` → «`T-017` llegó después de cerrar esta repetición y no está cubierta.» Hasta que la repetición esté en el repositorio, **el criterio 14 y la parte de la revisión que depende de `T-017` no tienen dictamen**: lo que digo de ellos sale de los logs y del informe de pruebas, y queda `PENDING`. Cuando llegue la repetición, esta revisión se actualiza (su fila de §3.2, §5 y el estado de CT-27) sin cambiar la propuesta salvo que el dictamen cambie.

### 3.2. Los catorce criterios de éxito

Estados `PASS`, `FAIL`, `PENDING`, `N/A`. «Propuesto `PASS`» es lo que dice la auditoría, no una aprobación. Los criterios de `docs/specs/incrementos/I01/alcance.md:118-131 @ 595167c`.

| # | Criterio (resumido) | Estado según la auditoría vigente | Evidencia |
|---|---|---|---|
| 1 | Los 31 CA tienen prueba y pasan | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:73 @ be63c13` → «`PENDING` · Propuesto `PASS` (igual)»; batería sobre `a077c62`; el resto en `081190e` (80 citas de pruebas comprobadas) |
| 2 | Navegador y línea de órdenes idénticos byte a byte (19 entradas) | `PENDING` · Propuesto `PASS`, sin la reserva de H-04 | `docs/auditorias/T-I01-09.md:72 @ be63c13` → «`PENDING` · Propuesto `PASS` (**sin la reserva de H-04**)» |
| 3 | Prueba de humo: código 0 y «19 de 19» | `PENDING` · Propuesto `PASS` con reserva (H-05, `Q-193`) | `docs/auditorias/T-I01-09.md:90 @ 081190e` → «`PENDING` · Propuesto `PASS` con reserva (H-05)»: la prueba usa resultados vacíos |
| 4 | Copia restaurada idéntica; copia alterada rechazada | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:91 @ 081190e` |
| 5 | Auditoría de cada acción sensible; alterar un registro se detecta | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:92 @ 081190e`; el registro del `411` sin prueba (`Q-154`) |
| 6 | `/metriques` refleja tráfico, errores, latencia y módulos | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:93 @ 081190e` |
| 7 | 20 clientes: p95 ≤ 500 ms, 0 errores; módulo ≤ 5 s; expediente ≤ 120 s | `PENDING`, **sin propuesta de `PASS`** (H-01, `Q-110`) | `docs/auditorias/T-I01-09.md:94 @ 081190e` → «`PENDING` (no se propone `PASS`: H-01)»: una ejecución da `NO COMPLEIX` y otra, media hora después, `COMPLEIX` sobre el mismo código |
| 8 | 0 incumplimientos de accesibilidad, también en lo que crea el JavaScript; contraste ≥ 4,5:1 | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:95 @ 081190e`; el DOM mínimo no es un navegador |
| 9 | `scripts/qualitat.py` en verde y una comprobación sin herramienta falla | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:96 @ 081190e` |
| 10 | Sin error interno ante peticiones mal formadas; `/salut` `503`; `408` a los 30 s; 60 conexiones a la vez | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:97 @ 081190e`; muestra no exhaustiva |
| 11 | Con contraseña, el motor carga y evalúa los 19 módulos | `PENDING` · Propuesto `PASS` solo en local | `docs/auditorias/T-I01-09.md:98 @ 081190e` → «`PENDING` · Propuesto `PASS` en local»: dos pruebas estáticas y una comprobación manual en Chromium (`Q-161`) |
| 12 | Las guías dicen lo que hace el servidor, nada falso, el código no cambia | `PENDING` · Propuesto `PASS` | `docs/auditorias/T-I01-09.md:99 @ 081190e`; sin prueba automática: ninguna prueba lee las guías |
| 13 | La página del expediente sintético no llama prototipo ni maqueta a la aplicación | `PENDING` · Propuesto `PASS` con reserva | `docs/auditorias/T-I01-09.md:71 @ be63c13`: la reserva era la palabra «demostración» (`Q-209`); el alcance de `595167c` ya no la nombra en el 13 y la lleva al 14 |
| 14 | Nada de lo que publica la página del expediente de ejemplo la llama «demostració» | **`PENDING`, sin dictamen** (la auditoría no cubre `T-017`) | Lo que consta, sin auditar: rojo `3a86318` con 25 fallos, verde `ad6c3bd` (`docs/logs/T-017_20261215-0238.md:79 @ 595167c` → «FAILED (failures=25)»), 547 pruebas `OK` (`docs/logs/T-017_20261215-0238.md:117 @ 595167c` → «Ran 547 tests in 150.321s») |

Recuento: del 1 al 14, doce con «Propuesto `PASS`» (el 3 y el 13 con reserva, el 11 solo en local), uno sin propuesta (7) y uno sin auditar (14). Ninguno está en `PASS` confirmado.

### 3.3. Dictamen y condiciones

`docs/auditorias/T-I01-09.md:96 @ be63c13` → «**`CONDITIONAL`** (igual que en `081190e`).» Las condiciones que **bloquean la aprobación** (`docs/auditorias/T-I01-09.md:100-106 @ be63c13`): C-1 (aprobar o devolver `T-001` … `T-016` y las tareas de comprobación, y responder `Q-055` y `Q-027`), C-2 a C-4 (segunda revisión de los diez cambios sensibles o aceptar `R-010`, `Q-018`; decisión sobre `S-01` … `S-06`, `Q-141`, y CI, `Q-044`; medida estable del criterio 7, `Q-110`) y C-5 (la repetición de `T-I01-04` que cubre las tareas nuevas). No bloquean C-6, C-8, C-9 y C-10. C-7 (la batería con `CEDIAL_EXIGEIX_PYODIDE=1`) está cumplida (`docs/auditorias/T-I01-09.md:104 @ be63c13` → «**Cumplida:** salida literal de la batería con `CEDIAL_EXIGEIX_PYODIDE=1` sobre `a077c62`»). Con `T-017`, C-1 y C-5 pasan a nombrar `T-017`; la repetición en curso lo dirá.

**Lo que la auditoría ya da por comprobado con git** (sin ejecutar código): trece tareas con código tienen el rojo en un commit anterior al verde (`docs/auditorias/T-I01-09.md:49 @ be63c13` → «**trece tareas con código tienen el rojo en un commit anterior al verde**»); `T-017` sería la decimocuarta según el informe de pruebas, sin auditar.

### 3.4. Las diecisiete tareas

Todas en `tareas/revision/`, ninguna aprobada. Rojo → verde según `docs/generada/incrementos/I01/informe_tests.md` §5.1.

| Tarea | Qué entrega | Rojo → verde | Criterios |
|---|---|---|---|
| `T-001` | Métricas en `/metriques` | `c5676e1` → `77d3cf3` | 6 |
| `T-002` | Auditoría de acciones sensibles | `b1fc5e9` → `9bdff5a` | 5 |
| `T-003` | Límite de peticiones, tiempo por conexión, sin CORS | `32c80e5` → `552385d`; `18c153e` → `645d45e` | 10 |
| `T-004` | Copia y restauración | `b49fd32` → `7b63a07` | 4 |
| `T-005` | Prueba de humo | `68103c6` → `dc402cd`; `b3c48fa` → `39e4636` | 3 |
| `T-006` | Accesibilidad del HTML publicado | `a1461b6` → `c67b045` | 8 |
| `T-007` | Pruebas de rendimiento | `22e91a9` → `b70896c` (rojo nominal: es una medida) | 7 |
| `T-008` | Cobertura de M11 y M12 | `2b15109` (solo pruebas, sin rojo) | 9 |
| `T-009` | Endurecimiento del servidor | `334b08e` → `037db92` | 10 |
| `T-010` | Puerta de calidad y cadena de suministro | `e560ac7` → `a415f0d` | 9 |
| `T-011` | Tope de 30 s por petición | `e42b1b0` → `9efc532` | 10 |
| `T-012` | Accesibilidad de lo que crea el JavaScript | `916ce60` → `7f20de0` | 8 |
| `T-013` | Cola de escucha y límite configurable | `fc1e5fa` → `f75e6c3` | 7, 10 |
| `T-014` | El motor carga con contraseña | `8ee2b73` → `5d5d973` | 11 |
| `T-015` | Guías del producto al día | sin rojo (solo documentación), `cfb7982` | 12 |
| `T-016` | La página sintética no llama prototipo a la aplicación | `908cf97` → `a077c62` | 13 |
| `T-017` | El expediente de ejemplo no se llama demostración | `3a86318` → `ad6c3bd` | 14 |

### 3.5. Informe de pruebas y logs

- **Informe de pruebas del incremento:** `docs/generada/incrementos/I01/informe_tests.md` (`T-I01-06`). La batería sobre el código congelado: `docs/generada/incrementos/I01/informe_tests.md:14 @ 595167c` → «545 pruebas, todas `OK`, 0 omitidas». Con `CEDIAL_EXIGEIX_PYODIDE=1`: `docs/generada/incrementos/I01/informe_tests.md:15 @ 595167c` → «546 pruebas, todas `OK`, 0 omitidas; cobertura 95,0 %; código 0» sobre `a077c62`, y `docs/generada/incrementos/I01/informe_tests.md:16 @ 595167c` → «547 pruebas, todas `OK`, 0 omitidas; cobertura 95,0 %; código 0» sobre `ad6c3bd`.
- **Cobertura:** `docs/generada/incrementos/I01/informe_tests.md:94 @ 595167c` → «95,0 % (3944 sentencias, 170 sin ejecutar; 1232 ramas, 83 parciales)»; las diez críticas entre 92,4 % y 100 % (§4 del informe).
- **Logs de la batería sobre el último código:** `docs/logs/T-017_20261215-0238.md:117 @ 595167c` → «Ran 547 tests in 150.321s», `:119` «OK» y `:172` «codi=0»; la de `a077c62`, `docs/logs/T-016_20261215-0158.md:107 @ 595167c` → «Ran 546 tests in 151.592s».
- **Lo que el informe no hace** (lo dice él): no es una ejecución en CI, no hay Python 3.9 ni Linux; la comprobación de `T-014` en un navegador fue manual y solo en Chromium (`docs/logs/T-014_20261215-0023.md:70 @ 595167c` → «"Motor a punt."»).
- **Seguridad (`T-I01-07`):** 0 críticos, 0 altos y 6 medios; «Revisión por otra persona de los cambios sensibles»: `docs/generada/incrementos/I01/revision_seguridad.md:21 @ 595167c` → «**No hay** (`Q-018`, `R-010`)». Sin análisis en CI ni prueba de penetración (`docs/auditorias/T-I01-09.md:76 @ 081190e` → «Que no haya críticos ni altos es lo que encontró una lectura»).
- **Documentación (`T-I01-08`):** el `FAIL` de las guías quedó sustituido tras `T-015` (`docs/generada/incrementos/I01/documentacion.md:253 @ 595167c` → «el `FAIL` propuesto de la primera ejecución queda sustituido por esta propuesta»), pero el informe sigue contando catorce tareas (`docs/generada/incrementos/I01/documentacion.md:12 @ 595167c` → «con catorce tareas de implementación»); no recoge `T-015` … `T-017` como tareas (hallazgo H-03 de `081190e`).
- **Defectos del propio informe de pruebas** que la auditoría vigente pide corregir en la próxima ejecución de `T-I01-06` (C-10): la trazabilidad de CA-024 y el recuento de tareas de §5.1 (`docs/auditorias/T-I01-09.md:106 @ be63c13`). El informe de `595167c` ya añade `T-017` en §1, §5.1 y §7.

### 3.6. Lo que I01 no ha demostrado

Nada se ha ejecutado en GitHub, en Python 3.9, en Linux ni en Sliplane (`Q-044`); no hay UAT, ni prueba de penetración, ni revisión manual de accesibilidad con teclado y lector de pantalla, ni medida del entorno desplegado (`Q-071`). Es el contenido de §9.

## 4. Efecto en los OKR y KPI

`docs/RESUMEN_PROYECTO.md:103 @ 595167c` → «Ninguno se ha medido todavía.» y `docs/generada/trazabilidad_completa.md:197 @ 595167c` → «Ninguno se ha medido: el resumen los declara propuesta sin confirmar (`Q-003`)». Sin despliegue no hay medida del entorno. Lo que I01 deja es el instrumento y, en algunos casos, una medida local:

| Indicador | Qué pide el resumen | Lo que I01 aporta | Medido | No medido |
|---|---|---|---|---|
| OKR-01.1 | 19 de 19 módulos evaluados en el entorno desplegado (`docs/RESUMEN_PROYECTO.md:96 @ 595167c` → «en el entorno desplegado») | `/metriques` (`T-001`), prueba de humo (`T-005`), motor con contraseña (`T-014`) | En local: prueba de humo en verde (con resultados vacíos, `Q-193`); a mano, en Chromium, 19 módulos con contraseña (`T-014`) | Entorno desplegado y persona sin perfil técnico: `PENDING` (UAT `ESC-04`; `docs/generada/trazabilidad_completa.md:201 @ 595167c`) |
| OKR-01.2 y OKR-01.3 | Juristas que completan el circuito y observaciones con decisión | Ninguna tarea de I01 | Nada | Todo: es de `T-F06-06` (UAT), en `tareas/pendientes/` |
| OKR-02.1 | 100 % de resultados idénticos byte a byte (`docs/RESUMEN_PROYECTO.md:99 @ 595167c` → «Mantener el 100 %») | Criterio 2 mantenido; motor sin cambios (ADR-004) | Sí, en local, con el intérprete real bajo `node`: criterio 2, Propuesto `PASS` sin reserva | En el entorno desplegado y en un navegador real distinto de Chromium |
| KPI-01 | Módulos evaluables en el entorno (`docs/RESUMEN_PROYECTO.md:107 @ 595167c` → «No medido (entorno sin desplegar)») | Métrica y prueba de humo | Prueba de humo local (criterio 3, con la reserva de `Q-193`) | El valor del entorno: depende de `T-F09-05` |
| KPI-02 | Concordancia con la decisión humana en un piloto | Ninguna tarea de I01 | Nada | Todo (`Q-037`) |
| KPI-03 | Disponibilidad ≥ 99 % mensual en horario laboral (`docs/RESUMEN_PROYECTO.md:109 @ 595167c` → «≥ 99 % mensual en horario laboral») | Salud que prueba la escritura (`T-009`) y métricas (`T-001`) | Que `/salut` responde y da `503` si no se escribe (criterio 10) | La disponibilidad: no hay servicio que medir |
| KPI-04 | Evaluar los 19 módulos en el navegador en ≤ 120 s (`docs/RESUMEN_PROYECTO.md:110 @ 595167c` → «≤ 120 s») | Guion de carga (`T-007`); cola de escucha (`T-013`) | En local, bajo `node`: `docs/generada/trazabilidad_completa.md:208 @ 595167c` → «en local, bajo `node`, 0,757 s frente a 120 s»; otra ejecución, 0,777 s (`docs/logs/T-F06-04_20261215-0110.md:60 @ 595167c` → «expedient: 0,777 s para 19 de 19»). Mismo equipo, Windows | En un navegador y en el entorno (`Q-069`, `Q-071`); la parte «navegador» de RNF-001 no se puede verificar como está escrita |
| KPI-05 | Observaciones jurídicas críticas abiertas | Ninguna tarea de I01 | Nada | Todo |

Además, el p95 de RNF-001 (≤ 500 ms con 20 clientes) **no es estable** sobre el código congelado: una medida da `NO COMPLEIX` y otra `COMPLEIX` (`docs/auditorias/T-I01-09.md:116 @ 081190e` → «**El criterio 7 no se sostiene de forma estable sobre el código congelado.**»; `Q-110`). Y la medida no se repitió tras `T-013` en el informe de pruebas (`docs/generada/incrementos/I01/informe_tests.md:163 @ 595167c` → «Tras `T-013` (cola de 128) no se repitió la medida.»); la de `T-F06-04` sí la repitió (`docs/generada/informe_rendimiento.md`).

**Conclusión sobre los KPI:** I01 no mueve ninguna meta, porque todas son del entorno desplegado; deja listos los instrumentos (métricas, auditoría, copia, prueba de humo) y una medida local de KPI-04 y OKR-02.1. Decir más sería inventarlo (`docs/specs/mapa_incrementos.md:29 @ 595167c` → «alcanzar la meta exige además desplegar (`T-F09-05`)»).

## 5. Lo aprendido

Con la auditoría (o el documento) que lo sostiene.

1. **Test primero, sin rojo real en parte de las tareas.** Trece (hoy catorce con `T-017`) tareas con código tienen rojo y verde en commits separados, pero dentro de nueve de ellas hay comportamientos que describen código existente y no pudieron fallar, `T-007` es una medida y `T-008` no tiene commit de código (`docs/generada/incrementos/I01/informe_tests.md:141 @ 595167c` → «**no lo suaviza**»). La auditoría las considera declaradas con honradez y deja la decisión: `docs/auditorias/T-I01-09.md:60 @ 081190e` → «**Ninguna acompaña a código nuevo sin otro rojo:**»; si `AGENTS.md` §10 («sin excepciones») las admite lo decide `Q-055`. **Lección:** la plantilla de tarea necesita un sitio para escribir la excepción al rojo (caracterización de código existente, medida, solo documentación) *antes* de ejecutar, no después. Responde `Q-055`.
2. **Código antes de su tarea (y las fases de cierre antes de cerrar I01).** El código de `T-001`, `T-002` y el primer límite de `T-003` se escribió antes de existir su tarea, el mapa y la auditoría de diseño y plan: `docs/auditorias/T-I01-09.md:53 @ 081190e` → «el orden del historial es rojo → verde, pero el orden en que se escribió no se puede reconstruir (`Q-027`, abierta)». Y las fases 5 a 10 se ejecutaron con I01 abierto: `docs/specs/mapa_incrementos.md:153 @ 595167c` → «**27 tareas de las fases 5 a 10 están en revisión**», de las que siete tienen una dependencia sin ejecutar (`docs/specs/mapa_incrementos.md:154 @ 595167c` → «**7 de esas 27 tienen una dependencia sin ejecutar**»). **Lección:** «Todo seguido, apruebo al final» se llevó el orden de dependencias de Kodex (`AGENTS.md` §4). Si se vuelve a usar ese ritmo, la excepción al orden hay que escribirla y acotarla de entrada. Responden `Q-027`, `Q-177`, `Q-188`.
3. **Dos correcciones de código posteriores a la congelación, nacidas de revisiones.** `T-016` (una línea de `portal/expedient_demo.py`, nota que llamaba «prototip» a la aplicación) nace de la limpieza global y del registro de defectos (`docs/specs/incrementos/I01/alcance.md:77 @ 595167c` → «`DEF-131`»); `T-017` (tres textos del caso sintético y el aviso de `demo/index.html`) nace del hallazgo N-13 de la repetición de la auditoría de tests (`docs/specs/incrementos/I01/alcance.md:78 @ 595167c` → «Hallazgo N-13 de la repetición acotada de la auditoría de tests»). La prueba de `T-016` solo buscaba `prototip`, `maqueta` y `mockup`, y `AGENTS.md` §17 excluye también «demostración»: por eso hizo falta `T-017`, y la auditoría vigente dejó la reserva del criterio 13 (`docs/auditorias/T-I01-09.md:71 @ be63c13`; `Q-209`). Cada cambio de código después de la congelación invalida las tareas del cierre que lo leen (`AGENTS.md:133 @ 595167c` → «cualquier cambio de código invalida las tareas del cierre que lo leen»): `T-017` lo reconoce y deja a `T-F11-02` y `T-F11-03` describir `ad6c3bd` (`docs/logs/T-017_20261215-0238.md:194 @ 595167c`). **Lecciones:** (a) una regla de vocabulario se comprueba entera de una vez, no palabra por palabra; (b) el resumen sigue usando «la demostración» para el expediente de ejemplo (`docs/RESUMEN_PROYECTO.md:293 @ 595167c` → «el sitio contiene solo la lista cerrada, la demostración y el paquete del motor»), y el identificador y la ruta siguen diciendo «demo» (`Q-206`): cerrar la palabra exige decidir también eso. Nuevas: `Q-215`; ya abiertas: `Q-206`, `Q-209`.
4. **Tareas que tocan el mismo fichero sin depender una de otra.** Quince parejas (`portal/README.md`, `tests/servidor_de_prova.py`, `tests/test_desplegament.py`, `motor/index.html`, `demo/index.html`, `portal/expedient_demo.py`, `tests/test_portal.py`): `docs/specs/incrementos/I01/alcance.md:164 @ 595167c` → «Quince parejas de tareas pueden modificar el mismo fichero sin dependencia declarada». En `T-015` reescribió una frase de `portal/README.md` que había cambiado `T-009`, y las dos parejas nuevas de `T-017` tampoco están en las preguntas previas. No rompió nada porque se ejecutaron en serie y solo en cinco parejas las dos tareas llegaron a tocar el fichero. **Lección:** detectar las parejas al crear las tareas (el guion existe) y declarar la dependencia o la excepción en el fichero de tarea. Responden `Q-189` (la que nombra a `T-015`; hay que ampliarla a `T-017`), `Q-053`, `Q-087`, `Q-160`, `Q-173`.
5. **Otras cosas que las auditorías encontraron y que conviene recordar.** La batería no ejecutaba las páginas contra un servidor con contraseña, y por eso el defecto de `T-014` llegó hasta la revisión de la UAT (`Q-161`); la puerta de calidad ejecutaba las pruebas con `CEDIAL_EXIGEIX_PYODIDE=0` por omisión, y una prueba del intérprete saltada no fallaba (`Q-185`); el «19 de 19» de la prueba de humo cuenta ficheros y no resultados (`Q-193`).

## 6. Decisión del responsable técnico

**Propuesta de este documento (no es la decisión):** *adoptar I01 y pasar al cierre del producto.* Alternativas: *ajustar* (abrir una petición y un incremento `I02` con las correcciones sin tarea de §8) o *descartar* (no hay nada que descartar: el código está construido y las pruebas lo verifican).

| Fecha | Decisión (adoptar / ajustar / descartar) | Comentario |
|---|---|---|
| | | |

Lo que cambia según la decisión:

- **Adoptar:** I01 se da por cerrado con sus condiciones y preguntas abiertas visibles; se aprueban (o se devuelven) las tareas del incremento (`Q-213`); el cierre sigue por `T-F05-01` (§9). `T-F05-01` ya depende de esta tarea (§10).
- **Ajustar:** sale una petición nueva con las correcciones elegidas de §8 y se abre `I02` con las diez plantillas (`AGENTS.md` §4). Cada cambio de código invalida las tareas del cierre que lo leen (`AGENTS.md:133 @ 595167c`), que ya están hechas: es lo que más cuesta.
- **Descartar:** no se propone. Se dejaría el producto sin los instrumentos de operación (métricas, auditoría, copia, prueba de humo).

## 7. Cambios propuestos al resumen

Se proponen como preguntas para una nueva versión del resumen (v0.4). El resumen sigue siendo borrador (`docs/RESUMEN_PROYECTO.md:4 @ 595167c` → «BORRADOR v0.3»); esta revisión no lo toca.

| Cambio al resumen | Dónde | Pregunta |
|---|---|---|
| RF-029, RF-030 y RF-031 dejan de ser «a construir»: existen y tienen pruebas | `docs/RESUMEN_PROYECTO.md:186 @ 595167c` → «a construir (no existe en `12c2ff5`; la base del registro en `T-F04-03`» | `Q-194` (y `Q-043`, desfases en general) |
| Añadir el límite de peticiones a RNF-004 con sus umbrales y un CA (hoy existe sin requisito) | RNF-004; `docs/generada/trazabilidad_completa.md:260 @ 595167c` → «la cadena se cierra en la tarea, no en un requisito» | `Q-026` y `Q-042` |
| Que CA-028 (o CA-026) exija que el circuito funcione con contraseña | `docs/RESUMEN_PROYECTO.md:297 @ 595167c` → «con contraseña no se sirve nada sin ella, salvo `/salut`» | `Q-161` |
| Qué cuenta como «19 de 19 módulos evaluados» | OKR-01.1 y KPI-01 (`docs/RESUMEN_PROYECTO.md:107 @ 595167c`) | `Q-193` |
| KPI-04 y RNF-001: método de medida («navegador»), límite de escrituras y umbral del p95 | `docs/RESUMEN_PROYECTO.md:110 @ 595167c` | `Q-069`, `Q-070`, `Q-110` |
| Citas de líneas de CA-001 … CA-031 que han derivado respecto a las pruebas | `docs/RESUMEN_PROYECTO.md` §8 | `Q-155` |
| Numeración de los riesgos R-014 … R-026, propuestos dos veces con significados distintos | `docs/RESUMEN_PROYECTO.md` §15 | `Q-190` (con `Q-063` y `Q-170`) |
| «La demostración» como nombre del expediente de ejemplo en CA-024, frente a `AGENTS.md` §17 | `docs/RESUMEN_PROYECTO.md:293 @ 595167c` | `Q-209` y `Q-206` (se propone ampliar su texto al resumen) |
| Qué hace «adoptar» con las tareas aprobables en bloque | — | `Q-213` |

## 8. Cambios propuestos a la base y al mapa

**ADR propuesto: ninguno.** Ninguna de las lecciones de §5 cambia una decisión base: son del proceso (excepción al rojo, orden de dependencias, vocabulario, parejas de ficheros). Lo que sí queda **condicionado a una respuesta del responsable**: `T-009` … `T-014` pueden cambiar decisiones base (cómo comprueba `/salut` la escritura, una variable de entorno que la base no lista, la configuración del CI, `credentials: 'same-origin'`); se pregunta en `Q-054`, `Q-085` y `Q-172`. Si la respuesta es que sí, hará falta un ADR o una enmienda de `docs/specs/observabilidad.md` y de `docs/specs/arquitectura.md`, y la regla de invalidación (`AGENTS.md:131 @ 595167c` → «Solo invalida las tareas base el cambio de una decisión base»). **No he creado ningún ADR.** También sigue abierta qué commit describe la base (`Q-062`).

**Mapa de incrementos (`docs/specs/mapa_incrementos.md`):** se añade al final una sección con la propuesta y la tabla de la decisión en blanco (§9 del mapa). No hay siguiente incremento: I01 es el único (`docs/specs/mapa_incrementos.md:14 @ 595167c` → «Un incremento posterior solo nacería de una petición nueva»). **Qué entraría en un `I02`, si el responsable decide ajustar** (todo sin tarea hoy; cada uno es una pregunta abierta, no una propuesta de esta revisión): las dos correcciones de seguridad pequeñas CP-01 y CP-02 (`Q-141`), los hallazgos medios `S-01` … `S-06` (`Q-056`, `Q-094`, `Q-156`, `Q-157`), la prueba del registro del `411` (`Q-154`), el comentario de `TEMPS_CONNEXIO` (`Q-158`), las cuatro tareas de pruebas de `T-F06-01` (`Q-162`) y, si se quiere, el identificador y la ruta «demo» (`Q-206`). `Q-214` pregunta si se abre o se aceptan como excepciones.

## 9. Siguiente paso propuesto: el cierre del producto

Orden del grafo: `T-I01-10` → `T-F05-01` … fases 5 a 11 (`docs/specs/mapa_incrementos.md:109 @ 595167c` → «`T-F05-01`, de `T-F04-07` y `T-I01-10`»). Lo que queda en `tareas/pendientes/`, además de esta tarea: `T-F06-06` (UAT), `T-F07-05` (prueba de penetración), `T-F11-02` (revisión final y README) y `T-F11-03` (auditoría de cierre y evidencia de entrega). El resto del cierre está ejecutado y en `tareas/revision/`, sin aprobar.

| Qué falta | Quién | Pregunta |
|---|---|---|
| Decidir esta revisión y aprobar o devolver las tareas de I01 y del cierre | `ramsestein` | `Q-213`, `Q-027`, `Q-055`, `Q-177`, `Q-188` |
| Subir la rama y abrir la Pull Request para que corran los cinco flujos de CI (hoy «No toques el repo») | `ramsestein` | `Q-044` |
| Crear el servicio en Sliplane y rellenar la evidencia con salida literal; medir KPI-01, KPI-03, KPI-04 en el entorno | `ramsestein` (USR-008) | `Q-109`, `Q-071` |
| Sesiones de UAT con al menos tres juristas y actas firmadas | Responsable funcional | `Q-038`, `Q-041` |
| Prueba de penetración o revisión especializada | Equipo independiente (responsable de seguridad) | `Q-091` … `Q-093` |
| Segunda revisión de los diez cambios sensibles, o aceptar `R-010` | `ramsestein` | `Q-018` |
| Decidir `S-01` … `S-06`, `CP-01` y `CP-02`: tarea de corrección o excepción con fecha | `ramsestein` y responsable de seguridad | `Q-141`, `Q-056`, `Q-094`, `Q-156`, `Q-157`, `Q-214` |
| Una medida estable del p95 de RNF-001 o un umbral reformulado | `ramsestein` | `Q-110` |
| Repetir `T-I01-09` y `T-I01-04` por `T-017` (en curso), y regenerar `T-I01-06`, `T-I01-07` y `T-I01-08` si el responsable lo pide | Quien lance las tareas | `Q-189` (ampliada) |
| Que las tareas del cierre que describen código anterior a `ad6c3bd` se repitan (`T-F11-02`, `T-F11-03`, la matriz completa) | Quien lance las tareas | `docs/logs/T-017_20261215-0238.md:194 @ 595167c` |

Esta revisión **no mueve** ninguna tarea y no escribe que esté decidida.

## 10. `T-F05-01` depende ya de `T-I01-10`

Comprobado, sin editar el fichero: `tareas/revision/T-F05-01_limpieza_global_de_codigo.md:7 @ 595167c` → «depende_de: [T-F04-07, T-I01-10]». El marcador `T-Inn-10` de la plantilla **ya no está**: se sustituyó al abrir I01 (el propio comentario de esa línea lo dice), no al decidir pasar al cierre, que es cuando la tabla de `AGENTS.md:105 @ 595167c` → «La revisión del último incremento, al decidir pasar al cierre» prevé la sustitución. El criterio de aceptación de esta tarea («`T-F05-01` depende de esta tarea y ya no tiene el marcador») se cumple por tanto de forma anticipada, y **eso no significa que la decisión esté tomada**. `T-F05-01` está además en `tareas/revision/` aunque esta tarea no esté terminada (`Q-177`). El mapa dice lo mismo en su grafo (`docs/specs/mapa_incrementos.md:109 @ 595167c`).

## 11. Preguntas, discrepancias y comprobación

**Preguntas nuevas propuestas** (en `preguntas.json`; las registra quien lanzó la tarea):

- `Q-213`: qué significa «adoptar» sobre las tareas (aprobar en bloque o una a una) y qué pasa con las condiciones bloqueantes de `T-I01-09`.
- `Q-214`: si las correcciones propuestas sin tarea van a un `I02` o se aceptan como excepciones en el cierre.
- `Q-215`: si una prueba única comprueba las palabras que `AGENTS.md` §17 excluye en todo lo que el constructor publica.

**Discrepancias detectadas** (sin pregunta nueva): la nota posterior de `docs/generada/trazabilidad_completa.md:270 @ 595167c` dice que `T-017` está «en `tareas/pendientes/`, no ejecutada del todo» y sin log, y hoy está en `tareas/revision/` con log (`docs/logs/T-017_20261215-0238.md`); el informe de documentación (`T-I01-08`) cuenta catorce tareas; la tabla de §9 del informe de pruebas habla de catorce tareas y la de §5.1 de diecisiete. Que ninguna se corrija aquí es deliberado: no son ficheros de esta tarea.

**Lo que no he verificado:** no he ejecutado código, batería ni `scripts/qualitat.py`; las cifras de pruebas y cobertura son las de los logs. No he visto la repetición de `T-I01-09` por `T-017` (no está en el repositorio). El estado del tablero es el del commit `595167c`; otros agentes siguen cambiando el árbol.

**Citas:** comprobadas con `comprova.py`, un guion de solo lectura (`git show <commit>:<ruta>`): resultado en el log de esta ejecución (`docs/logs/T-I01-10_20261215-0255.md` §5).

**Control `CT-27` (propuesta, no se edita el checklist):** `PENDING`. Falta la decisión del responsable técnico, que esta revisión no sustituye.
