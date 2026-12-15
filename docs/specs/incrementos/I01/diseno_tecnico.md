# Incremento I01 — Diseño técnico

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-I01-02`, petición `P-001`). Sexta versión, cerrada el 2026-12-15: incluye `T-017` (§5.18, con código: el expediente de ejemplo ya no se llama «demostració»; creada en `20c027c`, rojo `3a86318`, verde `ad6c3bd`), con dos parejas nuevas de tareas sin dependencia, y el último cambio de código pasa a ser `ad6c3bd`. La quinta versión incluyó `T-016` (§5.17, con código: el texto de una nota de la página del expediente sintético) y su efecto en el cierre (el último cambio de código es `a077c62`). La cuarta versión respondió a la tercera auditoría de `T-I01-04`, `docs/auditorias/T-I01-04.md @ 42f4619` (propuesto `CONDITIONAL`, hallazgos H-20 … H-26): §1.3 y §1.4 rehechos contra la base re-sincronizada (H-20), la batería de `T-I01-05` citada (H-22), `Q-172`/`Q-173` registradas (H-23) y las citas de `reglas_desarrollo.md` con su commit (H-24). La tercera versión (H-14 … H-19) integró `T-012` como ejecutada y `T-014` con su apartado propio (§5.15); la segunda, las tareas de corrección. Tiene que volver a pasar la auditoría (su condición C-5). Incluye `T-015` (creada en `30780e3`, después de `fe588de`) con su apartado (§5.16), y absorbe las dos notas de integración que el coordinador añadió a la segunda versión (H-18): ya no existen como notas, su contenido está en §1.2, §5.12, §5.15 y §5.16. `T-016` (creada en `14de60a`, ejecutada en `908cf97` y `a077c62`) se recoge en §1.2, §1.3, §2, §5.17, §8 y §9; `T-017` (creada en `20c027c`, ejecutada en `3a86318` y `ad6c3bd`), en §1.2, §1.3, §2, §5.18, §8 y §9.
> **Alcance:** `docs/specs/incrementos/I01/alcance.md`. **Diseño funcional:** `docs/specs/incrementos/I01/diseno_funcional.md`.
> **Base que sigue:** `docs/specs/arquitectura.md`, `modelo_datos.md`, `api/`, `seguridad/modelo_amenazas.md`, `observabilidad.md`, `estrategia_testing.md` y ADR-001 … ADR-010. La base se re-sincronizó con el código de `5c089f8` en `e8d12cc` (`T-F02-01`, segunda ejecución) y el mapa en `b1ab940` (`T-F03-01`), ambos a las 01:16 del 2026-12-15 (el mapa, otra vez en `be61e46`, a las 01:59, para recoger `T-016`, y en `34badd5`, a las 02:39, para `T-017`), y **esa base no está auditada**: la repetición de `T-F02-02` (`docs/auditorias/T-F02-02.md`) está en curso, y la anterior proponía `REJECTED` sobre una versión que ya no existe (`Q-062`). Si la base cambia al corregirse, este diseño se revisa (§1.4).
> **Citas:** toda cita `ruta:líneas` es del commit `aa306fe`, salvo que diga otro; las de la base (`docs/specs/`) de §1.3, §1.4 y §1.5, y las del mapa, son de `42f4619`. Comprobadas con un guion el 2026-12-15, leyendo el contenido de las citas nuevas y no solo que la línea exista.
> **Estado de las tareas:** el del commit `cb8f2fa` (`HEAD` al empezar esta versión; en la quinta, `6ffd07e`; en la cuarta, `42f4619`; las catorce primeras, medidas en `fe588de`; `T-015`, en `cfb7982`; `T-016`, en `a077c62`, creada después de ese commit): las dieciséis ejecutadas y en `tareas/revision/`, ninguna aprobada (§1.2).

## 1. Punto de partida

### 1.1. Lo que hay en el servidor

En `aa306fe` el servidor tiene la base que construyó `T-F04-03` y lo que han añadido cinco tareas de este incremento (`T-001`, `T-002`, `T-003`, `T-009` y `T-011`):

| Pieza | Dónde | Tarea |
|---|---|---|
| Catálogo de errores: código → estado y nivel | `ERRORS`, `portal/serveix.py:170-191` | `T-F04-03`. `MTR-405`: `T-001`. `AUD-500`: `T-002`. `LIM-429` y `PET-408`: `T-003` |
| Códigos que no viajan en ninguna respuesta | `ENG-001` (`portal/serveix.py:193`) y `REG-001` (`portal/serveix.py:195`) | `T-F04-03`. `REG-001`: `T-002` |
| Log: una línea JSON por hecho; lo que no se puede escribir en él sale por la salida de errores | `Registre`, `portal/serveix.py:280-347` | `T-F04-03`, `T-002` |
| Identificadores de la petición | `portal/serveix.py:783`, `:808-814` | `T-F04-03` |
| Anotación de cada respuesta, ya enviada | `Peticio.anota`, `portal/serveix.py:859-898` | `T-F04-03`, `T-001`, `T-002`, `T-009` |
| Salud: mira las carpetas y prueba a escribir en ellas | `Magatzem.disponible`, `portal/serveix.py:562-583`; `Peticio.salut`, `:1002-1007` | `T-F04-03`, `T-009` |
| Contadores y su publicación | `Metriques`, `portal/serveix.py:395-524`; `Peticio.publica_metriques`, `:996-1000` | `T-001`, `T-002`, `T-003` |
| Qué es una autenticación fallida: una credencial enviada que no es la esperada; pedir sin credencial no lo es | `Peticio.autoritzada`, `portal/serveix.py:983-994` | `T-F04-03` |
| Auditoría encadenada de las acciones sensibles | `portal/auditoria.py`; `Peticio.audita`, `portal/serveix.py:936-955` | `T-002` |
| Límite por dirección de cliente | `Limit`, `portal/serveix.py:350-392` | `T-003` |
| Tiempo máximo para recibir una petición | `Entrada`, `portal/serveix.py:720-747`; `Peticio.setup`, `:767-773` | `T-003`, `T-011` |

**El log, la correlación, los códigos de error y la salud no son tareas de este incremento:** son de la base (`T-F04-03`). I01 construye sobre ellos y, con `T-009`, corrige tres defectos que la auditoría de la fase 4 encontró en ellos (§5.9).

Después de `aa306fe`, `T-013` cambió dos cosas más del servidor: la cola de escucha y que el límite de escrituras se pueda fijar al desplegar (§5.13, citado en `f75e6c3`). Las líneas de `portal/serveix.py` que se citan en el resto del documento son las de `aa306fe`: en el árbol actual están desplazadas.

### 1.2. Estado de las diecisiete tareas

El incremento tiene diecisiete tareas de implementación: las ocho del primer plan (`T-001` … `T-008`) y nueve de corrección creadas después (`T-009` … `T-017`), cada una con su apartado en §5 (de §5.1 a §5.13, `T-014` en §5.15, `T-015` en §5.16, `T-016` en §5.17 y `T-017` en §5.18; §5.14 es la evidencia de las pruebas sin rojo).

| Tarea | Estado en `cb8f2fa` | Commits (pruebas → código) | Log |
|---|---|---|---|
| `T-001` | Ejecutada, en `tareas/revision/` | `c5676e1` → `77d3cf3` | `docs/logs/T-001_20261214-2257.md` |
| `T-002` | Ejecutada, en `tareas/revision/` | `b1fc5e9` → `9bdff5a` | `docs/logs/T-002_20261214-2257.md` |
| `T-003` | Ejecutada, en `tareas/revision/` | `32c80e5` → `552385d`, y `18c153e` → `645d45e` | `docs/logs/T-003_20261214-2257.md` |
| `T-008` | Ejecutada, en `tareas/revision/` | `2b15109` (solo pruebas) | `docs/logs/T-008_20261214-2258.md` |
| `T-009` | Ejecutada, en `tareas/revision/` | `334b08e` → `037db92` | `docs/logs/T-009_20261214-2257.md` |
| `T-011` | Ejecutada, en `tareas/revision/` | `e42b1b0` → `9efc532` | `docs/logs/T-011_20261214-2318.md` |
| `T-006` | Ejecutada, en `tareas/revision/` | `a1461b6` → `c67b045` | `docs/logs/T-006_20261214-2315.md` |
| `T-005` | Ejecutada después de `aa306fe`, dos veces; en `tareas/revision/` | `68103c6` → `dc402cd`; el paso del CI, `b3c48fa` → `39e4636` | `docs/logs/T-005_20261214-2326.md`, `docs/logs/T-005_20261214-2346.md` |
| `T-007` | Ejecutada después de `aa306fe`; en `tareas/revision/` | `22e91a9` → `b70896c` | `docs/logs/T-007_20261214-2332.md` |
| `T-004` | Ejecutada después de `aa306fe`; en `tareas/revision/` | `b49fd32` → `7b63a07` | `docs/logs/T-004_20261214-2333.md` |
| `T-010` | Ejecutada después de `aa306fe`; en `tareas/revision/` | `e560ac7` → `a415f0d` | `docs/logs/T-010_20261214-2337.md` |
| `T-013` | Creada (`f98c7c1`) y ejecutada después de `aa306fe`; en `tareas/revision/` | `fc1e5fa` → `f75e6c3` | `docs/logs/T-013_20261214-2345.md` |
| `T-012` | Ejecutada después de `aa306fe`; en `tareas/revision/` desde `ac79b53` | `916ce60` → `7f20de0` | `docs/logs/T-012_20261214-2359.md` |
| `T-014` | Creada (`8ee2b73`, con su prueba en rojo) y ejecutada después de `aa306fe`; en `tareas/revision/` desde `521a045` | `8ee2b73` → `5d5d973` | `docs/logs/T-014_20261215-0023.md` |
| `T-015` | Creada (`30780e3`, 01:01) y ejecutada después de `aa306fe`; en `tareas/revision/` desde `cfb7982`. Sin rojo ni verde: solo cambia documentación | `cfb7982` (un solo commit) | `docs/logs/T-015_20261215-0101.md` |
| `T-016` | Creada (`14de60a`, 01:53) y ejecutada después de `aa306fe`; en `tareas/revision/` desde `6ffd07e`. Con rojo y verde | `908cf97` → `a077c62` | `docs/logs/T-016_20261215-0158.md` |
| `T-017` | Creada (`20c027c`, 02:34) y ejecutada después de `aa306fe`; en `tareas/revision/` desde `cb8f2fa`. Con rojo y verde | `3a86318` → `ad6c3bd` | `docs/logs/T-017_20261215-0238.md` |

Cómo describe este documento cada grupo:

- **Las siete que ya estaban ejecutadas en `aa306fe`** (`T-001`, `T-002`, `T-003`, `T-006`, `T-008`, `T-009`, `T-011`): lo construido, leído en ese commit.
- **Las diez que se ejecutaron después de `aa306fe`** (`T-004`, `T-005`, `T-007`, `T-010`, `T-012`, `T-013`, `T-014`, `T-015`, `T-016` y `T-017`; la segunda versión de este documento se escribía mientras se ejecutaban las cinco primeras, y `T-012`, `T-014`, `T-015` y `T-016` entraron después): el diseño, tomado de su fichero de tarea, y, al final de su apartado, lo que la ejecución decidió o hizo distinto, tomado de su log. Su código se cita solo donde hace falta, con su commit. No se ha comparado línea a línea con este diseño: eso es de `T-I01-06` y de la auditoría del incremento. `T-014`, `T-015`, `T-016` y `T-017` se crearon después de la auditoría y de la primera versión de este diseño: sus apartados son §5.15, §5.16, §5.17 y §5.18, y entran en §1.3, §2, §8 y §9 como las demás (`T-014` también en §5.14 y §6).

No se ha ejecutado nada para escribir este documento: los resultados de pruebas y las medidas que se citan son los que declara el log de cada tarea.

Las diecisiete ejecutadas se hicieron sin que la auditoría `T-I01-04` pudiera actuar como puerta (su hallazgo H-01): cinco (`T-001`, `T-002`, `T-003`, `T-008` y `T-009`), antes del primer dictamen (`a9442c3`, 23:06 del 2026-12-14) o mientras se escribía; las otras doce (`T-004`, `T-005`, `T-006`, `T-007`, `T-010`, `T-011`, `T-012`, `T-013`, `T-014`, `T-015`, `T-016` y `T-017`), después de él y antes de su repetición (`T-016` y `T-017`, después de la tercera, `42f4619`). La decisión es del responsable y **sigue abierta**: `Q-027` (`ABIERTA`); alcanza a las diecisiete tareas y a la limpieza `T-I01-05`, que se ejecutó antes de que se repitiera la auditoría de la que depende.

### 1.3. ¿Cambia alguna decisión base?

**Propuesta de este diseño: ninguna de las diecisiete tareas cambia una decisión base, con una reserva en `T-010` (más abajo), y no hace falta ningún ADR nuevo.** Las decisiones del incremento caben en ADR-006 (carpetas), ADR-007 (solo biblioteca estándar) y ADR-008 (observabilidad en un proceso). **La decisión es del responsable técnico y está abierta:** `Q-054` (`ABIERTA`) nombra solo `T-009` y `T-010`, las dos que existían cuando se registró; `Q-085` (`ABIERTA`) pregunta lo mismo para `T-011`, `T-012` y `T-013`; y ninguna de las dos nombra `T-014`, que cubre la pregunta `Q-172` (§1.5). `T-015` solo cambia dos guías del producto y no toca ninguna decisión base; `T-016` cambia el texto de una nota que escribe el constructor de la página del expediente sintético, no lo que escribe el motor (ADR-004), y tampoco la toca; `T-017` cambia tres textos del caso sintético y un aviso de la página, tampoco lo que escribe el motor, y no toca ninguna. Mientras estén sin responder, este razonamiento es una propuesta y este diseño no resuelve ninguna. **Contra qué base se razona:** la re-sincronizada en `e8d12cc`, que describe el código de `5c089f8` y que está **sin auditar** (repetición de `T-F02-02` en curso). Que esa base ya recoja lo construido, con las tareas citadas, no es que el responsable lo haya decidido: describe, no decide.

Las ocho primeras tareas añaden piezas que la base ya preveía: cuatro códigos del catálogo (`MTR-405`, `AUD-500`, `LIM-429`, `PET-408`; `docs/specs/api/README.md:77-78`, `:80`, `:84`; en `aa306fe` estaban en `:79` y `:82-83`) y lo que describen `docs/specs/observabilidad.md` §4 y §7. Las nueve de corrección tocan cosas que la base describe (la séptima, solo las guías del producto; la octava y la novena, textos de la página del expediente de ejemplo), y por eso se razona una a una:

| Tarea | Qué toca de lo que la base describe | Por qué se propone que no es un cambio de decisión |
|---|---|---|
| `T-009` | Cómo comprueba `/salut` que se puede escribir (ahora escribe y borra un fichero en la carpeta de datos); el tamaño de dos campos del log (`method`, `detail`); y qué recibe una longitud o una dirección ilegibles (`PET-400` en vez de `INT-500`) | La decisión base es que `/salut` responde `503` «cuando no se puede escribir en la carpeta de datos» (`docs/specs/api/README.md:81`) y que responde «por el proceso y por las carpetas, incluida una escritura de prueba» (`docs/specs/adr/ADR-008_observabilidad_en_un_solo_proceso.md:34`, que cita a `T-009`): la base re-sincronizada ya describe la comprobación. Cambia la forma de comprobarlo, que antes no veía un disco lleno, no lo que se promete. Los campos del log son los de `docs/specs/observabilidad.md:41` y `:48`, ahora con tope. `PET-400` ya estaba en el catálogo. Ningún código nuevo |
| `T-010` | **Dos cosas distintas.** (a) La configuración del CI y de la puerta de calidad (`.github/workflows/`, `scripts/qualitat.py`, `pyproject.toml`) y una prueba de guarda (`tests/test_workflows.py:163-170`, que exigía que cada acción se nombre por etiqueta de versión). (b) Las reglas base `docs/generada/reglas_desarrollo.md`, que escribió `T-F04-06` | (a) Endurece la configuración hacia lo que las reglas ya decían: una comprobación falla si su herramienta no se ejecuta, las acciones se fijan por huella (el tratamiento que el modelo de amenazas propone para R-018, `docs/specs/seguridad/modelo_amenazas.md:147`) y cada trabajo tiene tiempo máximo. (b) **No ajusta la configuración a las reglas: reescribe las reglas para que digan lo que la configuración comprueba** (fila 8 de §5.10; `Q-077`): la longitud de línea deja de ser un umbral (`E501` sigue sin activarse), las anotaciones de tipos se exigen solo en `scripts/` y no en `portal/`, y `scripts/` queda fuera de la medida de cobertura (`docs/generada/reglas_desarrollo.md:79`, `:80` y `:122` @ `a415f0d`, el commit de `T-010`; el encabezado, `:3` @ `a415f0d`, dice «corregido por `T-010`»; en `aa306fe` no lo dice). **Esto no es una corrección de configuración: es un cambio de las reglas base,** y `AGENTS.md` §4 cuenta «la configuración base del repositorio» entre las decisiones base. Este diseño propone que `Q-054` (con `Q-077`) lo trate como tal: si el responsable lo acepta como cambio de decisión base, lo que sigue es una enmienda de las reglas o un ADR, propuestos en una nueva versión de este diseño, y la invalidación de las tareas que leen esas reglas (el dictamen cita `T-F04-06`). Hoy no invalida nada (ninguna tarea base está en `tareas/terminadas/`), pero obliga a repetir `T-F04-07` sobre el commit corregido. Las filas 5 y 6 esperan además `Q-049` y `Q-047` |
| `T-011` | El tiempo máximo: de un tiempo por lectura a un tope para la petición entera | Es lo que la base ya decía: «La petición no llega entera en 30 s» (`docs/specs/api/README.md:84`) y el criterio de RS-12 (`docs/specs/seguridad/modelo_amenazas.md:133`). Hace que el código cumpla la spec. Qué lectura quiere el responsable sigue en `Q-052` |
| `T-012` | Las pruebas de accesibilidad y las páginas | RNF-006 no cambia. No añade herramientas: usa Node, como otras pruebas del proyecto, de modo que ADR-007 y ADR-010 siguen igual |
| `T-013` | La configuración del servicio: una variable de entorno nueva, `CEDIAL_ESCRIPTURES_PER_MINUT`, y el tamaño de la cola de escucha | El valor por defecto del límite sigue siendo el de la base, 300 escrituras por minuto y dirección, ahora «configurable con `CEDIAL_ESCRIPTURES_PER_MINUT` (1 a 100 000)» (`docs/specs/api/README.md:101`); la variable está entre las ocho de la base (`docs/specs/arquitectura.md:172` y `:190`) y la cola de 128 también (`docs/specs/arquitectura.md:137` y `:269`). Lo que queda por decidir es **el valor** en el entorno de validación (`Q-070`): es configuración del despliegue, no diseño |
| `T-014` | Cómo piden las páginas y el hilo del motor sus ficheros al propio sitio: el valor de `credentials` de `fetch`, de `omit` a `same-origin`. Es autenticación vista desde el cliente (el servidor ya pedía la credencial a todo salvo `/salut`) | **La base re-sincronizada ya lo dice y cita a `T-014`:** «la carga del paquete usa `credentials: 'same-origin'`» (`docs/specs/adr/ADR-005_motor_en_el_navegador.md:45`), «pide los ficheros con la credencial de la página» (`docs/specs/arquitectura.md:133`) y «el hilo del motor la usa porque pide con `same-origin`» (`docs/specs/arquitectura.md:257`). La versión anterior de esta fila decía que una búsqueda de `credentials` en `docs/specs/` no encontraba nada: era cierto en `aa306fe` y ya no lo es. Que la base lo recoja es que describe lo construido (`docs/specs/arquitectura.md:5`), no que alguien lo haya aprobado. `same-origin` es el valor por defecto de `fetch`: la credencial va al propio sitio y a ningún otro, y las peticiones siguen limitadas a él (`motor/treballador.mjs:12` @ `5d5d973`). No cambia ninguna ruta, ninguna respuesta del servidor ni qué se autentica (ADR-006: una credencial compartida). Corrige un defecto: con contraseña el motor no se cargaba (§5.15). Es razonamiento de este diseño, no una decisión: `Q-172` |
| `T-015` | Dos guías del producto, `portal/README.md` y `GUIA-VALIDACIO.md`. Ningún código, ninguna prueba y ningún fichero de `docs/specs/` | La base describe el servidor; la guía lo cuenta. Corrige la guía para que diga lo que el código ya hace (`docs/logs/T-015_20261215-0101.md` §4): no cambia ninguna decisión |
| `T-016` | El texto de la nota que el constructor escribe para M14, M15 y M16 en la página del expediente sintético, y una prueba de lo que se publica en `demo/dades.js`. Nada de lo que escribe el motor | La regla es la del proyecto (`AGENTS.md` §17: las páginas no se presentan como prototipo); lo que escribe el motor queda como está por ADR-004 (`Q-101`). No cambia ninguna decisión base |
| `T-017` | Los textos del caso sintético (`portal/expedient_demo.py`) y el aviso de la página sin construir (`demo/index.html:72-73`) que decían «demostració», y una prueba de la página y de todo lo que el constructor publica en `demo/`. Nada de lo que escribe el motor, ni el identificador `EXP-DEMO-2026-001`, ni la ruta `/demo/` | La regla es la misma (`AGENTS.md` §17, que también excluye «demostración»; hallazgo N-13 de `docs/auditorias/T-F06-07.md @ 89772cc`). Lo que escribe el motor queda como está por ADR-004. No cambia ninguna decisión base; si se cambian también el identificador y la ruta lo decide el responsable (`Q-206`) |

Si el responsable responde a `Q-054` que alguna sí es un cambio de decisión, lo que sigue es un ADR o una enmienda de la spec base afectada, propuestos en una nueva versión de este diseño, y la regla de invalidación de `AGENTS.md` §4.

### 1.4. Cómo recoge la base lo construido

Este diseño describe lo construido. La versión anterior de este apartado listaba «lo que la base no recoge todavía»; después se re-sincronizó la base con el código de `5c089f8` (`e8d12cc`, 01:16 del 2026-12-15) y el mapa (`b1ab940`, y de nuevo `be61e46` para `T-016` y `34badd5` para `T-017`; con dictamen propuesto `REJECTED` de `docs/auditorias/T-F03-02.md`, por decisiones pendientes sobre la base y no por su contenido), y casi todo lo que esa lista daba por pendiente ya está recogido. **La base re-sincronizada no está auditada** (la repetición de `T-F02-02` está en curso), así que «recogido» quiere decir «lo dice ahora la base», no «está aprobado». Las citas de la base de esta tabla son de `42f4619`.

| Punto | Lo que dice ahora la base | Lo construido | Estado |
|---|---|---|---|
| `REG-001` | En el catálogo, como código que no viaja en ninguna respuesta (`docs/specs/api/README.md:87`; `docs/specs/observabilidad.md:61`) | `portal/serveix.py:195` @ `aa306fe` (`:200` en `44207d0`), y lo fija `tests/test_auditoria.py:338` (§5.2) | Recogido |
| Texto de `PET-408` | «La petició ha trigat massa a arribar.», el del código, y dice que el diseño de I01 proponía otro (`docs/specs/api/README.md:84`) | `portal/serveix.py:855` @ `aa306fe`, fijado por `tests/test_limits.py:224` | Recogido. `Q-084` sigue registrada y `ABIERTA` |
| Línea de arranque | Lleva `audit_records` (`docs/specs/observabilidad.md:56`) | `portal/serveix.py:1220` @ `aa306fe` | Recogido |
| Tabla de direcciones del límite | «se olvidan primero las direcciones cuya última petición ya ha salido de la ventana» (`docs/specs/api/README.md:110`) | `Limit.fa_lloc`, `portal/serveix.py:381-392` @ `aa306fe` (§5.3) | Recogido |
| `/salut` | «incluida una escritura de prueba» (`docs/specs/adr/ADR-008_observabilidad_en_un_solo_proceso.md:34`); `SAL-503` (`docs/specs/api/README.md:81`) | Escribe y borra `<carpeta de datos>/.prova`, como mucho una vez cada 5 s (§5.9) | Recogido en lo que promete; si es un cambio de decisión base es `Q-054` |
| Contrato OpenAPI | `408` y `429` en las operaciones (`docs/specs/api/openapi.yaml:1668`, `Temps408`; `:1764`, `Limit429`) | El servidor los da | Recogido |
| Variable del límite de escrituras | `CEDIAL_ESCRIPTURES_PER_MINUT`, una de las ocho variables, de 1 a 100 000 (`docs/specs/api/README.md:101`; `docs/specs/arquitectura.md:172` y `:190`; `docs/specs/adr/ADR-009_un_unico_entorno_desplegado_validacion.md:34`) | `portal/serveix.py:98`, `:717-725` @ `f75e6c3` | Recogido. El valor en el entorno de validación: `Q-070` |
| Cola de escucha | 128 conexiones (`docs/specs/arquitectura.md:137` y `:269`) | `T-013` | Recogido |
| Credencial del motor en el navegador | `same-origin` (`docs/specs/adr/ADR-005_motor_en_el_navegador.md:45`; `docs/specs/arquitectura.md:133` y `:257`), con `T-014` citada | `motor/treballador.mjs:15` @ `5d5d973` (§5.15) | Recogido. Si es un cambio de decisión base: `Q-172` |
| Requisito del límite | El mapa reconoce que el límite no tiene requisito (`docs/specs/mapa_incrementos.md:55` y `:155`) | Las tareas lo declaran bajo RNF-004 y RNF-002 | **Pendiente, del responsable:** `Q-026`, `Q-042` |
| Requisitos de `T-014` en el mapa | El mapa de `b1ab940` decía «RF-029, RF-031, KPI-01» (`docs/specs/mapa_incrementos.md:126 @ b1ab940`); el de `be61e46` y el de `34badd5` dicen RF-026, RF-028, CA-026 y CA-028 (`docs/specs/mapa_incrementos.md:128 @ 34badd5`) | El fichero de la tarea dice RF-026, RF-028, CA-026 y CA-028 (`tareas/revision/T-014_el_motor_carga_con_contrasena.md:9`) | **Recogido** en el mapa de `be61e46`, que sigue con dictamen propuesto `REJECTED` por decisiones sobre la base |
| `T-015` y `T-016` en la base y el mapa | La base nombra hasta `T-014` (`docs/specs/arquitectura.md:5`; `docs/specs/adr/ADR-001_adopcion_kodex_sobre_base_existente.md:13`); el mapa de `34badd5` nombra `T-001` … `T-017` (`docs/specs/mapa_incrementos.md:96`, `:129-131`) | `T-015` solo cambia guías del producto; `T-016`, el texto de una nota de la página del expediente sintético | **Pendiente, solo en la base:** lo recoge la tarea que la re-sincroniza; no es de este diseño |

Qué commit tiene que describir la base, y si lo posterior a él lo describe solo este diseño, está preguntado en `Q-062`. Lo que este diseño no puede hacer es auditar la base: cuando `T-F02-02` se repita, esta tabla se revisa contra su dictamen.

### 1.5. Dónde están las preguntas y los riesgos

- **Preguntas.** Todas las `Q-xxx` que cita este documento están registradas en `docs/PREGUNTAS.md` (hasta `Q-206` en `cb8f2fa`; las anteriores a `Q-020`, en `docs/RESUMEN_PROYECTO.md` §16), todas `ABIERTA` salvo que se diga otra cosa. Solo bloquea una tarea una pregunta `ABIERTA` de ese registro (`AGENTS.md` §4). Las que propuso la segunda ejecución de esta tarea son `Q-084`, `Q-085` y `Q-086`, y la de `T-I01-03`, `Q-087` (columna de origen del registro). La tercera ejecución propuso dos más, ya registradas: `Q-172` (`T-014` y las decisiones base) y `Q-173` (las parejas sin dependencia por `motor/index.html`). La auditoría repetida registró `Q-189` (las parejas de `T-015` por `portal/README.md`).
- **Riesgos.** El registro de riesgos es `docs/RESUMEN_PROYECTO.md` §15 (R-001 … R-013). R-014 … R-019 **no están en él**: son una propuesta del modelo de amenazas (`docs/specs/seguridad/modelo_amenazas.md:143-148`, y `:139` dice «No están aprobados»). Siguen siendo propuesta hasta la revisión de riesgos, `T-F07-03`, o hasta una versión nueva del resumen. Cuando este documento cita uno, lo cita como «riesgo propuesto».

## 2. Ficheros que toca cada tarea

Según el apartado «Alcance» de cada tarea (lo que puede modificar). En las ejecutadas, «crea» y «modifica» son lo que hicieron sus commits (§1.2).

| Tarea | Crea | Modifica |
|---|---|---|
| `T-001` | `tests/test_metriques.py`, `tests/servidor_de_prova.py` | `portal/serveix.py` |
| `T-002` | `portal/auditoria.py`, `tests/test_auditoria.py` | `portal/serveix.py`, `tests/test_metriques.py` |
| `T-003` | `tests/test_limits.py` | `portal/serveix.py`, `tests/servidor_de_prova.py`, `tests/test_metriques.py`, `tests/test_desplegament.py` |
| `T-004` | `portal/copia.py`, `tests/test_copia.py` | Nada. Podía, y no hizo falta: `tests/servidor_de_prova.py` |
| `T-005` | `portal/fum.py`, `tests/test_fum.py` | Primera ejecución: nada (podía `tests/servidor_de_prova.py`). Segunda ejecución: `.github/workflows/qualitat.yml` y `tests/test_workflows.py`, **que no están en la lista de lo que su fichero le deja modificar** y son ficheros de `T-010` (§5.5) |
| `T-006` | `tests/test_accessibilitat.py` | `motor/index.html`, `revisor/index.html`. Podía, y no hizo falta: `index.html`, `demo/`, `formulari/`, `pipeline/`, `portal/circuit-sense-motor.html` y, solo para cambiar qué variable usa un texto, `marca/clinic.css` |
| `T-007` | `tests/performance/carrega.py` | Nada. Podía, y no hizo falta: `tests/servidor_de_prova.py` |
| `T-008` | — | `tests/test_m11.py`, `tests/test_m12.py` |
| `T-009` | — | `portal/serveix.py`, `tests/test_observabilitat.py`, `portal/README.md`. Podía, y no hizo falta: `tests/test_desplegament.py`, `tests/test_metriques.py`, `tests/servidor_de_prova.py` |
| `T-010` | `tests/test_qualitat.py`, `tests/test_sbom.py` | `scripts/qualitat.py`, `scripts/sbom.py`, `tests/test_workflows.py`, `tests/test_desplegament.py` (solo la rama sin probar de `portal/obte_pyodide.py`), cuatro flujos de `.github/workflows/` (`codeql.yml`, `portal.yml`, `qualitat.yml`, `tests.yml`), `pyproject.toml`, `docs/generada/reglas_desarrollo.md`, `.env.example`. Su commit lleva además `docs/generada/sbom.json`, regenerado, que no estaba en la lista de la tarea (lo dice su log) |
| `T-011` | — | `portal/serveix.py`, `tests/test_limits.py` |
| `T-012` | `tests/dom_minim.js` (935 líneas): el DOM mínimo con el que Node ejecuta el JavaScript de las páginas (`916ce60`) | `tests/test_accessibilitat.py` (`916ce60`) y `formulari/index.html` (`7f20de0`). Podía, y no hizo falta: `revisor/index.html`, `motor/index.html`, `motor/pont.js`, `pipeline/index.html`, `demo/index.html` |
| `T-013` | — | `portal/serveix.py`, `tests/test_limits.py`, `.env.example`, `portal/README.md` |
| `T-014` | — | `motor/treballador.mjs`, `motor/index.html` (`5d5d973`) y `tests/test_motor_navegador.py` (`8ee2b73`) |
| `T-015` | — | `portal/README.md` y `GUIA-VALIDACIO.md` (`cfb7982`) |
| `T-016` | — | `tests/test_portal.py` (`908cf97`) y `portal/expedient_demo.py` (`a077c62`, una línea). Solo `T-017` los vuelve a tener en «Puede modificar» |
| `T-017` | — | `tests/test_portal.py` (`3a86318`), `portal/expedient_demo.py` y `demo/index.html` (`ad6c3bd`, tres textos y un aviso). Comparte `tests/test_portal.py` y `portal/expedient_demo.py` con `T-016` y `demo/index.html` con `T-006` (`demo/`) y `T-012`, sin dependencia declarada: parejas 14 y 15 de `docs/generada/plan_implementacion.md` §4.1 |

Qué ficheros comparten varias tareas, en qué orden los han tocado y qué parejas no tienen dependencia declarada (quince, no nueve; `T-016` no añadió ninguna y `T-017` añade dos, con `T-012` por `demo/index.html` y con `T-016` por `portal/expedient_demo.py` y `tests/test_portal.py`; antes, dos nuevas por `motor/index.html`, que modificaron `T-006` y `T-014` y podía modificar `T-012`, y otras dos por `portal/README.md`, que modificaron `T-009`, `T-013` y `T-015`) está en `docs/generada/plan_implementacion.md` §4.1.

Reglas comunes: solo biblioteca estándar (ADR-007); nombres, mensajes y comentarios del producto en catalán (`AGENTS.md` §17); ninguna tarea toca `motor_cedial/` (ADR-004); las órdenes nuevas toman la lista cerrada, el límite de tamaño y el formato de `portal/serveix.py` (`FORMAT_CARPETES`, `LIMIT` y `CARPETES`, `portal/serveix.py:101-110`) y no los repiten.

## 3. Entidades

Las definiciones están en `docs/specs/modelo_datos.md` §3. Aquí, lo que el incremento precisa.

| Entidad | Dónde vive | Campos | RF |
|---|---|---|---|
| Registro de auditoría | `<carpeta de datos>/.auditoria/registre.jsonl`, una línea por registro, solo se añade | `n`, `timestamp`, `actor`, `origen`, `accio`, `recurs`, `resultat`, `estat`, `abans_sha256`, `despres_sha256`, `mida`, `correlation_id`, `anterior`, `empremta` (`portal/auditoria.py:44-59`) | RF-029 |
| Copia del expediente | Un fichero zip que elige quien la hace | `manifest.json` (`format: cedial-copia-1.0`, `creada`, `origen`, `fitxers: [{ruta, mida, sha256}]`) y `dades/<carpeta>/<fichero>` (`modelo_datos.md` §3.3) | RF-030 |
| Contadores | Memoria del proceso; se reinician con él | §5.1 | RF-029 |
| Ventanas del límite | Memoria del proceso | Por dirección de cliente: instantes de las escrituras del último minuto y de los fallos de credencial de los últimos 5 minutos. Como máximo 10 000 direcciones en cada una de las dos tablas (`portal/serveix.py:206`, `:357-361`) | — (`Q-026`) |
| Fichero de comprobación de la salud | `<carpeta de datos>/.prova`; existe solo mientras dura la comprobación | Vacío (`portal/serveix.py:221`, `:562-566`) | RF-028 (`T-009`) |

Integridad del registro de auditoría: `n` correlativo desde 1; `anterior` es la `empremta` del registro anterior (64 ceros en el primero, `portal/auditoria.py:41`); `empremta` es el SHA-256 del JSON canónico del registro sin ese campo (claves ordenadas, separadores `,` y `:`, UTF-8; `portal/auditoria.py:68-76`).

Ninguna de las cinco entra en la lista cerrada del expediente ni se sirve por HTTP, salvo los contadores, que se publican en `/metriques`.

## 4. Endpoints

| Ruta | Métodos | Qué cambia | Tarea | RF |
|---|---|---|---|---|
| `/metriques` | `GET`, `HEAD` (`PUT` y `DELETE`: `405`, `MTR-405`) | Nueva | `T-001` | RF-029 |
| `/dades/{carpeta}/{fitxer}` | `PUT`, `DELETE` | Respuestas nuevas: `429` (`LIM-429`) y `500` por `AUD-500`; cada petición deja un registro de auditoría | `T-002`, `T-003` | RF-029 |
| `/dades/` | `DELETE` | Ídem | `T-002`, `T-003` | RF-029 |
| Cualquiera, con una credencial no válida | Todos | `429` (`LIM-429`) tras 10 fallos en 5 minutos; cada `401` por credencial no válida deja un registro de auditoría | `T-002`, `T-003` | RF-029 |
| Cualquiera | Todos | `408` (`PET-408`) y cierre si la petición, cabeceras y cuerpo, no ha llegado entera en 30 s | `T-003`, `T-011` | — (`Q-026`) |
| Cualquiera | Todos | `400` (`PET-400`) si la longitud declarada no son de 1 a 10 cifras, o si la dirección no se puede descomponer. Antes podía acabar en `INT-500` | `T-009` | — |
| `/salut` | `GET`, `HEAD` | `503` (`SAL-503`) también cuando las carpetas existen y no se puede escribir en ellas | `T-009` | RF-028 |

No hay más rutas nuevas: la auditoría no se sirve, y la copia, la restauración y la prueba de humo usan las rutas existentes. `T-010`, `T-012`, `T-013` y `T-014` no cambian ninguna ruta ni ninguna respuesta (`T-014` cambia cómo piden las páginas lo que ya pedían, §5.15): `T-013` cambia cuántas conexiones pueden esperar a ser aceptadas y permite fijar al desplegar el número de escrituras a partir del cual se responde `429` (§5.13).

### Fragmento OpenAPI

Extraído de `docs/specs/api/openapi.yaml` con un guion: la ruta de métricas, y las respuestas nuevas de la escritura de un fichero con los componentes que necesitan. Vuelto a comparar con el contrato base de `aa306fe` en esta versión: lo que incluye es idéntico. Validado como OpenAPI 3.0.3 con `openapi-spec-validator` 0.9.0, instalado en un entorno temporal fuera del repositorio; no es una herramienta del proyecto, y con cuál se valida de forma estable está preguntado en `Q-064`.

Dos advertencias de lectura. Los campos `x-estado` son los del contrato base, escritos antes de construir: siguen diciendo «a construir»; el estado real es el de §1.2. Y el fragmento hereda lo que al contrato base le falta (hallazgo H-04 de `docs/auditorias/T-F02-02.md`): el `429` de una credencial no válida en las lecturas y el `408` no aparecen como respuestas de ninguna operación, aunque el servidor los da (tabla anterior).

```yaml
openapi: "3.0.3"
info:
  title: "Avaluador CEDIAL: lo que construye el incremento I01"
  version: "1.0.0"
