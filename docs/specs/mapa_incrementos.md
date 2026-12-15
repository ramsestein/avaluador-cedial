# Mapa de incrementos — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F03-01`, quinta ejecución; petición `P-001`).
> **Contrato:** `docs/RESUMEN_PROYECTO.md` v0.3 (borrador; puerta 1 no superada). **Arquitectura:** `docs/specs/arquitectura.md`, también propuesta y pendiente de aprobación (`T-F02-01`, segunda ejecución).
> **Commit de referencia:** `9372b3d`. Toda cita `ruta:líneas` se refiere a ese commit; el nombre entre paréntesis es el símbolo o el texto que contienen esas líneas. El estado del tablero es el de ese commit (el código estaba congelado desde `44207d0`). La cuarta ejecución solo añade `T-016` (creada en `14de60a`, en revisión desde `6ffd07e`), que cambió código en `a077c62`; las demás cifras siguen siendo las de `9372b3d`. La foto de `5c089f8`, que describía la segunda ejecución, se conserva en §6.1 con su rótulo. La quinta añade `T-017` (creada en `20c027c`, en revisión desde `cb8f2fa`), que pasa a ser el último cambio de código (`ad6c3bd`).

## 1. Por qué hay un solo incremento

El producto ya estaba construido cuando el proyecto adoptó Kodex: RF-001 … RF-028 existen en el commit `12c2ff5` y tienen pruebas (resumen §4 y §8). Repartirlos ahora en varios incrementos por módulo simularía un historial que no existió. Lo que queda por hacer es de dos clases, y las dos atraviesan todo el producto:

1. **Regularizar** lo heredado: darle diseño, verificarlo contra sus criterios de aceptación, revisarlo y documentarlo (ADR-001).
2. **Construir** lo que falta frente al resumen y frente a Kodex: RF-029, RF-030, RF-031 y las carencias de calidad (accesibilidad, rendimiento, cobertura, endurecimiento).

Por eso se propone un único incremento, `I01`. Un incremento posterior solo nacería de una petición nueva (una versión nueva del motor, reglas IVDR, un uso con expedientes reales): hoy no hay ninguna.

## 2. Incremento I01

| Campo | Valor |
|---|---|
| ID | `I01` |
| Nombre | Regularización de la base heredada y carencias frente a Kodex |
| Objetivo | Que la aplicación completa —formulario, revisor, expediente, motor y servidor— quede diseñada, verificada, auditada y documentada según Kodex, y que el entorno de validación con datos ficticios se pueda operar: saber qué pasa en el servidor, copiar y restaurar el expediente y comprobar un despliegue con una orden (HU-010) |
| Módulos | Todos: motor (`motor_cedial/`), páginas (`formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`), constructor, servidor y órdenes de operación (`portal/`) |
| Requisitos funcionales | RF-001 … RF-031 (§3) |
| Historias | HU-001 … HU-010 |
| Criterios de aceptación | CA-001 … CA-031 |
| Requisitos no funcionales | RNF-001 … RNF-006, RNF-008 … RNF-012 (§4). RNF-007 no lo mueve I01: es la matriz del CI, de la base |
| Integraciones | INT-002 (comprobar que el motor no consulta nada), INT-003 (prueba de humo del despliegue), INT-004 (verificación de Pyodide) (§5) |
| OKR y KPI que mueve | OKR-01 y KPI-01: da la métrica y la prueba de humo con las que se comprueban los 19 módulos en el entorno; alcanzar la meta exige además desplegar (`T-F09-05`). OKR-02: mantiene el 100 % de resultados idénticos byte a byte. KPI-03: da la salud y las métricas que la miden. KPI-04: lo mide por primera vez, en local (`T-007`) |
| Dependencias | La auditoría de este mapa (`T-F03-02`) y la de preparación (`T-F04-07`) (`tareas/revision/T-I01-01_alcance_y_resultado_esperado_del_incremento.md:7` (`depende_de: [T-F03-02, T-F04-07]`)). Ningún incremento anterior |
| Orden | 1 (único) |
| Entrega un flujo de extremo a extremo | Sí: el circuito formulario → revisor → expediente → resultado ya funciona y se verifica entero (CA-026, CA-027, CA-028); al terminar, además, se puede operar |
| Diseño del incremento | `docs/specs/incrementos/I01/` (`T-I01-01` … `T-I01-04`) |

## 3. Requisitos funcionales

