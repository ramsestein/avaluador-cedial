# Plan de implementación

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Sexta versión, cerrada el 2026-12-15: incluye `T-017` (creada en `20c027c`, con código: el expediente de ejemplo ya no se llama «demostració»; rojo `3a86318`, verde `ad6c3bd`) en todas las tablas, el grafo, las matrices y el historial, con dos parejas nuevas de tareas sin dependencia (§4.1) y lo que hay que repetir por ella (§6); el último cambio de código pasa a ser `ad6c3bd`. La quinta versión incluyó `T-016` (creada en `14de60a`, con código: ejecutada en `908cf97` y `a077c62`) en todas las tablas, el grafo, las matrices y el historial, y lo que hay que repetir por ella (§6); el último cambio de código pasa a ser `a077c62`. La cuarta versión respondió a la tercera auditoría de `T-I01-04`, `docs/auditorias/T-I01-04.md @ 42f4619` (propuesto `CONDITIONAL`, hallazgos H-20 … H-26): lo que hay que repetir por `T-015` (§6, H-21), la batería de `T-I01-05` en la excepción (§4.1, H-22), las preguntas registradas (H-23), `Q-189` para las parejas de `T-015` y la frase sobre el mapa (§1, H-20). La tercera versión (H-14 … H-19) integró `T-014` y `T-015` como tareas más (la segunda, creada en `30780e3` después de la primera redacción de esta versión), cada una con su fila en el orden, las matrices y la tabla de ficheros, y `T-012` como ejecutada; corrige la afirmación de que ninguna otra tarea toca `motor/index.html` y lista las trece parejas que comparten fichero sin dependencia (§4.1; las dos nuevas son de `T-015`). **La nota de integración que el coordinador añadió a la segunda versión (§8, de 293 a 305 líneas) queda absorbida:** su contenido está en §2, §2.1, §3 y §4, y esa sección ya no existe.
> **Lo escribe:** `T-I01-03` (petición `P-001`). Es acumulado: cada incremento añade aquí sus tareas.
> **Fuentes:** `docs/specs/mapa_incrementos.md`, `docs/specs/incrementos/I01/` (alcance, diseño funcional y técnico), los ficheros de las tareas en `tareas/`, sus logs en `docs/logs/`, los dictámenes `docs/auditorias/T-I01-04.md` y `docs/auditorias/T-F04-07.md`, y `docs/RESUMEN_PROYECTO.md` v0.3 (borrador; la puerta 1 no está superada).
> **Fecha de los datos:** el estado del tablero y de las tareas es el del commit `cb8f2fa`, del 2026-12-15 (las catorce primeras, medidas en `fe588de`, de las 00:56; `T-015`, en `cfb7982`, de las 01:02; `T-016`, en `6ffd07e`, de las 01:58; `T-017`, en `cb8f2fa`, de las 02:38); las citas `ruta:líneas` son del commit `aa306fe`, salvo que digan otro; las del mapa, de `42f4619`. `HEAD` al empezar esta versión: `cb8f2fa`. (La quinta empezó en `6ffd07e` y cerró en `c3d7fa2`, que añadía las repeticiones de `T-I01-05` y `T-I01-06`, la re-sincronización del mapa y la auditoría de `T-F05-03`.)
> **Qué es ya este plan:** las diecisiete tareas están ejecutadas y en `tareas/revision/`. Lo que sigue describe lo que se hizo y en qué orden. Nada está aprobado.

## 1. Incrementos

| Incremento | Nombre | Requisitos | Tareas de implementación | Estado |
|---|---|---|---|---|
| I01 | Regularización de la base heredada y carencias frente a Kodex | RF-001 … RF-031 (`docs/specs/mapa_incrementos.md` §2) | `T-001` … `T-017`: ocho del primer plan y nueve de corrección | Abierto. Diecisiete tareas ejecutadas y en `tareas/revision/`. Diseño y plan auditados tres veces (`CONDITIONAL` las tres) y corregidos en esta versión, sin volver a auditar |

No hay más incrementos en el mapa (`docs/specs/mapa_incrementos.md` §2). El mapa se re-sincronizó por última vez en `34badd5` (`T-F03-01`, quinta ejecución, 02:39 del 2026-12-15, después de `T-017`): ya nombra `T-001 … T-017` (`docs/specs/mapa_incrementos.md:96 @ 34badd5`; las filas de `T-016` y `T-017`, `:130-131`) y da a `T-014` los requisitos de su fichero, RF-026, RF-028, CA-026 y CA-028 (`docs/specs/mapa_incrementos.md:128 @ 34badd5`; `tareas/revision/T-014_el_motor_carga_con_contrasena.md:9`), que son los que usa este plan. **El mapa tiene dictamen propuesto `REJECTED`** (`docs/auditorias/T-F03-02.md`, sobre `b1ab940`, repetición `9372b3d`) por decisiones pendientes sobre la base y no por su contenido; la tercera ejecución corrige sus hallazgos H-08 … H-12, la cuarta y la quinta solo añaden `T-016` y `T-017`, y no se ha vuelto a auditar.

## 2. Tareas de I01

Las diecisiete tienen su fichero en `tareas/`, con la plantilla `docs/prompts/TAREA.md`, `peticion: P-001` e `incremento: "01"`. El diseño de cada una está en `docs/specs/incrementos/I01/diseno_tecnico.md` §5 (un apartado por tarea: de §5.1 a §5.13 las trece primeras, `T-014` en §5.15, `T-015` en §5.16, `T-016` en §5.17 y `T-017` en §5.18; §5.14 es la evidencia de las pruebas sin rojo).

| Tarea | Qué construye o corrige | Requisitos | Controles | Depende de | Comportamientos |
|---|---|---|---|---|---|
| `T-001` | Métricas del servicio en `/metriques` | RF-029, RNF-002, RNF-009, CA-029, KPI-01, KPI-03 | CT-55 | `T-I01-04` | 10 |
| `T-002` | Auditoría de las acciones sensibles y verificación de la cadena (`portal/auditoria.py`) | RF-029, RNF-005, RNF-009, CA-029, RN-015 | CT-58 | `T-I01-04`, `T-001` | 15 |
| `T-003` | Límite de peticiones, tiempo máximo por conexión y ningún otro origen | RNF-004, RNF-002 | CT-43, CT-38 | `T-I01-04`, `T-002` | 13 en su tabla; 17 pruebas reales (§2.1) |
| `T-004` | Copia y restauración del expediente (`portal/copia.py`) | RF-030, RNF-011, RN-014, CA-030 | CT-67 | `T-I01-04`, `T-003` | 9 |
| `T-005` | Prueba de humo de un despliegue (`portal/fum.py`) | RF-031, RN-014, RN-015, CA-031, KPI-01 | CT-69 | `T-I01-04`, `T-001` | 12 |
| `T-006` | Tests de accesibilidad del HTML publicado y corrección de lo que encuentren | RNF-006, RF-021, RF-022, RF-023, RF-024, RF-026 | CT-39 | `T-I01-04` | 8 |
| `T-007` | Pruebas de rendimiento, carga, estrés y concurrencia (`tests/performance/carrega.py`) | RNF-001, RNF-003, RNF-010, KPI-04 | CT-38 | `T-I01-04`, `T-003` | 6 |
| `T-008` | Tests del motor hasta el 90 % de cobertura en M11 y M12 | RNF-008, RF-012, RF-013, CA-012, CA-013 | CT-35 | `T-I01-04` | 3 |
| `T-009` | **Corrección.** Endurecimiento del servidor: entradas mal formadas, salud que prueba la escritura y campos del log con tope | RNF-004, RNF-009, RNF-010 | CT-17, CT-43 | `T-I01-04`, `T-003` | 7 |
| `T-010` | **Corrección.** Puerta de calidad que no falla abierta y cadena de suministro del CI | RNF-008 | CT-16, CT-18 | `T-I01-04` | 9 |
| `T-011` | **Corrección.** Tope total de 30 s para recibir una petición | RNF-004 | CT-43 | `T-I01-04`, `T-009` | 3 |
| `T-012` | **Corrección.** Accesibilidad de los controles que crea el JavaScript de las páginas | RNF-006 | CT-39 | `T-I01-04`, `T-006` | 4 |
| `T-013` | **Corrección.** Cola de escucha de 128 y límite de escrituras que se puede fijar al desplegar | RNF-001, RNF-003, RNF-004 | CT-38, CT-43 | `T-I01-04`, `T-007`, `T-010`, `T-011` | 5 |
| `T-014` | **Corrección.** El motor se carga en el navegador cuando el servicio pide contraseña | RF-026, RF-028, CA-026, CA-028 | CT-69 | `T-I01-04` | 3 (la 3.ª, manual) |
| `T-015` | **Corrección de documentación del producto.** `portal/README.md` y `GUIA-VALIDACIO.md` dicen lo que añadió I01 (auditoría, métricas, límites y `429`, tope de 30 s, comprobar un despliegue, copia) y se corrige la frase falsa de `portal/README.md:107`. Nace del `FAIL` propuesto por `T-I01-08` y de `Q-159` | RF-028, RF-029, RF-030, RF-031, CA-028 | CT-26 | `T-I01-04` | 3 (texto de documentación, sin prueba) |
| `T-016` | **Corrección de código, de una línea.** La nota que el constructor escribe para M14, M15 y M16 en la página del expediente sintético ya no llama «prototip» a la aplicación (`portal/expedient_demo.py`); lo que escribe el motor no cambia (ADR-004). Nace de la limpieza `T-F05-01` (`Q-101`, `DEF-131`) | RF-024, CA-024 | CT-30 | `T-I01-04` | 1 |
| `T-017` | **Corrección de código, de cuatro textos.** El expediente de ejemplo ya no se llama «demostració»: tres textos del caso sintético (`portal/expedient_demo.py`) y el aviso de la página sin construir (`demo/index.html:72-73`). El identificador `EXP-DEMO-2026-001` y la ruta `/demo/` no cambian (`Q-206`). Nace del hallazgo N-13 de `docs/auditorias/T-F06-07.md @ 89772cc` | RF-024, CA-024 | CT-30 | `T-I01-04` | 1 |

