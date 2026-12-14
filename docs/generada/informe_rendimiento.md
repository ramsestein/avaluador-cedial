# Informe de rendimiento, carga y estrés

Documento propuesto, pendiente de aprobación del responsable técnico (`ramsestein`). Tarea `T-F06-04`, control `CT-38`. Código descrito: commit `5c089f8` (el último cambio de código es `44207d0`; el código no ha cambiado desde entonces). Sustituye a cualquier informe anterior: no existía ninguno.

## 1. Resumen

- **Qué se ha medido y dónde.** Se ha ejecutado `tests/performance/carrega.py` (de `T-007`, sin modificarlo) contra el servidor de prueba que el propio guion arranca en `127.0.0.1`, en un puerto libre, en un proceso aparte. Máquina: Windows 11 (10.0.26300), 24 núcleos lógicos, CPython 3.12.10, node v24.15.0. Servidor y clientes comparten máquina, sin red, sin intermediario y sin TLS, y la máquina la compartían otros agentes que ejecutaban baterías a la vez (carga no cuantificada). Una segunda medida, con la máquina menos ocupada, está en §11.
- **Es una medida local en Windows. El entorno de validación desplegado (Sliplane, Linux, detrás de un proxy con TLS) no se ha medido** (`Q-071`). Nada de lo que sigue es una garantía sobre ese entorno.
- **Resultado principal: el umbral de latencia de RNF-001 (p95 ≤ 500 ms con 20 clientes) se cumple en local cuando la máquina no está saturada, con poco margen en la operación «estado».** Primera medida, con unos diez agentes ejecutando baterías a la vez: en siete ejecuciones del escenario `carga` sobre `5c089f8` el p95 del total quedó entre 461,5 y 563,3 ms (por encima de 500 ms en tres) y el de «estado» entre 498,9 y 626,8 ms (por encima en seis). Segunda medida, con cuatro agentes que no ejecutaban código (§11): en seis ejecuciones del mismo código, p95 del total entre 271,0 y 415,6 ms y de «estado» entre 340,8 y 454,2 ms, todas por debajo de 500 ms y con 0 errores. El código es el mismo: la diferencia apunta a la carga de la máquina. `T-007` midió 227,5 y 248,0 ms. El entorno desplegado sigue sin medir (`Q-071`, `Q-110`).
- **Los demás umbrales medibles se cumplen en local:** 0 errores con 20 clientes y con 100, el motor por línea de órdenes (el módulo más lento, 0,591 s frente a 5 s), la aproximación de KPI-04 bajo `node` (0,757 s frente a 120 s), la atomicidad de las escrituras concurrentes y que lo inválido no se guarda (RNF-010).
- **KPI-04 y la parte «navegador» de RNF-001 no se pueden verificar tal como están escritos** (no hay navegador en la medida; `Q-069`).
- **Estado propuesto de `CT-38`: `PENDING`.** No se propone `PASS`: falta el entorno desplegado, la parte «navegador» de RNF-001 y KPI-04 no es verificable como está escrita, y el punto de rotura no se ha encontrado (100 clientes durante 120 s, sin errores; más de 128 sin medir) (§8, §11).

## 2. Qué mide el guion y contra qué umbrales

Escenarios de `tests/performance/carrega.py` (descripción en `tests/performance/carrega.py:14-22` @ `5c089f8`; umbrales en `:84-90` @ `5c089f8`; son constantes, no opciones). Orden ejecutada: `python tests/performance/carrega.py --estres --durada-estres 20 --informe <fuera del repositorio>`.

