# Incremento I01 — Alcance y resultado esperado

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-I01-01`, petición `P-001`).
> **Nombre:** Regularización de la base heredada y carencias frente a Kodex.
> **Mapa:** `docs/specs/mapa_incrementos.md` §2. **Contrato:** `docs/RESUMEN_PROYECTO.md` v0.3 (borrador; la puerta 1 no está superada).

## 1. Qué es este incremento

El producto ya estaba construido cuando el proyecto adoptó Kodex (ADR-001). I01 hace dos cosas con él:

1. **Verificar lo heredado** (RF-001 … RF-028): darle diseño de incremento, comprobar cada criterio de aceptación con su test, revisarlo y documentarlo. No se reescribe.
2. **Construir lo que falta** (RF-029, RF-030, RF-031 y las carencias de calidad frente a los RNF), con ocho tareas de implementación, `T-001` … `T-008`.

El log estructurado, la correlación, los códigos de error y la salud ampliada **no son tareas de I01**: los construye la tarea base `T-F04-03`. I01 los verifica como parte de RF-029 y de CA-029.

## 2. Lo que entra (lista cerrada)

### 2.1. Requisitos funcionales

| RF | Qué | Forma | CA | Tarea |
|---|---|---|---|---|
| RF-001 … RF-019 | Módulos M00 … M18 del motor | Verificar | CA-001 … CA-019 | `T-I01-06` (y `T-008` para la cobertura de M11 y M12) |
| RF-020 | Línea de órdenes | Verificar | CA-020 | `T-I01-06` |
| RF-021 | Formulario | Verificar | CA-021 | `T-I01-06`, `T-006` (accesibilidad) |
| RF-022 | Revisor | Verificar | CA-022 | `T-I01-06`, `T-006` |
| RF-023 | Pipeline | Verificar | CA-023 | `T-I01-06`, `T-006` |
| RF-024 | Construcción del sitio | Verificar | CA-024 | `T-I01-06` |
| RF-025 | Integridad del paquete de reglas | Verificar | CA-025 | `T-I01-06` |
| RF-026 | Expediente completo en el navegador | Verificar | CA-026 | `T-I01-06`, `T-007` (tiempo) |
| RF-027 | Expediente en las carpetas del servidor | Verificar | CA-027 | `T-I01-06`, `T-007` (concurrencia) |
| RF-028 | Servir la aplicación, salud y contraseña opcional | Verificar | CA-028 | `T-I01-06` |
| RF-029 | Log, códigos de error, métricas y auditoría | **Construir** las métricas y la auditoría; verificar el conjunto | CA-029 | `T-001`, `T-002` (el log y los códigos: base, `T-F04-03`) |
| RF-030 | Copia y restauración del expediente | **Construir** | CA-030 | `T-004` |
| RF-031 | Prueba de humo de un despliegue | **Construir** | CA-031 | `T-005` |

### 2.2. Historias, reglas e integraciones

| Elemento | Incluidos |
|---|---|
| Historias | HU-001 … HU-010. Las nueve primeras, verificar; HU-010 (operar el entorno) es la que el incremento hace posible |
| Reglas de negocio | RN-001 … RN-015, como las aplican los RF anteriores. Las nuevas órdenes respetan RN-014 (lista cerrada) y RN-015 (el servidor no calcula ni consulta otros servicios) |
| Integraciones | INT-003 (Sliplane): solo la prueba de humo que comprobará un despliegue. INT-004 (Pyodide): verificar la descarga verificada |

### 2.3. Requisitos no funcionales

| RNF | Qué aporta I01 | Tarea |
|---|---|---|
| RNF-001, RNF-003 | Primera medida: p95 y errores con 20 clientes, prueba de estrés con 100, tiempo por módulo, tiempo del expediente completo | `T-007` |
| RNF-002 | Las métricas con las que se mide la disponibilidad | `T-001` |
| RNF-004 | Límite de peticiones, tiempo máximo por conexión y comprobación de que no se habilita otro origen (control CT-43; véase §5) | `T-003` |
| RNF-005 | La auditoría guarda huellas y no contenido | `T-002` |
| RNF-006 | Tests automáticos de accesibilidad y corrección de lo que encuentren | `T-006` |
| RNF-008 | Cobertura de M11 y M12 hasta el 90 %; limpieza del incremento | `T-008`, `T-I01-05` |
| RNF-009 | Métricas y auditoría (el log y la correlación: base) | `T-001`, `T-002` |
| RNF-010, RNF-012 | Verificar lo existente | `T-I01-06` |
| RNF-011 | Copia y restauración | `T-004` |

### 2.4. Tareas de implementación

| Tarea | Qué construye | Requisitos |
|---|---|---|
| `T-001` | Métricas del servicio en `/metriques` | RF-029, RNF-002, RNF-009 |
| `T-002` | Auditoría de las acciones sensibles y verificación de la cadena | RF-029, RNF-005, RNF-009 |
| `T-003` | Límite de peticiones, tiempo máximo por conexión, sin CORS | RNF-004 |
| `T-004` | Copia y restauración (`portal/copia.py`) | RF-030, RNF-011 |
| `T-005` | Prueba de humo (`portal/fum.py`) | RF-031 |
| `T-006` | Tests de accesibilidad y corrección de lo que encuentren | RNF-006 |
| `T-007` | Pruebas de rendimiento, carga, estrés y concurrencia | RNF-001, RNF-003 |
| `T-008` | Tests del motor hasta el 90 % de cobertura en M11 y M12 | RNF-008 |

El detalle está en `docs/specs/incrementos/I01/diseno_tecnico.md` y en `docs/generada/plan_implementacion.md`.

## 3. Lo que queda fuera

| Fuera | Por qué | Dónde se trata |
|---|---|---|
| Cambiar reglas, tablas de decisión o el texto del motor | Cambia la huella de todos los resultados publicados (ADR-004) | Una petición nueva con versión nueva del motor |
| Log estructurado, correlación, códigos de error y salud ampliada | Es base | `T-F04-03` |
| Cuentas individuales, roles y permisos por usuario | El resumen fija una credencial compartida (§3; ADR-006) | Fuera del proyecto actual |
| Desplegar el entorno de validación, HTTPS, volumen y secretos | No hay entorno todavía | `T-F09-01` … `T-F09-05` |
| Vigilancia programada y avisos | Necesita el entorno y secretos del repositorio | Fase 9 (pregunta propuesta `Q-024`) |
| Cifrado de la copia del expediente | Datos ficticios; se registra como excepción | `T-F07-03` |
| Pruebas automáticas en un navegador real; cobertura del JavaScript | Sin dependencias nuevas (ADR-007, ADR-010) | Revisión manual en `T-F06-05` y UAT |
| UAT con juristas externos | Es del cierre y depende del entorno | `T-F06-06` |
| Revisión manual de accesibilidad con teclado y lector de pantalla | Es del cierre | `T-F06-05` |
| Informe de rendimiento del producto | I01 escribe las pruebas y da una primera medida; el informe es del cierre | `T-F06-04` |
| Pentest y revisión de seguridad final | Es del cierre | Fase 7 |
| Llevar M13 y M15 al 90 % de cobertura | No son lógica crítica (RNF-008); están en 87,4 % y 88,6 % | — |
| INT-001 (GitHub) e INT-002 (fuentes normativas) | Base, y consulta manual fuera de la ejecución | `T-F04-04`; R-006 |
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
| 7 | Con 20 clientes concurrentes, p95 ≤ 500 ms y 0 errores; cada módulo por línea de órdenes ≤ 5 s; expediente completo ≤ 120 s con el motor cargado (medido con el intérprete real bajo `node`) | `tests/performance/carrega.py` (`T-007`) | RNF-001, RNF-003, KPI-04 |
| 8 | 0 incumplimientos del subconjunto automático de accesibilidad en las páginas del sitio y contraste ≥ 4,5:1 en el texto de la paleta | `tests/test_accessibilitat.py` (`T-006`) | RNF-006 |
| 9 | `python scripts/qualitat.py` termina en verde: cobertura ≥ 80 % global y ≥ 90 % en cada fichero de lógica crítica, sin tocar el texto del motor | Salida de la orden | RNF-008 |

**Lo que I01 no puede demostrar.** La meta de OKR-01.1 y de KPI-01 es «19 de 19 en el entorno desplegado»: I01 lo demuestra contra un servidor local y deja la orden con la que se comprobará el entorno, que se despliega en `T-F09-05`. La medida de KPI-04 en un navegador real es de `T-F06-04`.

## 5. Completitud y vigencia de los requisitos

- Los 31 RF y los 31 CA del alcance están en el resumen v0.3 (§4 y §8). **Todos los del resumen son propuesta** hasta que el responsable supere la puerta 1; RF-029 … RF-031, CA-029 … CA-031, HU-009 y HU-010 son además nuevos de `P-001`.
- RF-029 y RF-031 dejan dos decisiones «al diseño de I01»: qué se hace con una acción sensible que no puede auditarse, y cómo se garantiza que la prueba de humo no destruye el expediente compartido. Las dos se resuelven en `diseno_tecnico.md`.
- **Falta un requisito** (pregunta propuesta `Q-026`): el **límite de peticiones** de `T-003` no tiene RF, RNF ni CA en el resumen. Lo exigen el control CT-43 («rate limiting», «CORS restrictivo») y el Estándar §7.3 («protección frente a ataques de fuerza bruta»), y el diseño base lo recoge como requisito de seguridad RS-07, con RS-08 y RS-12 (`docs/specs/seguridad/modelo_amenazas.md` §6). Se propone añadirlo a RNF-004 con sus umbrales. Según el criterio de esta tarea, lo que falta bloquea el incremento: se propone que bloquee solo `T-003`, que es la única tarea afectada.

## 6. Dependencias

| Dependencia | Estado el 2026-12-14 |
|---|---|
| `T-F03-02`, auditoría del mapa de incrementos | Sin ejecutar |
| `T-F04-07`, auditoría de la preparación del repositorio | Sin ejecutar. `T-F04-01` … `T-F04-06` están en revisión |
| `T-F04-03`, base de log, errores y salud | En revisión (commit `e697edf`). `T-001`, `T-002` y `T-003` se apoyan en ella |
| Incrementos anteriores | Ninguno: I01 es el primero |
| Puerta 1 del resumen | **No superada.** El incremento se ejecuta seguido por decisión del responsable (`docs/peticiones/P-001_20261214-2108.md`, §6: «Todo seguido, apruebo al final») |

## 7. Riesgos del incremento

| Riesgo | Tratamiento |
|---|---|
| Un incremento que abarca todo el producto: su auditoría revisa 31 RF de una vez | 28 ya tienen tests en verde; la verificación se apoya en la matriz RF → CA → test |
| Tres tareas (`T-001`, `T-002`, `T-003`) cambian el mismo fichero, `portal/serveix.py`, que es lógica crítica (≥ 90 %) | Se ejecutan una tras otra, cada una con su regresión completa (`plan_implementacion.md`) |
| La auditoría guarda la dirección de red del cliente, y detrás del proxy puede ser la misma para todos | Pregunta propuesta `Q-022` |
| El límite por autenticaciones fallidas no impide la fuerza bruta | Pregunta propuesta `Q-023`; riesgo propuesto R-016; contraseña larga (RS-03) |
| Corregir la accesibilidad puede exigir tocar la paleta de la identidad del hospital (`marca/clinic.css`) | Calculado en el diseño: los colores de texto de la paleta superan 4,5:1 sobre los fondos claros; `--green` y `--indigo-soft` no, y no pueden ser color de texto. Si `T-006` encuentra ese uso, cambia la variable usada, no el color de la marca |
| Las pruebas de rendimiento dependen de la máquina: un umbral puede fallar en el CI y pasar en local | `tests/performance/` queda fuera de la batería y del despliegue; se lanza a mano y en `T-F06-04` |
| Nada se ha probado contra Sliplane | Riesgo R-012; `T-F09-05` |
| El resumen puede cambiar al superar la puerta 1 | Si cambia un RF o un CA del alcance, se aplica la regla de invalidación (`AGENTS.md` §4) |

Riesgos del resumen que el incremento reduce: R-011 (cambios sin constancia: auditoría y copia) y R-012 (pérdida del expediente: copia y restauración).