Los controles son aquellos a los que la tarea contribuye. Los cierran las tareas del cierre de producto que indica `docs/CHECKLIST_TECNICO.md`, no estas.

**No son tareas de I01:** el log estructurado, la correlación, los códigos de error y la salud ampliada. Los construye la tarea base `T-F04-03` (`docs/specs/incrementos/I01/alcance.md` §1 y §3). `T-009` corrige en ellos lo que la auditoría de la fase 4 encontró.

**Si alguna tarea cambia una decisión base:** se propone que ninguna, con una reserva en `T-010`, que reescribió las reglas base en lugar de ajustar la configuración (`diseno_tecnico.md` §1.3). **Lo decide el responsable y está abierto:** `Q-054` (con `Q-077`) nombra `T-009` y `T-010`; `Q-085`, `T-011`, `T-012` y `T-013`; y `T-014` no está en ninguna de las dos, por lo que se propone `Q-172`. `T-015` solo cambia documentación del producto `T-016` el texto de una nota de la página del expediente sintético y `T-017` cuatro textos del expediente de ejemplo (no lo que escribe el motor, ADR-004): ninguna toca una decisión base.

### 2.1. Estado real de cada tarea

Estado en `cb8f2fa`. «Rojo → verde» son los commits de las pruebas y del código; el log de cada tarea da la evidencia por comportamiento.

| Tarea | Estado | Rojo → verde | Entró en revisión | Log |
|---|---|---|---|---|
| `T-001` | Ejecutada | `c5676e1` → `77d3cf3` | `7fc78e7` | `docs/logs/T-001_20261214-2257.md` |
| `T-002` | Ejecutada | `b1fc5e9` → `9bdff5a` | `ec0115f` | `docs/logs/T-002_20261214-2257.md` |
| `T-003` | Ejecutada entera: el límite (`32c80e5` → `552385d`) y el tiempo máximo, la regla de olvido y el origen (`18c153e` → `645d45e`) | Los dos pares | `1ecf8ed` | `docs/logs/T-003_20261214-2257.md` |
| `T-008` | Ejecutada | `2b15109` (solo pruebas) | `d2aeba8` | `docs/logs/T-008_20261214-2258.md` |
| `T-009` | Ejecutada | `334b08e` → `037db92` | `0b6f481` | `docs/logs/T-009_20261214-2257.md` |
| `T-011` | Ejecutada | `e42b1b0` → `9efc532` | `abe2784` | `docs/logs/T-011_20261214-2318.md` |
| `T-006` | Ejecutada | `a1461b6` → `c67b045` | `701b241` | `docs/logs/T-006_20261214-2315.md` |
| `T-005` | Ejecutada, dos veces | `68103c6` → `dc402cd`; el paso del CI, `b3c48fa` → `39e4636` | `f2046f5`; la segunda, `75224f2` | `docs/logs/T-005_20261214-2326.md`, `docs/logs/T-005_20261214-2346.md` |
| `T-007` | Ejecutada | `22e91a9` → `b70896c` | `1b599be` | `docs/logs/T-007_20261214-2332.md` |
| `T-004` | Ejecutada | `b49fd32` → `7b63a07` | `5c9c498` | `docs/logs/T-004_20261214-2333.md` |
| `T-010` | Ejecutada | `e560ac7` → `a415f0d` | `1870b82` | `docs/logs/T-010_20261214-2337.md` |
| `T-013` | Ejecutada | `fc1e5fa` → `f75e6c3` | `613b803` | `docs/logs/T-013_20261214-2345.md` |
| `T-012` | Ejecutada | `916ce60` → `7f20de0` | `ac79b53` | `docs/logs/T-012_20261214-2359.md` |
| `T-014` | Ejecutada | `8ee2b73` → `5d5d973` | `521a045` | `docs/logs/T-014_20261215-0023.md` |
| `T-015` | Ejecutada. Sin rojo ni verde: solo cambia documentación del producto | `cfb7982` (un solo commit, con el log y el paso a `tareas/revision/`) | `cfb7982` | `docs/logs/T-015_20261215-0101.md` |
| `T-016` | Ejecutada. Con rojo y verde | `908cf97` → `a077c62` | `6ffd07e` | `docs/logs/T-016_20261215-0158.md` |
| `T-017` | Ejecutada. Con rojo y verde (25 subpruebas fallan antes) | `3a86318` → `ad6c3bd` | `cb8f2fa` | `docs/logs/T-017_20261215-0238.md` |

Tres precisiones sobre lo que la versión anterior de este plan decía:

- **`T-003` está hecha entera.** La versión anterior decía que faltaban el tiempo máximo y el origen: estaban hechos en `18c153e` y `645d45e`. `tests/test_limits.py` tenía 17 pruebas al acabar `T-003`, 21 tras `T-011` (`aa306fe`) y 27 tras `T-013` (`f75e6c3`).
- **La tabla de comportamientos del fichero de `T-003` se quedó en 13 filas,** dos de ellas con nombres de prueba que no existen. Es el fichero de una tarea ejecutada y este plan no lo edita: la relación real de pruebas está en `diseno_tecnico.md` §5.3.
- **Lo que `T-003` construyó como tiempo máximo era un tiempo por lectura;** el tope para la petición entera lo construyó `T-011` (`diseno_tecnico.md` §5.11). Cuál de las dos lecturas quiere el responsable sigue abierto: `Q-052`.

Ninguna de las diecisiete cumple su apartado «Antes de empezar»: la puerta 1 no está superada y `T-I01-04` no está en `tareas/terminadas/`. Las diecisiete ejecutadas se hicieron por la decisión de ritmo del responsable (`docs/peticiones/P-001_20261214-2108.md` §6, «Todo seguido, apruebo al final»); si esa decisión cubre escribir código antes de la auditoría es `Q-027`, **`ABIERTA`, del responsable**.

### 2.2. Qué evidencia de test primero tiene cada tarea

`AGENTS.md` §10 pide un rojo antes de cada verde, sin excepciones. Una prueba que describe lo que el código ya hace no puede tener ese rojo. Si se acepta, y con qué evidencia, lo decide el responsable: `Q-055`. Este plan solo deja escrito qué hay:

