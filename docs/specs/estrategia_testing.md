# Estrategia de pruebas — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, petición `P-001`).
> **Citas:** comprobadas el 2026-12-14 contra el commit `73e21de`.

## 1. Punto de partida

| Dato | Valor | Fuente |
|---|---|---|
| Pruebas existentes | 338, en 37 ficheros `tests/test_*.py`, todas con `unittest` | Ejecutadas en esta tarea: `python -m unittest discover -s tests` → `Ran 338 tests in 51.912s`, `OK` |
| Pruebas nuevas en curso | 12, en `tests/test_observabilitat.py`, en rojo en `73e21de`. Después de ese commit se han añadido más, de `T-F04-03` y de `T-001` (`tests/test_metriques.py`) | `git show --stat 73e21de`; `git log` |
| Cobertura | 93,1 % global (líneas y ramas). Por debajo del 90 %: `motor_cedial/m11.py` 88,0 %, `m12.py` 88,1 %, `m13.py` 87,4 %, `m15.py` 88,6 %, `portal/construeix.py` 84,9 %, `portal/obte_pyodide.py` 86,2 % | Medida en `T-F04-02` (`docs/logs/T-F04-02_20261214-2136.md:84-86`). **No repetida en esta tarea** |
| Matriz del CI | Python 3.12 en Linux y Windows; Python 3.9 en Ubuntu 24.04 y Windows; node 24 | `.github/workflows/tests.yml:22-26` |
| Batería en el despliegue | Se ejecuta entera antes de construir el sitio | `railpack.json:10-15` |
| Navegador real | **No hay ninguna prueba automática en un navegador real** | `motor/README.md:86` |

## 2. Principios

1. **Test primero** en todo comportamiento nuevo (`AGENTS.md` §10): el test se escribe, se ve fallar, se implementa y se ve pasar; el log de la tarea lo deja escrito en su apartado 5.1. Rige desde la adopción de Kodex (ADR-001): para el código heredado existe el test, no la evidencia de que se escribiera antes.
2. **Cada criterio de aceptación tiene al menos un test** con nombre propio, y la matriz de trazabilidad (`T-F06-01`) lo enlaza con su `RF` y su `CA`.
3. **Sin dependencias nuevas:** `unittest` de la biblioteca estándar y `node` para ejecutar el JavaScript (ADR-007, ADR-010).
4. **Las pruebas usan lo real siempre que es barato:** peticiones HTTP de verdad contra un servidor en un puerto libre, el motor como proceso, el intérprete Pyodide real bajo `node`. Los dobles se reservan para provocar fallos (un disco lleno, un reloj).
5. **Una prueba nunca toca la red ni datos reales**, ni deja ficheros fuera de un directorio temporal.
6. **El motor no se toca para probarlo** (ADR-004): si un módulo es difícil de cubrir, se añaden tests, no se reescribe.
7. Los nombres de los tests describen el comportamiento, en inglés, como los existentes (`test_a_file_is_text_of_limited_size`).

## 3. Tipos de prueba y qué verifica cada uno