| Escenario | Qué hace |
|---|---|
| `carrega` | 20 clientes, 15 s, sin pausa: portada, estado del expediente, portada, estado y, de cada cinco peticiones, una escritura. El servidor lleva el expediente sintético entero (57 ficheros, 546.975 octetos, según `docs/logs/T-007_20261214-2332.md` §5), con el límite de escrituras desactivado |
| `estres` | Lo mismo con 100 clientes (`--estres`); sin umbral en el resumen; se comprueba que `/salut` responde al acabar. Aquí se ejecutó 20 s, no los 120 s por defecto |
| `concurrencia` | 20 clientes guardan el mismo fichero con contenidos distintos mientras otros lo leen y otros intentan guardar texto que no es UTF-8 |
| `limit` | Con el límite por defecto: de 400 escrituras seguidas deben hacerse 300 y recibir `429` el resto; las lecturas no se frenan; pasada la ventana se vuelve a guardar |
| `motor` | Cada uno de los 19 módulos del expediente sintético por línea de órdenes, 3 ejecuciones |
| `expedient` | Los 19 módulos con el intérprete real bajo `node`, con la sesión de carpetas de la página y un servidor simulado; cuenta las escrituras que la página haría |

Cómo se exige el p95: a cada operación y al total (`docs/logs/T-007_20261214-2332.md` §7). Es la lectura más estricta de un umbral que el resumen escribe sin decir a qué se aplica.

## 3. Umbrales del resumen

| ID | Umbral (`docs/RESUMEN_PROYECTO.md`) |
|---|---|
| RNF-001, servidor | p95 ≤ 500 ms y 0 errores con 20 clientes concurrentes sobre las páginas y la API de carpetas (`:200`) |
| RNF-001, motor | Cada módulo del expediente sintético ≤ 5 s por la línea de órdenes (`:200`) |
| RNF-001, navegador | Expediente completo ≤ 120 s con el motor ya cargado (`:200`) |
| RNF-003 | ≥ 20 clientes concurrentes sin errores en una instancia (`:202`); el escalado a varias instancias queda fuera del alcance (`:88`) |
| KPI-04 | Segundos desde que se pide evaluar los 19 módulos hasta el último resultado, con el motor ya cargado, ≤ 120 s; línea base «se mide en `T-F06-04`» (`:110`) |
| RNF-010 | 0 ficheros escritos ante una entrada inválida; un fichero se escribe entero o no se toca (`:209`) |

## 4. Resultados medidos (2026-12-15, commit `5c089f8`)

Ejecución completa, 00:36 hora local (UTC 2026-12-14 15:36), código de salida 1 (un umbral incumplido):

```text
Escenari      Clients  Operació    Peticions  Errors  p50 ms  p95 ms  p99 ms  màx ms  Per segon
carrega            20  portada           599       0     7,8    24,3    26,7    29,6       39,1
carrega            20  estat             599       0   375,2   626,8   659,0   676,8       39,1
carrega            20  escriptura        289       0   250,8   483,6   606,8   635,0       18,9
carrega            20  total            1487       0   178,9   557,1   643,7   676,8       97,1
estres            100  portada          1000       0     8,8    69,8   107,3   118,0       46,9
estres            100  estat            1000       0  1693,4  2112,8  2355,5  2380,9       46,9
estres            100  escriptura        416       0  1254,1  2115,5  2337,9  2377,5       19,5
estres            100  total            2416       0   773,8  2078,5  2307,1  2380,9      113,3
concurrencia       35  escriptura       1000       0   102,3   197,2   221,9   247,6      174,6
concurrencia       35  rebuig            250       0   102,0   211,3   235,9   238,9       43,6
concurrencia       35  total            1250       0   102,3   197,9   228,2   247,6      218,2
  NO COMPLEIX  carrega · RNF-001 · p95 ≤ 500 ms amb 20 clients alhora  (p95 del total 557,1 ms; el pitjor, «estat», 626,8 ms)
  COMPLEIX     carrega · RNF-001, RNF-003 · 0 errors amb 20 clients alhora  (0 errors en 1487 peticions)
  INFORMATIU   estres · RNF-003 · 100 clients alhora  (p95 del total 2078,5 ms; 0 errors en 2416 peticions)
  COMPLEIX     estres · /salut respon en acabar l’estrès  (respon «ok»)
  COMPLEIX     concurrencia · RNF-010 · cada lectura és un contingut sencer  (555 lectures: 0 a mitges; 1000 escriptures: 0 amb error)
  COMPLEIX     concurrencia · RNF-010 · 0 fitxers escrits davant d’una entrada invàlida  (250 de 250 rebutjades amb un 400)
  COMPLEIX     concurrencia · RF-029 · cadena d’auditoria íntegra  (2013 registres)
  COMPLEIX     limit · 300 de 400 escriptures fetes i 100 amb un 429; lectures 200; passats 59 s de Retry-After, 200
  COMPLEIX     motor · RNF-001 · el més lent, M11: 0,591 s (la pitjor de 3 execucions de cada un dels 19 mòduls)
  COMPLEIX     expedient · KPI-04, RNF-001 · 0,757 s per a 19 de 19 mòduls, iguals als que publica el lloc; carregar el motor, 1,804 s més
  COMPLEIX     expedient · RNF-004 · la pàgina desa 76 fitxers a les carpetes
[código de salida: 1]
```