| Tarea | Evidencia |
|---|---|
| `T-001`, `T-002`, `T-004`, `T-005`, `T-013` | Rojo y verde en commits separados (§2.1). En `T-004`, cuatro pruebas se añadieron después del primer verde; en `T-013`, el rojo registrado es el de la versión corregida de una prueba (lo dicen sus logs) |
| `T-003`, `T-009`, `T-011` | Rojo y verde en commits separados, y además pruebas de guarda que pasaron a la primera: el origen y la petición que llega a tiempo (`T-003`); `PET-400`, `PET-414`, `PET-431` y «la comprobación no deja nada» (`T-009`); la descarga lenta, en Windows (`T-011`) |
| `T-006` | Una de sus ocho comprobaciones tuvo rojo real. Las otras siete no encontraron nada: su evidencia son once pruebas de detección, con páginas mínimas que contienen el fallo, que se quedan en la batería |
| `T-008` | Sin rojo: solo añade pruebas a código que no se puede tocar. Evidencia: la cobertura antes y después (88,0 % y 88,1 % → 100 % y 100 %) |
| `T-010` | Rojo real en las filas 1 y 5 a 8. En las filas 2 y 3, solo de lo que es nuevo; en la 4, ninguno |
| `T-007` | El guion queda fuera de la batería. Su rojo es el esqueleto sin medidas y, para la concurrencia, una escritura deliberadamente no atómica. Nada en la batería prueba al guion mismo |
| `T-012` | Filas 1 y 2: rojo real (51 y 64 incumplimientos, `916ce60`) y verde (`7f20de0`). Fila 3 (el revisor): sin rojo, no había nada que corregir. Fila 4: prueba de detección, sin rojo con el fichero final, que se queda en la batería |
| `T-014` | Filas 1 y 2: rojo real (`8ee2b73`: el código tenía `omit`) y verde (`5d5d973`); son pruebas estáticas, que leen el código. Fila 3: comprobación manual en un navegador, antes (falla) y después (carga), sin prueba automática: el log la declara (`Q-161`) |
| `T-015` | Sin rojo ni verde: es documentación del producto y no hay comportamiento ejecutable que una prueba pueda poner en rojo; añadir una cambiaría el código (que era el de `44207d0`). El log lo declara y da la fuente de cada dato en el código (`docs/logs/T-015_20261215-0101.md` §4 y §5.1). Ninguna prueba lee las dos guías |

El detalle, caso por caso, está en `diseno_tecnico.md` §5.14.

## 3. Orden y dependencias

```mermaid
flowchart TD
    A[T-I01-04 · auditoría de diseño y plan] --> T1[T-001 · métricas]
    A --> T6[T-006 · accesibilidad del HTML]
    A --> T8[T-008 · cobertura M11 y M12]
    A --> T10[T-010 · puerta de calidad y CI]
    A --> T14[T-014 · el motor con contraseña]
    A --> T15[T-015 · guías del producto]
    A --> T16[T-016 · página del expediente sintético]
    A --> T17[T-017 · el expediente de ejemplo no es una demostración]
    T1 --> T2[T-002 · auditoría de acciones]
    T1 --> T5[T-005 · prueba de humo]
    T2 --> T3[T-003 · límite de peticiones]
    T3 --> T4[T-004 · copia y restauración]
    T3 --> T7[T-007 · rendimiento y concurrencia]
    T3 --> T9[T-009 · endurecimiento del servidor]
    T9 --> T11[T-011 · tope total de la petición]
    T6 --> T12[T-012 · accesibilidad del JavaScript]
    T7 & T10 & T11 --> T13[T-013 · cola de escucha y límite configurable]
    T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10 & T11 & T12 & T13 & T14 & T15 & T16 & T17 --> L[T-I01-05 · limpieza]
    L --> V[T-I01-06, T-I01-07, T-I01-08 · tests, seguridad y documentación]
    V --> U[T-I01-09 · auditoría del incremento]
    U --> R[T-I01-10 · revisión y decisión]
```

| Dependencia | Por qué |
|---|---|
| `T-001` → `T-002` → `T-003` → `T-009` → `T-011` → `T-013` | Las seis cambian `portal/serveix.py`: van una detrás de otra para no pisarse. `T-002` añade dos métricas a las de `T-001`; `T-003` comprueba el límite antes de auditar; `T-009` corrige lo que la auditoría de la fase 4 encontró en el servidor; `T-011` cambia el tiempo máximo que dejó `T-003`; `T-013` cambia el arranque y la cola |
| `T-003` → `T-004` | La restauración por HTTP pasa por la auditoría y por el límite: se prueba contra el servidor completo (`diseno_tecnico.md` §5.4) |
| `T-003` → `T-007` | La prueba de carga arranca el servidor con el límite de escrituras desactivado: necesita que el límite sea un parámetro (`diseno_tecnico.md` §5.7) |
| `T-001` → `T-005` | La prueba de humo comprueba `/metriques` (`diseno_tecnico.md` §5.5) |
| `T-006` → `T-012` | `T-012` amplía el test de `T-006` y usa su analizador |
| `T-007`, `T-010` → `T-013` | `T-013` nace de las medidas de `T-007`, y toca `.env.example`, que también toca `T-010` |
| `T-006`, `T-008`, `T-010`, `T-014`, `T-015`, `T-016`, `T-017` | No dependen de otras tareas de implementación: una toca páginas y su test; otra, dos ficheros de pruebas; la tercera, la puerta de calidad y el CI; la cuarta, el hilo del motor y la página del expediente; la quinta, dos guías del producto; la sexta, una línea de `portal/expedient_demo.py` y su prueba; la séptima, tres textos de ese fichero, un aviso de `demo/index.html` y una prueba. **`T-017` toca `tests/test_portal.py` y `portal/expedient_demo.py`, como `T-016`, y `demo/index.html`, que podían tocar `T-006` (el directorio `demo/`) y `T-012`, y no depende de ninguna de las tres** (parejas 14 y 15 de §4.1): se ejecutó después de ellas, partiendo del commit de `T-016`. **`T-014` toca `motor/index.html`, como `T-006` y `T-012`, y no depende de ninguna de las dos** (pareja 10 y 11 de §4.1): se ejecutó después de ellas, partiendo de su commit |

**Sin ciclos.** Comprobado con un guion sobre el campo `depende_de` de las 75 tareas del tablero en `cb8f2fa` (6 en `tareas/pendientes/`, 69 en `tareas/revision/`, ninguna en `tareas/terminadas/`): existe un orden que las respeta todas y ninguna dependencia apunta a una tarea que no exista. `T-I01-05` depende de `T-I01-04` y de las diecisiete. **El grafo de arriba dibuja el orden lógico, no el que se siguió con `T-015`:** `T-I01-05` se ejecutó a las 00:30 (en revisión desde `796e61b`, 00:33) y `T-I01-08` a las 00:51 (en revisión desde `4278107`, 00:53), y `T-015` se creó a las 01:01 (`30780e3`); nace, además, del `FAIL` propuesto por `T-I01-08`. Qué hay que repetir por eso está en §6.

**Orden en que se ejecutaron,** por la hora de sus commits del 2026-12-14 (los cinco últimos, del 15): `T-001` (22:03) → `T-002` (22:12) → `T-003` (22:23) → `T-008` (22:44) → `T-009` (22:48) → `T-011` (23:12) → `T-006` (23:19) → `T-005` (23:27) → `T-007` (23:33) → `T-004` (23:35) → `T-010` (23:38) → `T-013` (23:40) → `T-005`, segunda ejecución (23:46) → `T-012` (00:19 del 2026-12-15) → `T-014` (00:22) → `T-015` (01:02) → `T-016` (01:54) → `T-017` (02:35). Varias se trabajaron a la vez, por agentes distintos, y sus commits entraron uno detrás de otro en la única rama, `kodex/arranque-y-cierre`. El orden respeta todas las dependencias declaradas entre tareas de implementación.

**Por qué ese orden reduce el riesgo:** primero lo que cambia el servidor (lo más delicado, y lo que las demás necesitan), con la batería entera entre una tarea y la siguiente; después las órdenes, que no cambian el servidor; las tareas de pruebas y la del CI no cambian el producto.