paths:
  /metriques:
    get:
      tags:
        - "operación"
      operationId: "metriques"
      summary: "Métricas del servicio en el formato de texto de Prometheus"
      description: "Protegida por la misma credencial que el resto. El catálogo de métricas está en docs/specs/observabilidad.md, apartado 4. PUT y DELETE sobre esta ruta responden 405 con Allow: GET, HEAD y el código MTR-405. Las lecturas correctas se registran con nivel DEBUG."
      x-estado: "a construir en T-001 (I01): en el commit 73e21de esta ruta responde 404; implementada despues, en el commit 77d3cf3"
      x-operation: "metriques"
      parameters:
        - $ref: "#/components/parameters/X-Correlation-ID"
        - $ref: "#/components/parameters/traceparent"
      responses:
        "200":
          description: "Métricas, una por línea, con sus líneas HELP y TYPE."
          headers:
            X-Correlation-ID:
              $ref: "#/components/headers/X-Correlation-ID"
          content:
            "text/plain; version=0.0.4; charset=utf-8":
              schema:
                type: "string"
              example: "# HELP cedial_peticions_total Respostes enviades, per mètode i estat.\n# TYPE cedial_peticions_total counter\ncedial_peticions_total{metode=\"GET\",estat=\"200\"} 42\n"
        "401":
          $ref: "#/components/responses/NoAutorizado"
        "500":
          $ref: "#/components/responses/ErrorInterno"
    head:
      tags:
        - "operación"
      operationId: "metriquesSinCuerpo"
      summary: "Como GET, sin cuerpo"
      x-estado: "a construir en T-001 (I01): en el commit 73e21de esta ruta responde 404; implementada despues, en el commit 77d3cf3"
      x-operation: "metriques"
      parameters:
        - $ref: "#/components/parameters/X-Correlation-ID"
        - $ref: "#/components/parameters/traceparent"
      responses:
        "200":
          description: "Métricas, una por línea, con sus líneas HELP y TYPE."
          headers:
            X-Correlation-ID:
              $ref: "#/components/headers/X-Correlation-ID"
        "401":
          $ref: "#/components/responses/NoAutorizado"
        "500":
          $ref: "#/components/responses/ErrorInterno"
  /dades/{carpeta}/{fitxer}:
    put:
      operationId: "carpetesDesa"
      summary: "Guarda un fichero del expediente"
      parameters:
        - $ref: "#/components/parameters/carpeta"
        - $ref: "#/components/parameters/fitxer"
        - $ref: "#/components/parameters/X-Correlation-ID"
        - $ref: "#/components/parameters/traceparent"
        - $ref: "#/components/parameters/Content-Length"
      responses:
        "429":
          $ref: "#/components/responses/Limitado"
        "500":
          description: "El servidor no ha podido escribir el fichero (DAD-500), no ha podido dejar el registro de auditoría y por eso no ha hecho la acción (AUD-500), o ha fallado de forma inesperada (INT-500). El cuerpo no incluye el texto del error del sistema: va al log."
          x-error-codes:
            - "DAD-500"
            - "AUD-500"
            - "INT-500"
          x-estado: "El 500 existe y hoy devuelve el texto del error del sistema; DAD-500 e INT-500 sin ese texto, a construir en T-F04-03 (base); AUD-500, a construir en T-002 (I01)"
          headers:
            X-Error-Code:
              $ref: "#/components/headers/X-Error-Code"
            X-Correlation-ID:
              $ref: "#/components/headers/X-Correlation-ID"
          content:
            "text/plain; charset=utf-8":
              schema:
                $ref: "#/components/schemas/MensajeDeError"
