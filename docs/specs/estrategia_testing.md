# Estrategia de pruebas — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, segunda ejecución; petición `P-001`).
> **Commit de referencia:** `5c089f8`. Toda cita `ruta:líneas` se refiere a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian); el nombre entre paréntesis es el símbolo o el texto que contienen esas líneas.

## 1. Punto de partida

| Dato | Valor | Fuente |
|---|---|---|
| Pruebas | 545 `def test_` en 46 ficheros `tests/test_*.py`, todas con `unittest` (recuento estático en `5c089f8`) | `grep -c "def test_"`. La batería completa dio 545 pruebas correctas en `44207d0`, último cambio de código (ejecución registrada: `docs/logs/T-F05-01_20261215-0030.md:48 @ 337288c` (`Ran 545 tests`); con el intérprete exigido, `docs/logs/T-F06-02_20261215-0149.md:46-53 @ 337288c` (`Ran 545 tests in 135.097s`); **esta ejecución no la ha vuelto a pasar**) |
| Cobertura | 95,0 % global (3944 sentencias, 170 sin ejecutar). Lógica crítica: m05 95,2 %, m06 92,4 %, m07 97,2 %, m08 94,6 %, m09 93,9 %, m10 97,5 %, m11 100 %, m12 100 %, `motor_cedial/__main__.py` 97,5 %, `portal/serveix.py` 98,1 % | `python scripts/qualitat.py` en `44207d0`, todas las comprobaciones correctas (ejecución registrada: `docs/logs/T-F05-01_20261215-0030.md:49-51 @ 337288c` (`95.0%`); desglose por módulo con el intérprete exigido, `docs/logs/T-F06-02_20261215-0149.md:199-226 @ 337288c` (`92.4%`); no repetido aquí) |
| Matriz del CI | Python 3.12 en Linux y Windows; 3.9 en Ubuntu 24.04 y Windows; node 24 | `.github/workflows/tests.yml:23-27` (`ubuntu-24.04`). **Ningún workflow se ha ejecutado para el código de I01** (`Q-044`) |
| Batería en el despliegue | Entera, antes de construir el sitio | `railpack.json:13` (`unittest discover`) |
| Navegador real | **No hay ninguna prueba automática en un navegador real** | `motor/README.md:86` (`No hi ha cap prova automàtica amb un navegador`) |

## 2. Principios

1. **Test primero** en todo comportamiento nuevo (`AGENTS.md` §10): rojo, verde, refactorización, regresión; el log de la tarea deja el hash de cada commit. Rige desde la adopción de Kodex (ADR-001): para el código heredado existe el test, no la evidencia de que se escribiera antes. Qué evidencia vale cuando la prueba describe código que ya existe: `Q-055`.
2. **Cada criterio de aceptación tiene al menos un test** con nombre propio; la matriz de trazabilidad (`T-F06-01`) lo enlaza con su `RF` y su `CA`.
3. **Sin dependencias nuevas:** `unittest` y `node` para el JavaScript (ADR-007, ADR-010). El despliegue ejecuta la batería sin instalar nada (`AGENTS.md` §17).
4. **Lo real siempre que es barato:** peticiones HTTP contra un servidor en un puerto libre (`tests/servidor_de_prova.py`), el motor como proceso, Pyodide real bajo `node`. Los dobles se reservan para provocar fallos (disco lleno, reloj).
5. **Una prueba nunca toca la red ni datos reales**, ni deja ficheros fuera de un directorio temporal.
6. **El motor no se toca para probarlo** (ADR-004): si un módulo es difícil de cubrir, se añaden tests (lo hizo `T-008` con M11 y M12).
7. Los nombres describen el comportamiento, en inglés (`test_a_file_is_text_of_limited_size`).

## 3. Tipos de prueba y qué verifica cada uno