## 4. Ficheros que toca cada tarea

### 4.1. Ficheros compartidos y orden seguido

La primera versión de este plan decía que `T-010` no compartía ningún fichero con las demás y que el ayudante de pruebas era el único fichero común; la segunda lo corrigió, pero la nota de integración que se le añadió después decía de `T-014` que sus ficheros «ninguna otra tarea del incremento toca». Tampoco era cierto. Esta es la tabla real, sacada con un guion del apartado «Alcance» de las quince tareas (`b13a318`) y del historial de cada fichero:

| Fichero | Tareas que pueden tocarlo | Quién lo ha tocado, en orden | ¿Dependencia declarada entre ellas? |
|---|---|---|---|
| `portal/serveix.py` | `T-001`, `T-002`, `T-003`, `T-009`, `T-011`, `T-013` | `77d3cf3` (`T-001`) → `9bdff5a` (`T-002`) → `552385d`, `645d45e` (`T-003`) → `037db92` (`T-009`) → `9efc532` (`T-011`) → `f75e6c3` (`T-013`) | Sí, en cadena |
| `tests/test_metriques.py` | `T-001`, `T-002`, `T-003`, `T-009` | `c5676e1` (`T-001`) → `b1fc5e9` (`T-002`) → `552385d` (`T-003`). `T-009` no lo tocó | Sí, en cadena |
| `tests/test_limits.py` | `T-003`, `T-011`, `T-013` | `32c80e5`, `18c153e` (`T-003`) → `e42b1b0` (`T-011`) → `fc1e5fa` (`T-013`) | Sí, en cadena |
| **`portal/README.md`** | `T-009`, `T-013`, `T-015` | `037db92` (`T-009`, `:106`, una frase) → `f75e6c3` (`T-013`, `:95`, una fila de la tabla de variables) → `cfb7982` (`T-015`, 43 líneas añadidas y 3 cambiadas) | `T-009`–`T-013`, sí (`T-013` → `T-011` → `T-009`). **No en dos parejas:** 12 y 13 |
| **`GUIA-VALIDACIO.md`** | `T-015` | `cfb7982` (`T-015`, 2 líneas añadidas) | Solo la toca `T-015`; ninguna pareja |
| **`portal/expedient_demo.py`, `tests/test_portal.py`** | `T-016`, `T-017` | `908cf97` (`T-016`, 8 líneas añadidas en `tests/test_portal.py`, `:273-279`) → `a077c62` (`T-016`, una línea de `portal/expedient_demo.py`, `:47`) → `3a86318` (`T-017`, 8 líneas añadidas en `tests/test_portal.py`, `:281-287`) → `ad6c3bd` (`T-017`, `portal/expedient_demo.py:1`, `:40` y `:102`). Ninguna otra tarea de I01 los modifica (`T-007` solo lee `portal/expedient_demo.py`) | **No en una pareja:** la 15 |
| **`demo/index.html`** | `T-006` (por `demo/`), `T-012`, `T-017` | `ad6c3bd` (`T-017`, `:72-73`, el aviso de la página sin construir). `T-006` y `T-012` podían y no lo tocaron | `T-006` → `T-012`, sí. **No en una pareja con `T-012`:** la 14 (`T-006` solo tiene `demo/`, el directorio, en su alcance, y el guion no la cuenta; tampoco la tocó) |
| `.env.example` | `T-010`, `T-013` | `a415f0d` (`T-010`) → `f75e6c3` (`T-013`) | Sí |
| `tests/test_accessibilitat.py` y las páginas `revisor/index.html`, `formulari/index.html`, `pipeline/index.html`, `demo/index.html` | `T-006`, `T-012` | `a1461b6`, `c67b045` (`T-006`; `revisor/index.html` y `motor/index.html`) → `916ce60` (`T-012`, `tests/test_accessibilitat.py` y `tests/dom_minim.js`) y `7f20de0` (`T-012`, solo `formulari/index.html`) | Sí |
| **`tests/servidor_de_prova.py`** | `T-001`, `T-003`, `T-004`, `T-005`, `T-007`, `T-009` | `c5676e1` (`T-001`, 57 líneas añadidas) → `18c153e` (`T-003`, 14 líneas añadidas). Las otras cuatro no lo tocaron | **No en siete parejas:** 1 a 7 de la tabla siguiente |
| **`tests/test_desplegament.py`** | `T-003`, `T-009`, `T-010` | `552385d` (`T-003`, `:121-123`) → `e560ac7` (`T-010`, 38 líneas añadidas en `:17` y `:620-656`). `T-009` no lo tocó | **No en dos parejas:** 8 y 9 |
| **`motor/index.html`** | `T-006`, `T-012`, `T-014` | `c67b045` (`T-006`, `:96`) → `5d5d973` (`T-014`, `:381`). `T-012` podía y no lo tocó (`7f20de0` solo cambia `formulari/index.html`) | `T-006` → `T-012`, sí. **No en dos parejas:** 10 y 11 |
| **`tests/test_workflows.py`** | `T-010` | `e560ac7` (`T-010`) → `b3c48fa` (`T-005`, segunda ejecución) | **No.** El fichero no está en lo que `T-005` puede modificar |
| **`.github/workflows/qualitat.yml`** | `T-010` | `a415f0d` (`T-010`) → `39e4636` (`T-005`, segunda ejecución) | **No.** El fichero de `T-005` excluye `.github/workflows/` |

**Las quince parejas de tareas que pueden modificar el mismo fichero sin dependencia declarada, ni directa ni transitiva** (hallazgos H-02 y H-15 del dictamen; el guion cuenta 33 parejas con algún fichero común, 22 con dependencia y 11 sin ella en `fe588de`; con `T-015`, 35 parejas, 22 con dependencia y 13 sin ella; con `T-016` no cambian, porque sus dos ficheros no estaban en lo que podía modificar ninguna otra tarea del incremento; con `T-017`, 37 parejas, 22 con dependencia y 15 sin ella, comprobado con el mismo guion y `range(1, 18)` sobre `cb8f2fa`):

| # | Pareja | Fichero compartido | Quién lo tocó de las dos |
|---|---|---|---|
| 1 | `T-003`–`T-005` | `tests/servidor_de_prova.py` | Solo `T-003` (`18c153e`) |
| 2 | `T-004`–`T-005` | `tests/servidor_de_prova.py` | Ninguna |
| 3 | `T-004`–`T-007` | `tests/servidor_de_prova.py` | Ninguna |
| 4 | `T-004`–`T-009` | `tests/servidor_de_prova.py` | Ninguna |
| 5 | `T-005`–`T-007` | `tests/servidor_de_prova.py` | Ninguna |
| 6 | `T-005`–`T-009` | `tests/servidor_de_prova.py` | Ninguna |
| 7 | `T-007`–`T-009` | `tests/servidor_de_prova.py` | Ninguna |
| 8 | `T-003`–`T-010` | `tests/test_desplegament.py` | **Las dos,** una detrás de otra: `552385d` (22:28) → `e560ac7` (23:38) |
| 9 | `T-009`–`T-010` | `tests/test_desplegament.py` | Solo `T-010` |
| 10 | `T-006`–`T-014` | `motor/index.html` | **Las dos,** una detrás de otra: `c67b045` (23:19) → `5d5d973` (00:22) |
| 11 | `T-012`–`T-014` | `motor/index.html` | Solo `T-014` |
| 12 | `T-009`–`T-015` | `portal/README.md` | **Las dos,** una detrás de otra y **en la misma frase**: `037db92` (22:50) → `cfb7982` (01:02) |
| 13 | `T-013`–`T-015` | `portal/README.md` | **Las dos,** una detrás de otra, en líneas contiguas: `f75e6c3` (23:41) → `cfb7982` (01:02) |
| 14 | `T-012`–`T-017` | `demo/index.html` | Solo `T-017` (`ad6c3bd`, 02:35, el aviso de `:72-73`); `T-012` podía y no lo tocó |
| 15 | `T-016`–`T-017` | `portal/expedient_demo.py` y `tests/test_portal.py` | **Las dos,** una detrás de otra, en líneas distintas y contiguas en la prueba: `908cf97` y `a077c62` (01:54) → `3a86318` y `ad6c3bd` (02:34 y 02:35) |