Todos los RF del resumen se asignan a `I01`. «Verificar» significa que el código ya existe y el incremento lo comprueba contra su criterio de aceptación, sin reescribirlo: lo hace `T-I01-06` (cada `CA` con su test y su resultado; `docs/specs/incrementos/I01/diseno_tecnico.md:870` (`Verificación:`)) y lo audita `T-I01-09`. «Construir», que no existía al adoptar Kodex.

| RF | Qué es | Forma | Quién | CA |
|---|---|---|---|---|
| RF-001 … RF-019 | Módulos M00 … M18 del motor | Verificar | `T-I01-06`, `T-I01-09`; `T-008` añade pruebas a M11 y M12 | CA-001 … CA-019 |
| RF-020 | Línea de órdenes | Verificar | `T-I01-06`, `T-I01-09` | CA-020 |
| RF-021 | Formulario | Verificar | `T-I01-06`, `T-I01-09`; accesibilidad, `T-006` y `T-012` | CA-021 |
| RF-022 | Revisor | Verificar | `T-I01-06`, `T-I01-09`; accesibilidad, `T-006` y `T-012` | CA-022 |
| RF-023 | Pipeline | Verificar | `T-I01-06`, `T-I01-09` | CA-023 |
| RF-024 | Construcción del sitio | Verificar | `T-I01-06`, `T-I01-09`; la página del expediente sintético no llama prototipo a la aplicación, `T-016`; el expediente de ejemplo no se llama demostración, `T-017` | CA-024 |
| RF-025 | Integridad del paquete de reglas | Verificar | `T-I01-06`, `T-I01-09` | CA-025 |
| RF-026 | Expediente completo en el navegador | Verificar | `T-I01-06`, `T-I01-09`; el motor carga con la credencial, `T-014` | CA-026 |
| RF-027 | Expediente en las carpetas del servidor | Verificar; los dos casos de error sin test que señalaba CA-027 los cubrió `T-F04-03` | `T-I01-06`, `T-I01-09`; entradas mal formadas, `T-009` | CA-027 |
| RF-028 | Servir la aplicación, salud y contraseña opcional | Verificar. La salud `503` la construyó la base (`T-F04-03`) y la escritura de prueba, `T-009` | `T-I01-06`, `T-I01-09`; el motor carga con la contraseña, `T-014`; guías del producto, `T-015` | CA-028 |
| RF-029 | Log estructurado, códigos de error, métricas y auditoría | **Construir**, repartido: log, correlación y códigos en la base (`T-F04-03`); métricas (`T-001`) y auditoría (`T-002`) en I01 | `T-I01-06` verifica el conjunto contra CA-029; guías del producto, `T-015` | CA-029 |
| RF-030 | Copia y restauración | **Construir** | `T-004`; guías del producto, `T-015` | CA-030 |
| RF-031 | Prueba de humo de un despliegue | **Construir** | `T-005`; guías del producto, `T-015` | CA-031 |

El límite de peticiones (`T-003`, `T-011`, `T-013`) no es ningún RF: ver §8.

## 4. Requisitos no funcionales

| RNF | Base | I01 | Cierre |
|---|---|---|---|
| RNF-001 Rendimiento | — | Prueba de carga y tiempo por módulo (`T-007`); tope de recepción (`T-011`, †); cola y límite configurable (`T-013`) | Informe en el entorno, `T-F06-04` |
| RNF-002 Disponibilidad | Salud ampliada (`T-F04-03`) | Métricas para medirla (`T-001`); salud que comprueba la escritura (`T-009`, †); `T-003` la declara entre sus requisitos | Entorno y vigilancia: fases 9 y 10 |
| RNF-003 Escalabilidad | — | Prueba con 20 y 100 clientes (`T-007`); cola de escucha (`T-013`) | `T-F06-04` |
| RNF-004 Seguridad | Análisis estático, de dependencias y de secretos (`T-F04-02`, `T-F04-04`) | Límite de peticiones (`T-003`, `T-011`, `T-013`); endurecimiento (`T-009`); revisión de seguridad del incremento (`T-I01-07`) | Fase 7 |
| RNF-005 Privacidad | El log no escribe cuerpos ni credenciales (`T-F04-03`) | La auditoría guarda huellas, no contenido (`T-002`) | Fase 7 |
| RNF-006 Accesibilidad | — | Pruebas automáticas de las páginas (`T-006`) y de lo que crea el JavaScript (`T-012`) | Revisión manual, `T-F06-05` |
| RNF-007 Compatibilidad | Matriz del CI (`T-F04-04`) | — (sin ejecución del CI para I01: `Q-044`) | Navegadores: `T-F06-05` y UAT |
| RNF-008 Mantenibilidad | Linter, tipos, complejidad, duplicación y cobertura (`T-F04-02`) | Cobertura de M11 y M12 (`T-008`); puerta de calidad y cadena de suministro (`T-010`); limpieza (`T-I01-05`) | Fase 5 |
| RNF-009 Observabilidad | Log y correlación (`T-F04-03`) | Métricas y auditoría (`T-001`, `T-002`); topes de los campos del log (`T-009`) | Evidencia en el entorno: fases 8 y 9 |
| RNF-010 Recuperación ante errores | — | Verificación (CA-020, CA-027); entradas mal formadas (`T-009`); concurrencia (`T-007`) | — |
| RNF-011 Copias de seguridad | — | Copia y restauración (`T-004`) | Prueba de restauración, `T-F09-04` |
| RNF-012 Determinismo | — | Verificación (CA-001, CA-024, CA-026) | — |