Según el servidor, a «carrega»: 1.488 respuestas, 0 con un `5xx`, el 93,0 % en medio segundo o menos; a «estres»: 2.417 respuestas, 0 con un `5xx`, el 44,4 %. Espera para conectar a «carrega»: p95 22,5 ms, máximo 28,4 ms. Los tiempos del guion los toma el cliente; el servidor no recibe 5xx.

### 4.1. Repeticiones del escenario `carrega` (p95 en ms, 15 s cada una)

| Ejecución | p95 total | p95 «estado» | Peticiones | Resultado del guion |
|---|---|---|---|---|
| 1 (la completa de arriba) | 557,1 | 626,8 | 1.487 | NO COMPLEIX |
| 2 | 563,3 | 608,8 | 1.487 | NO COMPLEIX |
| 3 | 488,1 | 576,6 | 1.595 | NO COMPLEIX |
| 4 | 494,9 | 553,1 | 1.591 | NO COMPLEIX |
| A1 (copia de `5c089f8`) | 502,2 | 543,9 | 1.591 | supera 500 |
| A2 (copia de `5c089f8`) | 461,5 | 498,9 | 1.765 | cumple por poco |
| 5 | 482,4 | 519,5 | 1.566 | NO COMPLEIX (por «estado») |

0 errores en todas. Los siete p95 de «portada» están entre 23,5 y 25 ms: el cuello de botella es «estado», que lee, serializa y envía todo el expediente en cada petición (`portal/serveix.py:683-687` y `:1066-1070` @ `5c089f8`: `Magatzem.estat` y `Peticio.carpetes`, ruta `ESTAT` en `:105`).

### 4.2. Comparación con `T-007`

`docs/logs/T-007_20261214-2332.md` (medida antes de `T-013`, que subió la cola de escucha de 5 a 128: `portal/serveix.py:1160-1165` @ `5c089f8`):

| Medida | `T-007` (14-dic, 23:24, servidor en `9efc532`) | Esta (15-dic, 00:36, `5c089f8`) |
|---|---|---|
| `carrega`, p95 total | 227,5 ms | 557,1 ms (otras seis: 461,5 a 563,3) |
| `carrega`, p95 «estado» | 248,0 ms | 626,8 ms (otras seis: 498,9 a 608,8) |
| `carrega`, peticiones en 15 s | 2.849 | 1.487 (otras seis: 1.487 a 1.765) |
| `carrega`, espera para conectar, máximo | 1.010,3 ms | 28,4 ms |
| `carrega`, máximo total | 1.123,7 ms | 676,8 ms |
| `estres` (100 clientes, 20 s), errores | 0 en 4.031 (antes de esa medida final: 7 en 3.381 y 65 en 3.635) | 0 en 2.416 |
| `estres`, p95 total | 1.134,0 ms | 2.078,5 ms |
| `concurrencia`, errores | 0 | 0 |
| `motor`, módulo más lento | M11, 0,245 s | M11, 0,591 s |
| `expedient`, 19 módulos | 0,538 s (+1,29 s de carga del motor) | 0,757 s (+1,804 s) |