| Tipo | Qué prueba | Cómo | Dónde | Estado |
|---|---|---|---|---|
| Unitaria | Un módulo del motor: validación, reglas, estados, huellas | Llamada directa a `validate`, `evaluate` y `report` | `tests/test_m00.py` … `tests/test_m18.py` (132 pruebas), `tests/test_contractes.py` | Existente |
| Integración: línea de órdenes | El motor como proceso: ficheros escritos, código de salida, cadena de antecedentes | Proceso aparte | `tests/test_cli.py`, `tests/test_exemples.py`, `tests/test_m07.py` | Existente |
| Integración: HTTP | El servidor: rutas, estados, cabeceras, lista cerrada, credencial, arranque | Peticiones reales a un servidor en un puerto libre | `tests/test_desplegament.py` (27 pruebas) | Existente |
| Integración: HTTP, observabilidad | Log, correlación, códigos de error, salud | Ídem | `tests/test_observabilitat.py` | En curso (`T-F04-03`); métricas, auditoría y límite, **a construir** en `T-001` … `T-003` |
| Integración: páginas | El JavaScript de formulario, revisor, pipeline y expediente | `node` con un DOM simulado | `tests/test_formulari*.py`, `tests/test_revisor_*.py`, `tests/test_pipeline.py`, `tests/test_expedient_navegador.py`, `tests/test_escapament_html.py`, `tests/test_guia_revisor.py` | Existente |
| Contrato | (a) Cada contrato de entrada nombra la versión de esquema que acepta su validador. (b) La API responde con el estado, las cabeceras y el código del catálogo | (a) `tests/test_contractes.py:28-37`. (b) Las pruebas HTTP comprueban cada fila del catálogo (`tests/test_observabilitat.py:152`) | — | (a) Existente; (b) en curso. **No hay comprobación automática del servidor contra `openapi.yaml`**: la biblioteca estándar no lee YAML. La coherencia la revisa `T-F08-05` |
| Extremo a extremo | El sitio construido con el motor real: se carga, se verifica y da los mismos bytes que la línea de órdenes para las 19 entradas | Construcción real + Pyodide bajo `node` | `tests/test_motor_navegador.py:487-533`, `tests/test_portal.py` | Existente. Obligatorias con `CEDIAL_EXIGEIX_PYODIDE=1` (`tests/test_motor_navegador.py:433-436`) |
| Extremo a extremo: operación | Copia y restauración, y prueba de humo, contra un servidor local | Las órdenes como procesos | — | **A construir** en `T-004` y `T-005` |
| Humo del despliegue | El entorno desplegado responde | `python portal/fum.py <dirección>` | — | **A construir** en `T-005`; contra el entorno, en `T-F09-05` |
| Configuración del despliegue | `railpack.json` y los workflows hacen lo que deben | Lectura de los ficheros | `tests/test_desplegament.py:41-81`, `tests/test_workflows.py` | Existente |
| Seguridad | Cabeceras, lista cerrada, escapado, nada de red, secretos fuera del log | Tests | `tests/test_desplegament.py:170`, `:399`; `tests/test_escapament_html.py`; `tests/test_formulari.py:66`; `tests/test_observabilitat.py:192` | Existente o en curso |
| Seguridad: análisis | Estático (`ruff` reglas `S`, CodeQL), dependencias (`pip-audit`), secretos (`gitleaks`), dinámico (ZAP) | CI | `.github/workflows/qualitat.yml`, `codeql.yml` | Existente (hecho en `T-F04-02`); informe en `T-F07-02` |
| Accesibilidad | Idioma, título, texto alternativo, nombre accesible de los controles y contraste de la paleta | Lectura de las páginas y de `marca/clinic.css` | `tests/test_accessibilitat.py` | **A construir** en `T-006`; revisión manual con teclado en `T-F06-05` |
| Rendimiento, carga, estrés y concurrencia | p95 y errores con 20 y 100 clientes; escrituras concurrentes sin ficheros a medias; tiempo de cada módulo | Guion aparte, fuera de la batería | `tests/performance/carrega.py` | **A construir** en `T-007`; informe en `T-F06-04` |
| Regresión | Todo lo anterior en cada cambio; el expediente sintético y los ejemplos dan los mismos bytes | CI | `tests/test_exemples.py`, `tests/test_portal.py:214`, `:227` | Existente |
| Aceptación de usuario | El circuito completo, con personas | §7 | — | `T-F06-06` |

### Tipo de verificación de cada criterio de aceptación

El resumen (§8) da a cada `CA` un tipo de verificación. Correspondencia:

| Tipo en el resumen | Criterios | Tipo de prueba de esta estrategia |
|---|---|---|
| Unit | CA-001 … CA-007, CA-009 … CA-019, CA-025 | Unitaria |
| Integración | CA-008, CA-020 | Integración: línea de órdenes |
| Integración (DOM simulado) | CA-021, CA-022, CA-023 | Integración: páginas |
| E2E | CA-024 | Extremo a extremo |
| Integración (intérprete real, fuera del navegador) | CA-026 | Extremo a extremo |
| Integración (peticiones HTTP reales) | CA-027, CA-028, CA-029 | Integración: HTTP |
| Integración | CA-030 | Extremo a extremo: operación |
| E2E contra un servidor local | CA-031 | Extremo a extremo: operación; humo del despliegue |

Huecos conocidos, que el propio resumen señala: el `500` por fallo de escritura y el `400` por un fichero que no llega entero no tenían test (CA-027). Los dos los cubre `T-F04-03`: `test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller` (`tests/test_observabilitat.py:179`) y `test_a_file_that_does_not_arrive_whole_is_not_stored`, añadido a ese mismo fichero después de `73e21de`.

## 4. Cuándo se verifica cada cosa