Fuente de la columna I01: el campo `requisitos` de cada tarea (`tareas/revision/T-001_metricas_del_servicio.md:9` (`RNF-002`), `tareas/revision/T-003_limite_de_peticiones.md:9` (`requisitos: [RNF-004, RNF-002]`), `tareas/revision/T-013_cola_de_escucha_y_limite_configurable.md:9` (`RNF-001, RNF-003, RNF-004`)), salvo las dos asignaciones marcadas con †.

† **Asignaciones del propio mapa, que no salen del campo `requisitos`** (`T-011` declara solo `[RNF-004]`, `tareas/revision/T-011_tiempo_maximo_total_de_la_peticion.md:9` (`requisitos: [RNF-004]`); `T-009`, `[RNF-004, RNF-009, RNF-010]`, `tareas/revision/T-009_endurecimiento_del_servidor.md:9` (`requisitos: [RNF-004, RNF-009, RNF-010]`)). Se conservan como juicio del mapa, con otra fuente cada una: `T-011` evita que una conexión lenta retenga un hilo sin límite (`tareas/revision/T-011_tiempo_maximo_total_de_la_peticion.md:21` (`retiene un hilo del servidor sin límite`)), y RNF-001 pide que el servidor responda con rapidez a la carga prevista (`docs/RESUMEN_PROYECTO.md:200` (`RNF-001`)); `T-009` hace que `/salut` detecte que el expediente no se puede escribir (`tareas/revision/T-009_endurecimiento_del_servidor.md:45` (`/salut` escribe y borra un fichero de comprobación)), y el resumen mide RNF-002 con `/salut` (`docs/RESUMEN_PROYECTO.md:201` (`RNF-002`)). Ninguna tarea declara un RNF que el mapa no le dé. Si el responsable prefiere que la columna salga solo de `requisitos`, se quitan las dos marcas y nada más cambia.

## 5. Integraciones

| INT | Asignación | Motivo |
|---|---|---|
| INT-001 GitHub | **Base** (`T-F00-01`, `T-F04-04`) | Repositorio e integración continua |
| INT-002 Fuentes normativas | **Fuera de la ejecución.** I01 solo verifica que el motor no consulta nada durante el cálculo (RN-010) | Consulta manual; su vigencia es el riesgo R-006 |
| INT-003 Sliplane | **Base** para la definición del despliegue (`railpack.json`, ADR-003); **I01** para la prueba de humo (`T-005`); **fase 9** para el entorno (`T-F09-05`) | El entorno no está desplegado |
| INT-004 Pyodide | **I01**, verificar: la descarga verificada ya existe (CA-024) | Sin cambios previstos |

## 6. Orden y dependencias

```mermaid
flowchart LR
  F02["T-F02-01 / T-F02-02<br/>diseño base y su auditoría"] --> F03["T-F03-01 / T-F03-02<br/>este mapa y su auditoría"]
  F02 --> F04["T-F04-01 … T-F04-07<br/>preparación (incluye T-F04-03)"]
  F03 --> I0101["T-I01-01 alcance"]
  F04 --> I0101
  I0101 --> I0102["T-I01-02 diseño"] --> I0103["T-I01-03 tareas"] --> I0104["T-I01-04 auditoría de diseño y plan"]
  I0104 --> IMPL["T-001 … T-017<br/>implementación"]
  IMPL --> I0105["T-I01-05 limpieza"]
  I0105 --> I0106["T-I01-06 tests y calidad"]
  I0105 --> I0107["T-I01-07 seguridad"]
  I0105 --> I0108["T-I01-08 documentación"]
  I0106 --> I0109["T-I01-09 auditoría"]
  I0107 --> I0109
  I0108 --> I0109
  I0109 --> I0110["T-I01-10 revisión y decisión"]
  I0110 --> F05["T-F05-01 … fases 5 a 11"]
  F04 --> F05
```