Lo que cambia por `T-013`: **las esperas de hasta 1 s para ser aceptado y los rechazos de conexión desaparecen** (la espera máxima al conectar baja de 1.010,3 ms a 28,4 ms y el estrés a 100 clientes no rechaza ninguna conexión). Eso es lo que `T-013` decía que debía pasar (`docs/logs/T-013_20261214-2345.md`, que no repitió la medida). Lo que no mejora: la latencia, que empeora entre las dos medidas.

## 5. Veredicto por umbral

Estados propuestos; los confirma el responsable técnico. «Cumple» significa «cumple en esta máquina y en estas condiciones».

| Umbral | Medido | Veredicto |
|---|---|---|
| RNF-001 servidor: p95 ≤ 500 ms con 20 clientes | p95 del total 557,1 ms; «estado» 626,8 ms (siete ejecuciones: total 461,5 a 563,3; «estado» 498,9 a 626,8) | **Cumple en local con la máquina no saturada** (segunda medida, §11: seis de seis, p95 del total 271,0 a 415,6 ms; «estado» 340,8 a 454,2). Con la máquina saturada no cumplió de forma estable (primera medida, columna anterior). `T-007` lo vio cumplir (227,5 ms). En el entorno desplegado: no verificado |
| RNF-001 / RNF-003: 0 errores con 20 clientes | 0 errores en 1.487 peticiones (y en las seis repeticiones); 0 `5xx` | **Cumple** en local. Desplegado: no verificado |
| RNF-003: ≥ 20 clientes concurrentes sin errores | 20 clientes: 0 errores; 35 (concurrencia): 0 errores en 1.250 escrituras; 100 clientes: 0 errores en 2.416 | **Cumple** en local. Sin umbral para 100 clientes: p95 2.078,5 ms |
| RNF-001 motor: cada módulo ≤ 5 s | M11, 0,591 s (peor de 3 ejecuciones de cada uno de los 19 módulos) | **Cumple** |
| RNF-001 navegador y KPI-04: expediente completo ≤ 120 s con el motor cargado | 0,757 s bajo `node` con el intérprete real (19 de 19 resultados idénticos a los publicados); cargar el motor, 1,804 s más | **No verificable tal como está escrito** (no hay navegador: `Q-069`). La aproximación cumple. Línea base de KPI-04 (`Q-039`): 0,757 s bajo `node` |
| RNF-010: 0 ficheros escritos ante entrada inválida | 250 de 250 escrituras de texto no UTF-8 rechazadas con `400`, a la vez que 20 clientes escribían el mismo fichero; ese texto no aparece en el fichero final ni en ninguna lectura | **Cumple** para el servidor y esa entrada. La parte del motor la cubre `tests/test_cli.py:79-90`, no esta medida |
| RNF-010: un fichero se escribe entero o no se toca | 555 lecturas durante 1.000 escrituras del mismo fichero: 0 a medias; fichero final entero; cadena de auditoría íntegra (2.013 registros) | **Cumple** |

### 5.1. Escrituras y su límite