| Tipo | Qué prueba | Cómo | Dónde (en `5c089f8`) |
|---|---|---|---|
| Unitaria | Un módulo del motor: validación, reglas, estados, huellas | Llamada directa | `tests/test_m00.py` … `tests/test_m18.py`, `tests/test_contractes.py` |
| Integración: línea de órdenes | El motor como proceso: ficheros, código de salida, antecedentes | Proceso aparte | `tests/test_cli.py`, `tests/test_exemples.py` |
| Integración: HTTP | Rutas, estados, cabeceras, lista cerrada, credencial, arranque | Peticiones reales | `tests/test_desplegament.py` |
| Integración: observabilidad | Log, correlación, códigos, salud, topes | Ídem | `tests/test_observabilitat.py` (`T-F04-03`, `T-009`) |
| Integración: métricas, auditoría, límite | `/metriques`, cadena de auditoría, `429`, tiempo máximo, cola | Ídem | `tests/test_metriques.py` (`T-001`), `tests/test_auditoria.py` (`T-002`), `tests/test_limits.py` (`T-003`, `T-011`, `T-013`) |
| Integración: páginas | El JavaScript de formulario, revisor, pipeline y expediente | `node` con un DOM mínimo (`tests/dom_minim.js`) | `tests/test_formulari*.py`, `tests/test_revisor_*.py`, `tests/test_pipeline.py`, `tests/test_expedient_navegador.py`, `tests/test_escapament_html.py` |
| Contrato | (a) Cada contrato de entrada nombra la versión de esquema que acepta. (b) La API responde con el estado, las cabeceras y el código del catálogo | (a) `tests/test_contractes.py:31` (`test_the_title_names_the_schema_version_the_validator_accepts`). (b) `tests/test_observabilitat.py:186` (`test_every_error_carries_the_same_code_in_the_answer_and_in_the_log`) | **No hay comprobación automática del servidor contra `openapi.yaml`**: la biblioteca estándar no lee YAML. Se validó a mano en esta ejecución (`docs/specs/api/README.md` §12; `Q-064`); la coherencia la revisa `T-F08-05` |
| Extremo a extremo | El sitio con el motor real da los mismos bytes que la línea de órdenes en las 19 entradas | Construcción + Pyodide bajo `node` | `tests/test_motor_navegador.py:495` (`test_every_entry_gives_the_same_bytes_as_the_command_line`), `tests/test_portal.py:214` (`test_demo_is_the_engine_output_for_the_19_modules`). Obligatorias con `CEDIAL_EXIGEIX_PYODIDE=1` (`tests/test_motor_navegador.py:434` (`CEDIAL_EXIGEIX_PYODIDE=1`)) |
| Extremo a extremo: operación | Copia y restauración, y prueba de humo, contra un servidor local | Las órdenes como procesos | `tests/test_copia.py` (`T-004`), `tests/test_fum.py` (`T-005`) |
| Humo del despliegue | El entorno desplegado responde | `python portal/fum.py <dirección>`; workflow manual `.github/workflows/desplegament.yml:52` (`python portal/fum.py`) | Contra el entorno, en `T-F09-05`. En el CI, contra un servidor local (`.github/workflows/qualitat.yml:92` (`fum.py http://127.0.0.1:8080 --escriu`)) |
| Configuración del despliegue | `railpack.json` y los workflows hacen lo que deben | Lectura de los ficheros | `tests/test_desplegament.py:43-81` (`railpack`), `tests/test_workflows.py` |
| Seguridad | Cabeceras, lista cerrada, escapado, nada de red, secretos fuera del log | Tests | RS-01 … RS-14 de `docs/specs/seguridad/modelo_amenazas.md` §6 |
| Seguridad: análisis | Estático (`ruff` reglas `S`, CodeQL), dependencias (`pip-audit`), licencias, secretos (gitleaks), dinámico (ZAP pasivo) | CI y `scripts/qualitat.py` | `.github/workflows/qualitat.yml`, `.github/workflows/codeql.yml`; informe en `T-F07-02` |
| Accesibilidad | Idioma, título, texto alternativo, nombre accesible, contraste, lo que crea el JavaScript | Lectura de las páginas y ejecución del JavaScript | `tests/test_accessibilitat.py` (`T-006`, `T-012`); revisión con teclado en `T-F06-05` |
| Rendimiento, carga, estrés, concurrencia | p95 y errores con 20 y 100 clientes; escrituras concurrentes; tiempo por módulo | Guion aparte, fuera de la batería | `tests/performance/carrega.py` (`T-007`); medido en local (`docs/logs/T-007_20261214-2332.md:8` (`Todos los umbrales que se pueden medir se cumplen`)); informe en `T-F06-04` |
| Regresión | Todo lo anterior en cada cambio; ejemplos y expediente sintético con los mismos bytes | CI | `tests/test_exemples.py`, `tests/test_portal.py:227` (`test_build_is_reproducible_and_embeds_no_machine_paths`) |
| Calidad de las herramientas | Que `scripts/qualitat.py` y `scripts/sbom.py` fallan cuando deben | Tests | `tests/test_qualitat.py`, `tests/test_sbom.py` (`T-010`) |
| Aceptación de usuario | El circuito completo, con personas | §7 | `T-F06-06` |

### Tipo de verificación de cada criterio de aceptación