Aristas: `T-F04-01` depende de `T-F02-02` (`tareas/revision/T-F04-01_estructura_del_repositorio_y_dependencias.md:7` (`depende_de: [T-F02-02]`)); `T-I01-01`, de `T-F03-02` y `T-F04-07`; `T-I01-05`, de `T-I01-04` y de las diecisiete tareas de implementación (`tareas/revision/T-I01-05_limpieza_del_incremento.md:7` (`T-017]`)); `T-F05-01`, de `T-F04-07` y `T-I01-10` (`tareas/revision/T-F05-01_limpieza_global_de_codigo.md:7` (`depende_de: [T-F04-07, T-I01-10]`)).

Dentro de la implementación, todas dependen de `T-I01-04` y, además:

| Tarea | Depende también de | Requisitos que declara |
|---|---|---|
| `T-001` Métricas | — | RF-029, RNF-002, RNF-009, CA-029, KPI-01, KPI-03 |
| `T-002` Auditoría | `T-001` | RF-029, RNF-005, RNF-009, CA-029, RN-015 |
| `T-003` Límite de peticiones | `T-002` | RNF-004, RNF-002 (ninguno lo pide: §8) |
| `T-004` Copia y restauración | `T-003` | RF-030, RNF-011, RN-014, CA-030 |
| `T-005` Prueba de humo | `T-001` | RF-031, RN-014, RN-015, CA-031, KPI-01 |
| `T-006` Accesibilidad | — | RNF-006, RF-021 … RF-024, RF-026 |
| `T-007` Rendimiento y concurrencia | `T-003` | RNF-001, RNF-003, RNF-010, KPI-04 |
| `T-008` Cobertura de M11 y M12 | — | RNF-008, RF-012, RF-013, CA-012, CA-013 |
| `T-009` Endurecimiento del servidor | `T-003` | RNF-004, RNF-009, RNF-010 |
| `T-010` Puerta de calidad y cadena de suministro | — | RNF-008 |
| `T-011` Tiempo máximo total de la petición | `T-009` | RNF-004 |
| `T-012` Accesibilidad de lo que crea el JavaScript | `T-006` | RNF-006 |
| `T-013` Cola de escucha y límite configurable | `T-007`, `T-010`, `T-011` | RNF-001, RNF-003, RNF-004 |
| `T-014` El motor carga con contraseña | — | RF-026, RF-028, CA-026, CA-028 |
| `T-015` Guías del producto al día con I01 | — | RF-028, RF-029, RF-030, RF-031, CA-028 |
| `T-016` La página del expediente sintético no llama prototipo a la aplicación | — | RF-024, CA-024 |
| `T-017` El expediente de ejemplo no se llama demostración | — | RF-024, CA-024 |

Fuente: líneas 8 y 9 de cada fichero de `tareas/revision/T-0nn_*.md`. No hay ciclos: cada tarea depende solo de tareas anteriores en el grafo.

### 6.1. Lo que ha pasado con el orden

El responsable decidió que las fases se ejecuten seguidas y se aprueben al final (`docs/peticiones/P-001_20261214-2108.md:119` (`Todo seguido, apruebo al final`)). Kodex pide además que cada tarea espere a que sus dependencias estén en `tareas/terminadas/` (`AGENTS.md` §4). Esta sección es una relación de hechos del historial y del tablero; **no decide si ese orden queda autorizado**: eso es de `Q-027`, `Q-177` y `Q-188`, `ABIERTA`.