components:
  securitySchemes:
    credencialCompartida:
      type: "http"
      scheme: "basic"
      description: "Autenticación básica con una única credencial compartida (CEDIAL_USUARI y CEDIAL_CONTRASENYA). Si las variables no están, el servidor es abierto y no pide credencial. No hay perfiles ni permisos: quien entra puede leer, cambiar y vaciar el expediente."
  parameters:
    X-Correlation-ID:
      name: "X-Correlation-ID"
      in: "header"
      required: false
      description: "Identificador de correlación del llamante. Se acepta si cumple el patrón; si no, se usa el trace_id. A construir en T-F04-03."
      schema:
        type: "string"
        pattern: "^[A-Za-z0-9._-]{8,64}$"
    traceparent:
      name: "traceparent"
      in: "header"
      required: false
      description: "Cabecera W3C Trace Context. Si llega y es válida, su identificador de traza (32 dígitos hexadecimales) es el trace_id del log; si no, se genera uno. A construir en T-F04-03."
      schema:
        type: "string"
      example: "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    carpeta:
      name: "carpeta"
      in: "path"
      required: true
      description: "Carpeta del expediente: una por etapa del circuito."
      schema:
        type: "string"
        enum:
          - "formulari"
          - "revisio"
          - "M00"
          - "M01"
          - "M02"
          - "M03"
          - "M04"
          - "M05"
          - "M06"
          - "M07"
          - "M08"
          - "M09"
          - "M10"
          - "M11"
          - "M12"
          - "M13"
          - "M14"
          - "M15"
          - "M16"
          - "M17"
          - "M18"
    fitxer:
      name: "fitxer"
      in: "path"
      required: true
      description: "Fichero de la carpeta. formulari admite formulari.json y pendent-de-revisio.txt; revisio, revisio.json; M00 a M18, entrada.json, resultat.json, informe.md y resum.txt. Cualquier otra combinación responde 404."
      schema:
        type: "string"
        enum:
          - "formulari.json"
          - "pendent-de-revisio.txt"
          - "revisio.json"
          - "entrada.json"
          - "resultat.json"
          - "informe.md"
          - "resum.txt"
    Content-Length:
      name: "Content-Length"
      in: "header"
      required: true
      description: "Tamaño del cuerpo en bytes. Obligatorio al guardar."
      schema:
        type: "integer"
        minimum: 0
        maximum: 1048576
  headers:
    X-Correlation-ID:
      description: "Identificador de correlación de la petición; el mismo que queda en el log. Se devuelve siempre. A construir en T-F04-03."
      schema:
        type: "string"
    X-Error-Code:
      description: "Código del catálogo de errores; el mismo valor que queda en el log. Solo en respuestas de error. A construir en T-F04-03."
      schema:
        $ref: "#/components/schemas/CodigoDeError"
    WWW-Authenticate:
      description: "Basic realm=\"Avaluador CEDIAL\", charset=\"UTF-8\""
      schema:
        type: "string"
    Retry-After:
      description: "Segundos que faltan para poder repetir la petición."
      schema:
        type: "integer"
        minimum: 1
  responses:
    NoAutorizado:
      description: "Falta la credencial o no es válida. Solo ocurre si el servidor tiene usuario y contraseña configurados."
      x-error-codes:
        - "AUT-401"
      x-estado: "El 401 existe; las cabeceras X-Error-Code y X-Correlation-ID, a construir en T-F04-03 (base)"
      headers:
        X-Error-Code:
          $ref: "#/components/headers/X-Error-Code"
        X-Correlation-ID:
          $ref: "#/components/headers/X-Correlation-ID"
        WWW-Authenticate:
          $ref: "#/components/headers/WWW-Authenticate"
      content:
        "text/plain; charset=utf-8":
          schema:
            $ref: "#/components/schemas/MensajeDeError"
          example: "Cal l’usuari i la contrasenya que t’han donat amb l’adreça.\n"
    ErrorInterno:
      description: "Error interno inesperado. El cuerpo no dice nada interno: el detalle va solo al log (campo detail)."
      x-error-codes:
        - "INT-500"
      x-estado: "a construir en T-F04-03 (base)"
      headers:
        X-Error-Code:
          $ref: "#/components/headers/X-Error-Code"
        X-Correlation-ID:
          $ref: "#/components/headers/X-Correlation-ID"
      content:
        "text/plain; charset=utf-8":
          schema:
            $ref: "#/components/schemas/MensajeDeError"
    Limitado:
      description: "Demasiadas peticiones desde la misma dirección: más de 300 escrituras en un minuto, o más de 10 autenticaciones fallidas en cinco minutos."
      x-error-codes:
        - "LIM-429"
      x-estado: "a construir en T-003 (I01)"
      headers:
        X-Error-Code:
          $ref: "#/components/headers/X-Error-Code"
        X-Correlation-ID:
          $ref: "#/components/headers/X-Correlation-ID"
        Retry-After:
          $ref: "#/components/headers/Retry-After"
      content:
        "text/plain; charset=utf-8":
          schema:
            $ref: "#/components/schemas/MensajeDeError"
  schemas:
    MensajeDeError:
      type: "string"
      description: "Texto breve en catalán, acabado en salto de línea, sin detalles internos. Las páginas lo muestran tal cual."
    CodigoDeError:
      type: "string"
      enum:
        - "AUT-401"
        - "LLOC-404"
        - "DAD-404"
        - "DAD-411"
        - "DAD-413"
        - "DAD-400-INCOMPLET"
        - "DAD-400-UTF8"
        - "DAD-500"
        - "SAL-405"
        - "SAL-503"
        - "MTR-405"
        - "MET-501"
        - "INT-500"
        - "PET-400"
        - "PET-408"
        - "PET-414"
        - "PET-431"
        - "PET-505"
        - "LIM-429"
        - "AUD-500"
      description: "Catálogo completo, con nivel de log y tarea que lo construye, en docs/specs/api/README.md. ENG-001 (el servicio no arranca) no es HTTP y solo aparece en el log."
security:
  - credencialCompartida: []