Lo que resulta:

- **La versión anterior de este plan decía «nueve» y que ninguna otra tarea tocaba `motor/index.html`.** Eran nueve parejas (la 1 a la 9); las dos últimas, nacidas de `T-014` (que depende solo de `T-I01-04`, como `T-006`), no estaban contadas. Es el hallazgo H-15 del dictamen repetido.
- **Solo en cinco de las quince parejas (8, 10, 12, 13 y 15) llegaron a tocar el fichero las dos tareas,** y en las cinco entraron una detrás de otra, con más de una hora de por medio salvo en la 15 (41 minutos: `a077c62`, 01:54 → `3a86318`, 02:34). En las otras diez, como mucho una de las dos lo tocó (las parejas 2 a 7, ninguna).
- **Las parejas 14 y 15 (`T-017`) tampoco están en `Q-053` ni en `Q-173`, y `Q-189` nombra solo las de `T-015`: se proponen bajo `Q-189`, que pregunta lo mismo (si se aceptan con la misma excepción escrita o se declara la dependencia), y el responsable decide si la amplía. La 15 es de las que tocaron las dos tareas: `T-017` partió del commit de `T-016`, en líneas distintas, y ejecutó la batería entera.**
- **Las parejas 12 y 13 (`T-015`) no están en `Q-053` ni en `Q-173`: las recoge `Q-189`, registrada por la auditoría `T-I01-04 @ 42f4619`.** **La pareja 12 es la más delicada:** `T-015` reescribió la frase de `portal/README.md` que `T-009` había cambiado (`:106` en `037db92`, `:107` después de `T-013`), porque era falsa (su fichero y su log lo dicen: `tareas/revision/T-015_guias_del_producto_al_dia_con_i01.md`, criterios de aceptación; `docs/logs/T-015_20261215-0101.md` §4). No fue una edición a ciegas: partió del commit que tenía ya la de `T-009`. Pero aquí el argumento «líneas distintas» no vale, y esta pareja descansa en los puntos 2 y 3 de la excepción
- **Hay un caso que el dictamen no vio la primera vez, porque es posterior:** la segunda ejecución de `T-005` tocó dos ficheros de `T-010`, minutos después de ella, y esos ficheros no están en el alcance de `T-005`. Su log lo presenta como una continuación de la petición. Que una tarea se amplíe así sin cambiar su fichero es una decisión del responsable: `Q-087`. Lo mismo, en pequeño, con `docs/generada/sbom.json` en el commit de `T-010` (§4.2).
- **Regla que se ha seguido y se propone para lo que venga:** una sola rama; por cada fichero, una tarea detrás de otra; quien llega después parte del commit de quien llegó antes y ejecuta la batería entera.

**Excepción escrita propuesta para las quince parejas.** Este plan no puede declarar las dependencias que faltan: están en los ficheros de las tareas ya ejecutadas, que solo el responsable decide si se corrigen (`Q-160`). Propone en cambio que las quince se acepten como excepción, con esta razón y esta evidencia, y que el responsable la acepte o la rechace en `Q-053` (que pregunta por las parejas 1 a 9), `Q-087` (el caso de `T-005`) `Q-173` (las dos parejas de `motor/index.html`, que `Q-053` no nombra) y `Q-189` (las dos de `T-015` con `T-009` y `T-013` por `portal/README.md`, que ni `Q-053` ni `Q-173` nombran, y, propuestas aquí, las dos de `T-017` con `T-012` por `demo/index.html` y con `T-016` por `portal/expedient_demo.py` y `tests/test_portal.py`):

1. **Por qué no rompió nada.** Los ficheros comunes se tocaron solo para añadir: `tests/servidor_de_prova.py`, 57 y 14 líneas añadidas y ninguna quitada (`git show --numstat` de `c5676e1` y `18c153e`); `tests/test_desplegament.py`, en bloques distintos (`:121-123` de `T-003`; `:17` y `:620-656` de `T-010`); `motor/index.html`, en líneas distintas (`:96`, un atributo de la barra de carga, de `T-006`; `:381`, el valor de `credentials`, de `T-014`); `portal/README.md`, con `T-013` en líneas contiguas y distintas (`:95` frente a `:96`, `:98`) y con `T-009` en la misma frase (pareja 12, ver arriba). Salvo en esa frase, ninguna de las dos tareas de una misma pareja cambió lo que había escrito la otra.
2. **Se ejecutaron en serie sobre una sola rama.** Todos los commits de las tareas son de una sola cuenta (`ramsestein`) y entraron uno detrás de otro en `kodex/arranque-y-cierre`: el que llegó después partió del commit del que llegó antes. Varias tareas se trabajaron a la vez, por agentes distintos (§3), pero cada una sobre sus ficheros; los logs de `T-010` y `T-012` lo comprueban con `git diff --stat` entre el commit de partida y el que ve la tarea al cerrar, sin salida sobre los ficheros de la tarea (`docs/logs/T-010_20261214-2337.md` §1; `docs/logs/T-012_20261214-2359.md` §1).
3. **Cada tarea tiene su rojo y su verde en commits propios** (§2.1), así que cualquier cambio de una pisaría una prueba en rojo o en verde de la otra, y su regresión la habría detectado. La batería completa la ejecutaron, en verde, `T-003` (413 pruebas, `docs/logs/T-003_20261214-2257.md`), `T-010` (525, `docs/logs/T-010_20261214-2337.md` §5) y `T-012` (543, `docs/logs/T-012_20261214-2359.md` §5). `T-014` ejecutó solo `tests/test_motor_navegador.py` y `tests/test_expedient_navegador.py` (`docs/logs/T-014_20261215-0023.md` §3); **la completa con `T-014` sí está ejecutada:** `T-I01-05` registró 545 pruebas en verde con las catorce tareas, sobre `44207d0` (entonces el último cambio de código; hoy lo es `a077c62`), del que `5d5d973` es antecesor (`docs/logs/T-I01-05_20261215-0030.md:32-46`). Hay además una ejecución posterior: 545 pruebas, `OK`, 0 omitidas, con `CEDIAL_EXIGEIX_PYODIDE=1`, el 2026-12-15 de 01:35:53 a 01:38:09 sobre `a7dee0e`, cuyo código es idéntico al de `44207d0` (solo cambian `portal/README.md` y `GUIA-VALIDACIO.md`, de `T-015`); la registra `docs/logs/T-I01-05_20261215-0139.md` §2. **`T-016` sí ejecutó la completa:** 546 pruebas, `OK`, con `CEDIAL_EXIGEIX_PYODIDE=1`, sobre `a077c62`, con 95,0 % de cobertura (`docs/logs/T-016_20261215-0158.md` §5). Su cambio fue el último de código (`a077c62`) hasta `T-017`; las 545 de `T-I01-05` y de `a7dee0e` son del código anterior y de antes de `T-016`. `T-016` no tenía pareja sin dependencia. **`T-017` también ejecutó la completa, y es la última:** 547 pruebas, `OK`, con `CEDIAL_EXIGEIX_PYODIDE=1`, sobre `ad6c3bd`, con 95,0 % de cobertura (`docs/logs/T-017_20261215-0238.md` §5); su cambio es hoy el último de código (`ad6c3bd`), y la prueba de `T-016` sigue en verde en esa batería. `T-015` no ejecutó ninguna: solo cambia dos guías y ninguna prueba las lee (`docs/logs/T-015_20261215-0101.md` §5), así que para sus dos parejas no hay regresión que citar.
4. **Lo que la excepción no cubre:** los ficheros que `T-005` tocó sin tenerlos en su alcance (`Q-087`), `docs/generada/sbom.json` en el commit de `T-010`, y cualquier tarea futura: para esas, la regla de arriba, o una dependencia declarada.

Cómo se cierra: o se declaran las dependencias que faltan en los ficheros de las tareas (con las quince ya ejecutadas, sería dejar constancia, no ordenar nada), o se quita `tests/servidor_de_prova.py` del alcance de quien no lo necesitó (`T-004`, `T-005`, `T-007`, `T-009`), o se acepta la excepción de arriba. **Lo decide el responsable. Este plan propone la excepción y no edita ningún fichero de tarea.**