| Tipo en el resumen (§8) | Criterios | Tipo de prueba |
|---|---|---|
| Unit | CA-001 … CA-007, CA-009 … CA-019, CA-025 | Unitaria |
| Integración | CA-008, CA-020 | Integración: línea de órdenes |
| Integración (DOM simulado) | CA-021, CA-022, CA-023 | Integración: páginas |
| E2E | CA-024 | Extremo a extremo |
| Integración (intérprete real, fuera del navegador) | CA-026 | Extremo a extremo |
| Integración (peticiones HTTP reales) | CA-027, CA-028, CA-029 | Integración: HTTP, observabilidad, métricas, auditoría |
| Integración | CA-030 | Extremo a extremo: operación |
| E2E contra un servidor local | CA-031 | Extremo a extremo: operación; humo |

Los dos huecos de CA-027 que señalaba el resumen tienen prueba: `tests/test_observabilitat.py:213` (`test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller`) y `tests/test_observabilitat.py:256` (`test_a_file_that_does_not_arrive_whole_is_not_stored`). El caso `411` en la auditoría no tiene prueba (diseño de I01 §9; `T-I01-06`).

## 4. Cuándo se verifica cada cosa

| Momento | Qué se ejecuta | Quién |
|---|---|---|
| En cada tarea de implementación (`T-001` … `T-014`) | El test nuevo en rojo y en verde; la batería completa; `python scripts/qualitat.py` | El agente; evidencia en el log |
| En cada cambio subido | `Proves` (cuatro combinaciones), `Qualitat` (calidad, secretos, servicio con prueba de humo y ZAP), `CodeQL`, `Portal` | CI (sin ejecución para I01: `Q-044`) |
| En cada despliegue | La batería, dentro de la construcción; después, `Verifica el desplegament` a mano | Sliplane y el administrador |
| Al cerrar el incremento I01 | Tests y calidad (`T-I01-06`), seguridad (`T-I01-07`), auditoría (`T-I01-09`): cada `CA` con su test y su resultado, y la regresión completa | Agente y auditor |
| En el cierre (fase 6) | Trazabilidad (`T-F06-01`), resultados y cobertura (`T-F06-02`), defectos (`T-F06-03`), rendimiento en el entorno (`T-F06-04`), accesibilidad y compatibilidad (`T-F06-05`), UAT (`T-F06-06`), auditoría (`T-F06-07`); pentest o revisión especializada en `T-F07-05` | Agente, responsable y validadores |

## 5. Cobertura

| Ámbito | Umbral | Dónde se impone |
|---|---|---|
| Global (`motor_cedial/` y `portal/`, líneas y ramas) | ≥ 80 % | `scripts/qualitat.py:50` (`COBERTURA_GLOBAL = 80.0`); `pyproject.toml:79-82` (`source = ["motor_cedial", "portal"]`) |
| Lógica crítica | ≥ 90 % por fichero | `scripts/qualitat.py:51-58` (`COBERTURA_CRITICA = 90.0`, `CRITICS = [`) |

**Definición de lógica crítica.** El código de los requisitos que el resumen marca como críticos (§4), la misma que da RNF-008:

| Requisito crítico | Código | ¿Se mide? |
|---|---|---|
| RF-006 … RF-013 (M05 … M12) | `motor_cedial/m05.py` … `m12.py` | Sí, ≥ 90 % |
| RF-025 (integridad del paquete) | `motor_cedial/__main__.py` y la verificación del `lock` en cada módulo | Sí |
| RF-027 (expediente en las carpetas) | `portal/serveix.py` | Sí |
| RF-026 (expediente completo en el navegador) | `motor/expedient.js`, `motor/pont.js`, `motor/executor.mjs`, `motor/treballador.mjs` | **No:** la cobertura del JavaScript no se mide (ADR-010). Lo verifican las pruebas de CA-026 |

**Lo que la cobertura no mide:** `scripts/` (`pyproject.toml:81` (`scripts/ són eines de desenvolupament`); `Q-076`), el JavaScript y `tests/performance/`.

## 6. Datos de prueba

Solo sintéticos (resumen §10):

| Dato | Dónde | Uso |
|---|---|---|
| Ejemplos de entrada y salida del motor | `exemples/`; se regeneran con `tests/actualitza_exemples.py` | Regresión y determinismo |
| Casos de M05 | `tests/casos_m05.json` | Reglas de M05 |
| Datos de M06 | `tests/m06_fixtures.py` | Clasificación |
| Expediente sintético M00–M18 | `portal/expedient_demo.py`, calculado con el motor actual en cada construcción | CA-024, CA-026, KPI-01 |
| Sitio y carpetas de prueba | Directorios temporales de cada test | Servidor |
| Credenciales de prueba | Inventadas en el servidor de prueba (`tests/test_observabilitat.py:48` (`prova.USUARI, prova.CONTRASENYA`)) | Acceso |