```

## 5. Diseño de cada tarea

### 5.1. `T-001` — Métricas (RF-029, RNF-002, RNF-009; CA-029)

Ejecutada: `c5676e1` (pruebas) → `77d3cf3` (código).

| Decisión | Dónde |
|---|---|
| Cada respuesta se cuenta al terminar de enviarse, en el mismo punto en que se escribe su línea de log: método, estado, duración y, si los hay, código de error, tipo de escritura y fallo de credencial | `portal/serveix.py:859-862`, `:411-424` |
| Formato de texto de Prometheus 0.0.4, con `HELP` y `TYPE` | `portal/serveix.py:226`, `:426-524` |
| Métricas: `cedial_info{versio,entorn}`, `cedial_engegat_segons`, `cedial_peticions_total{metode,estat}`, `cedial_durada_segons` (cubos 0,05, 0,1, 0,25, 0,5, 1, 2,5 y +Inf), `cedial_errors_total{codi}`, `cedial_escriptures_total{operacio}`, `cedial_autenticacions_fallides_total`, `cedial_fitxers_expedient`, `cedial_moduls_avaluats` | `portal/serveix.py:440-487`, `:510-523`; `:230` |
| Ninguna etiqueta lleva algo escrito por quien hace la petición: un método desconocido es `altres`; versión y entorno se limpian | `portal/serveix.py:228`, `:413`, `:438-439` |
| Misma credencial que el sitio; solo lectura (`MTR-405`, que se responde sin mirar la credencial); las lecturas correctas van al log con nivel `DEBUG` | `portal/serveix.py:996-1000`, `:199`, `:1094-1096`, `:866-867` |
| Las dos medidas del expediente miran qué ficheros existen, no su contenido, y no existen si el servidor no guarda expediente | `portal/serveix.py:666-674`, `:510-511` |

Las tres métricas que faltan hasta las doce de `docs/specs/observabilidad.md` §4 miden lo que construyen otras tareas y las añadieron ellas: `cedial_errors_registre_total{desti}` y `cedial_auditoria_registres`, `T-002` (`portal/serveix.py:494-509`); `cedial_peticions_limitades_total`, `T-003` (`portal/serveix.py:488-493`).

Tests: `tests/test_metriques.py`, diez pruebas con peticiones HTTP reales.

### 5.2. `T-002` — Auditoría de las acciones sensibles (RF-029, RNF-005, RNF-009; CA-029)

Ejecutada: `b1fc5e9` (pruebas) → `9bdff5a` (código).

**Módulo nuevo `portal/auditoria.py`**, con dos usos:

- Como biblioteca, para el servidor: la clase `Auditoria` (`portal/auditoria.py:163-215`) abre o crea `<carpeta de datos>/.auditoria/registre.jsonl`, lee el último registro para continuar la cadena (`portal/auditoria.py:133-155`) y añade registros.
- Como orden: `python portal/auditoria.py verifica <carpeta de datos>` (`portal/auditoria.py:218-232`). Recorre el fichero entero (`portal/auditoria.py:114-130`); imprime el número de registros y la última `empremta`; código 0 si la cadena es íntegra; 1 si no lo es o no se puede leer (dice qué línea no encaja y por qué); 2 si los argumentos no valen.

**Qué se audita** (`docs/specs/observabilidad.md` §7.1):

| Acción | Cuándo | `resultat` |
|---|---|---|
| `desa` | Un `PUT` a un fichero de la lista que ha pasado la credencial y el límite | `ok` si se guarda; `error` si se rechaza (`411`, `413`, `400`) o falla (`500`) |
| `treu` | Un `DELETE` de un fichero de la lista | `ok` o `error` |
| `buida` | `DELETE /dades/` | `ok` o `error` |
| `autenticacio_fallida` | Una petición, a cualquier ruta, con una credencial que no es la esperada y que recibe `401` | `error` |

No se auditan: las lecturas; las escrituras a rutas de fuera de la lista (`DAD-404`: no hay recurso; quedan en el log); las peticiones que el límite rechaza con `429` (quedan en el log y en su métrica: así una ráfaga no puede llenar la auditoría).

**El rechazo `411` no tiene prueba propia en la auditoría.** Los tres rechazos (`411`, `413`, `400`) pasan por la misma rama del código (`portal/serveix.py:1110-1115`), pero la prueba `test_a_write_that_is_rejected_is_recorded_as_an_error` solo ejerce `400` y `413` (`tests/test_auditoria.py:187-199`). La respuesta `411` sí está probada (`tests/test_desplegament.py:468`, `tests/test_observabilitat.py:203`); lo que nadie comprueba es que deje su registro. Queda para la tarea de tests del incremento, `T-I01-06`: añadir el caso o declarar la excepción.

**Orden de las operaciones en una escritura** (`Peticio.canvia`, `portal/serveix.py:1080-1141`), bajo el cerrojo de las carpetas (`portal/serveix.py:622-651`), para que el orden de los registros sea el de los cambios:

1. Preparar el cambio sin hacerlo efectivo: el contenido nuevo se escribe en un fichero provisional (`portal/serveix.py:627-630`).
2. Calcular `abans_sha256` del fichero (en `buida`, del conjunto) y **añadir el registro de auditoría**, forzando su escritura a disco (`portal/serveix.py:631-632`; `portal/auditoria.py:200-215`).
3. Hacer efectivo el cambio: sustituir, quitar o vaciar (`portal/serveix.py:633`, `:643`, `:649-651`).
4. Si el paso 3 falla, añadir un segundo registro con `resultat: error` y el mismo `correlation_id`, y responder `DAD-500` (`portal/serveix.py:1129-1139`).

Si falla el paso 2, **la acción no se hace**: se descarta el provisional (`portal/serveix.py:634-637`) y se responde `500` con `AUD-500` («No s’ha pogut registrar l’acció i no s’ha fet.», `portal/serveix.py:1127-1128`), nivel `ERROR`. Es la decisión que RF-029 dejaba al diseño.

Una petición rechazada antes de escribir (`411`, `413`, `400`) o una autenticación fallida se responde igual aunque no pueda auditarse (`portal/serveix.py:1113-1115`, `:973-974`): no había nada que impedir. El fallo no se calla: sale por la salida de errores (`portal/serveix.py:946-955`) y suma en `cedial_errors_registre_total{desti="auditoria"}`.

**Otros puntos:**

| Punto | Decisión | Motivo |
|---|---|---|
| `actor` | El usuario configurado, si la petición entró con la credencial; si no, `anonim` (`portal/auditoria.py:42`, `:179`). Nunca lo que envió quien falló | No guardar una contraseña mal tecleada como usuario (RNF-005). Que el actor sea el usuario compartido y no una persona: `Q-046` |
| `origen` | La dirección del otro extremo de la conexión (`portal/serveix.py:943`). No se lee `X-Forwarded-For`. **Solo en el fichero de auditoría, nunca en el log** | `AGENTS.md` §17; `Q-022` |
| Copia en el log | Cada registro deja además una línea de nivel `INFO` con `"audit": true` y operación `auditoria` (`portal/serveix.py:868-879`). Lleva nueve campos del registre: `n`, `accio`, `recurs`, `resultat`, `abans_sha256`, `despres_sha256`, `mida`, `anterior` y `empremta` (`COPIA_AUDITORIA`, `portal/serveix.py:197`); y, como campos de la propia línea, `status` (el `estat` del registro), `user_id` (solo si la petición entró con la credencial), `correlation_id` y `timestamp`. **No lleva `origen`** ni contenido alguno. Un campo sin valor no sale en la línea (`portal/serveix.py:312`). Lo comprueba `tests/test_auditoria.py:290-312` | Que quede algo fuera del volumen (amenaza A-12). Es todo el registro menos la dirección, como pide `docs/specs/observabilidad.md:229` |
| Arranque | Se lee el último registro y se comprueba su huella. Si no se puede, el servidor no arranca (`ENG-001`, código 2; `portal/serveix.py:1197-1207`). La línea de arranque dice además cuántos registros hay: campo `audit_records` (`portal/serveix.py:1220`) | No continuar una cadena rota sin que nadie lo sepa. Al arrancar se comprueba solo el último registro; la cadena entera la comprueba `verifica` |
| Fallo al escribir el **log** | `Registre.escriu` (`portal/serveix.py:316-334`) no puede dejar caer la petición: el fallo sale por la salida de errores, en una línea con el código **`REG-001`** (`portal/serveix.py:195`, `:332`), y suma en `cedial_errors_registre_total{desti="log"}`. Si tampoco se puede escribir por la salida de errores, queda el contador (`portal/serveix.py:345-347`) | RF-029: «no se ignora en silencio: queda en la salida de errores y en una métrica» |
| `REG-001` | Código propio de ese fallo. **No es una respuesta HTTP**, como `ENG-001`: no va en `X-Error-Code` ni en `ERRORS`, solo en la línea que sale por la salida de errores. Lo fija `tests/test_auditoria.py:322-340` | Poder buscar el fallo por su código. La base re-sincronizada ya lo recoge (§1.4) |
| Métrica | `cedial_auditoria_registres`: número del último registro | RNF-009 |
| Sin carpetas | Si el servidor se arranca sin expediente (solo en pruebas), no hay fichero de auditoría (`portal/serveix.py:938-939`) | — |
| Sin rotación | El fichero crece sin límite; la retención es la de `docs/specs/observabilidad.md` §7.5 | Va a la revisión de seguridad y a la operación (`T-F07-01`, `T-F10-01`) |

Tests (`tests/test_auditoria.py`, quince pruebas): un registro por cada acción con sus campos; la cadena; alterar, quitar y reordenar un registro; ninguna credencial, cuerpo ni consulta en el fichero; `AUD-500` con la auditoría sin poder escribirse (y el fichero del expediente intacto); el segundo registro cuando la escritura falla; el arranque con el último registro ilegible; la auditoría no se sirve; la copia en el log; la métrica; y el log que no se puede escribir (`REG-001`).

### 5.3. `T-003` — Límite de peticiones, tiempo máximo y origen (RNF-004; RS-07, RS-08, RS-12)

Ejecutada entera: el límite, `32c80e5` (pruebas) → `552385d` (código); el tiempo máximo, la regla de olvido y la comprobación del origen, `18c153e` (pruebas) → `645d45e` (código). El tiempo máximo que dejó `T-003` era por lectura; `T-011` lo convirtió en un tope para la petición entera (§5.11). Lo que sigue describe el resultado de las dos.

| Regla | Valor | Respuesta |
|---|---|---|
| Escrituras (`PUT`, `DELETE` bajo `/dades/`) que han pasado la credencial, por dirección | 300 por minuto, ventana deslizante (`portal/serveix.py:203`) | `429`, `LIM-429`, `Retry-After` con los segundos que faltan (mínimo 1; `portal/serveix.py:379`) |
| Credenciales no válidas, por dirección | Las 10 primeras en 5 minutos reciben `401`; las siguientes, `429` hasta que pasa la ventana (`portal/serveix.py:204`, `:966-971`) | `429`, `LIM-429`, `Retry-After` |
| Petición que no llega entera | 30 s para recibirla entera, cabeceras y cuerpo (`portal/serveix.py:209`; §5.11) | `408`, `PET-408`, «La petició ha trigat massa a arribar.» y cierre, si ya ha llegado la primera línea; si no ha llegado ni eso, cierre sin respuesta. Siempre, una línea `WARN` con operación `peticio` |
| `/salut`, `/metriques` y las lecturas | Sin límite de peticiones | — |

- **Orden de las comprobaciones en una escritura** (`portal/serveix.py:1085-1115`): lectura del cuerpo → ruta de solo lectura → credencial → **límite** → lista cerrada → rechazo por contenido → auditoría y cambio. El límite va antes que la auditoría (§5.2). El cuerpo se lee antes de mirar la credencial (`portal/serveix.py:1087-1093`), a propósito: `Q-056` (§8.2).
- **Una petición sin credencial** no cuenta como fallo (es lo que hace un navegador antes de preguntarla); una con la credencial correcta se atiende también durante el bloqueo (`Q-023`).
- **Qué cuenta:** una escritura que se rechaza por su contenido (`400`, `411`, `413`) cuenta como escritura, porque también se audita. Una petición rechazada con `429` no cuenta: insistir no alarga la espera (`portal/serveix.py:363-379`). Un `429` no lleva `WWW-Authenticate`, para que el navegador no vuelva a preguntar la contraseña (`portal/serveix.py:957-964`).
- **Tabla de direcciones:** como máximo 10 000 (`portal/serveix.py:206`). Cuando no cabe una más, `Limit.fa_lloc` (`portal/serveix.py:381-392`) olvida primero las direcciones cuyo último hecho ya ha salido de la ventana, y después, si aún no cabe, las que hace más tiempo que no se ven. La dirección que se está mirando no se olvida. Así una dirección que sigue limitada no se olvida antes que una que ya no lo está (`tests/test_limits.py:173-184`; que la tabla no crece, `:165-171`).
- **Valores:** constantes del módulo. Los dos límites entran como parámetro al construir el servidor (`limits`, `portal/serveix.py:1147`, `:1161-1163`), para que las pruebas usen ventanas cortas y `T-007` pueda desactivar el límite de escrituras. **El tiempo máximo no es un parámetro del constructor:** es un atributo del servidor, `temps_connexio` (`portal/serveix.py:1164`), que las pruebas cambian después de construirlo (`tests/test_limits.py:212`). La versión anterior de este diseño decía que todos entraban como parámetro. Desde `T-013`, el número de escrituras por minuto se puede fijar además al desplegar, con una variable de entorno; el valor por defecto no cambia (§5.13).
- **Tiempo agotado:** en Python 3.9 el error de un `socket` no es `TimeoutError`; se captura también `socket.timeout`, que vale en toda la matriz (`portal/serveix.py:211`; `.github/workflows/tests.yml:22-26`). Sin verificar en 3.9: no se ha ejecutado allí (`Q-044`).
- **Origen:** ninguna respuesta lleva una cabecera `Access-Control-*`, tampoco a una petición con cabecera `Origin`; `OPTIONS` sigue respondiendo `501` (`tests/test_limits.py:336-356`). No hubo que escribir código: es una prueba de guarda de lo que el servidor ya hacía (§5.14).
- **Métrica:** `cedial_peticions_limitades_total`. Un intento rechazado con `429` suma también en `cedial_autenticacions_fallides_total` y en `cedial_errors_total{codi="LIM-429"}` (`portal/serveix.py:419-424`).
- **Evaluar el expediente completo y el límite.** Una evaluación completa guarda 76 ficheros (19 módulos × 4; `portal/serveix.py:109`): una persona no llega al límite. Pero el límite es por dirección, y detrás del proxy del despliegue todas las personas pueden compartirla: cuatro evaluaciones completas en el mismo minuto son 304 escrituras, y la cuarta se queda a medias con `429`. **No hay ninguna prueba de esto en la batería**, y el criterio de la tarea que lo afirma (`tareas/revision/T-003_limite_de_peticiones.md:71`) no tiene comportamiento ni test. `T-007` contó después las 76 escrituras y midió el freno (su log, §6.1), y `T-013` permite subir el límite en el despliegue sin tocar el código (§5.13). Subirlo o no es `Q-070`; y si se decide leer la dirección que da el proxy (`Q-022`), el límite vuelve a ser por persona.

Tests (`tests/test_limits.py`, veintiuna pruebas en `aa306fe`: once del commit `32c80e5` y seis de `18c153e`, las diecisiete de `T-003`; y cuatro de `e42b1b0`, de `T-011`. `T-013` añadió después otras seis, §5.13):

| Clase | Qué comprueba | Líneas |
|---|---|---|
| `LimitsTests` (6) | Por HTTP: la escritura que supera el límite no se hace; la ventana desliza y `Retry-After` dice cuánto falta; la escritura rechazada también cuenta; las lecturas no se limitan; la credencial no válida tras diez fallos, la correcta durante el bloqueo y la petición sin credencial; lo rechazado se cuenta y se anota | `tests/test_limits.py:27-134` |
| `LimitTests` (6) | La clase `Limit` sola, con un reloj de prueba: cada dirección tiene su cuenta; la espera son segundos enteros; lo rechazado no alarga la espera; la tabla no crece sin límite; la regla de olvido; y los valores por defecto del servicio (300 en 60 s, 10 en 300 s, 30 s) | `tests/test_limits.py:136-194` |
| `TempsMaximTests` (8) | El fichero y las cabeceras que no llegan enteros; la conexión que no dice nada; la petición que llega a tiempo; y las cuatro de `T-011` (§5.11) | `tests/test_limits.py:197-333` |
| `OrigenTests` (1) | Ninguna respuesta abre el servicio a páginas de otro origen | `tests/test_limits.py:336-356` |

La tabla de comportamientos del fichero de la tarea (`tareas/revision/T-003_limite_de_peticiones.md`) se quedó en trece filas, dos de ellas «por escribir» con nombres de prueba que no existen. No se edita aquí: es el fichero de una tarea ejecutada. La relación real de pruebas es la de arriba y la evidencia de rojo y verde, la del log de la tarea.

### 5.4. `T-004` — Copia y restauración (RF-030, RNF-011, RN-014; CA-030)

En curso en `aa306fe`; ejecutada después (`b49fd32` → `7b63a07`; log `docs/logs/T-004_20261214-2333.md`). Lo que sigue es el diseño; al final, lo que la ejecución decidió donde el diseño callaba.

`portal/copia.py`, con tres órdenes (`diseno_funcional.md` §5.4):

| Orden | Pasos |
|---|---|
| `desa --origen <dirección o carpeta> --sortida <fichero>` | Lee el expediente (por HTTP, `GET /dades/expedient.js`; en una carpeta, los ficheros de la lista cerrada). Escribe el zip con el manifiesto y los ficheros. No sobrescribe un fichero que ya exista |
| `comprova <fichero>` | El zip se abre; tiene `manifest.json` con `format: cedial-copia-1.0`; sus entradas son exactamente el manifiesto y un `dades/<ruta>` por cada fichero declarado, sin repetidos; cada ruta está en la lista cerrada; cada tamaño es el declarado y no pasa de 1 MiB; cada huella coincide; cada fichero es texto UTF-8 |
| `restaura --copia <fichero> --desti <dirección o carpeta> [--substitueix]` | 1) `comprova`. 2) Lee y guarda en memoria lo que hay en el destino; si no está vacío y falta `--substitueix`, termina sin escribir. 3) Vacía (`DELETE /dades/`). 4) Escribe cada fichero (`PUT`). 5) Vuelve a leer el destino y comprueba que es exactamente el manifiesto. 6) Si algo falla en 3–5, vuelve a dejar lo guardado en el paso 2 y termina con código 1 |

- **«Sin escribir nada» ante una copia mala** (CA-030, RS-11): la comprobación entera va antes de la primera escritura.
- **«No deja las carpetas a medias»** (RF-030): pasos 2 y 6. Si tampoco se puede volver atrás, la orden dice qué ficheros faltan; es el único caso en que el destino queda distinto de como estaba y de la copia.
- **El zip no se extrae nunca a disco:** cada entrada se lee en memoria, con tope de 1 MiB, y se escribe solo en una ruta de la lista cerrada. Así una ruta con `..` o un tamaño falso no pueden escribir fuera ni agotar la memoria.
- **Por HTTP** la restauración pasa por la misma API que las páginas: se le aplican la lista cerrada, la auditoría (queda constancia de quién restauró) y el límite (80 peticiones de escritura como mucho: un vaciado y hasta 79 ficheros, que son los de la lista cerrada, `portal/serveix.py:106-110`; 160 si hay que volver atrás: por debajo de 300). También el tiempo máximo: cada petición tiene 30 s para llegar entera (§5.11).
- **Contra una carpeta**, con el servidor parado: la orden no comparte el cerrojo del servidor.
- **Credencial:** `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, las dos o ninguna; nunca en la línea de órdenes ni en la salida. Una dirección con usuario y contraseña dentro se rechaza.
- **La copia no incluye la auditoría y no va cifrada:** contiene el expediente entero, que es ficticio. Excepción a registrar en `T-F07-03`.
- Códigos de salida: 0 correcto; 1 la copia o la restauración no son correctas; 2 argumentos o entorno.

Tests (`tests/test_copia.py`): copia y restauración contra una carpeta y contra un servidor local, idénticas byte a byte; copia con un fichero alterado, con una ruta de fuera, con una entrada de más, con un tamaño falso; destino no vacío sin `--substitueix`; fallo a mitad y vuelta atrás; la credencial no aparece en la salida. En `7b63a07` el fichero tiene veinticinco pruebas.

**Lo que la ejecución decidió donde este diseño callaba** (log de la tarea; cada punto espera decisión):

| Punto | Qué se hizo | Pregunta |
|---|---|---|
| El servidor responde `429` durante una restauración | Espera lo que dice `Retry-After` (de 1 a 60 s) y repite la misma escritura, hasta 5 veces; si no basta, vuelve atrás. La cuenta de arriba (160 < 300) solo vale si nadie más escribe desde la misma dirección en ese minuto | `Q-072` |
| La credencial y una dirección `http` que no es local | La envía sin cifrar | `Q-073` (la misma decisión que `Q-065`) |
| Códigos de salida de los casos que el diseño no nombra | 2 solo para lo que se sabe sin intentar nada; un `401`, un servicio que no responde y un destino no vacío son 1 | `Q-074` |
| Quien ejecuta la restauración la corta | Se trata como un fallo: vuelve a dejar lo que había y termina con 1. No cubre que el proceso muera | `Q-075` |

Además rechaza más de lo que pide este diseño (entradas cifradas o comprimidas con otro método; direcciones con ruta, consulta o puerto no válido) y declara un límite: no hay transacción en el servidor, de modo que otra persona escribiendo a la vez, o un proceso que muere, pueden dejar el destino a medias.

### 5.5. `T-005` — Prueba de humo (RF-031, RN-014, RN-015; CA-031)

En curso en `aa306fe`; ejecutada después, dos veces: la orden y sus pruebas (`68103c6` → `dc402cd`; log `docs/logs/T-005_20261214-2326.md`) y el paso del CI (`b3c48fa` → `39e4636`; log `docs/logs/T-005_20261214-2346.md`). Lo que sigue es el diseño; lo que la ejecución añadió o hizo distinto está en esos logs y en `Q-065`, `Q-066` y `Q-067`.

`python portal/fum.py <dirección> [--escriu] [--exigeix-moduls N]`. Las ocho comprobaciones de `diseno_funcional.md` §5.5 y una novena: **métricas**, `/metriques` responde `200` y trae `cedial_info`; la línea dice la versión y el entorno que responden.

- Una línea por comprobación: `BÉ`, `AVÍS`, `OMESA` o `FALLA`, y el motivo. Código 0 si ninguna falla; 1 si alguna falla; 2 por argumentos o entorno.
- Cada petición lleva un `X-Correlation-ID` propio (`fum-…`), para encontrar la prueba en el log del servidor.
- Los módulos evaluados se cuentan en `/dades/expedient.js`, que la prueba ya ha pedido.
- Misma regla de credencial que `T-004`. Tiempo máximo de 30 s por petición.
- La prueba no evalúa módulos: el motor se ejecuta en el navegador (RN-015). «19 de 19» exige haber pulsado antes «Avalua tots els mòduls que tenen entrada».

**Cómo no destruye el expediente, y el límite de esa garantía.** Sin `--escriu` no escribe. Con `--escriu` guarda, lee y quita un único fichero, `formulari/pendent-de-revisio.txt`, y solo si no existe.

Ese fichero **no es un fichero propio de la prueba**, como decía la versión anterior de este diseño. Es uno de los 79 de la lista cerrada (`portal/serveix.py:107`), y para el producto significa «hay un formulario nuevo que el revisor aún no ha recogido» (`motor/expedient.js:32-33`, `:136`, `:155`). Se eligió porque la lista es cerrada (RN-014) y no hay en ella ningún fichero reservado para pruebas. Consecuencias, leídas en el código y no ejecutadas:

| Situación | Qué pasa | Efecto |
|---|---|---|
| Hay un formulario guardado y su aviso ya se había recogido; alguien abre el revisor durante los instantes que dura el ciclo | La página ve el aviso y toma el formulario por nuevo (`motor/expedient.js:155`; `motor/pont.js:393`) | Un aviso falso de «formulario nuevo», que desaparece al recargar |
| El revisor carga el formulario mientras dura el ciclo | Marca el formulario como recogido (`motor/expedient.js:110`; `motor/pont.js:356`, `:397`) y con ello quita el fichero | La prueba no encuentra lo que guardó y puede dar `FALLA` sin que el servicio falle |
| El aviso ya existe: el estado normal entre enviar un formulario y revisarlo | La comprobación se omite (`OMESA`) | La prueba termina con 0 **sin haber probado la escritura** que pide CA-031 |
| Entre mirar que no existe y guardarlo, alguien envía un formulario | La API no tiene escritura condicional: la prueba puede pisar el aviso verdadero y quitarlo | Un formulario nuevo sin su aviso (`Q-066`) |

La alternativa es reservar un fichero que el producto no use; cambia la lista cerrada (RN-014) y el contrato base, y por tanto es un cambio de decisión base. Este diseño no la elige: está preguntado en `Q-057`. Mientras tanto vale la limitación escrita aquí, y la recomendación de operación es lanzar `--escriu` justo después de desplegar, antes de avisar a los validadores.

Tests (`tests/test_fum.py`): contra un servidor local sano, con y sin `--escriu`, con y sin credencial; contra servidores de prueba que fallan en una sola cosa (sin una cabecera, formato de carpetas distinto, salud caída); el fichero de la prueba ya existe; `--exigeix-moduls`.

**El paso del CI.** La segunda ejecución sustituyó las dos peticiones con `curl` del trabajo `servei` de `.github/workflows/qualitat.yml` por `python portal/fum.py http://127.0.0.1:8080 --escriu`, con una prueba que lo vigila (`test_the_running_service_is_checked_with_the_smoke_test`, en `tests/test_workflows.py`). La versión anterior de este diseño no lo recogía, y el fichero de la tarea excluye `.github/workflows/` de lo que puede modificar: son ficheros de `T-010` (`docs/generada/plan_implementacion.md` §4.1). En el CI el servicio arranca sin credencial y con el expediente vacío: «Acceso» avisa y los módulos evaluados son 0 de 19. No se ha ejecutado en GitHub (`Q-044`).

### 5.6. `T-006` — Accesibilidad del HTML publicado (RNF-006)

Ejecutada: `a1461b6` (pruebas) → `c67b045` (correcciones).

`tests/test_accessibilitat.py`, con el analizador de HTML de la biblioteca estándar, sobre las páginas que publica el constructor (`portal/construeix.py:44-61`, `:65-71`), de modo que una página nueva queda cubierta sin tocar el test:

| Comprobación | Criterio WCAG 2.1 | Prueba |
|---|---|---|
| `<html lang>` declarado | 3.1.1 | `tests/test_accessibilitat.py:853` |
| `<title>` no vacío | 2.4.2 | `:856` |
| Cada `<img>` tiene `alt` | 1.1.1 | `:859` |
| Cada `input`, `select` y `textarea` tiene nombre accesible: `label` asociado, `aria-label`, `aria-labelledby` o `title` | 1.3.1, 4.1.2 | `:862` |
| Cada `button` y cada enlace tienen texto o `aria-label` | 4.1.2, 2.4.4 | `:865` |
| Contraste ≥ 4,5:1 de cada color de texto de la paleta sobre cada fondo claro con el que se usa | 1.4.3 | `:868` |
| Ningún color que no llega a 4,5:1 se usa como color de texto | 1.4.3 | `:879` |
| Las páginas comprobadas son las que el sitio publica | — | `:884` |

Dato de partida, calculado en `T-I01-01` con la fórmula de WCAG sobre `marca/clinic.css:10-37`: sobre blanco, los colores de texto dan entre 5,02 (`--green-dark`, `--ok`) y 16,83 (`--ink`); `--green` (1,96) e `--indigo-soft` (1,75) no sirven como color de texto.

**Resultado de la ejecución** (log de la tarea): de las ocho comprobaciones, una encontró incumplimientos, dos controles sin nombre accesible, corregidos con un atributo `aria-label` cada uno (`motor/index.html:96`, `revisor/index.html:73`). Ningún color, disposición ni script cambia. El test es más estricto que este diseño en tres puntos, que se dan por buenos: el idioma tiene que ser `ca`; `progress`, `meter`, los roles ARIA y `contenteditable` cuentan como campos, y `summary` como botón; y exige 4,5:1 también al texto grande.

**Límite:** el test lee el HTML tal como se publica. Los controles que el JavaScript crea al usar la página no los ve. La versión anterior de este diseño los dejaba para la revisión manual de `T-F06-05`; el log de `T-006` encontró, leyendo, un incumplimiento ahí (`Q-059`), y de eso nace `T-012` (§5.12). El contorno del foco (`Q-061`) y lo que solo se ve en un navegador siguen siendo de `T-F06-05`.

### 5.7. `T-007` — Rendimiento, carga, estrés y concurrencia (RNF-001, RNF-003; KPI-04)

En curso en `aa306fe`; ejecutada después (`22e91a9` → `b70896c`; log `docs/logs/T-007_20261214-2332.md`). Lo que sigue es el diseño; al final, lo que la ejecución añadió y encontró.

`tests/performance/carrega.py`, fuera de la batería (no se llama `test_*.py` y su carpeta no es un paquete) y fuera del despliegue. Arranca un servidor local con el sitio construido y el límite de escrituras desactivado (parámetro `limits`, §5.3): mide capacidad, no el límite.

| Escenario | Qué hace | Umbral |
|---|---|---|
| Carga | 20 clientes a la vez, mezcla de página principal, estado del expediente y escrituras | p95 ≤ 500 ms y 0 errores (RNF-001, RNF-003) |
| Estrés | 100 clientes a la vez | Sin umbral en el resumen: informa de p95, errores y de si `/salut` responde al acabar |
| Concurrencia | 20 clientes escriben el mismo fichero con contenidos distintos mientras otros lo leen | Cada lectura devuelve uno de los contenidos, entero; al final el fichero es exactamente uno de ellos (RNF-010) |
| Motor por línea de órdenes | Cada módulo del expediente sintético | ≤ 5 s por módulo (RNF-001) |
| Expediente completo | Las 19 entradas con el intérprete real bajo `node`, con el motor ya cargado | ≤ 120 s (KPI-04). Es una aproximación: no es un navegador |

Salida: una tabla y un informe JSON en `_qualitat/`; código 1 si se incumple un umbral. Los tiempos dependen de la máquina: el informe dice en cuál se midió. Un umbral incumplido no se oculta: se registra como defecto. Qué evidencia de test primero puede tener un guion de medida está en §5.14.

**Lo que la ejecución añadió y encontró** (log de la tarea; nada de esto se ha repetido para escribir este documento):

- Un sexto escenario, `limit`, que mide el freno con el límite por defecto, y un código de salida 2 para «no se ha podido medir». Contra una dirección que no es local el guion solo lee.
- **Primera medida, en la máquina de desarrollo y no en el entorno de validación:** todos los umbrales que se pueden medir se cumplen (tabla del log, §6.1). KPI-04 y la parte «navegador» de RNF-001 no son verificables como están escritos: se miden bajo `node` (`Q-069`). Quién mide el entorno desplegado, y si allí se miden escrituras: `Q-071`.
- **Dos hallazgos**, de los que nace `T-013` (§5.13): la cola de escucha del servidor era de 5 conexiones (`Q-068`); y con el límite por defecto la carga con escrituras no puede dar 0 errores, ni caben cuatro evaluaciones completas en un minuto desde una misma dirección (`Q-070`).
- La tarea se ejecutó con `Q-040` `ABIERTA`, que la bloquea (los umbrales de RNF-001 no dicen entorno ni equipo): lo declara su log.

### 5.8. `T-008` — Cobertura de M11 y M12 (RNF-008)

Ejecutada: `2b15109` (solo pruebas).

- **Antes:** `motor_cedial/m11.py` 88,0 % y `motor_cedial/m12.py` 88,1 % (líneas y ramas; medido en `T-F04-02`), con tres pruebas cada uno. Por eso `python scripts/qualitat.py cobertura` no pasaba.
- **Después** (log de la tarea, no repetido aquí): 100 % y 100 %, con diez pruebas en `tests/test_m11.py` (clase `M11Tests`, `tests/test_m11.py:135`) y once en `tests/test_m12.py` (clase `M12Tests`, `tests/test_m12.py:81`). Cada prueba comprueba un comportamiento (regla aplicada, estado, motivo), no solo que la línea se ejecuta.
- **No se toca `motor_cedial/`** (ADR-004). Dos pruebas fijan un comportamiento que puede ser un defecto del motor, y otro no tiene prueba que lo fije: no se corrigen aquí; están preguntados en `Q-050` y `Q-051`.
- Test primero: no hay comportamiento nuevo, así que las pruebas pasan al escribirse. La evidencia es la cobertura antes y después (§5.14).

### 5.9. `T-009` — Endurecimiento del servidor (corrección; hallazgos H-04, H-14, H-15, H-16 y H-21 de `docs/auditorias/T-F04-07.md`)

Ejecutada: `334b08e` (pruebas) → `037db92` (código). Tarea de corrección creada después del primer diseño, a partir de la auditoría de la fase 4. Todo el cambio está en `portal/serveix.py`, más una frase de `portal/README.md`.

| # | Qué cambia | Dónde | Por qué | Prueba |
|---|---|---|---|---|
| 1 | Una longitud declarada (`Content-Length`) que no son de 1 a 10 cifras planas recibe `400` con `PET-400` y cierre, con cualquier método | `MIDA`, `portal/serveix.py:214-216`; `Peticio.llegible`, `:817-826`; `Peticio.parse_request`, `:804-807` | Las cifras de otros alfabetos pasaban la comprobación y hacían fallar la conversión; miles de cifras, también: la petición acababa en `INT-500` (H-04) | `tests/test_observabilitat.py:493` |
| 2 | Una dirección que no se puede descomponer (corchetes mal formados) recibe `400` con `PET-400` | `portal/serveix.py:822-825` | Acababa en `INT-500` (H-04) | `tests/test_observabilitat.py:508` |
| 3 | `/salut` comprueba que se puede escribir **escribiendo**: crea y borra `<carpeta de datos>/.prova`. Si no puede, `503` con `SAL-503` y el texto «El servidor no pot desar l’expedient.» | `PROVA`, `portal/serveix.py:221`; `Magatzem.prova_d_escriure`, `:562-566`; `Magatzem.disponible`, `:581-583`; `Peticio.salut`, `:1002-1007` | Antes miraba que las carpetas existieran y sus permisos: no veía un disco lleno ni un volumen de solo lectura (H-14) | `tests/test_observabilitat.py:562` |
| 4 | Lo visto vale 5 s: la plataforma consulta `/salut` cada pocos segundos y no se escribe en cada consulta | `MEMORIA_SALUT`, `portal/serveix.py:219`; `Magatzem.s_hi_pot_escriure`, `:568-579` | No convertir la comprobación de salud en una carga de escrituras | `tests/test_observabilitat.py:575` |
| 5 | El fichero de comprobación está en la raíz de la carpeta de datos, fuera de las carpetas del expediente: no sale en el estado, no cuenta como fichero del expediente y no se audita | `portal/serveix.py:220-221`, `:564` | Que la comprobación no ensucie el expediente ni la auditoría | `tests/test_observabilitat.py:586` |
| 6 | En el log, el método se recorta a 16 caracteres y lo que dice una excepción a 400, conservando el tipo de la excepción y el fichero y la línea donde ocurrió | `MAXIM_METODE` y `MAXIM_DETALL`, `portal/serveix.py:223`; `retalla`, `:268-270`; `detall_de`, `:273-277`; `:882` | Lo que envía el cliente no puede hacer crecer una línea de log sin límite (H-15). `path` ya estaba acotado a 200 (`portal/serveix.py:880`) | `tests/test_observabilitat.py:603` |
| 7 | `PET-400`, `PET-414` y `PET-431` tienen su prueba: estado, código y línea `WARN` | Sin cambio de código: `Peticio.send_error`, `portal/serveix.py:845-857` | No tenían prueba (H-16) | `tests/test_observabilitat.py:520`, `:530`, `:538` |
| 8 | `portal/README.md` dice que `/salut` puede responder `503` | `portal/README.md` | Decía otra cosa (H-21) | Sin prueba: es documentación |

Precisiones:

- **La respuesta `503` es texto plano**, como todas las de error. El fichero de la tarea habla de un campo `storage: error` (`tareas/revision/T-009_endurecimiento_del_servidor.md:45`): no existe en el código ni en las specs. Vale el código.
- **Una longitud de 11 cifras o más recibe `PET-400`, no `DAD-413`:** el límite real, 1 MiB, tiene 7 cifras.
- **Efecto en el despliegue, sin verificar:** si la plataforma usa `/salut` como comprobación de salud y la escritura falla, reiniciará el servicio. Es lo que se quiere con un volumen que no se puede escribir, pero no se ha probado en Sliplane (`T-F09-05`). El fallo de escritura se simula en la prueba; no se ha probado con un disco lleno.
- **Pruebas de guarda:** las tres de la fila 7 y la de la fila 5 pasaron a la primera: describen lo que el código ya hacía (§5.14).
- **Lo que `T-009` no cubre:** la segunda mitad de H-05, leer el cuerpo antes de autenticar (§8.2; `Q-056`).
- **Citas del fichero de la tarea que no valen:** «§4» del dictamen, cuyos hallazgos se enumeran en su §6 (en su §4 se comentan algunos, como H-04 en `docs/auditorias/T-F04-07.md:239`), y `Peticio.cos`, un método que no existe (la lectura del cuerpo está en `Peticio.canvia`).

### 5.10. `T-010` — Puerta de calidad y cadena de suministro del CI (corrección; hallazgos H-06, H-07, H-11, H-12, H-18, H-19, H-23 y H-24 de `docs/auditorias/T-F04-07.md`)

En curso en `aa306fe`; ejecutada después (`e560ac7` → `a415f0d`; log `docs/logs/T-010_20261214-2337.md`). Lo que sigue es el diseño, tomado del fichero de la tarea; después de la tabla, lo que la ejecución decidió. No cambia el producto: ni `portal/`, ni las páginas, ni el motor.

| # | Qué cambia | Dónde | Por qué | Prueba prevista |
|---|---|---|---|---|
| 1 | Las comprobaciones `motor` y `duplicacio` fallan si la herramienta no se ejecuta, termina con un error propio o su salida no es la esperada | `scripts/qualitat.py` | Hoy pasan: una puerta que no mide da verde (H-06) | `tests/test_qualitat.py`: `test_a_check_whose_tool_does_not_run_fails`, `test_a_check_whose_tool_answers_nonsense_fails` |
| 2 | `scripts/qualitat.py` tiene pruebas de lo que decide: código de salida, comprobación desconocida y la línea base del motor (peor falla; igual o mejor pasa) | `tests/test_qualitat.py` (nuevo) | Código sin pruebas (H-07) | Las del fichero; sus nombres no están fijados en la tarea |
| 3 | `scripts/sbom.py` tiene pruebas: componentes del fichero de dependencias, del intérprete del navegador y formato del documento | `tests/test_sbom.py` (nuevo) | Ídem (H-07) | Las del fichero; ídem |
| 4 | La rama de `portal/obte_pyodide.py` que no tenía prueba la tiene | `tests/test_desplegament.py` | Ídem (H-07) | Sin nombre fijado en la tarea |
| 5 | Toda acción de terceros de los flujos se fija por huella de commit de 40 cifras hexadecimales, con la versión en un comentario; la imagen del análisis dinámico, por resumen. La prueba de guarda actual, que exige etiquetas de versión (`tests/test_workflows.py:163-170`), se cambia | `.github/workflows/*.yml`, `tests/test_workflows.py` | Estándar §7.5; riesgo propuesto R-018 (H-11). **Espera `Q-049`** | `test_every_action_is_pinned_to_a_commit` |
| 6 | La procedencia se firma solo al integrar en la rama principal, no en las Pull Requests; el comentario dice qué artefacto firma de verdad | `.github/workflows/portal.yml` | Se firmaba un commit de fusión efímero, y el comentario decía que el artefacto era el desplegado (H-12). **Espera `Q-047`** | `test_provenance_is_signed_only_on_the_main_branch` |
| 7 | Cada trabajo de cada flujo tiene `timeout-minutes` | `.github/workflows/*.yml` | Un trabajo colgado consume hasta seis horas (H-24) | `test_every_job_has_a_time_limit` |
| 8 | La longitud de línea (≤ 120) se comprueba, o la regla se reescribe para decir lo que se comprueba; lo mismo con las anotaciones de tipos | `pyproject.toml`, `docs/generada/reglas_desarrollo.md` | Tres reglas no coinciden con lo configurado (H-18) | En `tests/test_qualitat.py` o en `tests/test_workflows.py`, según lo que se decida |
| 9 | Las referencias a ficheros que no existen se corrigen o se marcan como pendientes de su tarea | `.env.example`, `.github/workflows/qualitat.yml` | H-19 | Sin prueba: es documentación y configuración |

**Lo que la tarea no fijaba lo decidió su ejecución,** y está en su log: los minutos de `timeout-minutes` de cada trabajo; de qué etiqueta sale cada huella (once acciones fijadas por huella de commit y la imagen del análisis dinámico por resumen, leídas del repositorio de cada acción); y, en la fila 8, **reescribir las reglas en vez de endurecerlas**: la longitud de línea deja de figurar como umbral y las anotaciones de tipos se exigen solo en `scripts/` (`Q-077`). Para las filas 5 y 6 cambió dos pruebas que ya existían en `tests/test_workflows.py`: la que exigía etiquetas de versión y otra que exigía firmar en las Pull Requests del propio repositorio. Las cinco pruebas con nombre de la tabla existen en `a415f0d` (`tests/test_qualitat.py:249`, `:273` @ `a415f0d`; `tests/test_workflows.py:114`, `:192`, `:213` @ `a415f0d`).

Límites, que la tarea ya declara o que señaló el dictamen:

- **H-23 (alcance del SBOM, `pip-tools` sin fijar, versiones de `railpack.json`) no tiene fila.** El criterio de la tarea dice «corregido o registrado como excepción propuesta». Dos de sus tres partes quedan fuera de lo que la tarea puede modificar (`requirements-dev.in` no está en su lista; `railpack.json` está prohibido). Este diseño no crea otra tarea: lo que `T-010` no pueda corregir va como excepción propuesta a `T-F07-03` (§8.2). La ejecución lo dejó así: el inventario declara ahora su alcance; `pip-tools` sin fijar y las versiones no exactas de `railpack.json` quedan como excepción propuesta, sin fecha (`Q-079`).
- **Las filas 2 a 4 son pruebas de código que ya existe:** no pueden tener un rojo real (§5.14). La ejecución lo confirma: en las filas 2 y 3 hay rojo solo de lo que es nuevo, y en la 4 no lo hay. `scripts/` sigue además fuera de la medida de cobertura (`Q-076`).
- **Nada de esto se puede verificar en GitHub** mientras la rama no se suba (`Q-044`): los flujos no se han ejecutado. Con las huellas fijadas, nadie avisa de versiones nuevas ni de correcciones de seguridad (`Q-078`).
- Es un cambio sensible (infraestructura: el CI): necesita además la revisión de otra persona, y hoy no la hay (Q-018 del resumen).

### 5.11. `T-011` — Tiempo máximo total para recibir una petición (corrección; hallazgo H-04 de `docs/auditorias/T-I01-04.md`)

Ejecutada: `e42b1b0` (pruebas) → `9efc532` (código). Creada a partir del dictamen de este diseño.

**El problema.** `T-003` puso el tiempo máximo en el `socket`: 30 s para cada lectura. Quien envía un octeto cada pocos segundos no lo agota nunca y retiene un hilo sin límite, que es justo la amenaza que el control quería cerrar (A-09).

**Lo construido.**

| # | Qué cambia | Dónde | Prueba |
|---|---|---|---|
| 1 | Una petición tiene 30 s **para llegar entera**, cabeceras y cuerpo, por despacio o seguido que lleguen sus octetos. La clase `Entrada` envuelve la conexión: guarda el instante límite y, antes de cada lectura, da al `socket` solo el tiempo que queda; si no queda, se comporta como un tiempo agotado | `Entrada`, `portal/serveix.py:720-747`; `Peticio.setup`, `:767-773` | `tests/test_limits.py:270` (cabeceras gota a gota), `:279` (cuerpo gota a gota) |
| 2 | El tiempo vuelve a contar al empezar cada petición de una misma conexión, incluida la espera hasta que llega. Una conexión abierta que no pide nada se cierra a los 30 s, sin respuesta | `Entrada.comenca`, `portal/serveix.py:734-736`; `:784` | La conexión que no dice nada: `tests/test_limits.py:239`. Que el tiempo vuelve a contar entre dos peticiones de una misma conexión no tiene prueba propia |
| 3 | El tope es para lo que llega, no para lo que se envía. Una respuesta se envía en trozos de 64 KiB, y cada trozo tiene sus 30 s | `TROS`, `portal/serveix.py:213`; `Peticio.envia`, `:908-911`; `:745-747` | `tests/test_limits.py:293`, `:312` |
| 4 | Lo que no llega a tiempo recibe `408` con `PET-408` y cierre, tanto en las cabeceras como en el cuerpo | `portal/serveix.py:800-803`, `:1090-1093`, `:853-855` | `tests/test_limits.py:217`, `:232` |

**Por qué la fila 3**, que el dictamen no pedía: con un tiempo máximo en el `socket`, enviar de una vez un fichero grande (el intérprete del navegador pesa varios MiB) tenía que acabar en 30 s; a quien descarga despacio se le cortaba. Con trozos, cada uno tiene su plazo.