### 4.2. Matriz de ficheros

Según el apartado «Alcance» de cada tarea. `x`: lo ha modificado o creado. `p`: podía y no le hizo falta. `!`: lo ha modificado sin tenerlo en su alcance.

| Fichero | 001 | 002 | 003 | 004 | 005 | 006 | 007 | 008 | 009 | 010 | 011 | 012 | 013 | 014 | 015 | 016 | 017 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `portal/serveix.py` | x | x | x | | | | | | x | | x | | x | | | | |
| `portal/auditoria.py` (nuevo) | | x | | | | | | | | | | | | | | | |
| `portal/copia.py` (nuevo) | | | | x | | | | | | | | | | | | | |
| `portal/fum.py` (nuevo) | | | | | x | | | | | | | | | | | | |
| `portal/README.md` | | | | | | | | | x | | | | x | | x | | |
| `GUIA-VALIDACIO.md` | | | | | | | | | | | | | | | x | | |
| `portal/expedient_demo.py` | | | | | | | | | | | | | | | | x | x |
| `tests/servidor_de_prova.py` | x | | x | p | p | | p | | p | | | | | | | | |
| `tests/test_metriques.py` | x | x | x | | | | | | p | | | | | | | | |
| `tests/test_auditoria.py` (nuevo) | | x | | | | | | | | | | | | | | | |
| `tests/test_limits.py` (nuevo) | | | x | | | | | | | | x | | x | | | | |
| `tests/test_desplegament.py` | | | x | | | | | | p | x | | | | | | | |
| `tests/test_observabilitat.py` | | | | | | | | | x | | | | | | | | |
| `tests/test_copia.py` (nuevo) | | | | x | | | | | | | | | | | | | |
| `tests/test_fum.py` (nuevo) | | | | | x | | | | | | | | | | | | |
| `tests/test_accessibilitat.py` (nuevo) | | | | | | x | | | | | | x | | | | | |
| `tests/dom_minim.js` (nuevo) | | | | | | | | | | | | x | | | | | |
| `motor/index.html` | | | | | | x | | | | | | p | | x | | | |
| `revisor/index.html` | | | | | | x | | | | | | p | | | | | |
| `formulari/index.html` | | | | | | p | | | | | | x | | | | | |
| `pipeline/index.html` | | | | | | p | | | | | | p | | | | | |
| `demo/index.html` | | | | | | p | | | | | | p | | | | | x |
| `index.html`, `portal/circuit-sense-motor.html`, `marca/clinic.css` | | | | | | p | | | | | | | | | | | |
| `motor/pont.js` | | | | | | | | | | | | p | | | | | |
| `motor/treballador.mjs` | | | | | | | | | | | | | | x | | | |
| `tests/test_motor_navegador.py` | | | | | | | | | | | | | | x | | | |
| `tests/test_portal.py` | | | | | | | | | | | | | | | | x | x |
| `tests/performance/carrega.py` (nuevo) | | | | | | | x | | | | | | | | | | |
| `tests/test_m11.py`, `tests/test_m12.py` | | | | | | | | x | | | | | | | | | |
| `scripts/qualitat.py`, `scripts/sbom.py`, `pyproject.toml`, `docs/generada/reglas_desarrollo.md` | | | | | | | | | | x | | | | | | | |
| `tests/test_qualitat.py`, `tests/test_sbom.py` (nuevos) | | | | | | | | | | x | | | | | | | |
| `tests/test_workflows.py` | | | | | ! | | | | | x | | | | | | | |
| `.github/workflows/` (`codeql.yml`, `portal.yml`, `qualitat.yml`, `tests.yml`) | | | | | ! | | | | | x | | | | | | | |
| `.env.example` | | | | | | | | | | x | | | x | | | | |

Ninguna tarea toca `motor_cedial/` (ADR-004) ni `railpack.json`. `.github/workflows/` ya no queda fuera del incremento: lo cambia `T-010`, que es una tarea de corrección de la configuración del CI, y `T-005` en su segunda ejecución (solo `qualitat.yml`). El commit de `T-010` lleva además `docs/generada/sbom.json`, regenerado, que no estaba en la lista de la tarea (lo dice su log). `T-006` modificó `motor/index.html` y `revisor/index.html` (`c67b045`: dos atributos); `T-012` solo `formulari/index.html` y las pruebas.

## 5. Matrices

### 5.1. Requisitos funcionales y criterios de aceptación

| RF | CA | Forma en I01 | Tarea |
|---|---|---|---|
| RF-001 … RF-011, RF-014 … RF-019 | CA-001 … CA-011, CA-014 … CA-019 | Verificar lo heredado | `T-I01-06` |
| RF-012, RF-013 | CA-012, CA-013 | Verificar, y completar las pruebas | `T-008`, `T-I01-06` |
| RF-020 | CA-020 | Verificar | `T-I01-06` |
| RF-021, RF-022, RF-023 | CA-021, CA-022, CA-023 | Verificar; accesibilidad | `T-I01-06`, `T-006`, `T-012` |
| RF-024 | CA-024 | Verificar; corregir que la página del expediente sintético llame «prototip» a la aplicación y que se llame «demostració» | `T-I01-06` (`T-006` usa la lista de páginas de RF-024); corrección: `T-016`, `T-017` |
| RF-025 | CA-025 | Verificar | `T-I01-06` |
| RF-026 | CA-026 | Verificar; tiempo del expediente completo; **corregir** que con contraseña el motor no se cargaba | `T-I01-06`, `T-007`, `T-006`; corrección: `T-014` |
| RF-027 | CA-027 | Verificar; concurrencia | `T-I01-06`, `T-007` |
| RF-028 | CA-028 | Verificar; corregir la salud y las páginas con contraseña; la guía dice qué hace el servidor | `T-I01-06`; corrección: `T-009`, `T-014`, `T-015` (guías) |
| RF-029 | CA-029 | Construir las métricas y la auditoría; corregir las entradas mal formadas y los campos del log | `T-001`, `T-002`; corrección: `T-009` (el log, la correlación y los códigos: base, `T-F04-03`); las guías, `T-015` |
| RF-030 | CA-030 | Construir; la guía explica la copia | `T-004`; corrección: `T-015` (guía) |
| RF-031 | CA-031 | Construir; la guía explica la prueba de humo | `T-005`; corrección: `T-015` (guía) |

Los 31 RF y los 31 CA tienen tarea. Para RF-001 … RF-028 no se crea tarea de implementación porque no se construye nada: el código y sus pruebas ya existen, y los verifica la tarea de tests del incremento, `T-I01-06` (`alcance.md` §2.1).

### 5.2. Requisitos no funcionales

| RNF | Tarea |
|---|---|
| RNF-001, RNF-003 | `T-007` (medida); `T-013` (la cola de escucha, que la medida encontró corta) |
| RNF-002 | `T-001` (las métricas con las que se mide) |
| RNF-004 | `T-003` (límite, tiempo máximo y origen), `T-011` (tope total), `T-009` (entradas mal formadas), `T-013` (límite configurable); lo demás, existente: `T-I01-06` y `T-I01-07`. El límite no está en el texto de RNF-004: `Q-026`, `Q-042` |
| RNF-005 | `T-002` |
| RNF-006 | `T-006`, `T-012` |
| RNF-007 | Fuera del incremento: la matriz de versiones de Python es base (`T-F04-04`) y los navegadores se revisan a mano en `T-F06-05` y en la UAT (`docs/specs/mapa_incrementos.md` §4) |
| RNF-008 | `T-008`, `T-010`, `T-I01-05` |
| RNF-009 | `T-001`, `T-002`, `T-009` |
| RNF-010, RNF-012 | `T-I01-06`; `T-007` comprueba además la escritura atómica bajo concurrencia |
| RNF-011 | `T-004` |

### 5.3. Controles de seguridad del modelo de amenazas