Reglas: ningún test usa una credencial, una dirección ni un expediente reales; ningún dato contiene nombres de personas reales; las pruebas de rendimiento y la prueba de humo con `--escriu` no se lanzan contra el entorno de validación sin avisar a los validadores (`Q-057`). El formulario de ejemplo sitúa su caso ficticio en un hospital real (R-008, Q-012).

## 7. Plan de aceptación de usuario (UAT)

Propuesta para `T-F06-06`:

| Aspecto | Plan |
|---|---|
| Quién | El responsable funcional y, cuando estén disponibles, los validadores externos (USR-010; al menos 3, OKR-01) |
| Dónde | El entorno de validación con datos ficticios, una vez desplegado (`T-F09-05`) |
| Con qué | El expediente sintético y `GUIA-VALIDACIO.md` |
| Qué se recorre | Formulario → revisor (M04–M06) → página del expediente (resto de módulos) → guardar y volver a abrir; métricas, copia y restauración, prueba de humo (administrador) |
| Navegadores | Chrome y Edge actuales; Firefox y Safari, a mano (RNF-007) |
| Criterio de aceptación de negocio | Los 19 módulos evaluados de punta a punta sin ayuda técnica (OKR-01, KPI-01); expediente completo en ≤ 120 s con el motor cargado (KPI-04); circuito recorrido solo con teclado (RNF-006); el 100 % de las observaciones con decisión (OKR-01) |
| Registro | Un acta por sesión; cada observación, una incidencia (KPI-05) |
| Quién acepta | El responsable funcional |

Nada de esto se ha hecho: no hay entorno desplegado ni sesiones con personas.

## 8. Pruebas de I01

| Tarea | Pruebas | Requisito |
|---|---|---|
| `T-001` | Métricas: formato, valores, credencial, etiquetas | RF-029, CA-029 |
| `T-002` | Auditoría: registro por acción, cadena, verificación, sin contenido, `AUD-500`, `REG-001` | RF-029, CA-029 |
| `T-003`, `T-011`, `T-013` | Límite de escrituras y credenciales, tiempo máximo de recepción, sin CORS, cola, límite configurable | Sin requisito literal (`Q-026`, `Q-042`); RNF-001, RNF-003 |
| `T-004` | Copia, restauración, copia alterada, ruta ajena, interrupción | RF-030, CA-030 |
| `T-005` | Prueba de humo contra un servidor sano y contra uno con fallos | RF-031, CA-031 |
| `T-006`, `T-012` | Accesibilidad automática de las páginas y de lo que crea el JavaScript | RNF-006 |
| `T-007` | Carga, estrés, concurrencia, tiempo por módulo | RNF-001, RNF-003, KPI-04 |
| `T-008` | Ramas de M11 y M12 | RNF-008 |
| `T-009`, `T-010`, `T-014` | Entradas mal formadas, salud que escribe, topes del log; calidad de las herramientas; credencial del motor | RNF-004, RNF-008 |

## 9. Defectos y pruebas inestables

- Un defecto se registra (`docs/generada/registro_defectos.md`, `T-F06-03`) y se corrige con un test que lo reproduce antes.
- Un test intermitente no se desactiva ni se reintenta: se arregla o se registra. Los workflows no ignoran pasos fallidos (`tests/test_workflows.py:90-91` (`continue-on-error`)).

## 10. Límites de esta estrategia

| Límite | Consecuencia | Tratamiento |
|---|---|---|
| Sin navegador real automatizado | Una regresión de compatibilidad o de foco puede pasar la batería | Revisión manual en `T-F06-05` y UAT (R-019) |
| Cobertura solo de Python | No se sabe qué parte del JavaScript ejecutan las pruebas | ADR-010 |
| Accesibilidad automática parcial | Solo el subconjunto de RNF-006 | `T-F06-05` |
| Rendimiento en el navegador | `T-007` mide Pyodide bajo `node`, no un navegador | `T-F06-04` (`Q-069`) |
| El entorno desplegado no existe | Nada se ha probado contra Sliplane | `T-F09-05` |
| Complejidad de las pruebas | El resumen fija ≤ 30 para el código de pruebas (RNF-008), pero la configuración excluye `tests/` de la regla (`pyproject.toml:46` (`"tests/*.py"`)) | `Q-021` |