**Consecuencias que hay que conocer:**

- Subir un fichero de 1 MiB, el tamaño máximo, a menos de unos 35 KiB por segundo recibe `408`. El resumen no fija una velocidad mínima de conexión.
- Una descarga no tiene tope total: quien lee muy despacio, pero sin parar más de 30 s por trozo, mantiene su hilo. Es la mitad de A-09 que este control no cierra.
- **La decisión sigue abierta.** `T-011` construyó la lectura que dicen la spec base y el criterio de RS-12, sin esperar la respuesta a `Q-052`. Si el responsable prefiere el tiempo de inactividad, se deshace con `git revert 9efc532` y este apartado y §5.3 se corrigen.
- El comentario de la constante sigue describiendo un tiempo de inactividad (`portal/serveix.py:207-208`). Es un resto, que `T-013` tampoco tocó: se corrige en la limpieza del incremento, `T-I01-05`.
- **Sin verificar:** Python 3.9, Linux y el CI. La prueba de la descarga lenta (`tests/test_limits.py:293`) no puede fallar en Windows, donde el sistema acepta de una vez todo lo que se le da a enviar: allí pasó antes y después del cambio (log de la tarea). La que falla sin la corrección es la que mira el tamaño de los trozos (`tests/test_limits.py:312`).

### 5.12. `T-012` — Accesibilidad de lo que crea el JavaScript (corrección; `Q-059`, `Q-060`)

Ejecutada: `916ce60` (pruebas, en rojo) → `7f20de0` (código); en `tareas/revision/` desde `ac79b53`. Log: `docs/logs/T-012_20261214-2359.md`. Las citas de este apartado son de `7f20de0`, salvo que digan otro. Nace del log de `T-006`, que encontró leyendo un incumplimiento de RNF-006 que su test no ve: el formulario crea con JavaScript, por cada pregunta de texto libre, un `textarea` sin nombre accesible, y los grupos de opciones no tienen nombre de grupo. Lo que sigue es el diseño de la tarea y, en cada punto, lo que la ejecución hizo (log de la tarea; nada se ha repetido para escribir este documento).

**Enfoque.** Las mismas reglas de §5.6, aplicadas al HTML que el script de cada página escribe. El script se ejecuta con Node y un DOM mínimo, sin bibliotecas nuevas, como ya hacen otras pruebas del proyecto (`tests/test_revisor_antecedents.py`, `tests/test_expedient_navegador.py`); el HTML que produce se pasa al mismo analizador de `tests/test_accessibilitat.py`. El DOM mínimo es un fichero nuevo, `tests/dom_minim.js` (935 líneas, solo `fs`, `path` y `vm` de Node), que la tarea preveía como «fichero de apoyo».

| # | Comportamiento | Prueba (`tests/test_accessibilitat.py` @ `7f20de0`) | Resultado |
|---|---|---|---|
| 1 | Cada campo que crea el JavaScript del formulario tiene nombre accesible (el `textarea` de las preguntas de texto libre) | `test_every_control_the_form_script_writes_has_an_accessible_name`, `:1047` | **Rojo real:** 51 incumplimientos (los 50 `textarea` de texto libre y el campo `expedient`); verde con la corrección |
| 2 | Cada grupo de opciones que crea el formulario tiene nombre de grupo: `fieldset` con `legend`, o `role="group"` o `radiogroup` con `aria-labelledby` | `test_every_group_of_options_the_form_script_writes_has_a_name`, `:1050` | **Rojo real:** 64 incumplimientos (los 64 grupos); verde con la corrección |
| 3 | Los controles, botones, enlaces e imágenes que crea el JavaScript del revisor cumplen las mismas reglas que el HTML publicado | `test_every_control_the_reviewer_script_writes_has_an_accessible_name`, `:1055` | **Sin rojo:** el revisor no tenía incumplimientos (0 en tres usos de la página). No hubo nada que corregir |
| 4 | La detección funciona sobre HTML creado por un script: una página mínima cuyo script escribe un campo sin nombre da un incumplimiento | `test_a_control_written_by_a_script_without_a_name_is_detected`, `:1058` | **Sin rojo con el fichero final:** es una prueba de detección, que se queda en la batería (§5.14). La primera vez falló por un defecto del propio DOM mínimo |

- **Corrección (`7f20de0`, solo `formulari/index.html`):** el enunciado de cada pregunta lleva identificador (`<h3 id="p-${id}">`, `:405`); el `textarea` y el grupo de opciones toman su nombre de él con `aria-labelledby` (`:401`), y el grupo lleva `role="radiogroup"` o `role="group"` si admite varias respuestas (`:400`). `revisor/index.html`, `motor/index.html`, `motor/pont.js`, `pipeline/index.html` y `demo/index.html` no cambian: no hizo falta. Sin cambiar la disposición ni la identidad.
- **Un incumplimiento que `Q-059` no recogía:** el campo «Identificador d’expedient» no tenía nombre accesible en un navegador, porque su `id="expedient"` repetía el de la sección (`formulari/index.html:107` @ `aa306fe`) y una etiqueta `for` es del primer elemento con ese identificador. La corrección cambia el ancla de la primera sección del índice, de `#expedient` a `#identificacio` (`:103`, `:107`): es lo único visible. Si es lo que se quiere: `Q-080`.
- **Lo que no toca:** el contorno del foco (`Q-061`), que es una decisión de identidad pendiente.
- **Límites que la tarea obliga a declarar, y su log declara:** el DOM mínimo no es un navegador. No ejecuta el motor, de modo que lo que las páginas escriben con el motor en marcha (`motor/pont.js:233-251`, las tablas de `motor/index.html`) no se comprueba; `motor/index.html`, `demo/index.html` y `pipeline/index.html` solo se midieron de apoyo (0 incumplimientos) y fuera de la batería (`Q-081`). Código que no se ejecuta nunca y parece sobrar: `Q-082`. Sin tiempo máximo para la carga del motor: `Q-083`. La revisión manual de `T-F06-05` sigue haciendo falta; el supuesto de que un lector de pantalla anuncia bien `role="radiogroup"` con `aria-labelledby` no se ha probado con ninguno.
- **Pruebas de `T-006`:** las 19 pasan sin cambiar ninguna expectativa, aunque por dentro cambió cómo se busca la etiqueta de un campo y cómo se dice dónde está un elemento.
- **Resultado de la batería** (su log, una vez): 543 pruebas, 0 fallos.
- El fichero de la tarea la marca como cambio sensible «(registros y datos del expediente)». No toca ni lo uno ni lo otro: es un resto de la plantilla, igual que en `T-011` y `T-013`. No se edita aquí (`Q-160`).

### 5.13. `T-013` — Cola de escucha y límite de escrituras configurable (corrección; hallazgos 1 y 2 de las medidas de `T-007`; `Q-068`, `Q-070`)

Creada (`f98c7c1`) y ejecutada (`fc1e5fa` → `f75e6c3`) después de `aa306fe`, mientras se escribía la segunda versión de este diseño; en `tareas/revision/` desde `613b803`. Log: `docs/logs/T-013_20261214-2345.md`. No estaba en ningún diseño anterior. Todas las citas de este apartado son de `f75e6c3`.

| # | Qué cambia | Dónde | Por qué | Prueba |
|---|---|---|---|---|
| 1 | El servidor pide al sistema una cola de escucha de 128 conexiones | `Servidor.request_queue_size`, `portal/serveix.py:1165` @ `f75e6c3` | Heredaba 5: con 20 clientes a la vez había conexiones que esperaban hasta 1 s a ser aceptadas, y con 100 se rechazaban, sin que el servidor lo registrara ni lo contara (medido por `T-007`; `Q-068`) | Sesenta conexiones que llegan a la vez no se rechazan: `tests/test_limits.py:341` @ `f75e6c3` |
| 2 | `CEDIAL_ESCRIPTURES_PER_MINUT` fija cuántas escrituras por minuto puede hacer cada dirección. Sin la variable, las 300 de §5.3 | `ESCRIPTURES`, `portal/serveix.py:98` @ `f75e6c3`; `limits_de`, `portal/serveix.py:717-725` @ `f75e6c3`; `main`, `portal/serveix.py:1214` @ `f75e6c3` | Una evaluación completa son 76 escrituras; si la plataforma presenta a todas las personas con la misma dirección (`Q-022`), cuatro en un minuto frenan al resto. El valor por defecto **no** cambia: subirlo es decisión del responsable (`Q-070`) | `tests/test_limits.py:357`, `:366`, `:372` @ `f75e6c3` |
| 3 | Un valor que no es un entero de 1 a 100 000 impide arrancar (`ENG-001`, código 2), con un mensaje que nombra la variable | `portal/serveix.py:722-723` @ `f75e6c3` | Como ya pasaba con `PORT`: una configuración mal escrita no puede acabar en un límite distinto del que se pidió | `tests/test_limits.py:385` @ `f75e6c3` |
| 4 | Un puerto escrito con cifras que no son un número se rechaza con el mensaje de siempre, no con una traza | `ENTER`, `portal/serveix.py:223` @ `f75e6c3` | Visto al ejecutar la tarea; no viene de ningún hallazgo | `tests/test_limits.py:411` @ `f75e6c3` |
| 5 | `.env.example` y `portal/README.md` describen la variable | `.env.example:20-23` @ `f75e6c3` | Documentación | Sin prueba propia |

Precisiones:

- **Solo el número de escrituras es configurable.** La ventana de un minuto, el límite de credenciales no válidas (10 en 5 minutos) y el tiempo máximo siguen siendo constantes del módulo.
- **Un valor muy alto deja el límite sin efecto práctico** (el máximo admitido es 100 000 por minuto), y la línea de arranque no dice qué límite está en vigor (`portal/serveix.py:1233-1242` @ `f75e6c3`): solo se sabe mirando la configuración del despliegue. Si la línea de arranque, o una métrica, debe decirlo es la pregunta `Q-086`; no hay tarea para ello.
- **Lo que la cola mejora con 20 y con 100 clientes lo midió `T-007` con una subclase de prueba,** no con el código final: el log de `T-013` declara que no repitió la medida. En Linux el sistema recorta la cola pedida si su máximo es menor, y detrás del proxy del despliegue las conexiones las abre el proxy. Sin verificar en ninguno de los dos.
- **La base:** la variable ya está en la lista de variables de la base re-sincronizada (§1.4), que no está auditada.
- La fila 4 no viene de ningún hallazgo: la tarea se amplió al ejecutarla, y su log lo dice.
- Es un cambio sensible (límite de peticiones y arranque): necesita la revisión de otra persona, y hoy no la hay (Q-018 del resumen).
- Depende de `T-007`, `T-010` y `T-011`, las tres en `tareas/revision/`, no terminadas (`Q-027`).

### 5.14. Qué evidencia tienen las pruebas que describen código que ya existe

`AGENTS.md` §10 pide, sin excepciones, un rojo antes de cada verde. Una prueba que describe lo que el código ya hace no puede fallar por el motivo esperado: o pasa a la primera, o habría que fabricar el fallo. Varias tareas de este incremento tienen pruebas así. Este diseño no decide si se acepta ni con qué evidencia: está preguntado en `Q-055`. Lo que sí hace es dejar escrito qué evidencia hay en cada caso, para que la respuesta se dé sobre hechos:

| Caso | Tareas y pruebas | Evidencia que sustituye al rojo | Estado |
|---|---|---|---|
| Pruebas que suben la cobertura de código que no se puede tocar | `T-008` (las de `tests/test_m11.py` y `tests/test_m12.py`) | La cobertura antes y después: 88,0 % y 88,1 % → 100 % y 100 %. Además, declarado en el log y no repetido: cambiando una a una las 21 líneas que antes no se cubrían, las pruebas nuevas fallaron en las 21 | Hecho |
| Comprobaciones que no encontraron nada que corregir | `T-006`: siete de sus ocho comprobaciones | Pruebas de detección: once pruebas con páginas mínimas que contienen el fallo, y que se quedan en la batería (`tests/test_accessibilitat.py:969-1160`) | Hecho |
| Pruebas de guarda de lo que ya se cumplía | `T-003`: el origen (`tests/test_limits.py:337`) y la petición que llega a tiempo (`:246`). `T-009`: `PET-400`, `PET-414`, `PET-431` y «la comprobación no deja nada» (§5.9). `T-011`: la descarga lenta en Windows (§5.11) | Ninguna, más allá de declararlo: el log de cada tarea dice que pasaron a la primera | Hecho; es el caso más débil |
| Pruebas de herramientas que ya existen | `T-010`, filas 2 a 4 | Según su log: en las filas 2 y 3, rojo solo de lo que es nuevo, y para lo demás una detección que el log describe; en la fila 4, ninguna. La cobertura de `scripts/` no se mide en la puerta (`Q-076`) | Hecho; parcial |
| Un guion de medida fuera de la batería | `T-007` | El rojo registrado es el esqueleto del guion sin ninguna medida (`22e91a9`) y, para la concurrencia, el escenario contra una escritura deliberadamente no atómica, que el guion conserva como opción (`--escriptura-a-trossos`): con ella ve lecturas a medias. Nada dentro de la batería prueba al guion mismo: qué pasa si un umbral se incumple, o el formato del informe | Hecho; es el caso que el dictamen discute |
| Una prueba que solo tiene rojo si encuentra algo | `T-012`, fila 3 (el revisor no tenía incumplimientos) | La prueba de detección de su fila 4, que tampoco tuvo rojo con el fichero final y se queda en la batería. Las filas 1 y 2 sí tuvieron rojo real (51 y 64 incumplimientos) | Hecho |
| Una prueba que lee el código y no ejecuta la página | `T-014`, filas 1 y 2 (§5.15) | Rojo real: las dos pruebas fallan en `8ee2b73` porque el código tenía `omit`. La fila 3, que es lo que importa al usuario, no tiene prueba automática: una comprobación manual en un navegador, antes (falla) y después (carga), declarada en su log | Hecho; la fila 3, manual (`Q-161`) |

Lo que el dictamen propone y este diseño recoge como recomendación, sin poder imponerlo a tareas que ya tienen su fichero: en `T-007`, pruebas rápidas dentro de la batería de lo que el guion decide (umbral incumplido → código 1; formato del informe), con medidas inyectadas. No crea una tarea nueva: si la respuesta a `Q-055` lo exige, hace falta una tarea de corrección o se recoge en `T-I01-06`.

### 5.15. `T-014` — El motor se carga en el navegador cuando el servicio pide contraseña (corrección; RF-026, RF-028; CA-026, CA-028)

Creada y ejecutada después de `aa306fe`: la prueba en rojo, `8ee2b73` (00:20 del 2026-12-15, en el mismo commit que su fichero de tarea); el código, `5d5d973` (00:22); en `tareas/revision/` desde `521a045`. Log: `docs/logs/T-014_20261215-0023.md`. Fichero: `tareas/revision/T-014_el_motor_carga_con_contrasena.md`, que en `fe588de` ya cita RF-026, RF-028, CA-026 y CA-028 (no RF-029, RF-031 ni KPI-01, como decía en `8ee2b73`). Todas las citas de este apartado son de `5d5d973`.