**A) Lo que no cambia con el commit.** `T-001`, `T-002` y `T-003`: su código se escribió antes que este mapa, antes de abrir I01 y antes de la auditoría de diseño y plan. Sus commits de rojo y verde (`c5676e1`, `77d3cf3`, `b1fc5e9`, `9bdff5a`, `32c80e5`, `552385d`, `18c153e`, `645d45e`, del 2026-12-14 entre las 22:03 y las 22:34) son anteriores, en la historia, al commit de este mapa (`c98b711`), al de `T-I01-01` (`d96896e`), al que creó los ficheros de esas tareas (`d1997d7`, `T-I01-03`) y al de `T-I01-04` (`a9442c3`), comprobado con `git merge-base --is-ancestor`. Si «Todo seguido» autoriza ese orden o esas tareas se repiten es `Q-027`. Ninguna tarea está en `tareas/terminadas/`: todas las ejecutadas están en `tareas/revision/` y ninguna dependencia está, por tanto, cumplida en el sentido de Kodex.

**B) Foto de `5c089f8`** (la que describía la segunda ejecución del mapa). Tareas de las fases 5 a 10 en revisión: 4 (`T-F05-01`, `T-F05-02`, `T-F07-04`, `T-F09-01`), y 3 de ellas con una dependencia sin ejecutar:

- `T-F05-01` depende de `T-I01-10`, que está pendiente (`tareas/revision/T-F05-01_limpieza_global_de_codigo.md:7` (`depende_de: [T-F04-07, T-I01-10]`)); y `T-I01-05` y `T-F05-02` pasaron a revisión sin cerrar I01 (commits `796e61b`, `4051fdb`, `5c089f8`): `Q-177`.
- `T-F07-04` se ejecutó sin `T-F06-07`, y `T-F09-01` sin `T-F08-05`, ambas pendientes en esa foto: `Q-188`.
- `T-I01-04` estaba en revisión, no aprobada, y las catorce tareas de implementación de entonces (`T-001` … `T-014`) se ejecutaron igualmente.

**C) Estado a `9372b3d`** (el de este mapa).

- `T-I01-04` … `T-I01-08` están en revisión; `T-I01-09` y `T-I01-10` están pendientes.
- `T-015` se creó (`30780e3`, 2026-12-15 01:01) después de la segunda auditoría de diseño y plan (`a40900b`, 00:55) y después de que `T-I01-05`, que hoy depende de ella (`tareas/revision/T-I01-05_limpieza_del_incremento.md:7` (`T-015]`)), pasara a revisión (`796e61b`, 00:33); se ejecutó en `cfb7982` (01:02). Las quince tareas de implementación están en revisión.
- `T-016` se creó (`14de60a`, 2026-12-15 01:51) después de la tercera auditoría de diseño y plan (`42f4619`) y de la auditoría del incremento (`081190e`), y se ejecutó con su rojo (`908cf97`) y su verde (`a077c62`); fue el último cambio de código hasta `T-017`. Está en revisión y en el `depende_de` de `T-I01-05` (`tareas/revision/T-I01-05_limpieza_del_incremento.md:7`).
- `T-017` se creó (`20c027c`) después de la repetición de la auditoría de tests (`89772cc`, hallazgo N-13), y se ejecutó con su rojo (`3a86318`) y su verde (`ad6c3bd`); es el último cambio de código. Está en revisión y en el `depende_de` de `T-I01-05`.
- **27 tareas de las fases 5 a 10 están en revisión** con `T-I01-09` y `T-I01-10` pendientes, cuando el grafo pone todo el cierre después de `T-I01-10` (§6, `I0110 --> F05`).
- **7 de esas 27 tienen una dependencia sin ejecutar** (en `tareas/pendientes/`): `T-F05-01` ← `T-I01-10`; `T-F06-01`, `T-F06-04` y `T-F06-05` ← `T-F05-03`; `T-F06-07` ← `T-F06-06`; `T-F07-07` ← `T-F07-05`; `T-F09-01` ← `T-F08-05`.
- La cifra baja de 10 a 7 respecto de `b1ab940` (la que contó la auditoría `T-F03-02`, con 26 y 10) porque `T-F06-07` pasó a revisión (`a7dee0e`) y con ello `T-F07-01`, `T-F07-02`, `T-F07-04` y `T-F07-06` ya no dependen de una tarea pendiente. El orden no se ha corregido: se ha movido el hueco.

