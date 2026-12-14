# Incremento I01 — Alcance y resultado esperado

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-I01-01`, petición `P-001`). Actualizado en la segunda ejecución de `T-I01-02` (2026-12-15), para recoger las tareas de corrección que el dictamen `docs/auditorias/T-I01-04.md` (H-03) echó en falta, y en la tercera, tras la repetición de ese dictamen (H-14 … H-19): `T-014` entra en el alcance con su criterio de éxito (§2.4, §4) y `T-012` figura como ejecutada; y, en la misma ejecución, `T-015` (creada en `30780e3`, después de `fe588de`) entra en §2.1, §2.4 y §4; y en la cuarta, tras la tercera auditoría de `T-I01-04` (`docs/auditorias/T-I01-04.md @ 42f4619`), la base re-sincronizada (§7) y `Q-189` para las parejas de `T-015`. Y en la quinta, `T-016` (creada en `14de60a`, con código: ejecutada en `908cf97` y `a077c62`) entra en §2.1, §2.4 y §4. Y en la sexta, `T-017` (creada en `20c027c`, con código: ejecutada en `3a86318` y `ad6c3bd`), en los mismos sitios, con dos parejas nuevas de tareas sin dependencia (§7). El estado de las tareas es el del commit `cb8f2fa`.
> **Nombre:** Regularización de la base heredada y carencias frente a Kodex.
> **Mapa:** `docs/specs/mapa_incrementos.md` §2. **Contrato:** `docs/RESUMEN_PROYECTO.md` v0.3 (borrador; la puerta 1 no está superada).

## 1. Qué es este incremento

El producto ya estaba construido cuando el proyecto adoptó Kodex (ADR-001). I01 hace dos cosas con él:

1. **Verificar lo heredado** (RF-001 … RF-028): darle diseño de incremento, comprobar cada criterio de aceptación con su test, revisarlo y documentarlo. No se reescribe.
2. **Construir lo que falta** (RF-029, RF-030, RF-031 y las carencias de calidad frente a los RNF), con diecisiete tareas de implementación: las ocho del primer plan, `T-001` … `T-008`, y nueve de corrección, `T-009` … `T-017`, creadas después a partir de dos auditorías, de los logs de tres tareas, de las primeras medidas de rendimiento, de la documentación del incremento, de la limpieza global y de la auditoría de tests de la fase 6 (§2.4).

El log estructurado, la correlación, los códigos de error y la salud ampliada **no son tareas de I01**: los construye la tarea base `T-F04-03`. I01 los verifica como parte de RF-029 y de CA-029, y corrige en ellos lo que la auditoría de la fase 4 encontró (`T-009`).

## 2. Lo que entra (lista cerrada)

### 2.1. Requisitos funcionales

| RF | Qué | Forma | CA | Tarea |
|---|---|---|---|---|
| RF-001 … RF-019 | Módulos M00 … M18 del motor | Verificar | CA-001 … CA-019 | `T-I01-06` (y `T-008` para la cobertura de M11 y M12) |
| RF-020 | Línea de órdenes | Verificar | CA-020 | `T-I01-06` |
| RF-021 | Formulario | Verificar | CA-021 | `T-I01-06`; accesibilidad: `T-006`, `T-012` |
| RF-022 | Revisor | Verificar | CA-022 | `T-I01-06`; accesibilidad: `T-006`, `T-012` |
| RF-023 | Pipeline | Verificar | CA-023 | `T-I01-06`, `T-006` |
| RF-024 | Construcción del sitio | Verificar; **corregir** que la página del expediente sintético llame «prototip» a la aplicación y que la llame «demostració» | CA-024 | `T-I01-06`; corrección: `T-016`, `T-017` |
| RF-025 | Integridad del paquete de reglas | Verificar | CA-025 | `T-I01-06` |
| RF-026 | Expediente completo en el navegador | Verificar; **corregir** que, con contraseña, el motor no se cargaba | CA-026 | `T-I01-06`, `T-007` (tiempo); corrección: `T-014` |
| RF-027 | Expediente en las carpetas del servidor | Verificar | CA-027 | `T-I01-06`, `T-007` (concurrencia) |
| RF-028 | Servir la aplicación, salud y contraseña opcional | Verificar; **corregir** la salud, que no veía una carpeta en la que no se puede escribir, y las páginas, que con contraseña no pedían sus ficheros con la credencial | CA-028 | `T-I01-06`; corrección: `T-009`, `T-014`; la guía, `T-015` |
| RF-029 | Log, códigos de error, métricas y auditoría | **Construir** las métricas y la auditoría; **corregir** las entradas mal formadas y los campos sin tope del log; verificar el conjunto | CA-029 | `T-001`, `T-002`; corrección: `T-009` (el log y los códigos: base, `T-F04-03`); su guía, `T-015` |
| RF-030 | Copia y restauración del expediente | **Construir** | CA-030 | `T-004`; corrección: `T-015` (la guía) |
| RF-031 | Prueba de humo de un despliegue | **Construir** | CA-031 | `T-005`; corrección: `T-015` (la guía) |

### 2.2. Historias, reglas e integraciones

| Elemento | Incluidos |
|---|---|
| Historias | HU-001 … HU-010. Las nueve primeras, verificar; HU-010 (operar el entorno) es la que el incremento hace posible |
| Reglas de negocio | RN-001 … RN-015, como las aplican los RF anteriores. Las nuevas órdenes respetan RN-014 (lista cerrada) y RN-015 (el servidor no calcula ni consulta otros servicios) |
| Integraciones | INT-003 (Sliplane): solo la prueba de humo que comprobará un despliegue. INT-004 (Pyodide): verificar la descarga verificada. INT-001 (GitHub): solo la corrección de la configuración del CI que pidió la auditoría de la fase 4 (`T-010`) |

### 2.3. Requisitos no funcionales

| RNF | Qué aporta I01 | Tarea |
|---|---|---|
| RNF-001, RNF-003 | Primera medida: p95 y errores con 20 clientes, prueba de estrés con 100, tiempo por módulo, tiempo del expediente completo. Y la corrección de lo que esa medida encontró: la cola de escucha del servidor | `T-007`, `T-013` |
| RNF-002 | Las métricas con las que se mide la disponibilidad | `T-001` |
| RNF-004 | Límite de peticiones, que se puede fijar al desplegar; tope de 30 s para recibir una petición entera; comprobación de que no se habilita otro origen; y rechazo de las peticiones mal formadas sin error interno (control CT-43; véase §5) | `T-003`, `T-011`, `T-009`, `T-013` |
| RNF-005 | La auditoría guarda huellas y no contenido | `T-002` |
| RNF-006 | Tests automáticos de accesibilidad, del HTML publicado y de lo que crea el JavaScript, y corrección de lo que encuentren | `T-006`, `T-012` |
| RNF-008 | Cobertura de M11 y M12 hasta el 90 %; una puerta de calidad que falla cuando no mide, y pruebas de sus herramientas; limpieza del incremento | `T-008`, `T-010`, `T-I01-05` |
| RNF-009 | Métricas y auditoría (el log y la correlación: base); campos del log con tope | `T-001`, `T-002`, `T-009` |
| RNF-010, RNF-012 | Verificar lo existente | `T-I01-06` |
| RNF-011 | Copia y restauración | `T-004` |

### 2.4. Tareas de implementación

| Tarea | Qué construye o corrige | Requisitos | De dónde sale |
|---|---|---|---|
| `T-001` | Métricas del servicio en `/metriques` | RF-029, RNF-002, RNF-009 | Primer plan (`T-I01-03`) |
| `T-002` | Auditoría de las acciones sensibles y verificación de la cadena | RF-029, RNF-005, RNF-009 | Primer plan |
| `T-003` | Límite de peticiones, tiempo máximo por conexión, sin CORS | RNF-004 | Primer plan |
| `T-004` | Copia y restauración (`portal/copia.py`) | RF-030, RNF-011 | Primer plan |
| `T-005` | Prueba de humo (`portal/fum.py`) | RF-031 | Primer plan |
| `T-006` | Tests de accesibilidad del HTML publicado y corrección de lo que encuentren | RNF-006 | Primer plan |
| `T-007` | Pruebas de rendimiento, carga, estrés y concurrencia | RNF-001, RNF-003 | Primer plan |
| `T-008` | Tests del motor hasta el 90 % de cobertura en M11 y M12 | RNF-008 | Primer plan |
| `T-009` | **Corrección.** Endurecimiento del servidor: entradas mal formadas, salud que prueba la escritura y campos del log con tope | RNF-004, RNF-009, RNF-010 (los de su fichero) | Auditoría de la fase 4: `docs/auditorias/T-F04-07.md` §6, H-04, H-14, H-15, H-16, H-21 |
| `T-010` | **Corrección.** Puerta de calidad que no falla abierta y cadena de suministro del CI | RNF-008 | Auditoría de la fase 4: H-06, H-07, H-11, H-12, H-18, H-19, H-23, H-24 |
| `T-011` | **Corrección.** Tope total de 30 s para recibir una petición | RNF-004 | Auditoría de este incremento: `docs/auditorias/T-I01-04.md` H-04 (`Q-052`) |
| `T-012` | **Corrección.** Accesibilidad de los controles que crea el JavaScript de las páginas | RNF-006 | Log de `T-006` (`docs/logs/T-006_20261214-2315.md` §7; `Q-059`, `Q-060`) |
| `T-013` | **Corrección.** Cola de escucha de 128 conexiones y límite de escrituras que se puede fijar al desplegar, sin cambiar su valor por defecto | RNF-001, RNF-003, RNF-004 | Medidas de `T-007` (`docs/logs/T-007_20261214-2332.md`; `Q-068`, `Q-070`) |
| `T-014` | **Corrección.** Con usuario y contraseña activados, el hilo del motor y la página del expediente piden sus ficheros con la credencial del navegador (`credentials: 'same-origin'` en lugar de `'omit'`) y el motor se carga. **Criterio de éxito:** sus dos pruebas (estáticas) pasan, y en un navegador real con contraseña la página del expediente muestra «Motor a punt.» y evalúa los 19 módulos (comprobación manual, declarada en su log; sin prueba automática: `Q-161`) | RF-026, RF-028 (CA-026, CA-028) | Aviso del log de `T-F06-06` (`docs/logs/T-F06-06_20261214-2347.md`), confirmado en un navegador real; no nace de una auditoría |
| `T-015` | **Corrección de documentación del producto.** `portal/README.md` y `GUIA-VALIDACIO.md` dicen lo que añadió I01 (qué se registra y se audita, `/metriques` con credencial, los límites y el `429`, los 30 s para recibir una petición, cómo comprobar un despliegue, cómo copiar y restaurar) y se corrige la frase falsa de `portal/README.md:107`. **Criterio de éxito:** cada dato nuevo tiene su fuente en el código, ninguna guía afirma algo que el código no hace y el código no cambia (criterio 12, §4); sin prueba automática | RF-028, RF-029, RF-030, RF-031 (CA-028) | `FAIL` propuesto por `T-I01-08` para las guías del producto (`docs/generada/incrementos/I01/documentacion.md`) y `Q-159` |
| `T-016` | **Corrección, con código.** La nota que el constructor escribe para M14, M15 y M16 en la página del expediente sintético ya no dice «aquesta versió del prototip» sino «aquesta versió» (una línea de `portal/expedient_demo.py`); lo que escribe el motor («Prototip no aprovat», `prototip_no_aprovat`) no cambia (ADR-004). **Criterio de éxito:** la prueba nueva de `tests/test_portal.py` falla antes y pasa después, y el expediente sintético sale igual (criterio 13) | RF-024 (CA-024) | La limpieza `T-F05-01` lo dejó como decisión (`docs/generada/informe_limpieza.md:92`, `Q-101`) y el registro de defectos lo recoge como `DEF-131` |
| `T-017` | **Corrección, con código.** El expediente de ejemplo ya no se llama «demostració»: tres textos del caso sintético y su docstring en `portal/expedient_demo.py` y el aviso de la página sin construir en `demo/index.html:72-73`. No cambian lo que escribe el motor (ADR-004), el identificador del caso ni la ruta `/demo/` (`Q-206`). **Criterio de éxito:** la prueba nueva de `tests/test_portal.py` falla antes (25 subpruebas) y pasa después, y el expediente sintético sale igual (criterio 14) | RF-024 (CA-024) | Hallazgo N-13 de la repetición acotada de la auditoría de tests (`docs/auditorias/T-F06-07.md @ 89772cc`): `AGENTS.md` §17 también excluye «demostración» y la prueba de `T-016` no la buscaba |

Estado en `cb8f2fa`: las diecisiete, ejecutadas y en `tareas/revision/`. Ninguna está aprobada (`diseno_tecnico.md` §1.2).

Las nueve de corrección no nacen de un requisito nuevo del resumen: corrigen defectos de lo ya construido o cierran un incumplimiento conocido. Se propone que ninguna cambia una decisión base, con una reserva en `T-010`, que reescribió las reglas base en lugar de ajustar la configuración (`diseno_tecnico.md` §1.3). **Lo decide el responsable y está sin responder:** `Q-054` para `T-009` y `T-010` (con `Q-077`), `Q-085` para `T-011`, `T-012` y `T-013`, y la pregunta registrada `Q-172` para `T-014`. `T-015` no toca código y no cambia ninguna decisión base; `T-016` cambia una línea de `portal/expedient_demo.py` (el texto de una nota) y no cambia ninguna decisión base (la regla es la del proyecto, `AGENTS.md` §17; `Q-101`); `T-017` cambia tres textos del caso sintético y el aviso de `demo/index.html` (la regla es la misma; `Q-206` pregunta si se cambian también el identificador `EXP-DEMO-2026-001` y la ruta `/demo/`). `T-009` y `T-010` corrigen cosas que construyó la fase 4 y no el incremento: están aquí porque el incremento es el único grupo de trabajo abierto. `T-013` y `T-014` se crearon y se ejecutaron mientras se escribía la segunda versión de este alcance o después: no estaban en ningún diseño anterior. Lo mismo vale para `T-015`, `T-016` y `T-017`, creadas cuando ya estaban cerradas las otras.

El detalle está en `docs/specs/incrementos/I01/diseno_tecnico.md` §5 y en `docs/generada/plan_implementacion.md`.

## 3. Lo que queda fuera

| Fuera | Por qué | Dónde se trata |
|---|---|---|
| Cambiar reglas, tablas de decisión o el texto del motor | Cambia la huella de todos los resultados publicados (ADR-004) | Una petición nueva con versión nueva del motor |
| Construir el log estructurado, la correlación, los códigos de error y la salud ampliada | Es base. Sus correcciones sí entran (`T-009`) | `T-F04-03` |
| Los hallazgos de la auditoría de la fase 4 que no son de código de este incremento (H-01, H-03, H-08, H-09, H-10, H-13, H-17, H-20, H-22) | Son decisiones del responsable o correcciones de documentos de la fase 4 | Repetición de `T-F04-07`; `diseno_tecnico.md` §8.2 |
| Comprobar la credencial antes de leer el cuerpo de una escritura | Lo señaló la auditoría de la fase 4 (segunda mitad de su H-05). El servidor lee primero a propósito. No hay tarea | `Q-056` |
| Reservar un fichero para la prueba de humo que el producto no use | Cambia la lista cerrada (RN-014), que es una decisión base | `Q-057` |
| Cuentas individuales, roles y permisos por usuario | El resumen fija una credencial compartida (§3; ADR-006) | Fuera del proyecto actual |
| Desplegar el entorno de validación, HTTPS, volumen y secretos | No hay entorno todavía | `T-F09-01` … `T-F09-05` |
| Vigilancia programada y avisos | Necesita el entorno y secretos del repositorio | Fase 9 (`Q-024`) |
| Cifrado de la copia del expediente | Datos ficticios; se registra como excepción | `T-F07-03` |
| Pruebas automáticas en un navegador real; cobertura del JavaScript | Sin dependencias nuevas (ADR-007, ADR-010). `T-012` ejecuta el script de las páginas con Node y un DOM mínimo (`tests/dom_minim.js`), que no es un navegador; la comprobación de `T-014` en un navegador fue manual | Revisión manual en `T-F06-05` y UAT |
| UAT con juristas externos | Es del cierre y depende del entorno | `T-F06-06` |
| Revisión manual de accesibilidad con teclado y lector de pantalla; el contorno del foco | Es del cierre; el contorno del foco es una decisión de identidad | `T-F06-05`; `Q-061` |
| Informe de rendimiento del producto | I01 escribe las pruebas y da una primera medida; el informe es del cierre | `T-F06-04` |
| Pentest y revisión de seguridad final | Es del cierre | Fase 7 |
| Llevar M13 y M15 al 90 % de cobertura | No son lógica crítica (RNF-008); están en 87,4 % y 88,6 % | — |
| INT-001 (GitHub), salvo la corrección de `T-010`, e INT-002 (fuentes normativas) | Base, y consulta manual fuera de la ejecución | `T-F04-04`; R-006 |
| Ejecutar los flujos del CI en GitHub | La rama no se ha subido: decisión del responsable, «No toques el repo» | `Q-044` |
| Varias instancias del servidor | Fuera del alcance del producto (RNF-003) | — |
| Protección de la rama principal y reescritura del historial | Decisión del responsable: «No toques el repo» | Q-019, Q-013 |

## 4. Resultado esperado y criterio de éxito

**Resultado esperado.** Al cerrar I01, la aplicación completa tiene cada requisito funcional enlazado con su diseño, su test y su resultado, y el administrador del entorno (USR-008) puede, sin entrar en la máquina: saber qué ha pasado en el servidor (log, métricas, auditoría), guardar y restaurar el expediente, y comprobar un despliegue con una orden (HU-010).

**Criterio de éxito, medible al final del incremento:**

| # | Criterio | Cómo se mide | Liga con |
|---|---|---|---|
| 1 | Los 31 criterios de aceptación (CA-001 … CA-031) tienen al menos un test, y todos pasan | Informe `docs/generada/incrementos/I01/informe_tests.md` (`T-I01-06`); `python -m unittest discover -s tests` | Todos los RF |
| 2 | Los resultados e informes del navegador siguen siendo idénticos, byte a byte, a los de la línea de órdenes para las 19 entradas del expediente sintético | `tests/test_motor_navegador.py` con `CEDIAL_EXIGEIX_PYODIDE=1` | OKR-02.1 |
| 3 | La prueba de humo, contra un servidor local con el expediente sintético evaluado, termina con código 0 e informa de 19 módulos evaluados de 19; contra un servidor con un fallo, dice cuál y termina con código distinto de 0 | Tests de `T-005` | KPI-01, OKR-01.1, CA-031 |
| 4 | Una copia restaurada deja las carpetas idénticas, byte a byte, y una copia alterada se rechaza sin escribir nada | Tests de `T-004` | RNF-011, CA-030 |
| 5 | Cada escritura, borrado, vaciado y autenticación fallida deja un registro de auditoría, y alterar un registro anterior se detecta | Tests de `T-002` | RNF-009, CA-029, R-011 |
| 6 | `/metriques` refleja el tráfico, los errores, la latencia y los módulos evaluados | Tests de `T-001` | KPI-01, KPI-03, CA-029 |
| 7 | Con 20 clientes concurrentes, p95 ≤ 500 ms y 0 errores; cada módulo por línea de órdenes ≤ 5 s; expediente completo ≤ 120 s con el motor cargado (medido con el intérprete real bajo `node`). Las escrituras, con el límite desactivado (`Q-070`) | `tests/performance/carrega.py` (`T-007`). Primera medida, en la máquina de desarrollo: se cumple (log de `T-007`, §6.1) | RNF-001, RNF-003, KPI-04 |
| 8 | 0 incumplimientos del subconjunto automático de accesibilidad en las páginas del sitio, también en los controles que crea el JavaScript del formulario y del revisor, y contraste ≥ 4,5:1 en el texto de la paleta | `tests/test_accessibilitat.py` (`T-006`, `T-012`) | RNF-006 |
| 9 | `python scripts/qualitat.py` termina en verde: cobertura ≥ 80 % global y ≥ 90 % en cada fichero de lógica crítica, sin tocar el texto del motor; y una comprobación cuya herramienta no se ejecuta falla | Salida de la orden; tests de `T-010` | RNF-008 |
| 10 | Ninguna petición mal formada termina en error interno; `/salut` responde `503` cuando no se puede escribir en la carpeta de datos; una petición que no llega entera en 30 s recibe `408` y deja libre su hilo; sesenta conexiones que llegan a la vez no se rechazan | Tests de `T-009`, de `T-011` y de `T-013` | RNF-004, RNF-003, CA-028 |
| 11 | Con usuario y contraseña activados, ninguna petición de las páginas ni del hilo del motor al propio sitio se hace sin la credencial, y la página del expediente carga el motor y evalúa los 19 módulos | `tests/test_motor_navegador.py`, clase `CredencialTests` (dos pruebas estáticas, `T-014`); y, a mano, en un navegador real con contraseña, con su resultado en `docs/logs/T-014_20261215-0023.md`. Ninguna prueba automática recorre el circuito con contraseña (`Q-161`) | RF-026, RF-028, CA-026, CA-028 |
| 12 | `portal/README.md` y `GUIA-VALIDACIO.md` dicen lo que el servidor hace desde I01 (qué se registra y audita, métricas, límites y `429`, tope de 30 s, comprobar un despliegue, copia y restauración), y ninguna afirma algo que el código no hace; el código no cambia | Cada dato con su fuente en el código en `docs/logs/T-015_20261215-0101.md` §4; `git diff 44207d0` sin cambios en el código (el de `T-015`; desde `T-016` el último cambio de código es `a077c62`). **Sin prueba automática: ninguna prueba lee las guías** (log, §5) | RF-028 … RF-031, CA-028 |
| 13 | Ningún texto que el constructor escribe para la página del expediente sintético (título, grupo, descripción y nota de cada módulo) llama prototipo ni maqueta a la aplicación, y el expediente sintético sale igual | `tests/test_portal.py`, `test_the_synthetic_case_page_does_not_call_the_application_a_prototype` (rojo `908cf97`, verde `a077c62`); `test_demo_is_the_engine_output_for_the_19_modules` | RF-024, CA-024 |
| 14 | Nada de lo que publica la página del expediente de ejemplo la llama «demostració»: ni la página fuente (el aviso de `demo/index.html:72-73`), ni `dades.js`, ni los `entrada.json`, `resultat.json` e `informe.md` de cada módulo. El estado y la conclusión de cada módulo no cambian | `tests/test_portal.py`, `test_the_example_case_page_and_its_files_do_not_call_it_a_demonstration` (`:281-287`; rojo `3a86318`, 25 fallos; verde `ad6c3bd`); `test_demo_is_the_engine_output_for_the_19_modules`. El identificador `EXP-DEMO-2026-001` y la ruta `/demo/` no cambian (`Q-206`) | RF-024, CA-024 |

**Lo que I01 no puede demostrar.** La meta de OKR-01.1 y de KPI-01 es «19 de 19 en el entorno desplegado»: I01 lo demuestra contra un servidor local y deja la orden con la que se comprobará el entorno, que se despliega en `T-F09-05`. La medida de KPI-04 en un navegador real es de `T-F06-04` (`Q-069`), y nadie ha medido todavía el entorno desplegado (`Q-071`). Nada del incremento se ha ejecutado en GitHub ni en Python 3.9 (`Q-044`).

## 5. Completitud y vigencia de los requisitos

- Los 31 RF y los 31 CA del alcance están en el resumen v0.3 (§4 y §8). **Todos los del resumen son propuesta** hasta que el responsable supere la puerta 1; RF-029 … RF-031, CA-029 … CA-031, HU-009 y HU-010 son además nuevos de `P-001`.
- RF-029 y RF-031 dejan dos decisiones «al diseño de I01»: qué se hace con una acción sensible que no puede auditarse, y cómo se garantiza que la prueba de humo no destruye el expediente compartido. La primera se resuelve en `diseno_tecnico.md` §5.2. La segunda, solo en parte: el fichero que usa la prueba es un fichero del producto, y la garantía tiene los límites de `diseno_tecnico.md` §5.5 (`Q-057`).
- **Falta un requisito** (`Q-026`, registrada en `docs/PREGUNTAS.md`; incluida también en `Q-042`): el **límite de peticiones** de `T-003` no tiene RF, RNF ni CA en el resumen. Lo exigen el control CT-43 («rate limiting», «CORS restrictivo») y el Estándar §7.3 («protección frente a ataques de fuerza bruta»), y el diseño base lo recoge como requisito de seguridad RS-07, con RS-08 y RS-12 (`docs/specs/seguridad/modelo_amenazas.md` §6). Se propone añadirlo a RNF-004 con sus umbrales. La primera versión de este alcance proponía que la pregunta bloqueara `T-003`; no fue así: cuando se registró, `T-003` ya estaba construida. Tal como está registrada, lo que bloquea es **la aprobación** de `T-003`, no su ejecución. Lo mismo vale para `T-011` y `T-013`, que completan ese control.
- **Las tareas de corrección, salvo `T-014`, no tienen criterio de aceptación en el resumen.** Citan el RNF más cercano y el hallazgo que las origina (§2.4). RNF-004 y RNF-008 no contienen literalmente lo que `T-009` y `T-010` hacen: lo señala el dictamen `docs/auditorias/T-I01-04.md` (H-07) y depende de `Q-026` y `Q-042`. `T-014` sí cita requisitos del resumen, RF-026 y RF-028 con CA-026 y CA-028, pero ninguno de esos criterios exige que el circuito funcione con contraseña: CA-028 solo comprueba que con contraseña no se sirve nada sin ella (`docs/RESUMEN_PROYECTO.md:297`). Qué criterio lo recoge es `Q-161`.

## 6. Dependencias

| Dependencia | Estado el 2026-12-14 |
|---|---|
| `T-F03-02`, auditoría del mapa de incrementos | Ejecutada dos veces, en revisión. El dictamen propuesto sigue siendo `REJECTED`, ahora sobre el mapa re-sincronizado (`b1ab940`) y por decisiones pendientes sobre la base (`docs/auditorias/T-F03-02.md`). Sin aprobar |
| `T-F04-07`, auditoría de la preparación del repositorio | Ejecutada, en revisión. Dictamen propuesto `CONDITIONAL` (`docs/auditorias/T-F04-07.md` §9). De sus hallazgos salen `T-009` y `T-010`. Sin aprobar |
| `T-F02-02`, auditoría del diseño base, en el que se apoya el diseño de este incremento | Ejecutada después de `aa306fe`, en revisión desde `7b760b7`. El dictamen propuesto sobre la base anterior era `REJECTED` (`docs/auditorias/T-F02-02.md`); la base se re-sincronizó en `e8d12cc` y su repetición está en curso. Sin aprobar |
| `T-F04-03`, base de log, errores y salud | En revisión (commit `e697edf`). `T-001`, `T-002`, `T-003`, `T-009`, `T-011` y `T-013` se apoyan en ella |
| `T-I01-04`, auditoría del diseño y del plan de este incremento | Ejecutada dos veces, en revisión. Dictamen propuesto `CONDITIONAL` las dos (el repetido, sobre `5c089f8`: `docs/auditorias/T-I01-04.md` §9). Tiene que repetirse, de forma acotada, sobre el commit que recoja esta versión (su condición C-5) |
| Incrementos anteriores | Ninguno: I01 es el primero |
| Puerta 1 del resumen | **No superada.** El incremento se ejecuta seguido por decisión del responsable (`docs/peticiones/P-001_20261214-2108.md`, §6: «Todo seguido, apruebo al final») |

Ninguna de estas dependencias está en `tareas/terminadas/`: según `AGENTS.md` §4, ninguna tarea del incremento cumple su apartado «Antes de empezar». Se ha seguido adelante por la decisión citada; si esa decisión cubre también haber escrito código antes de las auditorías es `Q-027`.

## 7. Riesgos del incremento

Los riesgos R-014 … R-019 que aparecen aquí son una **propuesta** del modelo de amenazas (`docs/specs/seguridad/modelo_amenazas.md` §7): no están en el registro del resumen (§15) y siguen siendo propuesta hasta la revisión de riesgos, `T-F07-03`.

| Riesgo | Tratamiento |
|---|---|
| Un incremento que abarca todo el producto: su auditoría revisa 31 RF de una vez | 28 ya tienen tests en verde; la verificación se apoya en la matriz RF → CA → test |
| Seis tareas (`T-001`, `T-002`, `T-003`, `T-009`, `T-011`, `T-013`) cambian el mismo fichero, `portal/serveix.py`, que es lógica crítica (≥ 90 %) | Encadenadas por `depende_de` y ejecutadas una tras otra, cada una con su regresión (`plan_implementacion.md` §4) |
| **Quince parejas de tareas pueden modificar el mismo fichero sin dependencia declarada** (`tests/servidor_de_prova.py`, `tests/test_desplegament.py`, `motor/index.html`, `portal/README.md`, `demo/index.html`, `portal/expedient_demo.py` y `tests/test_portal.py`), y la segunda ejecución de `T-005` tocó dos ficheros de `T-010` que su tarea no le dejaba modificar | Las quince, con el orden en que se tocaron los ficheros, y una excepción escrita propuesta, en `plan_implementacion.md` §4.1. Declarar las dependencias, quitar el fichero de quien no lo necesitó o aceptar la excepción: `Q-053`, `Q-087`, `Q-160`, `Q-173`, `Q-189` (las dos de `T-015` por `portal/README.md`) y, para las dos nuevas de `T-017` (con `T-012` por `demo/index.html` y con `T-016` por `portal/expedient_demo.py` y `tests/test_portal.py`), la misma `Q-189`, cuyo texto nombra solo las de `T-015`. Los ficheros de las tareas ya ejecutadas no se editan sin que lo decida el responsable |
| El diseño del incremento se apoya en una base re-sincronizada con el código (`e8d12cc`) y un mapa re-sincronizado (`b1ab940`, y `be61e46` y `34badd5` para `T-016` y `T-017`); la base **no está auditada** y el mapa tiene dictamen propuesto `REJECTED`; el mapa nombra hasta `T-017`, la base solo hasta `T-014` | Qué recoge ya la base y qué no, en `diseno_tecnico.md` §1.4; `Q-062`. Si la base cambia al corregirse, el diseño de I01 se revisa |
| Nueve tareas se añadieron después del diseño y de su primera auditoría, y todo el código ejecutado se escribió sin que la auditoría pudiera actuar como puerta | Esta versión las incorpora; `T-I01-04` se repite (`AGENTS.md` §4); `T-015` se creó después de `T-I01-05` y `T-I01-08`, que se repiten (la limpieza para constatar que `T-015` no cambia código; la documentación para comprobar las guías; y, por `T-016` y `T-017`, que cambian código, `T-I01-05` y `T-I01-06`: `plan_implementacion.md` §6); la decisión de fondo es `Q-027`, `ABIERTA` |
| La auditoría guarda la dirección de red del cliente, y detrás del proxy puede ser la misma para todos. Con una dirección compartida, el límite de escrituras es común: cuatro evaluaciones completas en un minuto lo superan | `Q-022`. Desde `T-013` el límite se puede subir al desplegar; hacerlo o no, `Q-070`, que conviene decidir antes de la UAT |
| El límite por autenticaciones fallidas no impide la fuerza bruta | `Q-023`; riesgo propuesto R-016; contraseña larga (RS-03) |
| El tope de 30 s corta una subida lenta (1 MiB a menos de unos 35 KiB por segundo) y no pone tope a una descarga | `diseno_tecnico.md` §5.11; `Q-052` |
| `/salut` escribe en el volumen; si falla, la plataforma puede reiniciar el servicio | Memoria de 5 s; sin verificar en la plataforma (`T-F09-05`); `diseno_tecnico.md` §5.9 |
| La prueba de humo con `--escriu` usa el fichero con el que el producto avisa de un formulario nuevo | `diseno_tecnico.md` §5.5; `Q-057`, `Q-066` |
| Corregir la accesibilidad puede exigir tocar la paleta de la identidad del hospital (`marca/clinic.css`) | No ha hecho falta en `T-006`: corrigió dos atributos. Los colores de texto de la paleta superan 4,5:1 sobre los fondos claros; `--green` e `--indigo-soft` no, y no pueden ser color de texto. El contorno del foco usa `--indigo-soft`: `Q-061` |
| Las pruebas de rendimiento dependen de la máquina: un umbral puede fallar en el CI y pasar en local. La primera medida es de la máquina de desarrollo, no del entorno de validación | `tests/performance/` queda fuera de la batería y del despliegue; se lanza a mano y en `T-F06-04` (`Q-040`, `Q-071`) |
| Varias tareas tienen pruebas que describen código existente y no pueden tener un rojo real | Evidencia de cada caso en `diseno_tecnico.md` §5.14; `Q-055` |
| Con contraseña, las páginas no funcionaban y ninguna prueba lo veía: la batería no ejecuta las páginas contra un servidor con contraseña, y las dos pruebas de `T-014` leen el código | `diseno_tecnico.md` §5.15; comprobación manual en su log; `Q-161` |
| Nada se ha probado contra Sliplane ni en GitHub | Riesgo R-012; `T-F09-05`; `Q-044` |
| El resumen puede cambiar al superar la puerta 1 | Si cambia un RF o un CA del alcance, se aplica la regla de invalidación (`AGENTS.md` §4) |

Riesgos del resumen que el incremento reduce: R-011 (cambios sin constancia: auditoría y copia) y R-012 (pérdida del expediente: copia y restauración).
