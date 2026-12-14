# Plan de implementación

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Segunda versión, cerrada el 2026-12-15: responde al dictamen `docs/auditorias/T-I01-04.md` (propuesto `CONDITIONAL`) y tiene que volver a pasar esa auditoría (su condición C-4).
> **Lo escribe:** `T-I01-03` (petición `P-001`). Es acumulado: cada incremento añade aquí sus tareas.
> **Fuentes:** `docs/specs/mapa_incrementos.md`, `docs/specs/incrementos/I01/` (alcance, diseño funcional y técnico), los ficheros de las tareas en `tareas/`, sus logs en `docs/logs/`, los dictámenes `docs/auditorias/T-I01-04.md` y `docs/auditorias/T-F04-07.md`, y `docs/RESUMEN_PROYECTO.md` v0.3 (borrador; la puerta 1 no está superada).
> **Fecha de los datos:** el estado del tablero y de las tareas es el del commit `75224f2`, del 2026-12-14 a las 23:46; las citas `ruta:líneas` son del commit `aa306fe`, salvo que digan otro.
> **Qué es ya este plan:** doce de las trece tareas están ejecutadas. Lo que sigue describe, para ellas, lo que se hizo y en qué orden, y solo para `T-012` lo que queda por hacer. Nada está aprobado.

## 1. Incrementos

| Incremento | Nombre | Requisitos | Tareas de implementación | Estado |
|---|---|---|---|---|
| I01 | Regularización de la base heredada y carencias frente a Kodex | RF-001 … RF-031 (`docs/specs/mapa_incrementos.md` §2) | `T-001` … `T-013`: ocho del primer plan y cinco de corrección | Abierto. Doce tareas ejecutadas y en `tareas/revision/`, una en curso. Diseño y plan auditados una vez (`CONDITIONAL`) y corregidos en esta versión, sin volver a auditar |

No hay más incrementos en el mapa (`docs/specs/mapa_incrementos.md` §2). El mapa nombra solo `T-001` … `T-008` y su auditoría propone `REJECTED` (`docs/auditorias/T-F03-02.md` §9): si el mapa cambia al corregirse, este plan se revisa.

## 2. Tareas de I01

Las trece tienen su fichero en `tareas/`, con la plantilla `docs/prompts/TAREA.md`, `peticion: P-001` e `incremento: "01"`. El diseño de cada una está en `docs/specs/incrementos/I01/diseno_tecnico.md` §5 (un apartado por tarea, de §5.1 a §5.13).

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

Los controles son aquellos a los que la tarea contribuye. Los cierran las tareas del cierre de producto que indica `docs/CHECKLIST_TECNICO.md`, no estas.

**No son tareas de I01:** el log estructurado, la correlación, los códigos de error y la salud ampliada. Los construye la tarea base `T-F04-03` (`docs/specs/incrementos/I01/alcance.md` §1 y §3). `T-009` corrige en ellos lo que la auditoría de la fase 4 encontró.

**Si alguna tarea cambia una decisión base:** se propone que ninguna (`diseno_tecnico.md` §1.3). Lo decide el responsable: `Q-054`, que nombra `T-009` y `T-010`, y la pregunta propuesta `Q-085` para `T-011`, `T-012` y `T-013`.

### 2.1. Estado real de cada tarea

Estado en `75224f2`. «Rojo → verde» son los commits de las pruebas y del código; el log de cada tarea da la evidencia por comportamiento.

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
| `T-012` | En curso: en `tareas/pendientes/`, sin commits | — | — | — |

Tres precisiones sobre lo que la versión anterior de este plan decía:

- **`T-003` está hecha entera.** La versión anterior decía que faltaban el tiempo máximo y el origen: estaban hechos en `18c153e` y `645d45e`. `tests/test_limits.py` tenía 17 pruebas al acabar `T-003`, 21 tras `T-011` (`aa306fe`) y 27 tras `T-013` (`f75e6c3`).
- **La tabla de comportamientos del fichero de `T-003` se quedó en 13 filas,** dos de ellas con nombres de prueba que no existen. Es el fichero de una tarea ejecutada y este plan no lo edita: la relación real de pruebas está en `diseno_tecnico.md` §5.3.
- **Lo que `T-003` construyó como tiempo máximo era un tiempo por lectura;** el tope para la petición entera lo construyó `T-011` (`diseno_tecnico.md` §5.11). Cuál de las dos lecturas quiere el responsable sigue abierto: `Q-052`.