| Requisito de seguridad (`docs/specs/seguridad/modelo_amenazas.md` §6) | Tarea |
|---|---|
| RS-04, RS-06 (auditoría con integridad, sin contenido) | `T-002` |
| RS-07 (límite de peticiones) | `T-003`; `T-013` lo hace configurable |
| RS-08 (ningún otro origen) | `T-003` (prueba de guarda: el servidor ya lo cumplía) |
| RS-12 (tiempo máximo) | `T-003`, `T-011` (`Q-052`) |
| RS-11 (copia verificada antes de restaurar) | `T-004` |
| RS-13 (solo HTTPS) | Ninguna lo impone: `T-005` solo avisa si la dirección no es `https` ni local, y `T-004` no lo comprueba (`Q-065`, `Q-073`). Se comprueba en `T-F09-05` |

Los riesgos R-014 … R-019 que citan las tareas no están en el registro del resumen (§15): son una propuesta del modelo de amenazas (`docs/specs/seguridad/modelo_amenazas.md` §7) hasta la revisión de riesgos, `T-F07-03`.

### 5.4. Hallazgos de la auditoría de la fase 4

`docs/auditorias/T-F04-07.md` §6 tiene 24 hallazgos. Qué tarea recoge cada uno está, fila por fila, en `diseno_tecnico.md` §8.2. En resumen:

| Hallazgos de `T-F04-07` | Tarea |
|---|---|
| H-02 | `T-008` |
| H-04, H-14, H-15, H-16, H-21 | `T-009` |
| H-05, primera mitad (sin tiempo límite) | `T-003`, `T-011` |
| H-06, H-07, H-11, H-12, H-18, H-19, H-24 | `T-010` (H-07, en parte: `Q-076`) |
| H-23 | `T-010`, en parte; el resto, excepción propuesta (`Q-079`) |
| **H-05, segunda mitad (leer hasta 1 MiB antes de autenticar)** | **Ninguna.** Decisión: `Q-056` |
| H-01, H-03, H-08, H-09, H-10, H-13, H-17, H-20, H-22 | Ninguna tarea de implementación: no son de código de este incremento. Se cierran con decisiones del responsable y al repetir `T-F04-07` |

Este plan no crea tareas para lo que queda sin recoger.

## 6. Lo que el plan deja pendiente

Todas las preguntas `Q-nnn` están registradas en `docs/PREGUNTAS.md` (hasta `Q-206` en `cb8f2fa`) y siguen `ABIERTA`. Las que propuso la segunda ejecución son `Q-084`, `Q-085` y `Q-086` (de `T-I01-02`) y `Q-087` (de `T-I01-03`); la tercera, `Q-172` (`T-014` y las decisiones base) y `Q-173` (parejas de `motor/index.html`); la auditoría `T-I01-04 @ 42f4619`, `Q-189` (parejas de `T-015`). Solo una pregunta `ABIERTA` de ese registro bloquea una tarea (`AGENTS.md` §4). **Las que dependen del responsable y este plan no decide están marcadas «del responsable».**

| Pendiente | Efecto | Dónde está |
|---|---|---|
| La puerta 1 del resumen no está superada, y `T-I01-04` no está terminada. **Del responsable** | Ninguna tarea cumple su apartado «Antes de empezar» | `docs/RESUMEN_PROYECTO.md` §17; decisión del responsable en `P-001` §6; `Q-027` |
| Esta versión del diseño y del plan no está auditada | `T-I01-04` se repite, de forma acotada, sobre el commit que la recoja (`AGENTS.md` §4; condición C-5 del dictamen) | Repetición de `T-I01-04` |
| **Lo que hay que repetir por `T-015`** (H-21 del dictamen). `T-I01-05` (00:33) y `T-I01-08` (00:53) se ejecutaron antes de que existiera `T-015` (01:01), que está en el `depende_de` de la limpieza (`tareas/revision/T-I01-05_limpieza_del_incremento.md:7`) y nace del `FAIL` propuesto por `T-I01-08` | `T-I01-05` se repite para constatar que `T-015` no cambia código: solo `portal/README.md` y `GUIA-VALIDACIO.md` (`git diff --stat 44207d0 a7dee0e` sobre el código solo muestra `portal/README.md`; su batería es de antes de `T-016`, que sí cambia código). `T-I01-08` se repite para comprobar las guías tras `T-015`: su `FAIL` propuesto (`docs/logs/T-I01-08_20261215-0051.md:72`) es el que `T-015` responde. Las dos repeticiones las lanza el agente que coordina; esta versión del plan no las ejecuta ni las da por hechas. El orden de fondo (código antes de la auditoría y limpieza antes de `T-015`) es del responsable: `Q-027` y `Q-177` | Repeticiones de `T-I01-05` y `T-I01-08`; `Q-027`, `Q-177` |
| **Lo que hay que repetir por `T-016`.** Se creó (`14de60a`, 01:53) después de la limpieza (`0e408ef`, 01:40), de la verificación (`b202ad6`, 01:44) y de la auditoría del incremento (`081190e`, 01:43); está en el `depende_de` de `T-I01-05` (`tareas/revision/T-I01-05_limpieza_del_incremento.md:7`) y en la lista de la petición `P-001` | `T-I01-05` y `T-I01-06` las repite el agente que coordina: la limpieza, para constatar que una línea de texto y una prueba no dejan nada que limpiar, y la verificación, con la batería sobre `a077c62` (546 pruebas). **Al cerrar esta versión ya existen sus repeticiones** (`docs/logs/T-I01-05_20261215-0200.md`, `docs/logs/T-I01-06_20261215-0200.md`, commits `d57211a` y `1a575a6`, «sigue en revision»): sin auditar y sin aprobar, y este plan no las juzga. La auditoría de diseño y plan `T-I01-04` y la del incremento `T-I01-09` tienen que recoger `T-016` en su próxima repetición; no se han repetido. `Q-027`, `Q-177`, `Q-101` | Repeticiones de `T-I01-05` y `T-I01-06`; `T-I01-04` y `T-I01-09`; `Q-101` |
| **Lo que hay que repetir por `T-017`.** Se creó (`20c027c`, 02:34) después de `T-016`, de las repeticiones de `T-I01-05` y `T-I01-06` (`d57211a` y `1a575a6`, 02:00) y de la auditoría del incremento; está en el `depende_de` de `T-I01-05` y nace del hallazgo N-13 de `docs/auditorias/T-F06-07.md @ 89772cc` | `T-I01-05` y `T-I01-06` las repite otra vez el agente que coordina: las de las 02:00 describían `a077c62` (546 pruebas), y el último cambio de código es ahora `ad6c3bd` (547 pruebas, `docs/logs/T-017_20261215-0238.md` §5). **Al cerrar esta versión ya existen sus nuevas repeticiones** (`docs/logs/T-I01-05_20261215-0239.md`, `docs/logs/T-I01-06_20261215-0239.md`, commits `c383c28` y `c0759c1`, «sigue en revision»): sin auditar y sin aprobar, y este plan no las juzga. `T-I01-04` y `T-I01-09` recogen `T-017` en su próxima repetición, junto con `T-016`; no se han repetido, y esta versión no las da por hechas. `Q-206` (el identificador `EXP-DEMO-2026-001` y la ruta `/demo/`), del responsable | Repeticiones de `T-I01-05` y `T-I01-06`; `T-I01-04` y `T-I01-09`; `Q-206` |
| La base y el mapa se re-sincronizaron después de las versiones anteriores: la base está sin auditar (repetición de `T-F02-02` en curso) y el mapa tiene dictamen propuesto `REJECTED` | El diseño rehace §1.3 y §1.4 contra la base nueva; el plan, su frase sobre el mapa (§1). El mapa (`34badd5`) ya nombra `T-015`, `T-016` y `T-017` y da a `T-014` los requisitos de su fichero; la base nombra hasta `T-014`, y re-sincronizarla es de la tarea que lo hace | `diseno_tecnico.md` §1.3, §1.4; repetición de `T-F02-02`; `docs/auditorias/T-F03-02.md`; `Q-062` |
| Quince parejas de tareas comparten fichero sin dependencia declarada, y `T-005` tocó dos ficheros fuera de su alcance. **Del responsable** | No ha causado ningún conflicto; queda sin declarar. Este plan propone una excepción escrita (§4.1) y no edita los ficheros de tarea | `Q-053`, `Q-087`, `Q-160`; `Q-173` para las dos parejas de `motor/index.html`; `Q-189` para las dos de `portal/README.md` (`T-015` con `T-009` y con `T-013`) y, propuesta aquí, para las dos de `T-017` (con `T-012` y con `T-016`) |
| Si las tareas de corrección cambian una decisión base. **Del responsable** | Si alguna la cambia: ADR o enmienda de la spec, e invalidación. `T-010` reescribió las reglas base (`diseno_tecnico.md` §1.3) | `Q-054` con `Q-077`; `Q-085`; `Q-172` para `T-014` |
| El límite de peticiones no tiene RF, RNF ni CA en el resumen | `T-003`, `T-011` y `T-013` no pueden citar un criterio de aceptación del resumen; bloquea su aprobación, no su ejecución | `Q-026`, `Q-042` |
| De dónde se toma la dirección del cliente, y si puede guardarse | Detrás de un proxy, el límite es común a todos: cuatro evaluaciones completas en un minuto lo superan | `Q-022`; subir el límite en el despliegue, `Q-070`; que el servicio diga qué límite tiene, `Q-086` |
| El bloqueo deja pasar la credencial correcta | No frena un ataque de fuerza bruta: solo lo hace más lento | `Q-023` |
| El tiempo máximo: tope total (construido) o tiempo de inactividad | Si se prefiere la inactividad, se deshace `T-011` | `Q-052` |
| El cuerpo se lee antes de comprobar la credencial | Sin tarea | `Q-056` |
| Qué evidencia se acepta cuando una prueba describe código que ya existe | Afecta al cierre de `T-006`, `T-007`, `T-008` y `T-010`, y a pruebas sueltas de otras | `Q-055` (§2.2) |
| El fichero que usa la prueba de humo con `--escriu` es un fichero del producto | Avisos falsos, fallos falsos o una escritura que no se prueba | `Q-057`, `Q-066` |
| Lo que cada ejecución decidió donde el diseño callaba | Puede cambiar el comportamiento de `portal/copia.py` y `portal/fum.py` | `Q-065`, `Q-067`, `Q-072` … `Q-075` |
| Medidas de rendimiento solo en la máquina de desarrollo; KPI-04 medido bajo `node` | RNF-001 y KPI-04 no están verificados en el entorno de validación | `Q-040`, `Q-069`, `Q-071` |
| Lo que la ejecución de `T-010` deja abierto | Cobertura de `scripts/`, reglas reescritas, huellas sin quien las actualice, excepción de H-23 | `Q-076` … `Q-079`; antes, `Q-047` y `Q-049` |
| Lo que `T-012` deja abierto: el ancla `#identificacio`, la batería sin el motor en marcha, el código que no se ejecuta y la carga sin tiempo máximo; el contorno del foco | `T-012` está ejecutada; sus decisiones esperan | `Q-059`, `Q-060`, `Q-080` … `Q-083`; `Q-061` |
| Con contraseña, ningún criterio ni prueba automática exige que el circuito funcione. **Del responsable** | El defecto de `T-014` llegó a la UAT; su verificación en `T-I01-06` queda sin criterio | `Q-161` |
| Dos comportamientos del motor que las pruebas de `T-008` fijan o dejan sin fijar | Posibles defectos del motor, que no se toca | `Q-050`, `Q-051` |
| La base re-sincronizada ya recoge casi todo lo construido y está sin auditar | El diseño del incremento describe lo construido y marca qué recoge ya la base y qué no | `diseno_tecnico.md` §1.4; `Q-062`; texto de `PET-408`, `Q-084` |
| Nada se ha ejecutado en GitHub ni en Python 3.9 | Los flujos corregidos por `T-010` y el paso de `T-005` están sin verificar | `Q-044` |
| La petición se editó después de creada para listar las tareas, también al añadir `T-013` | Contradicción entre dos reglas de `AGENTS.md` | `Q-058` |
| Riesgos R-014 … R-019 | Citados como «riesgo propuesto» | `T-F07-03` |