El guion mide la carga con el límite de escrituras desactivado, porque 20 clientes hacen unas 19 escrituras por segundo (18,9 en esta ejecución; 36,7 en `T-007`) y el límite por defecto es de 300 por minuto y dirección (`portal/serveix.py:208` @ `5c089f8`: `LIMIT_ESCRIPTURES = (300, 60)`). Con el límite por defecto, el escenario `limit` mide que de 400 escrituras seguidas 300 se hacen y 100 reciben `429`, que las lecturas siguen respondiendo `200` y que tras los 59 s de `Retry-After` se vuelve a guardar. **Evaluar el expediente completo en la página son 76 escrituras** (medido por el escenario `expedient`): con el límite por defecto, la cuarta evaluación completa del mismo minuto desde una misma dirección (4 × 76 = 304 > 300) ya recibe `429`. Si la plataforma presenta a todos los usuarios con la misma dirección (`Q-022`, no verificado), cinco personas evaluando a la vez lo alcanzan. El límite se puede subir al desplegar con `CEDIAL_ESCRIPTURES_PER_MINUT` (`portal/serveix.py:98` y `limits_de` en `:717-735` @ `5c089f8`); subirlo o no es la decisión de `Q-070` (y `Q-026`).

### 5.2. Por qué la latencia es peor que en `T-007`

No se sabe con certeza. Lo comprobado:

- **No es `T-013`.** Se ha repetido `carrega` alternando el servidor de `5c089f8` con el de `fc1e5fa` (el commit anterior a `T-013`, que solo difiere en `portal/serveix.py`: 24 líneas añadidas y 3 quitadas). Ambos dieron p95 del total entre 441,6 y 502,2 ms y «estado» entre 475,7 y 543,9 ms; el servidor anterior tiene además esperas al conectar de hasta 1,2 y 1,4 s (cola de 5), el de `5c089f8` no.
- **El rendimiento por segundo de la máquina es la mitad que en `T-007`** con el mismo servidor: 97 a 116 peticiones por segundo en total frente a 187 en `T-007`. Es compatible con que la máquina esté más ocupada que entonces, pero la carga del procesador al medir (12 % y 30 % en dos muestras puntuales, 100 % en otra tomada justo al acabar una ejecución) no basta para afirmarlo, y no se repitió ninguna medida con la máquina en reposo garantizado.
- **No se ha comprobado** si otro cambio entre `9efc532` y `5c089f8` pesa (solo `T-013` toca el servidor en ese tramo: `git log 9efc532..5c089f8 -- portal/serveix.py portal/auditoria.py`).

Lo que sí es independiente de la causa: el umbral está pegado a lo que esta máquina da con la operación «estado», y en la primera medida no era lo bastante estable para dar un veredicto (`Q-110`). La segunda medida (§11), con la máquina menos ocupada, cumple en todas las ejecuciones: la carga de la máquina explica la mayor parte de la diferencia, aunque no se ha medido con la máquina en reposo garantizado.

## 6. Estrés y límite del sistema

- Con 100 clientes (20 s), 0 errores, ninguna conexión rechazada, ningún `5xx` y `/salut` responde `ok` al acabar. La latencia sí se degrada: p95 del total 2.078,5 ms y p95 de «estado» 2.112,8 ms (con 20 clientes, 557,1 y 626,8 ms). El rendimiento total no sube (113 peticiones por segundo con 100 clientes, 97 con 20): el servidor está saturado de procesador, y los clientes adicionales solo esperan.
- **El punto de rotura no se ha encontrado.** La cola de escucha es de 128 (`portal/serveix.py:1160-1165` @ `5c089f8`) y el estrés usa 100 clientes, por debajo de ella: con la cola de 5 se rechazaban conexiones a 100 clientes (7 y 65 errores en dos ejecuciones de `T-007`); con 128 no. El límite observable hoy es de latencia, no de errores. Más de 128 conexiones simultáneas, más duración (120 s por defecto, aquí 20 s) y la memoria no se han medido.
- Cada conexión ocupa un hilo del servidor (`ThreadingHTTPServer`, `daemon_threads = True`: `portal/serveix.py:1160-1161` @ `5c089f8`); el número máximo de hilos no está acotado en el código (no encontrado en el código ni en specs un límite de conexiones simultáneas).

## 7. Timeouts y consultas críticas