Ninguna de las trece cumple su apartado «Antes de empezar»: la puerta 1 no está superada y `T-I01-04` no está en `tareas/terminadas/`. Las doce ejecutadas se hicieron por la decisión de ritmo del responsable (`docs/peticiones/P-001_20261214-2108.md` §6, «Todo seguido, apruebo al final»); si esa decisión cubre escribir código antes de la auditoría es `Q-027`.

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
| `T-012` | Sin ejecutar. Sus filas 1 y 2 tendrán rojo real; la 3, solo si encuentra algo; la 4 es la prueba de detección |

El detalle, caso por caso, está en `diseno_tecnico.md` §5.14.

## 3. Orden y dependencias

```mermaid
flowchart TD
    A[T-I01-04 · auditoría de diseño y plan] --> T1[T-001 · métricas]
    A --> T6[T-006 · accesibilidad del HTML]
    A --> T8[T-008 · cobertura M11 y M12]
    A --> T10[T-010 · puerta de calidad y CI]
    T1 --> T2[T-002 · auditoría de acciones]
    T1 --> T5[T-005 · prueba de humo]
    T2 --> T3[T-003 · límite de peticiones]
    T3 --> T4[T-004 · copia y restauración]
    T3 --> T7[T-007 · rendimiento y concurrencia]
    T3 --> T9[T-009 · endurecimiento del servidor]
    T9 --> T11[T-011 · tope total de la petición]
    T6 --> T12[T-012 · accesibilidad del JavaScript]
    T7 & T10 & T11 --> T13[T-013 · cola de escucha y límite configurable]
    T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10 & T11 & T12 & T13 --> L[T-I01-05 · limpieza]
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
| `T-006`, `T-008`, `T-010` | No dependen de otras tareas de implementación: una toca páginas y su test; otra, dos ficheros de pruebas; la tercera, la puerta de calidad y el CI |

**Sin ciclos.** Comprobado con un guion sobre el campo `depende_de` de las 71 tareas del tablero en `75224f2` (42 en `tareas/pendientes/`, 29 en `tareas/revision/`, ninguna en `tareas/terminadas/`): existe un orden que las respeta todas y ninguna dependencia apunta a una tarea que no exista. `T-I01-05` depende de `T-I01-04` y de las trece.

**Orden en que se ejecutaron,** por la hora de sus commits del 2026-12-14: `T-001` (22:03) → `T-002` (22:12) → `T-003` (22:23) → `T-008` (22:44) → `T-009` (22:48) → `T-011` (23:12) → `T-006` (23:19) → `T-005` (23:27) → `T-007` (23:33) → `T-004` (23:35) → `T-010` (23:38) → `T-013` (23:40) → `T-005`, segunda ejecución (23:46). Queda `T-012`. Varias se trabajaron a la vez, por agentes distintos, y sus commits entraron uno detrás de otro en la única rama, `kodex/arranque-y-cierre`. El orden respeta todas las dependencias declaradas entre tareas de implementación.

**Por qué ese orden reduce el riesgo:** primero lo que cambia el servidor (lo más delicado, y lo que las demás necesitan), con la batería entera entre una tarea y la siguiente; después las órdenes, que no cambian el servidor; las tareas de pruebas y la del CI no cambian el producto.

## 4. Ficheros que toca cada tarea

### 4.1. Ficheros compartidos y orden seguido

La versión anterior de este plan decía que `T-010` no compartía ningún fichero con las demás, y que el ayudante de pruebas era el único fichero común. No es así. Esta es la tabla real, sacada con un guion del apartado «Alcance» de las trece tareas y del historial de cada fichero:

| Fichero | Tareas que pueden tocarlo | Quién lo ha tocado, en orden | ¿Dependencia declarada entre ellas? |
|---|---|---|---|
| `portal/serveix.py` | `T-001`, `T-002`, `T-003`, `T-009`, `T-011`, `T-013` | `77d3cf3` (`T-001`) → `9bdff5a` (`T-002`) → `552385d`, `645d45e` (`T-003`) → `037db92` (`T-009`) → `9efc532` (`T-011`) → `f75e6c3` (`T-013`) | Sí, en cadena |
| `tests/test_metriques.py` | `T-001`, `T-002`, `T-003`, `T-009` | `c5676e1` (`T-001`) → `b1fc5e9` (`T-002`) → `552385d` (`T-003`). `T-009` no lo tocó | Sí, en cadena |
| `tests/test_limits.py` | `T-003`, `T-011`, `T-013` | `32c80e5`, `18c153e` (`T-003`) → `e42b1b0` (`T-011`) → `fc1e5fa` (`T-013`) | Sí, en cadena |
| `portal/README.md` | `T-009`, `T-013` | `037db92` (`T-009`) → `f75e6c3` (`T-013`) | Sí (`T-013` → `T-011` → `T-009`) |
| `.env.example` | `T-010`, `T-013` | `a415f0d` (`T-010`) → `f75e6c3` (`T-013`) | Sí |
| `tests/test_accessibilitat.py` y las páginas (`motor/index.html`, `revisor/index.html`, `formulari/index.html`, `pipeline/index.html`, `demo/index.html`) | `T-006`, `T-012` | `a1461b6`, `c67b045` (`T-006`). `T-012`, en curso | Sí |
| **`tests/servidor_de_prova.py`** | `T-001`, `T-003`, `T-004`, `T-005`, `T-007`, `T-009` | `c5676e1` (`T-001`) → `18c153e` (`T-003`). Las otras cuatro no lo tocaron | **No en siete parejas:** `T-003`–`T-005`, `T-004`–`T-005`, `T-004`–`T-007`, `T-004`–`T-009`, `T-005`–`T-007`, `T-005`–`T-009`, `T-007`–`T-009` |
| **`tests/test_desplegament.py`** | `T-003`, `T-009`, `T-010` | `552385d` (`T-003`) → `e560ac7` (`T-010`). `T-009` no lo tocó | **No en dos parejas:** `T-003`–`T-010`, `T-009`–`T-010` |
| **`tests/test_workflows.py`** | `T-010` | `e560ac7` (`T-010`) → `b3c48fa` (`T-005`, segunda ejecución) | **No.** El fichero no está en lo que `T-005` puede modificar |
| **`.github/workflows/qualitat.yml`** | `T-010` | `a415f0d` (`T-010`) → `39e4636` (`T-005`, segunda ejecución) | **No.** El fichero de `T-005` excluye `.github/workflows/` |

Lo que resulta:

- **Nueve parejas de tareas pueden modificar el mismo fichero sin dependencia declarada** (las siete y las dos de la tabla): es el hallazgo H-02 del dictamen, y sigue siendo cierto en los ficheros de las tareas, que este plan no puede editar.
- **En la práctica no hubo dos tareas escribiendo el mismo fichero a la vez.** De las seis que podían tocar `tests/servidor_de_prova.py` lo tocaron dos, que dependen una de otra. `tests/test_desplegament.py` lo tocaron `T-003` y, más de una hora después, `T-010`. Todos los commits entraron uno detrás de otro en una sola rama.
- **Hay un caso que el dictamen no vio, porque es posterior:** la segunda ejecución de `T-005` tocó dos ficheros de `T-010`, minutos después de ella, y esos ficheros no están en el alcance de `T-005`. Su log lo presenta como una continuación de la petición. Que una tarea se amplíe así sin cambiar su fichero es una decisión del responsable: pregunta propuesta `Q-087`. Lo mismo, en pequeño, con `docs/generada/sbom.json` en el commit de `T-010` (§4.2).
- **Regla que se ha seguido y se propone para `T-012` y para lo que venga:** una sola rama; por cada fichero, una tarea detrás de otra; quien llega después parte del commit de quien llegó antes y ejecuta la batería entera.

Cómo se cierra: o se declaran las dependencias que faltan en los ficheros de las tareas (con las nueve parejas ya ejecutadas, sería dejar constancia, no ordenar nada), o se quita `tests/servidor_de_prova.py` del alcance de quien no lo necesitó (`T-004`, `T-005`, `T-007`, `T-009`), o se acepta como excepción escrita. Lo decide el responsable: `Q-053`. Este plan no elige.

### 4.2. Matriz de ficheros

Según el apartado «Alcance» de cada tarea. `x`: lo ha modificado o creado. `p`: podía y no le hizo falta, o puede y está en curso. `!`: lo ha modificado sin tenerlo en su alcance.

| Fichero | 001 | 002 | 003 | 004 | 005 | 006 | 007 | 008 | 009 | 010 | 011 | 012 | 013 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `portal/serveix.py` | x | x | x | | | | | | x | | x | | x |
| `portal/auditoria.py` (nuevo) | | x | | | | | | | | | | | |
| `portal/copia.py` (nuevo) | | | | x | | | | | | | | | |
| `portal/fum.py` (nuevo) | | | | | x | | | | | | | | |
| `portal/README.md` | | | | | | | | | x | | | | x |
| `tests/servidor_de_prova.py` | x | | x | p | p | | p | | p | | | | |
| `tests/test_metriques.py` | x | x | x | | | | | | p | | | | |
| `tests/test_auditoria.py` (nuevo) | | x | | | | | | | | | | | |
| `tests/test_limits.py` (nuevo) | | | x | | | | | | | | x | | x |
| `tests/test_desplegament.py` | | | x | | | | | | p | x | | | |
| `tests/test_observabilitat.py` | | | | | | | | | x | | | | |
| `tests/test_copia.py` (nuevo) | | | | x | | | | | | | | | |
| `tests/test_fum.py` (nuevo) | | | | | x | | | | | | | | |
| `tests/test_accessibilitat.py` (nuevo) | | | | | | x | | | | | | p | |
| `motor/index.html`, `revisor/index.html` | | | | | | x | | | | | | p | |
| `formulari/index.html`, `pipeline/index.html`, `demo/index.html` | | | | | | p | | | | | | p | |
| `index.html`, `portal/circuit-sense-motor.html`, `marca/clinic.css` | | | | | | p | | | | | | | |
| `motor/pont.js`; un fichero de apoyo en `tests/` | | | | | | | | | | | | p | |
| `tests/performance/carrega.py` (nuevo) | | | | | | | x | | | | | | |
| `tests/test_m11.py`, `tests/test_m12.py` | | | | | | | | x | | | | | |
| `scripts/qualitat.py`, `scripts/sbom.py`, `pyproject.toml`, `docs/generada/reglas_desarrollo.md` | | | | | | | | | | x | | | |
| `tests/test_qualitat.py`, `tests/test_sbom.py` (nuevos) | | | | | | | | | | x | | | |
| `tests/test_workflows.py` | | | | | ! | | | | | x | | | |
| `.github/workflows/` (`codeql.yml`, `portal.yml`, `qualitat.yml`, `tests.yml`) | | | | | ! | | | | | x | | | |
| `.env.example` | | | | | | | | | | x | | | x |

Ninguna tarea toca `motor_cedial/` (ADR-004) ni `railpack.json`. `.github/workflows/` ya no queda fuera del incremento: lo cambia `T-010`, que es una tarea de corrección de la configuración del CI, y `T-005` en su segunda ejecución (solo `qualitat.yml`). El commit de `T-010` lleva además `docs/generada/sbom.json`, regenerado, que no estaba en la lista de la tarea (lo dice su log).

## 5. Matrices

### 5.1. Requisitos funcionales y criterios de aceptación

| RF | CA | Forma en I01 | Tarea |
|---|---|---|---|
| RF-001 … RF-011, RF-014 … RF-019 | CA-001 … CA-011, CA-014 … CA-019 | Verificar lo heredado | `T-I01-06` |
| RF-012, RF-013 | CA-012, CA-013 | Verificar, y completar las pruebas | `T-008`, `T-I01-06` |
| RF-020 | CA-020 | Verificar | `T-I01-06` |
| RF-021, RF-022, RF-023 | CA-021, CA-022, CA-023 | Verificar; accesibilidad | `T-I01-06`, `T-006`, `T-012` |
| RF-024, RF-025 | CA-024, CA-025 | Verificar | `T-I01-06` (`T-006` usa la lista de páginas de RF-024) |
| RF-026 | CA-026 | Verificar; tiempo del expediente completo | `T-I01-06`, `T-007`, `T-006` |
| RF-027 | CA-027 | Verificar; concurrencia | `T-I01-06`, `T-007` |
| RF-028 | CA-028 | Verificar; corregir la salud | `T-I01-06`; corrección: `T-009` |
| RF-029 | CA-029 | Construir las métricas y la auditoría; corregir las entradas mal formadas y los campos del log | `T-001`, `T-002`; corrección: `T-009` (el log, la correlación y los códigos: base, `T-F04-03`) |
| RF-030 | CA-030 | Construir | `T-004` |
| RF-031 | CA-031 | Construir | `T-005` |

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

Todas las preguntas `Q-0nn` están registradas en `docs/PREGUNTAS.md`, `ABIERTA` (hasta `Q-079` en `75224f2`). Las que se escriben `Q-nueva-…` son las que proponen esta ejecución y la del diseño; están en sus logs, §7, hasta que quien lanzó las tareas las registre. Solo una pregunta `ABIERTA` de ese registro bloquea una tarea (`AGENTS.md` §4).

| Pendiente | Efecto | Dónde está |
|---|---|---|
| La puerta 1 del resumen no está superada, y `T-I01-04` no está terminada | Ninguna tarea cumple su apartado «Antes de empezar» | `docs/RESUMEN_PROYECTO.md` §17; decisión del responsable en `P-001` §6; `Q-027` |
| Esta versión del diseño y del plan no está auditada | `T-I01-04` se repite sobre el commit que la recoja (`AGENTS.md` §4; condición C-4 del dictamen) | Repetición de `T-I01-04` |
| Nueve parejas de tareas comparten fichero sin dependencia declarada, y `T-005` tocó dos ficheros fuera de su alcance | No ha causado ningún conflicto; queda sin declarar | `Q-053`; `Q-087` (§4.1) |
| Si las tareas de corrección cambian una decisión base | Si alguna la cambia: ADR o enmienda de la spec, e invalidación | `Q-054`; `Q-085` |
| El límite de peticiones no tiene RF, RNF ni CA en el resumen | `T-003`, `T-011` y `T-013` no pueden citar un criterio de aceptación del resumen; bloquea su aprobación, no su ejecución | `Q-026`, `Q-042` |
| De dónde se toma la dirección del cliente, y si puede guardarse | Detrás de un proxy, el límite es común a todos: cuatro evaluaciones completas en un minuto lo superan | `Q-022`; subir el límite en el despliegue, `Q-070`; que el servicio diga qué límite tiene, `Q-086` |
| El bloqueo deja pasar la credencial correcta | No frena un ataque de fuerza bruta: solo lo hace más lento | `Q-023` |
| El tiempo máximo: tope total (construido) o tiempo de inactividad | Si se prefiere la inactividad, se deshace `T-011` | `Q-052` |
| El cuerpo se lee antes de comprobar la credencial | Sin tarea | `Q-056` |
| Qué evidencia se acepta cuando una prueba describe código que ya existe | Afecta al cierre de `T-006`, `T-007`, `T-008` y `T-010`, y a pruebas sueltas de otras | `Q-055` (§2.2) |
| El fichero que usa la prueba de humo con `--escriu` es un fichero del producto | Avisos falsos, fallos falsos o una escritura que no se prueba | `Q-057`, `Q-066` |
| Lo que cada ejecución decidió donde el diseño callaba | Puede cambiar el comportamiento de `portal/copia.py` y `portal/fum.py` | `Q-065`, `Q-067`, `Q-072` … `Q-075` |
| Medidas de rendimiento solo en la máquina de desarrollo; KPI-04 medido bajo `node` | RNF-001 y KPI-04 no están verificados en el entorno de validación | `Q-040`, `Q-069`, `Q-071` |
| Lo que la ejecución de `T-010` deja abierto | Cobertura de `scripts/`, reglas reescritas, huellas sin quien las actualice, excepción de H-23 | `Q-076` … `Q-079`; antes, `Q-047` y `Q-049` |
| Los controles que crea el JavaScript | `T-012`, en curso | `Q-059`, `Q-060`; el contorno del foco, `Q-061` |
| Dos comportamientos del motor que las pruebas de `T-008` fijan o dejan sin fijar | Posibles defectos del motor, que no se toca | `Q-050`, `Q-051` |
| La base no recoge varias cosas construidas, y su auditoría propone `REJECTED` | El diseño del incremento describe lo construido y lista las diferencias | `diseno_tecnico.md` §1.4; `Q-062`; texto de `PET-408`, `Q-084` |
| Nada se ha ejecutado en GitHub ni en Python 3.9 | Los flujos corregidos por `T-010` y el paso de `T-005` están sin verificar | `Q-044` |
| La petición se editó después de creada para listar las tareas, también al añadir `T-013` | Contradicción entre dos reglas de `AGENTS.md` | `Q-058` |
| Riesgos R-014 … R-019 | Citados como «riesgo propuesto» | `T-F07-03` |

Restos que este plan ve y no puede corregir, porque están en ficheros que no son suyos; van al log de esta ejecución y a la limpieza `T-I01-05`: el comentario de `depende_de` de `T-I01-05`, que sigue diciendo «las ocho»; las citas «§4» de `T-009` y `T-010` a un dictamen cuyos hallazgos están en su §6; y la tabla de comportamientos de `T-003` (§2.1).

## 7. Historial: tareas añadidas después del primer plan

El primer plan (2026-12-14, 22:29, con el repositorio en `552385d`) tenía ocho tareas. Las cinco siguientes se crearon después. En la primera versión figuraban en un añadido al final; desde esta versión están integradas en §1 a §5, y aquí queda solo de dónde salió cada una.

| Tarea | Creada en | Nace de | Hallazgos que recoge |
|---|---|---|---|
| `T-009` | `ba74abb` (22:39) | Auditoría de la fase 4, `docs/auditorias/T-F04-07.md` §6 | H-04, H-14, H-15, H-16, H-21 |
| `T-010` | `ba74abb` (22:39) | Auditoría de la fase 4, `docs/auditorias/T-F04-07.md` §6 | H-06, H-07, H-11, H-12, H-18, H-19, H-23, H-24 |
| `T-011` | `e4744fd` (23:07) | Auditoría de este diseño y plan, `docs/auditorias/T-I01-04.md` §6 | H-04 de ese dictamen (`Q-052`) |
| `T-012` | `aa306fe` (23:20) | Log de `T-006` (`docs/logs/T-006_20261214-2315.md` §7) | Incumplimiento conocido de RNF-006 (`Q-059`, `Q-060`) |
| `T-013` | `f98c7c1` (23:35) | Medidas de `T-007` (`docs/logs/T-007_20261214-2332.md`) | Sus hallazgos 1 y 2 (`Q-068`, `Q-070`) |

Las cinco están en el `depende_de` de la limpieza del incremento (`T-I01-05`) y en la lista de la petición `P-001` §4. Cada vez que se añade una tarea, `T-I01-04` tiene que repetirse (`AGENTS.md` §4): desde su dictamen se han añadido tres (`T-011`, `T-012`, `T-013`).

## 8. Nota de integración (2026-12-15)

Añadida por quien integró la segunda ejecución de `T-I01-03`, después de cerrarla:

| Tarea | Qué pasó | Commits | Log |
|---|---|---|---|
| `T-012` | Ejecutada (estaba en curso al escribir este plan) | `916ce60` → `7f20de0`; a revisión en `ac79b53` | `docs/logs/T-012_20261214-2359.md` |
| `T-014` | **Nueva tarea de corrección:** el motor no se cargaba en el navegador cuando el servicio pide contraseña (aviso del log de `T-F06-06`, confirmado en un navegador real). Depende de `T-I01-04`; ficheros `motor/treballador.mjs`, `motor/index.html`, `tests/test_motor_navegador.py`, que ninguna otra tarea del incremento toca | `8ee2b73` → `5d5d973` | `docs/logs/T-014_20261215-0023.md` |

El incremento tiene **catorce** tareas de implementación; `T-014` está en el `depende_de` de `T-I01-05` y en `P-001` §4.