*Método* (guion `tablero.py`, de solo lectura, en la carpeta de trabajo fuera del repositorio): para cada commit lee con `git ls-tree` y `git show` los ficheros `tareas/*/T-*.md`; la carpeta da el estado (`revision` o `pendientes`; `terminadas` está vacía) y el campo `depende_de` de la cabecera, las dependencias. «Fases 5 a 10» son los ID `T-F05-…` a `T-F10-…`. «Dependencia sin ejecutar» es una dependencia en `tareas/pendientes/`; una en revisión no cuenta, porque se ha ejecutado aunque no esté aprobada. Resultado por commit (fases 5 a 10 en revisión / con dependencia sin ejecutar): `5c089f8`, 4 / 3; `b1ab940`, 26 / 10; `9372b3d`, 27 / 7. Los 26 y 10 de `b1ab940` coinciden con los de la auditoría.

Las preguntas que cubren esto: `Q-027` (`T-001` … `T-003`), `Q-177` (`T-I01-05`, `T-F05-01`, `T-F05-02`) y `Q-188` (el resto, `T-015`, `T-016` y `T-017`). Ninguna está respondida.

La primera ejecución de este mapa decía que «el orden del grafo se respeta»: no era cierto para `T-001` … `T-003` (dictamen de `T-F03-02`, H-01). La segunda contaba lo que pasó de forma incompleta (H-12).

## 7. Comprobación de cobertura

| Elemento del resumen | Cuántos | Asignados |
|---|---|---|
| RF | 31 (RF-001 … RF-031) | 31, todos a I01 (§3) |
| RNF | 12 (RNF-001 … RNF-012) | 12, a la base, a I01 o a ambos (§4) |
| INT | 4 (INT-001 … INT-004) | 4 (§5) |
| HU | 10 (HU-001 … HU-010) | 10, todas a I01 |
| CA | 31 (CA-001 … CA-031) | 31, todos a I01 |

## 8. Discordancias y preguntas

| Discordancia | Dónde | Pregunta |
|---|---|---|
| **El límite de peticiones no tiene requisito.** `T-003`, `T-011` y `T-013` lo construyen y declaran RNF-004 y RNF-002, pero ninguno de los dos, ni RF-029, contiene un límite de peticiones ni sus umbrales | §3, §4; `docs/specs/api/README.md` §6 | `Q-026` y `Q-042`, `ABIERTA` |
| **Código antes de su tarea, del mapa y de su auditoría; fases 5 a 10 ejecutadas antes de cerrar I01** (§6.1) | §6.1 | `Q-027` (`T-001` … `T-003`), `Q-177` (`T-I01-05`, `T-F05-01`, `T-F05-02`) y `Q-188` (el resto, `T-015`, `T-016` y `T-017` incluidas), `ABIERTA` |
| **Qué commit describen la base y este mapa.** Esta ejecución describe `9372b3d`; la segunda describía `5c089f8` y la primera, `73e21de` | Cabecera | `Q-062`, `ABIERTA` |
| **Si `T-009` … `T-014` cambian decisiones base** (salud, campos del log, configuración del CI, variable nueva; `T-014`, que el diseño no nombra) | §4 | `Q-054` y `Q-085` (`T-009` … `T-013`), `Q-172` (`T-014`), `ABIERTA` |
| **I01 no tiene ejecución del CI** (RNF-007) | §4 | `Q-044`, `ABIERTA` |
| **El mapa se apoya en una base no aprobada** (`T-F02-02` la dictaminó `REJECTED`; esta ejecución la corrige, pero sigue sin aprobar) | Cabecera | Decisión del responsable sobre `T-F02-01`; sin pregunta nueva |

El reparto de RF-029 y la definición de lógica crítica coinciden con el resumen v0.3 (RF-029, RNF-008, RNF-009).

## 9. Decisión sobre I01 y paso al cierre (propuesta de `T-I01-10`)

**La decisión es del responsable técnico (`ramsestein`) y no está tomada.** `T-I01-10` propone *adoptar I01 y pasar al cierre del producto* (`docs/generada/incrementos/I01/revision_incremento.md` §1 y §6). No hay siguiente incremento en el mapa: I01 es el único (§1) y uno nuevo solo nacería de una petición nueva. Si el responsable decide *ajustar*, lo que entraría en un `I02` está en §8 de esa revisión.

Si se decide pasar al cierre, el orden del grafo (§6) sigue siendo `T-I01-10` → `T-F05-01` … fases 5 a 11. `T-F05-01` ya depende de `T-I01-10` y ya no tiene el marcador `T-Inn-10` (`tareas/revision/T-F05-01_limpieza_global_de_codigo.md:7`).

| Fecha | Decisión (adoptar / ajustar / descartar) | Comentario |
|---|---|---|
| | | |