**Timeouts.** El tiempo máximo de una petición es de 30 s y cuenta para la petición entera (cabeceras y cuerpo), no por lectura (`TEMPS_CONNEXIO = 30` en `portal/serveix.py:214`; `Entrada` en `:737-766` @ `5c089f8`; `T-011`). Una petición que no llega a tiempo recibe `PET-408` (`:191`); una conexión que no dice nada se cierra sin respuesta; una respuesta se envía en trozos de 64 KiB, cada uno con su tiempo (`TROS`, `:218`). Están probados en `tests/test_limits.py:199-336` (clase `TempsMaximTests`) y la cola en `tests/test_limits.py:338-352` (`test_sixty_connections_at_once_are_not_refused`), que forman parte de la batería de 545 pruebas del agente que coordina; **en esta tarea no se han ejecutado por separado, y `carrega.py` no mide timeouts**. No hay otro timeout en el código (no hay base de datos ni llamadas a otros servicios: `portal/serveix.py:25`).

**Consultas críticas.** No hay base de datos. La operación crítica es «estado» (`GET` de `ESTAT`): lee todas las carpetas del expediente y las devuelve en un solo script (`Magatzem.estat`, `portal/serveix.py:683-687` @ `5c089f8`). Es la más lenta de las tres (p95 626,8 ms frente a 24,3 de la portada y 483,6 de la escritura) y la que decide el veredicto de RNF-001. **No se ha optimizado**: esta tarea solo escribe documentos y el código está congelado. Se deja como `PENDING` y se propone en `Q-110` decidir si se optimiza (por ejemplo, no releer ni recomprimir lo que no ha cambiado) o si el umbral se redefine.

## 8. Criterios de aceptación de `T-F06-04`

| Criterio | Estado propuesto | Evidencia |
|---|---|---|
| Cada RNF de rendimiento o escalabilidad tiene prueba y resultado medido | `PENDING` | Prueba y resultado de RNF-001, RNF-003 y KPI-04 en §4, §5 y §11, en local. RNF-001 (latencia) cumple con la máquina no saturada (§11) y no cumplió de forma estable con la máquina saturada; la parte «navegador» de RNF-001 y KPI-04 no es verificable como está escrita (`Q-069`); el entorno desplegado no se ha medido (`Q-071`) |
| Se identifica el límite del sistema (estrés) | `PENDING` | §6 y §11: 100 clientes durante 120 s, 0 errores en 16.396 peticiones y p95 de 1.727,3 ms; el punto de rotura (más de 128 conexiones) no se ha encontrado |
| Los timeouts están definidos y probados | `PENDING` (propuesto `PASS` para la definición y la prueba automática) | §7; las pruebas `tests/test_limits.py:199-352` no se han ejecutado por separado en esta tarea |
| Las consultas críticas están identificadas y optimizadas si no cumplen | `PENDING` | §7: identificada («estado»); cumple con la máquina no saturada (§11), con poco margen; no se ha optimizado (código congelado, `Q-110`) |

## 9. Lo que depende de personas