| Momento | Qué se ejecuta | Quién |
|---|---|---|
| En cada tarea de implementación (`T-F04-03`, `T-001` … `T-008`) | El test nuevo en rojo y en verde; la batería completa; `python scripts/qualitat.py` | El agente que ejecuta la tarea; evidencia en el log, apartado 5 |
| En cada cambio subido | `tests.yml` (batería en cuatro combinaciones), `qualitat.yml` (linter, tipos, línea base del motor, duplicación, sintaxis de JavaScript, cobertura, dependencias, SBOM, secretos, servicio y análisis dinámico), `codeql.yml` | CI |
| En cada despliegue | La batería, dentro de la construcción; después, la prueba de humo | Sliplane y el administrador |
| Al cerrar el incremento I01 | Informe de tests y calidad del incremento (`T-I01-06`), revisión de seguridad (`T-I01-07`), auditoría (`T-I01-09`): cada `CA` del incremento con su test y su resultado | Agente y auditor |
| En el cierre (fase 6) | Matriz de trazabilidad completa (`T-F06-01`), informe de resultados, cobertura y análisis (`T-F06-02`), defectos y regresión (`T-F06-03`), rendimiento (`T-F06-04`), accesibilidad y compatibilidad (`T-F06-05`), UAT (`T-F06-06`), auditoría (`T-F06-07`) | Agente, responsable y validadores |

## 5. Cobertura

| Ámbito | Umbral | Dónde se impone |
|---|---|---|
| Global (`motor_cedial/` y `portal/`, líneas y ramas) | ≥ 80 % | `scripts/qualitat.py:38`; `pyproject.toml:68-71` |
| Lógica crítica | ≥ 90 % por fichero | `scripts/qualitat.py:39`, `:42-46` |

**Definición de lógica crítica.** El código que implementa los requisitos que el resumen marca como críticos (§4):

| Requisito crítico | Código | ¿Se mide? |
|---|---|---|
| RF-006 … RF-013 (M05 … M12) | `motor_cedial/m05.py` … `m12.py` | Sí, ≥ 90 % |
| RF-025 (integridad del paquete) | La verificación del `lock` de cada módulo y `motor_cedial/__main__.py` | Sí, ≥ 90 % en los ficheros anteriores |
| RF-027 (expediente en las carpetas) | `portal/serveix.py` | Sí, ≥ 90 % |
| RF-026 (expediente completo en el navegador) | `motor/expedient.js`, `motor/pont.js`, `motor/executor.mjs`, `motor/treballador.mjs` | **No:** la cobertura del JavaScript no se mide (ADR-010). Lo verifican las pruebas de CA-026: igualdad byte a byte de las 19 entradas (`tests/test_motor_navegador.py:495-533`) y 29 pruebas de la sesión (`tests/test_expedient_navegador.py`) |

El resumen (RNF-008) da la misma definición: «el código de los RF críticos del bloque 4, es decir, los módulos M05 … M12 y la línea de órdenes, en `motor_cedial/`, y `portal/serveix.py`». `m13.py` (87,4 %) y `m15.py` (88,6 %) no son lógica crítica: están por debajo del 90 % sin incumplir el umbral.

**Estado hoy.** `python scripts/qualitat.py cobertura` no pasa: `m11.py` y `m12.py` están en 88 % (`docs/logs/T-F04-02_20261214-2136.md:91`). Lo resuelve `T-008`.

**Lo que la cobertura no mide:** `scripts/` (herramientas de desarrollo, `pyproject.toml:70`), el JavaScript y las pruebas de `tests/performance/`.

## 6. Datos de prueba

Solo datos sintéticos (resumen §10):

| Dato | Dónde | Uso |
|---|---|---|
| Ejemplos de entrada y de salida del motor | `exemples/`; se regeneran con `tests/actualitza_exemples.py` | Regresión y determinismo |
| Casos de M05 | `tests/casos_m05.json` | Todas las reglas ejercitadas |
| Datos de M06 | `tests/m06_fixtures.py` | Clasificación |
| Expediente sintético M00–M18 | `portal/expedient_demo.py:1-8`: se calcula con el motor actual en cada construcción | Demostración, CA-024, CA-026, KPI-01 |
| Sitio y carpetas de prueba | Directorios temporales creados por cada test | Servidor |
| Credenciales de prueba | Inventadas dentro del test (`tests/test_observabilitat.py:43-44`) | Acceso |