**El problema.** Con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` fijadas, el servidor responde `401` a toda petición que no lleve la credencial, salvo `/salut` (RF-028). El hilo del motor (`motor/treballador.mjs`) y la página del expediente (`motor/index.html`) pedían sus ficheros con `credentials: 'omit'`: el navegador no enviaba la credencial y el motor no se cargaba («El motor s’ha aturat: No s’ha pogut llegir paquet.json (401).»). Con contraseña nadie podía evaluar ningún módulo, es decir, el circuito de RF-026 no funcionaba. El `omit` venía del 2026-12-09 (`f9b98f9`), anterior a la contraseña (`646882d`); ninguna prueba lo detectó porque la batería no ejecuta las páginas contra un servidor con contraseña. Lo señaló el log de `T-F06-06` leyendo el código, y la tarea lo confirmó en un navegador real antes de corregirlo.

| # | Qué cambia | Dónde | Prueba |
|---|---|---|---|
| 1 | Ninguna petición de las páginas al propio sitio se hace con `credentials: 'omit'`: todas usan `same-origin` | `motor/index.html:381` (la entrada de cada módulo del expediente sintético, `fetch('../demo/' + modul + '/entrada.json', …)`) | `tests/test_motor_navegador.py:607`, `test_no_request_to_the_site_leaves_the_password_behind` |
| 2 | El hilo del motor pide sus ficheros con `same-origin` y solo al propio sitio | `motor/treballador.mjs:15`; la restricción al propio sitio, `:12` (sin cambio) | `tests/test_motor_navegador.py:616`, `test_the_engine_thread_asks_for_its_files_with_the_password_of_the_page` |
| 3 | Con un servicio local con contraseña, la página del expediente carga el motor («Motor a punt.») y evalúa los 19 módulos | Los dos ficheros anteriores | Sin prueba automática: comprobación manual en un navegador (Chromium del entorno de desarrollo), antes y después, con su resultado en el log |

- **Cambio mínimo:** dos palabras (`omit` → `same-origin`) y un comentario. `same-origin` es el valor por defecto de `fetch`, de modo que sin contraseña no cambia nada. Ningún cambio en `portal/serveix.py`, en las rutas, en las respuestas ni en el motor (ADR-004).
- **Qué prueban las dos pruebas de la batería, y qué no.** Son estáticas: leen el texto de las páginas y exigen `same-origin` en toda petición con `credentials` y en la del hilo del motor. Fallaban en `8ee2b73` (`{'motor/index.html': ['omit'], 'motor/treballador.mjs': ['omit']} != {}`) y pasan en `5d5d973`. No ejecutan las páginas contra un servidor con contraseña: lo que el usuario ve, la fila 3, solo se ha comprobado a mano, en Chromium, no en Firefox ni Safari ni en Sliplane. La prueba de que el defecto no vuelve es una lectura del código; no hay prueba de que el circuito funcione con contraseña (`Q-161`).
- **Qué corrige respecto a los criterios del resumen.** Lo que se rompía es RF-026 (tramitar el expediente en el navegador) cuando RF-028 (acceso con contraseña) está activo. CA-026 se comprueba sin contraseña y CA-028 solo comprueba que con contraseña no se sirve nada sin ella (`docs/RESUMEN_PROYECTO.md:295`, `:297`): ninguno exige que el circuito funcione con contraseña. Qué criterio lo recoge y con qué prueba es `Q-161`, que nombra la verificación de RF-026 y RF-028 en `T-I01-06`: hasta que se responda, ese caso no tiene criterio de aceptación.
- **Amenaza.** Es A-33 (§6): que la credencial viaje a otro sitio. `same-origin` solo la envía al propio sitio, y el hilo del motor rechaza cualquier dirección que no sea del propio sitio y de su carpeta (`motor/treballador.mjs:12`); `test_the_page_asks_only_for_files_of_its_own_site` (`tests/test_motor_navegador.py:324`) sigue pasando.
- **Es un cambio sensible** (autenticación: cómo pide sus ficheros el motor cuando el servicio pide contraseña): necesita además la revisión de otra persona, y hoy no la hay (Q-018 del resumen).
- **La batería completa con este cambio:** el log de la tarea ejecutó solo `tests/test_motor_navegador.py` y `tests/test_expedient_navegador.py`; la completa la ejecutó después la limpieza `T-I01-05`: 545 pruebas en verde sobre `44207d0` (entonces el último cambio de código; hoy lo es `a077c62`), del que `5d5d973` es antecesor, con las catorce tareas, `docs/logs/T-I01-05_20261215-0030.md:32-46`. Hay además una ejecución nueva: 545 pruebas, `OK`, 0 omitidas, con `CEDIAL_EXIGEIX_PYODIDE=1`, el 2026-12-15 de 01:35:53 a 01:38:09 sobre `a7dee0e`, cuyo código es idéntico al de `44207d0` (solo cambian `portal/README.md` y `GUIA-VALIDACIO.md`, de `T-015`); la registra `docs/logs/T-I01-05_20261215-0139.md` §2. **Después, `T-016` y `T-017`** cambiaron código (`a077c62` y `ad6c3bd`); la de `T-017`, con `CEDIAL_EXIGEIX_PYODIDE=1` sobre `ad6c3bd`, da 547 pruebas, `OK`, 95,0 % (`docs/logs/T-017_20261215-0238.md` §5). `T-016` cambió una línea (`a077c62`): la puerta completa de su log, con `CEDIAL_EXIGEIX_PYODIDE=1` sobre `a077c62`, da 546 pruebas, `OK`, y 95,0 % de cobertura (`docs/logs/T-016_20261215-0158.md` §5); las 545 pruebas de `T-I01-05` y de la ejecución sobre `a7dee0e` son de antes de `T-016` y las repeticiones de `T-I01-05` las rehacen (`docs/generada/plan_implementacion.md` §6). **Sin verificar:** cualquier navegador que no sea Chromium.
- Su fichero modifica `motor/index.html`, que también pueden modificar `T-006` (que lo modificó) y `T-012` (que no lo tocó), sin dependencia declarada entre ellas: parejas 10 y 11 de `docs/generada/plan_implementacion.md` §4.1.

### 5.16. `T-015` — Las guías del producto dicen lo que añadió I01 (corrección de documentación; RF-028, RF-029, RF-030, RF-031; CA-028)

Creada (`30780e3`, 01:01 del 2026-12-15) y ejecutada (`cfb7982`, 01:02) después de `aa306fe` y de la segunda versión de este diseño; en `tareas/revision/` desde `cfb7982`. Fichero: `tareas/revision/T-015_guias_del_producto_al_dia_con_i01.md`. Log: `docs/logs/T-015_20261215-0101.md`. Nace del `FAIL` propuesto por `T-I01-08` para los documentos del producto afectados por I01 (`docs/generada/incrementos/I01/documentacion.md`) y de `Q-159`. Depende solo de `T-I01-04`. Lo que sigue sale de su fichero y de su log; no se ha leído el texto de las guías para escribirlo.

**El problema.** Después de I01, las dos guías del producto no decían lo que el servidor hace: qué queda registrado y auditado, que `/metriques` pide la credencial, los límites y el `429`, el tope de 30 s para recibir una petición, cómo comprobar un despliegue y cómo copiar y restaurar el expediente. Y una frase de `portal/README.md` (`:107` en `fe588de`) afirmaba algo que el código no hace.

| # | Qué cambia | Dónde | Prueba |
|---|---|---|---|
| 1 | `portal/README.md` dice qué se registra y se audita (con `python portal/auditoria.py verifica`), que `/metriques` pide la credencial, los límites y el `429`, y los 30 s para recibir una petición; corrige la frase falsa | `portal/README.md` | Ninguna automática (ver abajo) |
| 2 | `portal/README.md` explica cómo comprobar un despliegue (navegador, `portal/fum.py`, flujo «Verifica el desplegament») y cómo copiar y restaurar (`portal/copia.py`) | `portal/README.md` | Ninguna automática |
| 3 | `GUIA-VALIDACIO.md` dice que los cambios quedan anotados en una auditoría que solo ve quien administra, y qué hacer ante «Massa peticions seguides» | `GUIA-VALIDACIO.md` (2 líneas) | Ninguna automática |

- **Sin rojo ni verde, y no puede tenerlos:** no hay comportamiento ejecutable que una prueba pueda poner en rojo, y añadir una cambiaría el código, que era el de `44207d0` cuando se ejecutó la tarea (el último cambio de código es hoy `a077c62`, de `T-016`). El fichero de la tarea y el log lo declaran (§5.1 del log); ninguna prueba de la batería lee las dos guías. Es una excepción más a «test primero» que el responsable decide, y se añade a las de §5.14 (`Q-055`).
- **Evidencia que sí hay:** el log da, por cada dato nuevo de las guías, su fuente en el código (`docs/logs/T-015_20261215-0101.md` §4) y las opciones de cada orden salen de su `--help`. El código no cambia: `git diff 44207d0 -- portal/*.py motor tests formulari revisor pipeline demo marca` vacío, según el log (§5).
- **Quién ve qué:** la guía del validador (`GUIA-VALIDACIO.md`) y la de quien despliega (`portal/README.md`) siguen en catalán, como el producto; esta tarea no cambia ninguna página.
- **Sin verificar:** que Sliplane muestre la salida estándar como registros del servicio (el texto lo da por hecho; no hay despliegue), y ninguna orden contra un servicio desplegado. Queda abierta `Q-158` (el comentario de `TEMPS_CONNEXIO`) y la guía avisa de usar `https://` por `Q-065` y `Q-073`.
- **Sobre `Q-159`:** la tarea la responde en parte; falta la aprobación del responsable.
- **No es un cambio sensible** (no toca autenticación, autorización, datos ni infraestructura: solo documentación del producto).
- Su fichero modifica `portal/README.md`, que también pueden modificar `T-009` (lo modificó, en la frase que `T-015` reescribió) y `T-013` (lo modificó, en la fila de una variable), sin dependencia declarada con ellas: parejas 12 y 13 de `docs/generada/plan_implementacion.md` §4.1. Si entran en la excepción es `Q-189`.
- **Repeticiones que `T-015` obliga a hacer:** `T-I01-05` (00:33) y `T-I01-08` (00:53) se ejecutaron antes de que existiera `T-015` (01:01). `T-I01-05` se repite para constatar que `T-015` no cambia código (solo `portal/README.md` y `GUIA-VALIDACIO.md`) y `T-I01-08` para comprobar las guías tras `T-015`; las dos las lanza el agente que coordina (`docs/generada/plan_implementacion.md` §6).

### 5.17. `T-016` — La página del expediente sintético no llama prototipo a la aplicación (corrección con código; RF-024; CA-024)

Creada (`14de60a`, 01:53 del 2026-12-15) y ejecutada (rojo `908cf97`, verde `a077c62`, ambos a las 01:54) después de `aa306fe`, de la tercera auditoría (`42f4619`) y de la cuarta versión de este diseño; en `tareas/revision/` desde `6ffd07e`. Fichero: `tareas/revision/T-016_la_pagina_del_expediente_sintetico_no_habla_de_prototipo.md`. Log: `docs/logs/T-016_20261215-0158.md`. Depende de `T-I01-04`, y `T-I01-05` depende de ella desde `14de60a`.

**El problema.** La limpieza `T-F05-01` dejó como decisión (`Q-101`, `DEF-131`) que la nota que el constructor escribe para M14, M15 y M16 en la página del expediente sintético decía «aquesta versió del prototip no té cap paquet d’obligacions aprovat», y `AGENTS.md` §17 dice que las páginas no se presentan como prototipo. La prueba que había (`tests/test_portal.py:205-212`) solo miraba los ficheros de las páginas, no lo que el constructor publica en `demo/dades.js`.

| # | Qué cambia | Dónde | Prueba |
|---|---|---|---|
| 1 | Ningún texto que el constructor escribe para la página (título, grupo, descripción y nota de cada módulo) llama prototipo ni maqueta a la aplicación (la prueba busca `prototip|maqueta|mockup`; «demostració» es de `T-017`) | `portal/expedient_demo.py` (una línea: la nota pasa a «aquesta versió no té cap paquet…») | `tests/test_portal.py`, `test_the_synthetic_case_page_does_not_call_the_application_a_prototype` (`:273-279`), rojo `908cf97` (tres fallos: M14, M15 y M16), verde `a077c62` |

- **Lo que no cambia:** lo que escribe el motor («Prototip no aprovat», `prototip_no_aprovat`, paquetes `…-prototip`), por ADR-004 (`motor_cedial/` no se toca); el expediente sintético sale igual, según `test_demo_is_the_engine_output_for_the_19_modules`, en verde.
- **Tiene rojo y verde, como pide el ciclo:** no entra en §5.14. La salida en rojo está en el log (§5.1): tres fallos, uno por cada módulo con la nota.
- **La batería completa con este cambio:** `CEDIAL_EXIGEIX_PYODIDE=1 python scripts/qualitat.py` sobre `a077c62`: 546 pruebas, `OK`, 95,0 % de cobertura, código de salida 0 (`docs/logs/T-016_20261215-0158.md` §5). Es la primera batería completa posterior al cambio de `T-016`; las 545 de `T-I01-05` son de `44207d0`, y la de `T-017` (547, `ad6c3bd`) es posterior (§5.18).
- **Decisión de redacción:** aplica la regla del proyecto a la nota; si el responsable prefiere otra redacción, es una línea. `Q-101` sigue `ABIERTA` hasta que lo diga.
- **Quién ve qué:** la nota la ve quien abre la página del expediente de ejemplo (en catalán, como el producto); nada más cambia en las páginas.
- **No es un cambio sensible** (no toca autenticación, autorización, datos ni infraestructura).
- Su fichero modifica `portal/expedient_demo.py` y `tests/test_portal.py`, que ninguna otra tarea del incremento tiene en «Puede modificar» (`T-007` solo lee `portal/expedient_demo.py`): no añade ninguna pareja de tareas sin dependencia (`docs/generada/plan_implementacion.md` §4.1).
- **Efecto en el cierre:** el último cambio de código pasa de `44207d0` a `a077c62` (y luego a `ad6c3bd`, de `T-017`). Los documentos que citan «código congelado `44207d0`» o las 545 pruebas describen el estado anterior (§5.16, `T-I01-05`).
- **Repeticiones que `T-016` obliga a hacer:** `T-I01-05` (limpieza) y `T-I01-06` (verificación del incremento) las repite el agente que coordina; `T-I01-04` (esta auditoría de diseño) y `T-I01-09` (auditoría del incremento) la recogen en su próxima repetición (`docs/generada/plan_implementacion.md` §6).

### 5.18. `T-017` — El expediente de ejemplo no se llama «demostració» (corrección con código; RF-024; CA-024)

Creada (`20c027c`, 02:34 del 2026-12-15) y ejecutada (rojo `3a86318`, verde `ad6c3bd`) después de `aa306fe`, de la tercera auditoría (`42f4619`) y de `T-016`; en `tareas/revision/` desde `cb8f2fa`. Fichero: `tareas/revision/T-017_el_expediente_de_ejemplo_no_se_llama_demostracion.md`. Log: `docs/logs/T-017_20261215-0238.md`. Depende solo de `T-I01-04` (no de `T-016`, con la que comparte dos ficheros) y `T-I01-05` depende de ella.

**El problema.** La repetición acotada de la auditoría de tests (`docs/auditorias/T-F06-07.md @ 89772cc`, hallazgo N-13) señaló que `AGENTS.md` §17 también excluye «demostración» y que la prueba de `T-016` solo busca `prototip|maqueta|mockup`. La página del expediente de ejemplo lo decía en dos sitios: el caso sintético (`portal/expedient_demo.py:40` y `:102`, que llega a los `entrada.json` y `resultat.json` publicados en `demo/`) y el aviso de la página sin construir (`demo/index.html:72-73`).

| # | Qué cambia | Dónde | Prueba |
|---|---|---|---|
| 1 | Nada de lo que publica la página del expediente de ejemplo dice «demostració»: ni la página fuente, ni `dades.js`, ni los `entrada.json`, `resultat.json` e `informe.md` de cada módulo | `portal/expedient_demo.py` (docstring y dos textos del caso: «cas d’exemple»); `demo/index.html` (aviso: «expedient d’exemple») | `tests/test_portal.py`, `test_the_example_case_page_and_its_files_do_not_call_it_a_demonstration` (`:281-287`), rojo `3a86318` (25 subpruebas fallan), verde `ad6c3bd` |

- **Lo que no cambia:** lo que escribe el motor (ADR-004); el identificador `EXP-DEMO-2026-001` y la ruta `/demo/`, cuyo cambio toca rutas, pruebas y documentos y se pregunta aparte (`Q-206`, `ABIERTA`, del responsable); el texto del formulario «demostració documentada», que es un tipo de evidencia y no nombra la aplicación; el estado y la conclusión de cada módulo (`test_demo_is_the_engine_output_for_the_19_modules`, en verde).
- **Tiene rojo y verde:** no entra en §5.14.
- **La batería completa con este cambio:** `CEDIAL_EXIGEIX_PYODIDE=1 python scripts/qualitat.py` sobre `ad6c3bd`: 547 pruebas, `OK`, 95,0 % de cobertura, código de salida 0 (`docs/logs/T-017_20261215-0238.md` §5). Es la última batería y el último cambio de código.
- **No es un cambio sensible** (textos de una página y de un caso ficticio).
- **Parejas sin dependencia, nuevas:** su fichero modifica `tests/test_portal.py` y `portal/expedient_demo.py`, que también modificó `T-016` sin que `T-017` dependa de ella (pareja 15), y puede modificar `demo/index.html`, que podía modificar `T-012` (pareja 14; `T-006` tiene `demo/`, el directorio, en su alcance y tampoco la tocó). En la 15 las dos tareas tocan líneas distintas: `T-016`, `portal/expedient_demo.py:47` y `tests/test_portal.py:273-279`; `T-017`, `:1`, `:40` y `:102`, y `tests/test_portal.py:281-287`, a continuación de la prueba de `T-016`. `T-017` partió del commit de `T-016`. Están en `docs/generada/plan_implementacion.md` §4.1; ni `Q-053`, `Q-173` ni `Q-189` las nombran y se citan bajo `Q-189`.
- **Efecto en el cierre:** el último cambio de código pasa de `a077c62` a `ad6c3bd`. Los documentos que describen `a077c62`, `44207d0` o 545 y 546 pruebas describen el estado anterior.
- **Repeticiones que `T-017` obliga a hacer:** `T-I01-05` (limpieza) y `T-I01-06` (verificación del incremento) las repite el agente que coordina; `T-I01-04` (esta auditoría de diseño) y `T-I01-09` (auditoría del incremento) la recogen en su próxima repetición (`docs/generada/plan_implementacion.md` §6).

## 6. Amenazas

El modelo base (`docs/specs/seguridad/modelo_amenazas.md` §5) ya recoge las amenazas que este incremento trata. Control que construye cada tarea:

| Amenaza base | Control de I01 | Tarea | Requisito |
|---|---|---|---|
| A-02 Fuerza bruta contra la contraseña | Límite de credenciales no válidas; auditoría de cada fallo; métrica y alerta AL-09. Lo frena, no lo impide (`Q-023`) | `T-002`, `T-003` | RS-07 |
| A-04, A-11 Cambios sin constancia | Auditoría encadenada | `T-002` | RS-06 |
| A-09 Agotamiento de recursos | Límite de escrituras; tope de 30 s para recibir una petición entera; cola de escucha de 128. No cubre la descarga lenta (§5.11) ni la lectura del cuerpo antes de autenticar (`Q-056`) | `T-003`, `T-011`, `T-013` | RS-07, RS-12 |
| A-10 El bloqueo deja fuera a usuarios legítimos | La credencial correcta pasa durante el bloqueo | `T-003` | — |
| A-12 Alteración de la auditoría | Cadena de huellas, verificación y copia de cada registro en el log | `T-002` | RS-06 |
| A-16 Petición desde otro sitio | Ninguna respuesta habilita otro origen | `T-003` | RS-08 |
| A-19 Copia alterada o que escribe fuera | Comprobación completa antes de escribir; lista cerrada | `T-004` | RS-11 |
| A-20 La prueba de humo destruye trabajo | Solo escribe con `--escriu`, un único fichero y si no existe. **El fichero no es propio de la prueba:** es el aviso de formulario nuevo del producto, con los efectos de §5.5 (`Q-057`, `Q-066`) | `T-005` | — |
| A-23 El volumen se pierde | Copia y restauración. Además, `/salut` detecta que el volumen no se puede escribir | `T-004`, `T-009` | RNF-011 |
| A-08 Un artefacto de construcción se altera | Acciones del CI fijadas por huella e imagen fijada por resumen (pendiente de `Q-049`) | `T-010` | — |

Amenazas nuevas, propias de lo que construye el incremento. Están solo en este diseño: se incorporan al modelo base en la revisión del incremento. Las nueve amenazas base sin riesgo asociado son `Q-063`.

| ID | STRIDE | Amenaza | Impacto | Prob. | Control propuesto | Tarea |
|---|---|---|---|---|---|---|
| A-24 | I | `/metriques` revela actividad, versión y entorno a quien no debe; si el servicio está abierto, a cualquiera | B | M | Misma credencial que el sitio; ninguna etiqueta con datos de quien pide; versión y entorno limpiados; la prueba de humo avisa si el servicio responde sin credencial | `T-001`, `T-005` |
| A-25 | D, T | Un zip preparado: rutas con `..`, entradas repetidas, tamaños declarados falsos | M | B | No se extrae a disco; lectura en memoria con tope de 1 MiB por entrada; entradas iguales al manifiesto, sin repetidos; rutas solo de la lista cerrada | `T-004` |
| A-26 | I | La credencial queda en el historial de la terminal, en la salida de una orden o en el log de un workflow, o viaja sin cifrar | A | M | Solo por variables de entorno; se rechaza una dirección con usuario y contraseña; la salida no la imprime nunca. Por `http` a una dirección que no es local la prueba de humo solo avisa y la copia la envía sin avisar: `Q-065`, `Q-073` | `T-004`, `T-005` |
| A-27 | D | La tabla de direcciones del límite, o el fichero de auditoría, crecen sin fin | M | B | Tabla acotada a 10 000 direcciones; las peticiones limitadas no se auditan; como mucho 10 registros de fallo por dirección cada 5 minutos; métrica `cedial_auditoria_registres` y alerta AL-06 | `T-002`, `T-003` |
| A-28 | T | Restaurar una copia antigua sobre el expediente en uso borra trabajo de los validadores | M | M | `--substitueix` obligatorio si el destino no está vacío; la restauración queda auditada; antes de restaurar se hace una copia de lo que hay (procedimiento de `T-F09-04`) | `T-004` |
| A-29 | D | La comprobación de salud escribe en el volumen: si falla por un motivo pasajero, la plataforma puede reiniciar el servicio; y cada consulta podría ser una escritura | B | B | Lo visto vale 5 s; el fichero es vacío y se borra; la respuesta `503` es la que la base ya preveía. Sin verificar en la plataforma (`T-F09-05`) | `T-009` |
| A-30 | D | Una línea de log crece sin límite con lo que envía el cliente | B | B | `method` recortado a 16 caracteres, `detail` a 400 y `path` a 200 | `T-009` |
| A-31 | D | El límite de escrituras se configura al desplegar con un valor tan alto que deja de frenar, o tan bajo que frena el uso normal | M | B | El valor por defecto no cambia; solo vale un entero de 1 a 100 000, y cualquier otro impide arrancar; la variable está descrita en `.env.example`. La línea de arranque no dice qué límite está en vigor (§5.13) | `T-013` |
| A-32 | D | Las conexiones que llegan a la vez esperan o se rechazan en el sistema, sin que el servidor lo registre ni lo cuente | B | M | Cola de escucha de 128. Sigue sin haber una medida de las conexiones no aceptadas: el servidor no puede verlas | `T-013` |
| A-33 | I, D | La credencial del navegador viaja a un origen que no es el del sitio, si una página pide un fichero con `credentials: 'include'` o a una dirección ajena; o, al revés, una página la omite y con contraseña el servicio queda inservible (el defecto que corrigió `T-014`) | A | B | `same-origin`: la credencial solo va al propio sitio; el hilo del motor rechaza cualquier dirección que no sea del propio sitio y su carpeta (`motor/treballador.mjs:12` @ `5d5d973`); dos pruebas estáticas (§5.15), que leen el código y no ejecutan las páginas | `T-014` |

## 7. Observabilidad del incremento

Sigue `docs/specs/observabilidad.md`; el responsable de todas las alertas es `ramsestein` (resumen §13) y el canal, las incidencias del repositorio. Hoy no hay un sistema que evalúe las alertas (`Q-024`; riesgo propuesto R-015).

| Qué | Nombre | Umbral y alerta | Tarea |
|---|---|---|---|
| Métricas de tráfico, latencia y errores | `cedial_peticions_total`, `cedial_durada_segons`, `cedial_errors_total` | AL-03: alguna respuesta `5xx` en 15 minutos. AL-04: menos del 95 % por debajo de 0,5 s en 15 minutos | `T-001` |
| Estado del expediente | `cedial_moduls_avaluats`, `cedial_fitxers_expedient` | AL-08: menos de 19 tras evaluar el expediente sintético en un despliegue | `T-001`, `T-005` |
| Arranques | `cedial_engegat_segons`, `cedial_info`; campo `audit_records` de la línea de arranque | AL-13: baja sin que haya habido despliegue | `T-001`, `T-002` |
| Fallos de credencial | `cedial_autenticacions_fallides_total`; registros `autenticacio_fallida` | AL-09: 10 o más en 5 minutos | `T-001`, `T-002` |
| Peticiones limitadas | `cedial_peticions_limitades_total` | AL-10: aumenta | `T-003` |
| Peticiones que no llegan a tiempo | `cedial_errors_total{codi="PET-408"}` | Sin alerta propia en la base. Se propone vigilarla junto a AL-10: un aumento puede ser un cliente lento o un intento de retener hilos | `T-003`, `T-011` |
| Auditoría | `cedial_auditoria_registres`; líneas de log con `"audit": true` | AL-06: más de 100 000 registros. AL-11: un vaciado. AL-12: la verificación termina con código 1 | `T-002` |
| Fallos al registrar | `cedial_errors_registre_total{desti}`; línea `REG-001` por la salida de errores | AL-07: mayor que 0 | `T-002` |
| Salud | `/salut`: `503` con `SAL-503` si no se puede escribir | AL-02, ya en la base. Ahora salta también con el disco lleno o el volumen de solo lectura | `T-009` |
| Conexiones que el sistema no llega a entregar al servidor | Ninguna medida: el servidor no las ve (`T-007` las vio desde el cliente) | Sin alerta. `T-013` las evita con una cola mayor; no las mide | `T-013` |

Eventos de log nuevos: la línea `"audit": true` de cada registro (nivel `INFO`, operación `auditoria`); las respuestas `LIM-429`, `PET-408` y `MTR-405` (`WARN`) y `AUD-500` (`ERROR`), con el formato de la base; y la línea `REG-001`, que no va al log sino a la salida de errores. Ninguno lleva cuerpos, credenciales, consultas ni la dirección de quien se conecta. `T-009` no añade eventos: acota dos campos de los que ya había.

## 8. Trazabilidad

### 8.1. Requisito → diseño → tarea → pruebas

| RF / RNF | CA | Diseño | Tarea | Tests |
|---|---|---|---|---|
| RF-001 … RF-028 | CA-001 … CA-028 | `diseno_funcional.md` §3 | Verificación: `T-I01-06` | Los existentes (`docs/specs/estrategia_testing.md` §3) |
| RF-029 (log, códigos) | CA-029 | `docs/specs/observabilidad.md` §2, §3; correcciones en §5.9 | Base: `T-F04-03`. Corrección: `T-009` | `tests/test_observabilitat.py` |
| RF-029 (métricas) | CA-029 | §5.1 | `T-001` | `tests/test_metriques.py` |
| RF-029 (auditoría) | CA-029 | §5.2 | `T-002` | `tests/test_auditoria.py` |
| RF-028 … RF-031 (lo que dicen las guías del producto) | CA-028 | §5.16 | Corrección: `T-015` | Ninguna: es documentación y ninguna prueba lee las guías; la evidencia es el log |
| RF-024 (la página del expediente sintético no llama prototipo a la aplicación) | CA-024 | §5.17 | Corrección: `T-016` (verificación: `T-I01-06`) | `tests/test_portal.py` (`test_the_synthetic_case_page_does_not_call_the_application_a_prototype`, `test_demo_is_the_engine_output_for_the_19_modules`) |
| RF-024 (el expediente de ejemplo no se llama «demostració») | CA-024 | §5.18 | Corrección: `T-017` (verificación: `T-I01-06`) | `tests/test_portal.py` (`test_the_example_case_page_and_its_files_do_not_call_it_a_demonstration`, `test_demo_is_the_engine_output_for_the_19_modules`) |
| RF-028 (salud) | CA-028 | §5.9 | Base: `T-F04-03`. Corrección: `T-009` | `tests/test_observabilitat.py` |
| RF-026, RF-028 (el circuito con contraseña) | CA-026, CA-028 | §5.15 | Corrección: `T-014` (verificación: `T-I01-06`) | `tests/test_motor_navegador.py` (dos pruebas estáticas); el circuito en un navegador, manual (`Q-161`) |
| RF-030, RNF-011 | CA-030 | §5.4 | `T-004`; la guía, `T-015` (§5.16) | `tests/test_copia.py` |
| RF-031 | CA-031 | §5.5 | `T-005`; la guía, `T-015` (§5.16) | `tests/test_fum.py` |
| RNF-004 | — (`Q-026`) | §5.3, §5.11; entradas mal formadas, §5.9; límite configurable, §5.13 | `T-003`, `T-011`, `T-009`, `T-013` | `tests/test_limits.py`, `tests/test_observabilitat.py` |
| RNF-006 | — | §5.6, §5.12 | `T-006`, `T-012` | `tests/test_accessibilitat.py` (con `tests/dom_minim.js`) |
| RNF-001, RNF-003 | — | §5.7; cola de escucha, §5.13 | `T-007`, `T-013` | `tests/performance/carrega.py` (fuera de la batería); `tests/test_limits.py` |
| RNF-008 | — | §5.8, §5.10 | `T-008`, `T-010` | `tests/test_m11.py`, `tests/test_m12.py`; `tests/test_qualitat.py`, `tests/test_sbom.py`, `tests/test_workflows.py` |

Las tareas de corrección citan como requisito el RNF más cercano (`T-009` y `T-011`, RNF-004; `T-010`, RNF-008; `T-012`, RNF-006; `T-013`, RNF-001, RNF-003 y RNF-004; `T-015`, `T-016` y `T-017` citan RF y CA, no RNF), pero lo que las origina es un hallazgo de una auditoría, de una medida o del log de otra tarea, no un criterio de aceptación del resumen. RNF-004 y RNF-008 no contienen literalmente lo que `T-009` y `T-010` construyen: lo señaló el dictamen (H-07) y depende de `Q-026` y `Q-042`. **`T-014` es distinta:** cita RF-026 y RF-028 y sus CA-026 y CA-028, que existen en el resumen; lo que el resumen no tiene es un criterio que exija que el circuito funcione con contraseña (`Q-161`).

### 8.2. Hallazgos de la auditoría de la fase 4 → tarea que los recoge

`docs/auditorias/T-F04-07.md` §6 tiene 24 hallazgos. Quién recoge cada uno:

| Hallazgo de `T-F04-07` | Lo recoge | Cómo |
|---|---|---|
| H-02 Cobertura de M11 y M12 por debajo del 90 % | `T-008` | §5.8 |
| H-04 Entradas sin validar que acaban en `INT-500` | `T-009` | §5.9, filas 1 y 2 |
| H-05, primera mitad: sin tiempo límite por conexión | `T-003` y `T-011` | §5.3, §5.11 |
| **H-05, segunda mitad: se leen hasta 1 MiB del cuerpo antes de autenticar** | **Ninguna tarea** | El código lo hace a propósito, para que quien envía vea la respuesta y no un corte (`portal/serveix.py:1087-1093`, antes de `:1098`). Con `T-011` esa lectura dura como mucho 30 s. Decisión: `Q-056` |
| H-06 Comprobaciones que pasan cuando la herramienta no se ejecuta | `T-010` | §5.10, fila 1 |
| H-07 `scripts/qualitat.py` y `scripts/sbom.py` sin pruebas; rama de `portal/obte_pyodide.py` sin probar | `T-010`, en parte | §5.10, filas 2 a 4. `scripts/` sigue fuera de la medida de cobertura: `Q-076` |
| H-11 Acciones fijadas por etiqueta e imagen sin fijar | `T-010` | §5.10, fila 5 (`Q-049`). Quién actualiza las huellas: `Q-078` |
| H-12 Procedencia firmada en Pull Requests y sobre otro artefacto | `T-010` | §5.10, fila 6 (`Q-047`) |
| H-14 `/salut` no comprueba la escritura | `T-009` | §5.9, filas 3 a 5 |
| H-15 `method` y `detail` sin tope en el log | `T-009` | §5.9, fila 6 |
| H-16 `PET-400`, `PET-414` y `PET-431` sin prueba | `T-009` | §5.9, fila 7 |
| H-18 Reglas que no coinciden con lo configurado | `T-010` | §5.10, fila 8: reescribió las reglas, no las endureció (`Q-077`) |
| H-19 Referencias a ficheros que no existen | `T-010` | §5.10, fila 9. Dos de ellas (`portal/copia.py`, `portal/fum.py`) han dejado de serlo: `T-004` y `T-005` crearon esos ficheros |
| H-21 `portal/README.md` desfasado sobre `/salut` | `T-009` | §5.9, fila 8 |
| **H-23 SBOM incompleto, `pip-tools` sin fijar, versiones de `railpack.json`** | **`T-010`, solo en parte y sin fila** | §5.10: el inventario declara su alcance; el resto, excepción propuesta (`Q-079`), que tiene que pasar por `T-F07-03` |
| H-24 Trabajos del CI sin tiempo límite | `T-010` | §5.10, fila 7 |
| **H-01, H-03, H-08, H-09, H-10, H-13, H-17, H-20, H-22** | **Ninguna tarea de implementación** | No son de código de este incremento: resultado del CI (`Q-044`), protección de la rama principal (Q-019 del resumen), estado del checklist, ADR sin aprobar, convención de commits, orden entre código y auditorías (`Q-027`), alcance del análisis de secretos, imprecisiones de logs y registro de preguntas. Son decisiones del responsable o correcciones de documentos de la fase 4, que se cierran al repetir `T-F04-07` |

Este diseño no crea tareas nuevas para lo que queda sin recoger. Dos puntos necesitan decisión antes de poder cerrar el control CT-43: `Q-056` y `Q-052`.

Fuera de esa auditoría, los dos hallazgos de las medidas de `T-007` (la cola de escucha y el límite fijo) los recoge `T-013` (§5.13); el hallazgo H-04 del dictamen de este diseño, `T-011` (§5.11); el incumplimiento que encontró el log de `T-006`, `T-012` (§5.12); el aviso del log de `T-F06-06` (el motor no se cargaba con contraseña), `T-014` (§5.15); y el `FAIL` propuesto por `T-I01-08` para las guías del producto (`Q-159`), `T-015` (§5.16).

## 9. Puntos abiertos

Todas las preguntas están en `docs/PREGUNTAS.md` (registradas hasta `Q-206` en `cb8f2fa`) y siguen `ABIERTA`, incluidas `Q-172` y `Q-173` (propuestas por la tercera ejecución y ya registradas) y `Q-189` (las parejas de `T-015`); `Q-101` (`T-016` la responde en la práctica) también sigue `ABIERTA`. **Este diseño no resuelve ninguna:** las que dependen del responsable están marcadas como abiertas.

| Punto | Dónde se decide |
|---|---|
| El límite de peticiones no tiene requisito en el resumen | `Q-026`, `Q-042` |
| Guardar la dirección del cliente, y de dónde tomarla detrás del proxy; con ella compartida, cuatro evaluaciones completas en un minuto superan el límite | `Q-022` |
| Bloqueo permisivo o estricto | `Q-023` |
| Subir o no el límite de escrituras en el entorno de validación, ahora que se puede configurar; y si RNF-001 se entiende con el límite desactivado | `Q-070` (§5.13) |
| La cola de escucha: `T-013` hizo la corrección que la pregunta proponía | `Q-068` |
| KPI-04 y el «navegador» de RNF-001 medidos bajo `node`; quién mide el entorno desplegado | `Q-069`, `Q-071`, `Q-040` (§5.7) |
| La restauración ante un `429`, la credencial por `http`, los códigos de salida y la interrupción | `Q-072` … `Q-075` (§5.4) |
| El tiempo máximo: tope para la petición entera (construido) o tiempo de inactividad | `Q-052` |
| Leer el cuerpo antes de comprobar la credencial | `Q-056` |
| Si las tareas de corrección cambian una decisión base. **Abiertas, del responsable** | `Q-054` para `T-009` y `T-010` (con `Q-077`: `T-010` reescribió las reglas base, §1.3); `Q-085` para `T-011`, `T-012` y `T-013`; `Q-172` para `T-014` (propuesta de este diseño en §1.3: no, con la reserva de `T-010`) |
| Qué evidencia se acepta cuando una prueba describe código que ya existe, y una tarea de documentación sin prueba (`T-015`) | `Q-055` (§5.14, §5.16) |
| La nota «prototip» de la página del expediente sintético: `T-016` aplica la regla del proyecto; falta la respuesta del responsable | `Q-101` (§5.17) |
| El identificador `EXP-DEMO-2026-001` y la ruta `/demo/` siguen diciendo «demo»: si se cambian también | `Q-206` (§5.18) |
| Si las guías del producto están al día con I01 (`T-015` lo responde en parte) y el comentario desfasado de `TEMPS_CONNEXIO` | `Q-159`, `Q-158` (§5.16) |
| El fichero que usa la prueba de humo con `--escriu` | `Q-057`, `Q-066` (§5.5) |
| La prueba de humo y la credencial por `http`; y «Acceso» que falla en vez de avisar | `Q-065`, `Q-067` |
| Los controles que crea el JavaScript, el contorno del foco y lo que `T-012` dejó sin cubrir (el ancla `#identificacio`, la batería sin el motor en marcha, código que no se ejecuta, la carga sin tiempo máximo) | `Q-059`, `Q-060`, `Q-061`, `Q-080` … `Q-083` (§5.12) |
| Que el circuito funcione con contraseña: ningún criterio ni prueba automática lo exige | `Q-161` (§5.15) |
| Tareas que comparten fichero sin dependencia declarada (quince parejas) y una excepción escrita que este plan propone | `Q-053`, `Q-087`, `Q-160`, `Q-173` (las dos de `motor/index.html`), `Q-189` (las dos de `T-015` por `portal/README.md`; las dos de `T-017` por `demo/index.html` y por `portal/expedient_demo.py` y `tests/test_portal.py`, que `Q-189` no nombra) (`docs/generada/plan_implementacion.md` §4.1) |
| Corregir los ficheros de tareas ya ejecutadas (tabla de `T-003`, citas de `T-009`, filas de `T-010`, rótulo «cambio sensible» de `T-011`, `T-012` y `T-013`) | `Q-160` |
| Dos comportamientos del motor que las pruebas de `T-008` fijan o dejan sin fijar | `Q-050`, `Q-051` |
| Texto de `PET-408`: la base re-sincronizada ya recoge el construido; la pregunta sigue registrada | `Q-084` (§1.4) |
| Que el servicio diga al arrancar qué límite de escrituras está en vigor | `Q-086` (§5.13) |
| La segunda ejecución de `T-005` tocó ficheros que su tarea no le deja modificar | `Q-087` (§5.5; `docs/generada/plan_implementacion.md` §4.1) |
| Qué commit describe la base, y quién describe lo posterior; la base re-sincronizada está sin auditar | `Q-062` (§1.4) |
| Con qué herramienta se valida el OpenAPI | `Q-064` |
| Código escrito antes de su tarea y de su auditoría. **Abierta, del responsable** (alcanza a las diecisiete tareas y a `T-I01-05`) | `Q-027` |
| Fijar las acciones por huella; qué firma la procedencia | `Q-049`, `Q-047` (`T-010`) |
| Cobertura de `scripts/`; longitud de línea y anotaciones; quién actualiza las huellas; la excepción de H-23 | `Q-076` … `Q-079` (§5.10) |
| Resultado del CI: nada de este incremento se ha ejecutado en GitHub ni en Python 3.9 | `Q-044` |
| Las peticiones limitadas no se auditan | Decisión de este diseño; revísala |
| El registro de auditoría se escribe antes de hacer efectivo el cambio, con un segundo registro si el cambio falla | Decisión de este diseño; revísala |
| Riesgos R-014 … R-019 | Propuesta del modelo de amenazas hasta `T-F07-03` (§1.5) |
| El caso `411` en la auditoría no tiene prueba | `T-I01-06` (§5.2) |
| El comentario desfasado de `TEMPS_CONNEXIO` | `T-I01-05` (§5.11) |