- **Responsable técnico:** decidir `Q-110` (qué se hace con RNF-001: optimizar «estado», medir en una máquina en reposo o en el entorno desplegado, o reformular el umbral); `Q-070` (límite de escrituras) y `Q-069` (método de KPI-04).
- **Responsable de operación:** medir el entorno desplegado (`Q-071`): `python tests/performance/carrega.py --adreca <dirección>` con la credencial en `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, que solo lee (`docs/logs/T-007_20261214-2332.md` §5). Las escrituras, el límite y la concurrencia no se pueden medir allí con el guion: se miden con el servidor de prueba.
- Hecho en parte (§11): medida con la máquina menos ocupada y estrés de 120 s. Falta medir con la máquina en reposo garantizado y con más de 128 clientes.

## 10. Reproducir

```text
python tests/performance/carrega.py --estres --durada-estres 20 --informe <ruta fuera del repositorio>
python tests/performance/carrega.py --escenari carrega --informe <ruta fuera del repositorio>
```

Necesita `node` y `.pyodide/` para el escenario `expedient`. Sin `--informe` escribe `_qualitat/rendiment.json`, que git ignora. La salida termina con 1 si un umbral no se cumple y con 2 si no se ha podido medir.

## 11. Segunda medida (2026-12-15, 01:03–01:09, segunda ejecución de `T-F06-04`)

La hizo el agente que coordina, con el mismo guion sin modificar y el mismo código (`5c089f8`; el último cambio de código es `44207d0`), cuando solo quedaban cuatro agentes trabajando y ninguno ejecutaba pruebas ni servidores (escribían documentos o auditaban leyendo). No es una máquina en reposo garantizado: la carga no se ha cuantificado.

**Escenario `carrega` repetido cinco veces** (`python tests/performance/carrega.py --escenari carrega`, 15 s cada una; las cinco terminan con código 0):

| Ejecución | Peticiones | Errores | p95 total (ms) | p95 «estado» (ms) | p99 «estado» (ms) | máx (ms) |
|---|---|---|---|---|---|---|
| 1 | 2.049 | 0 | 415,6 | 454,2 | 499,9 | 550,5 |
| 2 | 2.081 | 0 | 374,5 | 417,6 | 488,2 | 520,8 |
| 3 | 2.184 | 0 | 356,3 | 395,4 | 461,3 | 493,2 |
| 4 | 2.360 | 0 | 327,5 | 387,2 | 428,6 | 459,2 |
| 5 | 2.518 | 0 | 271,0 | 340,8 | 387,7 | 430,9 |

**Todos los escenarios con el estrés por defecto** (`python tests/performance/carrega.py --estres`, de 01:05:31 a 01:09:10; código 0, todas las comprobaciones `COMPLEIX`):

| Escenario | Resultado |
|---|---|
| `carrega` (20 clientes) | 2.579 peticiones, 0 errores; p95 del total 278,1 ms, «estado» 346,1 ms, escritura 274,0 ms; 169,9 peticiones por segundo. Según el servidor, el 100,0 % de las respuestas en medio segundo o menos y 0 `5xx` |
| `estres` (100 clientes, 120 s) | 16.396 peticiones, 0 errores, 0 `5xx`; p95 del total 1.727,3 ms, «estado» 1.808,5 ms; espera máxima al conectar 28,7 ms; `/salut` responde `ok` al acabar. Sin umbral en el resumen |
| `concurrencia` (35 clientes) | 1.000 escrituras y 558 lecturas del mismo fichero: 0 a medias, 0 errores, fichero final entero; 250 de 250 entradas no UTF-8 rechazadas con `400`; cadena de auditoría íntegra (5.023 registros) |
| `limit` | De 400 escrituras seguidas, 300 hechas y 100 con `429` en 1,2 s; las lecturas siguen con `200`; pasados los 59 s de `Retry-After` se vuelve a guardar |
| `motor` | El módulo más lento, M11, 0,35 s (peor de 3 ejecuciones de cada uno de los 19 módulos); umbral 5 s |
| `expedient` | 0,777 s para 19 de 19 módulos con el intérprete real bajo `node`, iguales a los publicados; cargar el motor, 1,848 s más; la página guarda 76 ficheros |

**Lectura.** Con el mismo código, el p95 de «estado» con 20 clientes pasa de 498,9–626,8 ms (primera medida, máquina saturada) a 340,8–454,2 ms (segunda medida), y el rendimiento de 97–116 a 136–170 peticiones por segundo. La latencia depende sobre todo de la carga de la máquina, y el margen con el umbral es pequeño en «estado» (la peor ejecución, 454,2 ms). Sigue sin medirse el entorno desplegado (`Q-071`), que es donde se decide RNF-001.

Las salidas completas están en la carpeta de trabajo del agente que coordina, fuera del repositorio; las cifras de esta sección son copia literal de ellas.