Reglas: ningún test usa una credencial, una dirección ni un expediente reales; ningún dato de prueba contiene nombres de personas reales; las pruebas de rendimiento y la prueba de humo con `--escriu` no se lanzan contra el entorno de validación sin avisar a los validadores. El formulario de ejemplo sitúa su caso ficticio en un hospital real (R-008): está pendiente de la decisión de Q-012.

## 7. Plan de aceptación de usuario (UAT)

Propuesta para `T-F06-06`:

| Aspecto | Plan |
|---|---|
| Quién | El responsable funcional y, cuando estén disponibles, los validadores externos (USR-010; al menos 3, OKR-01.2) |
| Dónde | El entorno de validación, una vez desplegado (`T-F09-05`) |
| Con qué | El expediente sintético y la guía `GUIA-VALIDACIO.md` |
| Qué se recorre | HU-008 y HU-009: formulario → revisor (M04–M06) → página del expediente (resto de módulos) → guardar y volver a cargar; HU-010: métricas, copia y restauración, prueba de humo |
| Navegadores | Las dos últimas versiones de Chrome y de Edge; Firefox y Safari, a mano (RNF-007) |
| Criterio de aceptación | Los 19 módulos evaluados de punta a punta sin ayuda técnica (OKR-01.1, KPI-01); expediente completo en ≤ 120 s con el motor cargado (KPI-04); circuito recorrido solo con teclado (RNF-006) |
| Registro | Un acta por sesión; cada observación, una incidencia del repositorio (KPI-05) |
| Quién acepta | El responsable funcional |

La UAT con juristas tiene en el resumen un plazo posterior a la entrega (2027-03-31, OKR-01.2): `T-F06-06` puede cerrarse con la sesión del responsable y dejar constancia de que la de los validadores está pendiente.

## 8. Pruebas que este diseño añade en I01

| Tarea | Pruebas | Requisito |
|---|---|---|
| `T-001` | Métricas: formato, valores, credencial | RF-029, CA-029 |
| `T-002` | Auditoría: registro por acción, cadena, verificación, sin contenido, `AUD-500` | RF-029, CA-029 |
| `T-003` | Límite de escrituras y de autenticaciones fallidas, tiempo máximo de conexión, sin CORS | RNF-004 |
| `T-004` | Copia, restauración, copia alterada, ruta ajena | RF-030, CA-030 |
| `T-005` | Prueba de humo contra un servidor local sano y contra uno con un fallo | RF-031, CA-031 |
| `T-006` | Accesibilidad automática de todas las páginas del sitio | RNF-006 |
| `T-007` | Carga, estrés y concurrencia; tiempo por módulo | RNF-001, RNF-003, KPI-04 |
| `T-008` | Ramas sin cubrir de M11 y M12 | RNF-008 |

## 9. Defectos y pruebas inestables

- Un defecto encontrado se registra (`docs/generada/registro_defectos.md`, `T-F06-03`) y se corrige con un test que lo reproduce antes de la corrección.
- Un test que falla de forma intermitente no se desactiva ni se reintenta: se arregla o se registra como defecto. Los workflows no ignoran pasos fallidos (`tests/test_workflows.py:80`).
- Las pruebas del servidor esperan al log con un tiempo máximo y no con pausas fijas (`tests/test_observabilitat.py:86-93`).

## 10. Límites de esta estrategia

| Límite | Consecuencia | Tratamiento |
|---|---|---|
| Sin navegador real automatizado | Una regresión de compatibilidad, de foco o de presentación puede pasar la batería | Revisión manual en `T-F06-05` y UAT. Riesgo propuesto `R-019` |
| Cobertura solo de Python | No se sabe qué parte del JavaScript ejecutan las pruebas | ADR-010 |
| Accesibilidad automática parcial | Solo el subconjunto de RNF-006; no sustituye una revisión con lector de pantalla | `T-F06-05` |
| Rendimiento en el navegador | `T-007` mide el intérprete real bajo `node`, no un navegador: es una aproximación a KPI-04 | Medida manual en Chrome y Edge en `T-F06-04` |
| El entorno desplegado no existe todavía | Nada se ha probado contra Sliplane | `T-F09-05` |
| Complejidad de las pruebas | El resumen fija ≤ 30 para el código de pruebas (RNF-008) y él mismo dice que todavía no se comprueba: la configuración excluye `tests/` de la regla (`pyproject.toml:44`) | Sin tarea asignada: propuesta `Q-021` |