Restos que este plan ve y no puede corregir, porque están en ficheros que no son suyos (la corrección de los ficheros de tareas ejecutadas es `Q-160`); van al log de esta ejecución y a la limpieza `T-I01-05`: el comentario de `depende_de` de `T-I01-05`, que sigue diciendo «las ocho»; las citas «§4» de `T-009` y `T-010` a un dictamen cuyos hallazgos se enumeran en su §6 (en su §4 se comentan algunos); la tabla de comportamientos de `T-003` (§2.1); el rótulo de «cambio sensible (registros y datos del expediente)» de plantilla de `T-011` y `T-013`; y en la petición `P-001`, que no se edita, el encabezado de `T-012` … `T-014` («a partir de la auditoría `T-I01-04`», cuando `T-012` y `T-014` salen de logs) y la cita «§4» del dictamen de la fase 4 (`P-001:54`), que es imprecisa por la misma razón.

## 7. Historial: tareas añadidas después del primer plan

El primer plan (2026-12-14, 22:29, con el repositorio en `552385d`) tenía ocho tareas. Las nueve siguientes se crearon después. En la primera versión figuraban en un añadido al final; desde la segunda están integradas en §1 a §5, y aquí queda solo de dónde salió cada una.

| Tarea | Creada en | Nace de | Hallazgos que recoge |
|---|---|---|---|
| `T-009` | `ba74abb` (22:39) | Auditoría de la fase 4, `docs/auditorias/T-F04-07.md` §6 | H-04, H-14, H-15, H-16, H-21 |
| `T-010` | `ba74abb` (22:39) | Auditoría de la fase 4, `docs/auditorias/T-F04-07.md` §6 | H-06, H-07, H-11, H-12, H-18, H-19, H-23, H-24 |
| `T-011` | `e4744fd` (23:07) | Auditoría de este diseño y plan, `docs/auditorias/T-I01-04.md` §6 | H-04 de ese dictamen (`Q-052`) |
| `T-012` | `aa306fe` (23:20) | Log de `T-006` (`docs/logs/T-006_20261214-2315.md` §7) | Incumplimiento conocido de RNF-006 (`Q-059`, `Q-060`) |
| `T-013` | `f98c7c1` (23:35) | Medidas de `T-007` (`docs/logs/T-007_20261214-2332.md`) | Sus hallazgos 1 y 2 (`Q-068`, `Q-070`) |
| `T-014` | `8ee2b73` (00:20 del 2026-12-15, el mismo commit que su prueba en rojo) | Aviso del log de `T-F06-06` (`docs/logs/T-F06-06_20261214-2347.md`), confirmado en un navegador real | El motor no se cargaba con contraseña (RF-026, RF-028; `Q-161`) |
| `T-015` | `30780e3` (01:01 del 2026-12-15) | `FAIL` propuesto por `T-I01-08` para las guías del producto (`docs/generada/incrementos/I01/documentacion.md`) y `Q-159` | Las guías no dicen lo que añadió I01 y `portal/README.md:107` afirma algo falso (RF-028 … RF-031, CA-028) |
| `T-016` | `14de60a` (01:53 del 2026-12-15) | La limpieza `T-F05-01` (`docs/generada/informe_limpieza.md:92`, `Q-101`) y el registro de defectos (`DEF-131`) | La página del expediente sintético llama «prototip» a la aplicación (RF-024, CA-024) |
| `T-017` | `20c027c` (02:34 del 2026-12-15) | Hallazgo N-13 de `docs/auditorias/T-F06-07.md @ 89772cc` (repetición acotada de la auditoría de tests): `AGENTS.md` §17 también excluye «demostración» | El expediente de ejemplo se llama «demostració» en el caso sintético y en el aviso de la página (RF-024, CA-024) |

Las nueve están en el `depende_de` de la limpieza del incremento (`T-I01-05`) y en la lista de la petición `P-001` §4. Cada vez que se añade una tarea, `T-I01-04` tiene que repetirse (`AGENTS.md` §4): desde su primer dictamen (`a9442c3`, 23:06) se han añadido siete (`T-011`, `T-012`, `T-013`, `T-014`, `T-015`, `T-016`, `T-017`); su repetición, sobre `5c089f8`, cuenta las catorce primeras y ni `T-015`, `T-016` ni `T-017`: la que siga a esta versión tiene que contarlas.
