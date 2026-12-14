# Trazabilidad completa: requisito → tarea → commits → prueba → despliegue → evidencia de operación

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Tarea `T-F11-01` (control `CT-77`), petición `P-001`. Nada de lo que sigue está aprobado. Documentos n.º 4, 6, 7, 8, 14, 40, 41 y 93 de `docs/MATRIZ_DOCUMENTAL.md`.
> **Commit de referencia:** `e1a8e77` (`HEAD` al empezar, rama local `kodex/arranque-y-cierre`). Toda cita `ruta:líneas` es de ese commit; el guion que las genera las ha comprobado una a una (§9). Los requisitos son los del resumen v0.3, que es un borrador: la puerta 1 no está superada (`docs/RESUMEN_PROYECTO.md:4`).
> **Último cambio de código:** `a077c62` (`T-016`). Entre él y el commit de referencia no cambia ningún fichero fuera de `docs/` y `tareas/`. Batería completa sobre él: 546 pruebas, todas bien (`docs/logs/T-016_20261215-0158.md:107`).
> **Segunda ejecución** (sobre `89078e0`): solo la nota de `T-017`, las filas de RF-024 y HU-007, el apéndice A y la «Nota de la segunda ejecución» (antes del apéndice A). El último cambio de código pasa a ser `ad6c3bd` (`T-017`, 547 pruebas). El resto sigue siendo `@ e1a8e77`.
> **Lectura de `tareas/terminadas/`:** está vacía. El responsable eligió «Todo seguido, apruebo al final» (`docs/peticiones/P-001_20261214-2108.md:119`): las tareas están en `tareas/revision/`, ejecutadas y sin aprobar. Donde la tarea `T-F11-01` o Kodex dicen `tareas/terminadas/`, aquí se lee `tareas/revision/`. Nada de lo que aparece como «tarea» está terminado. La dependencia `T-F09-06` de esta tarea sigue en `tareas/pendientes/` (`Q-204`).
> **Lo que no existe:** no hay Pull Request (la rama es local y no se ha subido: `Q-044`), no hay ejecución de CI en GitHub y no hay despliegue en Sliplane (`docs/generada/evidencia_staging.md:7`). Por eso los eslabones «despliegue» y «evidencia de operación» están vacíos en **todas** las filas, con su motivo; no se ha inventado ninguno.
> **Fuentes reutilizadas** (se citan, no se copian): `docs/generada/matriz_trazabilidad_tests.md` (T-F06-01, requisito → prueba), `docs/specs/mapa_incrementos.md` (RF → tarea), `docs/generada/plan_implementacion.md`, `docs/generada/incrementos/I01/informe_tests.md` §5.1 (rojo → verde), `docs/generada/evidencia_staging.md`, `docs/generada/operacion_continua.md`, los logs de `docs/logs/` y `git log`.

## 1. Resultado en pocas líneas

- **Cubierto:** los 31 RF, los 12 RNF, las 10 HU, los 31 CA, los 2 OKR (4 resultados clave) y los 5 KPI del resumen tienen fila (§3 a §6).
- **Cadena hasta la prueba:** los 31 RF·CA tienen tarea, commits y al menos una prueba que existe en el commit de referencia. La batería tiene 546 pruebas en 46 ficheros `tests/test_*.py`; la batería de `T-016` ejecutó 546 (coinciden).
- **Despliegue y evidencia de operación: vacíos en el 100 % de las filas.** No hay despliegue ni CI; la plantilla donde se rellenarán está en `evidencia_staging.md` y `operacion_continua.md` y todo es `PENDING` (§7).
- **Cadena incompleta por otro eslabón, además del despliegue:** ver §8 (grupo B). Los demás requisitos solo carecen de despliegue y operación (grupo A, §8).
- **Citas:** se han comprobado todas las del documento (§9).

## 2. Cómo leer la cadena

| Eslabón | Qué es en este proyecto | Fuente |
|---|---|---|
| Requisito | Fila del resumen con su ID (`RF`, `RNF`, `HU`, `CA`, `OKR`, `KPI`) | `docs/RESUMEN_PROYECTO.md` |
| Incremento y tarea | `I01` (único incremento, `docs/specs/mapa_incrementos.md:16`); tareas de código `T-nnn`, de proceso `T-Inn-nn` y de fase `T-Fnn-nn`. Una tarea entra en la fila por el mapa (`mapa_incrementos.md` §3 y §4), por el campo `requisitos` de su fichero o por ambos | `docs/specs/mapa_incrementos.md:39`, `tareas/revision/` |
| Commits | `ROJO` (prueba que falla) → `VERDE` (código que la pasa), por mensaje de commit `test(T-…)` y `feat/fix/ci(T-…)`. Para RF-001 … RF-028 heredados no hay rojo → verde: se da el commit de origen del código (`git log --diff-filter` desde el primer commit que lo contiene) y el de su último cambio | `git log` @ `e1a8e77` |
| Pull Request | **No existe.** La rama no se ha subido (`Q-044`). Sustituto, solo para localizar: el commit | — |
| Prueba | `fichero:líneas` del `def` de la prueba en el commit de referencia. Las pruebas de cada RF son las de T-F06-01 (`matriz_trazabilidad_tests.md` §3), resueltas por nombre contra el código actual, no por la línea que daba entonces | `docs/generada/matriz_trazabilidad_tests.md:48` |
| Despliegue | Evidencia de que lo construido corre en el entorno de validación. **Vacío**: no hay entorno (`docs/generada/evidencia_staging.md:7`). Se indica dónde se rellenará | `evidencia_staging.md` |
| Evidencia de operación | Resultado de operar el servicio (KPI medidos, revisiones). **Vacío** | `operacion_continua.md` |

**Claves de despliegue (D) y de operación (O).** Cada una apunta al sitio donde se registrará la evidencia; hoy todas están vacías (`PENDING`). La tarea que produce cada plantilla está en `tareas/revision/`, sin aprobar.

| Clave | Dónde se registrará | Tarea | Línea |
|---|---|---|---|
| **D1** | Qué se despliega: versión, commit, artefacto | `T-F09-05` | `docs/generada/evidencia_staging.md:15` |
| **D3** | Infraestructura verificada | `T-F09-05` | `docs/generada/evidencia_staging.md:40` |
| **D4** | Salud y prueba de humo | `T-F09-05` | `docs/generada/evidencia_staging.md:56` |
| **D5** | Motor con contraseña y 19 módulos en un navegador real | `T-F09-05` | `docs/generada/evidencia_staging.md:69` |
| **D6** | Integraciones (INT-001 … INT-004) | `T-F09-05` | `docs/generada/evidencia_staging.md:84` |
| **D7** | Logs y métricas visibles tras el despliegue | `T-F09-05` | `docs/generada/evidencia_staging.md:95` |
| **DB** | Prueba de restauración en el entorno de validación | `T-F09-04` | `docs/generada/backups_y_restauracion.md:108` |
| **O1** | Calendario de revisiones (tras cada despliegue) | `T-F10-03` | `docs/generada/operacion_continua.md:7` |
| **O2** | Monitorización: logs, métricas, alertas e incidentes | `T-F10-03` | `docs/generada/operacion_continua.md:29` |
| **O7** | Revisión periódica de copias | `T-F10-03` | `docs/generada/operacion_continua.md:124` |
| **O10** | Seguimiento de los KPI (CT-75) | `T-F10-03` | `docs/generada/operacion_continua.md:153` |
| **O11** | Registro de revisiones (plantilla vacía) | `T-F10-03` | `docs/generada/operacion_continua.md:170` |

La UAT (`ESC-nn`) la define `T-F06-06`, en `tareas/pendientes/` (`docs/generada/informe_uat.md:389`); sus actas no existen (`docs/generada/informe_uat.md:411`).

Estados: solo `PENDING` (falta o depende de personas), `N/A` propuesto (lo aprueba el responsable). Ningún eslabón se da por `PASS`.

**Verificación común a todos los RF y CA** (no se repite en cada fila): `T-I01-06` (tests y calidad del incremento, log `docs/logs/T-I01-06_20261215-0200.md`), `T-I01-09` (auditoría del incremento, log `docs/logs/T-I01-09_20261215-0141.md`), `T-F06-01` (matriz de pruebas, `docs/logs/T-F06-01_20261215-0144.md`), `T-F06-02` (resultados y cobertura, `docs/logs/T-F06-02_20261215-0149.md`) y `T-F06-07` (auditoría de testing, `docs/logs/T-F06-07_20261215-0131.md`). Todas están en `tareas/revision/`; ninguna está aprobada.

## 3. Requisitos funcionales y criterios de aceptación (RF · CA · HU)

El resumen empareja cada RF con un único CA del mismo número (`docs/RESUMEN_PROYECTO.md:158`, `docs/RESUMEN_PROYECTO.md:270`), por eso van en la misma fila. Prioridad y criticidad son propuestas sin confirmar (`Q-006`).

### 3.1. Del requisito a los commits

| RF · CA (crítico) | HU | Incremento y tareas | Commits |
|---|---|---|---|
| **RF-001** · **CA-001** (no) · M00: fijar fecha, versiones, expediente y huellas | HU-006 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m00.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-002** · **CA-002** (no) · M01: admitir y delimitar el expediente | HU-006 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m01.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-003** · **CA-003** (no) · M02: estructurar hechos y evidencias | HU-002 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m02.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-004** · **CA-004** (no) · M03: revisar clasificaciones previas | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m03.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-005** · **CA-005** (no) · M04: inventariar actores y roles por régimen | HU-002 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m04.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-006** · **CA-006** (sí) · M05: calificar el software dentro del MDR | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m05.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-007** · **CA-007** (sí) · M06: clasificar el software MDR | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m06.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-008** · **CA-008** (sí) · M07: determinar la vía reguladora | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m07.py`: origen `e475ceb`, último cambio `9f1aed7`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-009** · **CA-009** (sí) · M08: identificar sistema de IA y modelos | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m08.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-010** · **CA-010** (sí) · M09: determinar el ámbito del AI Act | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m09.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-011** · **CA-011** (sí) · M10: cribar prácticas prohibidas | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m10.py`: origen `e475ceb`, último cambio `646882d`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-012** · **CA-012** (sí) · M11: examinar alto riesgo por producto | HU-003 | `I01` (verificar): `T-008`, `T-I01-06`, `T-I01-09` | `T-008`: solo pruebas `2b15109` (sin rojo)<br>código `motor_cedial/m11.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-013** · **CA-013** (sí) · M12: examinar alto riesgo por caso de uso | HU-003 | `I01` (verificar): `T-008`, `T-I01-06`, `T-I01-09` | `T-008`: solo pruebas `2b15109` (sin rojo)<br>código `motor_cedial/m12.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-014** · **CA-014** (no) · M13: identificar transparencia y GPAI | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m13.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-015** · **CA-015** (no) · M14: componer obligaciones | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m14.py`: origen `e475ceb`, último cambio `5ffe580`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-016** · **CA-016** (no) · M15: verificar evidencias | HU-003 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m15.py`: origen `e475ceb`, último cambio `5ffe580`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-017** · **CA-017** (no) · M16: preparar la propuesta | HU-003, HU-004 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m16.py`: origen `e475ceb`, último cambio `5ffe580`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-018** · **CA-018** (no) · M17: registrar la validación institucional | HU-004 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m17.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-019** · **CA-019** (no) · M18: hacer seguimiento | HU-005 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m18.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-020** · **CA-020** (no) · Ejecutar un módulo por línea de órdenes y conservar entrada, resultad… | HU-006 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/__main__.py`: origen `e475ceb`, último cambio `f9b98f9`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-021** · **CA-021** (no) · Recoger las declaraciones del solicitante en un formulario | HU-001 | `I01` (verificar): `T-006`, `T-012`, `T-I01-06`, `T-I01-09` | `T-006`: ROJO `a1461b6` → VERDE `c67b045`<br>`T-012`: ROJO `916ce60` → VERDE `7f20de0`<br>código `formulari/index.html`: origen `e475ceb`, último cambio `44207d0`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-022** · **CA-022** (no) · Revisar los hechos declarados y exportar entradas ejecutables del mot… | HU-002 | `I01` (verificar): `T-006`, `T-012`, `T-I01-06`, `T-I01-09` | `T-006`: ROJO `a1461b6` → VERDE `c67b045`<br>`T-012`: ROJO `916ce60` → VERDE `7f20de0`<br>código `revisor/index.html`: origen `e475ceb`, último cambio `44207d0`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-023** · **CA-023** (no) · Orientar el siguiente paso de un expediente a partir de un fichero de… | HU-002 | `I01` (verificar): `T-006`, `T-012`, `T-I01-06`, `T-I01-09` | `T-006`: ROJO `a1461b6` → VERDE `c67b045`<br>`T-012`: ROJO `916ce60` → VERDE `7f20de0`<br>código `pipeline/index.html`: origen `e475ceb`, último cambio `dd0452a`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-024** · **CA-024** (no) · Construir la aplicación web como un sitio de ficheros estáticos: herr… | HU-007 | `I01` (verificar): `T-006`, `T-016`, `T-017`, `T-I01-06`, `T-I01-09` | `T-006`: ROJO `a1461b6` → VERDE `c67b045`<br>`T-016`: ROJO `908cf97` → VERDE `a077c62`<br>`T-017`: ROJO `3a86318` → VERDE `ad6c3bd` (nota posterior)<br>código `portal/construeix.py`: origen `4de2ff5`, último cambio `e77f15f`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-025** · **CA-025** (sí) · Detener el cálculo si el paquete de reglas ha cambiado sin revisión | HU-006 | `I01` (verificar): `T-I01-06`, `T-I01-09` | código `motor_cedial/m05.py`: origen `e475ceb`, último cambio `b702451`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-026** · **CA-026** (sí) · Tramitar un expediente completo en el navegador, sin línea de órdenes… | HU-008, HU-009 | `I01` (verificar): `T-006`, `T-007`, `T-014`, `T-I01-06`, `T-I01-09` | `T-006`: ROJO `a1461b6` → VERDE `c67b045`<br>`T-007`: ROJO `22e91a9` → VERDE `b70896c`<br>`T-014`: ROJO `8ee2b73` → VERDE `5d5d973`<br>código `motor/expedient.js`: origen `f9b98f9`, último cambio `646882d`<br>código `motor/pont.js`: origen `f9b98f9`, último cambio `646882d`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-027** · **CA-027** (sí) · Guardar y recuperar el expediente en carpetas compartidas del servido… | HU-008, HU-009 | `I01` (verificar): `T-007`, `T-009`, `T-F04-03`, `T-I01-06`, `T-I01-09` | `T-007`: ROJO `22e91a9` → VERDE `b70896c`<br>`T-009`: ROJO `334b08e` → VERDE `037db92`<br>`T-F04-03`: ROJO `73e21de`, `b6fe1ce` → VERDE `e697edf`<br>código `portal/serveix.py`: origen `646882d`, último cambio `f75e6c3`<br>sin rojo/verde (verificación, documentación): `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-028** · **CA-028** (no) · Servir la aplicación desplegada: el sitio construido, una ruta de sal… | HU-009, HU-010 | `I01` (verificar): `T-009`, `T-014`, `T-F04-03`, `T-015`, `T-I01-06`, `T-I01-09` | `T-009`: ROJO `334b08e` → VERDE `037db92`<br>`T-014`: ROJO `8ee2b73` → VERDE `5d5d973`<br>`T-F04-03`: ROJO `73e21de`, `b6fe1ce` → VERDE `e697edf`<br>código `portal/serveix.py`: origen `646882d`, último cambio `f75e6c3`<br>sin rojo/verde (verificación, documentación): `T-015` `fda1b1d`, `T-I01-06` `1a575a6`, `T-I01-09` `081190e` |
| **RF-029** · **CA-029** (no) · registrar cada petición en un log estructurado JSON con correlation_i… | HU-010 | `I01` (construir): `T-001`, `T-002`, `T-009`, `T-F04-03`, `T-015`, `T-I01-06` | `T-001`: ROJO `c5676e1` → VERDE `77d3cf3`<br>`T-002`: ROJO `b1fc5e9` → VERDE `9bdff5a`<br>`T-009`: ROJO `334b08e` → VERDE `037db92`<br>`T-F04-03`: ROJO `73e21de`, `b6fe1ce` → VERDE `e697edf`<br>código `portal/serveix.py`: origen `646882d`, último cambio `f75e6c3`<br>código `portal/auditoria.py`: origen `9bdff5a`, último cambio `9bdff5a`<br>sin rojo/verde (verificación, documentación): `T-015` `fda1b1d`, `T-I01-06` `1a575a6` |
| **RF-030** · **CA-030** (no) · copia de seguridad y restauración del expediente: una orden guarda to… | HU-010 | `I01` (construir): `T-004`, `T-015` | `T-004`: ROJO `b49fd32` → VERDE `7b63a07`<br>código `portal/copia.py`: origen `7b63a07`, último cambio `7b63a07`<br>sin rojo/verde (verificación, documentación): `T-015` `fda1b1d` |
| **RF-031** · **CA-031** (no) · prueba de humo de un despliegue: una orden que comprueba, contra una… | HU-010 | `I01` (construir): `T-005`, `T-015` | `T-005`: ROJO `68103c6`, `b3c48fa` → VERDE `dc402cd`, `39e4636`<br>código `portal/fum.py`: origen `dc402cd`, último cambio `dc402cd`<br>sin rojo/verde (verificación, documentación): `T-015` `fda1b1d` |

Fuente de las tareas: `docs/specs/mapa_incrementos.md:39` (columna «Quién»), el campo `requisitos` de cada fichero de tarea y, para `T-F04-03`, la base (`docs/specs/mapa_incrementos.md:51`). `ROJO → VERDE` sale de los asuntos de `git log` (`test(T-…)`, `feat|fix|ci(T-…)`); la tabla de tarea a tarea está en el Apéndice A.

### 3.2. De la prueba al despliegue y la operación

| RF · CA | Pruebas (`fichero:líneas`) | Despliegue | Evidencia de operación | Cadena |
|---|---|---|---|---|
| **RF-001** · **CA-001** | `tests/test_m00.py:13-22` `test_snapshot_is_deterministic_and_complete`<br>`tests/test_m00.py:24-29` `test_invalid_input_is_rejected` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-002** · **CA-002** | `tests/test_m01.py:30-32` `test_delimits_complete_expedient`<br>`tests/test_m01.py:34-35` `test_missing_conflict_declaration_is_pending` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-003** · **CA-003** | `tests/test_m02.py:40-54` `test_statuses_are_separated`<br>`tests/test_m02.py:56-64` `test_invalid_evidence_and_dates_are_rejected` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-004** · **CA-004** | `tests/test_m03.py:60-63` `test_reuses_only_matching_dimension`<br>`tests/test_m03.py:65-71` `test_missing_and_unit_mismatch_are_safe` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-005** · **CA-005** | `tests/test_m04.py:55-60` `test_empty_inventory_or_actor_without_role_is_pending`<br>`tests/test_m04.py:62-68` `test_conflicts_take_priority_over_missing_information`<br>`tests/test_m04.py:106-118` `test_unknown_actor_and_invalid_role_are_rejected` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-006** · **CA-006** | `tests/test_m05.py:27-35` `test_every_rule_exercised`<br>`tests/test_m05.py:37-55` `test_missing_material_facts_never_default_negative`<br>`tests/test_m05.py:57-65` `test_declarations_not_verified` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-007** · **CA-007** | `tests/test_m06.py:55-67` `test_missing_clinical_inputs_never_become_low_risk`<br>`tests/test_m06.py:81-89` `test_forged_or_stale_m05_rejected`<br>`tests/test_m06.py:209-217` `test_ivdr_payload_is_rejected_not_classified` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-008** · **CA-008** | `tests/test_m07.py:49-61` `test_real_chain_ordinary_classes`<br>`tests/test_m07.py:108-115` `test_special_routes_never_imply_exemption`<br>`tests/test_m07.py:143-151` `test_forged_and_stale_upstream` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-009** · **CA-009** | `tests/test_m08.py:101-106` `test_boundary_techniques_require_expert_review`<br>`tests/test_m08.py:108-129` `test_unknown_or_declared_material_facts_never_become_non_ai` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-010** · **CA-010** | `tests/test_m09.py:76-82` `test_scope_and_no_territorial_connection`<br>`tests/test_m09.py:84-91` `test_exclusions_are_limited_and_personal_is_partial` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-011** · **CA-011** | `tests/test_m10.py:26-30` `test_all_negative_is_only_no_indicator`<br>`tests/test_m10.py:32-42` `test_indicators_never_confirm_infringement` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-012** · **CA-012** | `tests/test_m11.py:139-148` `test_accumulates_article_6_1_conditions`<br>`tests/test_m11.py:150-156` `test_safe_gates_for_unknown_conflict_and_non_applicable_scope`<br>`tests/test_m11.py:169-190` `test_m07_under_review_or_pending_is_propagated_without_deciding` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-013** · **CA-013** | `tests/test_m12.py:64-71` `test_annex_iii_and_profiling_are_resolved_conservatively`<br>`tests/test_m12.py:73-79` `test_filter_and_missing_data_do_not_close_the_case`<br>`tests/test_m12.py:92-113` `test_m09_under_review_or_pending_does_not_close_the_result` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-014** · **CA-014** | `tests/test_m13.py:45-65` `test_transparency_and_gpai_are_review_triggers` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-015** · **CA-015** | `tests/test_m14.py:26-30` `test_m14_bloca_sense_paquet_aprovat`<br>`tests/test_m14.py:32-39` `test_m14_no_accepta_un_paquet_autodeclarat_aprovat` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-016** · **CA-016** | `tests/test_m15.py:59-63` `test_m15_bloqueja_sense_matriu_m14`<br>`tests/test_m15.py:71-75` `test_m15_rebutja_empremta_m14_alterada` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-017** · **CA-017** | `tests/test_m16.py:58-63` `test_m16_no_accepta_politica_i_plantilla_autodeclarades`<br>`tests/test_m16.py:71-80` `test_m16_prepara_proposta_sense_decidir` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-018** · **CA-018** | `tests/test_m17.py:25-26` `test_m17_pendent_fins_decisio`<br>`tests/test_m17.py:28-39` `test_m17_registra_decisio_adoptada` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-019** · **CA-019** | `tests/test_m18.py:18-22` `test_m18_no_reavaluacio_si_no_hi_ha_canvis`<br>`tests/test_m18.py:24-29` `test_m18_obre_tasca_per_font_nova` | `PENDING` **D5** | `PENDING` **O10** | A |
| **RF-020** · **CA-020** | `tests/test_cli.py:74-94` `test_writes_the_outputs_and_prints_the_result_fingerprint`<br>`tests/test_cli.py:96-107` `test_refuses_an_existing_output_folder_and_invalid_input` | `N/A` propuesto: la línea de órdenes no se despliega y el servicio no ejecuta el motor (`docs/RESUMEN_PROYECTO.md:177`) | `N/A` propuesto (idem) | A |
| **RF-021** · **CA-021** | `tests/test_formulari.py:71-75` `test_no_network_dependency_is_declared`<br>`tests/test_formulari_respostes.py:98-101` `test_unanswered_questions_are_not_exported`<br>`tests/test_formulari_respostes.py:117-129` `test_import_replaces_the_form_and_reports_what_it_could_not_apply` | `PENDING` **D5** · UAT ESC-02 | `PENDING` **O11** | B (B-1) |
| **RF-022** · **CA-022** | `tests/test_escapament_html.py:104-107` `test_revisor_escapa_els_valors_carregats`<br>`tests/test_revisor_actors.py:49-56` `test_q02_exports_executable_m04_with_multiple_regimes`<br>`tests/test_revisor_exportacions.py:190-202` `test_m05_exports_are_resolved_by_the_engine`<br>`tests/test_revisor_exportacions.py:217-220` `test_m06_export_with_pending_facts_is_accepted_by_the_engine` | `PENDING` **D5** · UAT ESC-03 | `PENDING` **O11** | B (B-1) |
| **RF-023** · **CA-023** | `tests/test_pipeline.py:144-151` `test_every_engine_entry_and_result_is_recognised`<br>`tests/test_pipeline.py:153-158` `test_unresolved_results_are_flagged_before_proposing_steps`<br>`tests/test_pipeline.py:160-170` `test_next_steps_follow_what_the_engine_declares` | `PENDING` **D5** | `PENDING` **O11** | B (B-1) |
| **RF-024** · **CA-024** | `tests/test_motor_navegador.py:273-289` `test_with_the_option_the_site_adds_only_the_page_the_package_and_the_interpreter`<br>`tests/test_motor_navegador.py:310-322` `test_the_interpreter_is_copied_only_if_it_matches_its_lock`<br>`tests/test_portal.py:106-130` `test_site_contains_only_the_allowlist_and_the_generated_demo`<br>`tests/test_portal.py:164-175` `test_every_link_resolves_inside_the_site_and_nothing_is_loaded_from_the_network`<br>`tests/test_portal.py:227-236` `test_build_is_reproducible_and_embeds_no_machine_paths` | `PENDING` **D1** **D6** · UAT ESC-01 | `PENDING` **O11** | A |
| **RF-025** · **CA-025** | `tests/test_m05.py:194-207` `test_lock_detects_modified_source`<br>`tests/test_m06.py:238-259` `test_locked_file_mutation_and_manifest_omission_detected`<br>`tests/test_m11.py:319-351` `test_changed_package_stops_the_module_and_the_lock_is_not_repaired`<br>`tests/test_m12.py:257-289` `test_changed_package_stops_the_module_and_the_lock_is_not_repaired` | `PENDING` **D5** | `PENDING` **O11** | B (B-2) |
| **RF-026** · **CA-026** | `tests/test_expedient_navegador.py:512-525` `test_a_saved_file_carries_the_entries_and_no_result_is_taken_from_it`<br>`tests/test_motor_navegador.py:495-518` `test_every_entry_gives_the_same_bytes_as_the_command_line`<br>`tests/test_motor_navegador.py:533-555` `test_the_file_chained_in_the_browser_gives_the_results_the_site_publishes`<br>`tests/test_motor_navegador.py:607-614` `test_no_request_to_the_site_leaves_the_password_behind`<br>`tests/test_motor_navegador.py:616-621` `test_the_engine_thread_asks_for_its_files_with_the_password_of_the_page` | `PENDING` **D5** · UAT ESC-04 | `PENDING` **O10** | B (B-1, B-3) |
| **RF-027** · **CA-027** | `tests/test_desplegament.py:332-350` `test_there_is_one_folder_for_each_part_of_the_circuit`<br>`tests/test_desplegament.py:352-386` `test_each_part_stores_its_files_and_any_page_recovers_them`<br>`tests/test_desplegament.py:388-400` `test_a_file_is_removed_alone_and_the_folders_are_emptied_at_once`<br>`tests/test_desplegament.py:402-447` `test_nothing_but_the_files_of_the_circuit_can_be_stored`<br>`tests/test_desplegament.py:449-485` `test_a_file_is_text_of_limited_size`<br>`tests/test_desplegament.py:511-532` `test_with_a_password_the_folders_are_closed_too`<br>`tests/test_desplegament.py:547-553` `test_what_is_stored_is_still_there_when_the_server_starts_again`<br>`tests/test_expedient_navegador.py:556-606` `test_the_server_folders_give_the_state_and_get_every_change_file_by_file`<br>`tests/test_expedient_navegador.py:608-659` `test_with_the_folders_the_session_is_on_the_server`<br>`tests/test_expedient_navegador.py:1172-1223` `test_with_the_folders_the_form_recovers_what_is_stored_and_waits_for_the_server`<br>`tests/test_expedient_navegador.py:1225-1265` `test_with_the_folders_the_reviewer_stores_each_module_and_the_review`<br>`tests/test_observabilitat.py:213-224` `test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller`<br>`tests/test_observabilitat.py:256-265` `test_a_file_that_does_not_arrive_whole_is_not_stored` | `PENDING` **D5** · UAT ESC-05/06/07 | `PENDING` **O11** | B (B-1) |
| **RF-028** · **CA-028** | `tests/test_desplegament.py:139-154` `test_pages_and_engine_files_arrive_whole_and_typed`<br>`tests/test_desplegament.py:156-171` `test_only_the_built_site_is_served`<br>`tests/test_desplegament.py:173-196` `test_every_answer_forbids_loading_or_sending_anything_elsewhere`<br>`tests/test_desplegament.py:247-268` `test_with_a_password_nothing_is_served_without_it`<br>`tests/test_desplegament.py:568-587` `test_it_does_not_start_if_the_folders_cannot_be_written`<br>`tests/test_desplegament.py:589-598` `test_one_variable_alone_does_not_leave_the_site_open`<br>`tests/test_desplegament.py:607-617` `test_it_does_not_start_without_a_built_site`<br>`tests/test_observabilitat.py:300-324` `test_health_answers_for_the_process_and_the_folders_without_filling_the_log`<br>`tests/test_observabilitat.py:551-562` `test_health_notices_a_folder_that_exists_but_cannot_be_written`<br>`tests/test_motor_navegador.py:607-614` `test_no_request_to_the_site_leaves_the_password_behind`<br>`tests/test_motor_navegador.py:616-621` `test_the_engine_thread_asks_for_its_files_with_the_password_of_the_page` | `PENDING` **D3** **D4** · UAT ESC-01/09 | `PENDING` **O10** | A |
| **RF-029** · **CA-029** | `tests/test_auditoria.py:67-114` `test_each_sensitive_action_leaves_who_what_when_and_on_what`<br>`tests/test_auditoria.py:128-153` `test_a_record_changed_removed_or_moved_breaks_the_chain`<br>`tests/test_auditoria.py:169-185` `test_no_record_holds_what_was_stored_nor_any_credential`<br>`tests/test_metriques.py:69-89` `test_every_answer_is_counted_by_method_and_status`<br>`tests/test_metriques.py:91-103` `test_the_time_each_answer_takes_is_a_histogram`<br>`tests/test_metriques.py:105-119` `test_errors_are_counted_by_their_code`<br>`tests/test_observabilitat.py:97-118` `test_each_request_leaves_one_json_line_with_the_standard_fields`<br>`tests/test_observabilitat.py:137-152` `test_the_correlation_id_is_the_callers_or_a_new_one_and_always_comes_back`<br>`tests/test_observabilitat.py:186-211` `test_every_error_carries_the_same_code_in_the_answer_and_in_the_log`<br>`tests/test_observabilitat.py:279-298` `test_what_is_stored_and_the_password_never_reach_the_log`<br>fichero entero: `tests/test_observabilitat.py:1-604` (27 pruebas)<br>fichero entero: `tests/test_metriques.py:1-234` (10 pruebas)<br>fichero entero: `tests/test_auditoria.py:1-344` (15 pruebas) | `PENDING` **D7** · UAT ESC-09 | `PENDING` **O2** | A |
| **RF-030** · **CA-030** | `tests/test_copia.py:228-255` `test_the_copy_holds_every_file_and_a_manifest_with_its_fingerprint`<br>`tests/test_copia.py:276-304` `test_a_restored_copy_is_byte_for_byte_what_was_stored`<br>`tests/test_copia.py:306-331` `test_an_altered_copy_is_refused_and_nothing_is_written`<br>fichero entero: `tests/test_copia.py:1-897` (25 pruebas) | `PENDING` **DB** · UAT ESC-09 | `PENDING` **O7** | A |
| **RF-031** · **CA-031** | `tests/test_workflows.py:220-232` `test_the_running_service_is_checked_with_the_smoke_test`<br>`tests/test_workflows.py:140-142` `test_it_is_started_by_a_person_and_by_nothing_else`<br>`tests/test_workflows.py:144-149` `test_it_runs_the_smoke_test_against_the_address_it_is_given`<br>`tests/test_workflows.py:151-156` `test_what_the_person_writes_is_never_part_of_a_command`<br>`tests/test_workflows.py:158-164` `test_the_password_comes_from_the_secrets_of_the_repository`<br>`tests/test_workflows.py:166-170` `test_it_deploys_nothing`<br>`tests/test_fum.py:301-316` `test_a_healthy_service_passes_every_check`<br>`tests/test_fum.py:318-353` `test_a_service_that_is_not_healthy_fails_and_says_so`<br>`tests/test_fum.py:459-489` `test_the_write_cycle_leaves_the_folders_as_they_were`<br>fichero entero: `tests/test_fum.py:1-763` (14 pruebas) | `PENDING` **D4** · UAT ESC-09 | `PENDING` **O1** | A |

Las pruebas salen de `docs/generada/matriz_trazabilidad_tests.md:48-78`. Los nombres de las pruebas se han resuelto contra el commit de referencia: los números de línea del resumen §8 caen en otras pruebas (el resumen apunta a `12c2ff5`; `Q-163`). `RF-029`, `RF-030` y `RF-031` llevan además el fichero entero porque el resumen no listaba pruebas para ellos y la matriz de T-F06-01 las asigna por nombre (M) o por la docstring del fichero (C-fichero).

`CredencialTests` (`tests/test_motor_navegador.py:607` y `tests/test_motor_navegador.py:616`) cita `RF-029` en su clase y trata de la credencial de las páginas; la propia matriz de T-F06-01 dice que la cita «parece equivocada» (`docs/generada/matriz_trazabilidad_tests.md:84`). Aquí se asignan a RF-026 y RF-028, que son los requisitos que declara `T-014` (`tareas/revision/T-014_el_motor_carga_con_contrasena.md:9`); la cita de la clase es `Q-205`.

Claves de la columna «Cadena»: **A** = tarea, commits y pruebas presentes; falta solo despliegue y operación. **B** = además un eslabón parcial o ausente (§8).

## 4. Historias de usuario

| HU | RF relacionados | Incremento y tareas | Commits | Pruebas | Despliegue | Evidencia de operación | Cadena |
|---|---|---|---|---|---|---|---|
| **HU-001** describir mi solución y sus documentos en un formulario | RF-021 | `T-006`, `T-012`, `T-I01-06`, `T-I01-09` | `T-006` `a1461b6`→`c67b045`, `T-012` `916ce60`→`7f20de0`; el resto, código heredado (origen en §3.1) | 3 pruebas distintas de sus RF (§3.2) | `PENDING` (plan de UAT, ESC-02: `docs/generada/informe_uat.md:389`; sin actas, `docs/generada/informe_uat.md:411`) | `PENDING` (`docs/generada/operacion_continua.md:170`) | B (B-1) |
| **HU-002** contrastar cada declaración con su evidencia y registrar su… | RF-003, RF-005, RF-022, RF-023 | `T-006`, `T-012`, `T-I01-06`, `T-I01-09` | `T-006` `a1461b6`→`c67b045`, `T-012` `916ce60`→`7f20de0`; el resto, código heredado (origen en §3.1) | 12 pruebas distintas de sus RF (§3.2) | `PENDING` (plan de UAT, ESC-03: `docs/generada/informe_uat.md:389`; sin actas, `docs/generada/informe_uat.md:411`) | `PENDING` (`docs/generada/operacion_continua.md:170`) | B (B-1) |
| **HU-003** una propuesta de calificación, clasificación y vía con la r… | RF-004, RF-006, RF-007, RF-008, RF-009, RF-010, RF-011, RF-012, RF-013, RF-014, RF-015, RF-016, RF-017 | `T-008`, `T-I01-06`, `T-I01-09` | `T-008` `2b15109`; el resto, código heredado (origen en §3.1) | 30 pruebas distintas de sus RF (§3.2) | `PENDING` (plan de UAT, ESC-05: `docs/generada/informe_uat.md:389`; sin actas, `docs/generada/informe_uat.md:411`) | `PENDING` (`docs/generada/operacion_continua.md:170`) | A |
| **HU-004** que la propuesta esté separada de mi decisión y que esta qu… | RF-017, RF-018 | `T-I01-06`, `T-I01-09` | —; el resto, código heredado (origen en §3.1) | 4 pruebas distintas de sus RF (§3.2) | `PENDING` (como los de sus RF, §3.2) | `PENDING` (`docs/generada/operacion_continua.md:170`) | A |
| **HU-005** que un cambio o un incidente abra una tarea de reevaluación | RF-019 | `T-I01-06`, `T-I01-09` | —; el resto, código heredado (origen en §3.1) | 2 pruebas distintas de sus RF (§3.2) | `PENDING` (como los de sus RF, §3.2) | `PENDING` (`docs/generada/operacion_continua.md:170`) | A |
| **HU-006** ejecutar un módulo y conservar su entrada, su resultado y s… | RF-001, RF-002, RF-020, RF-025 | `T-I01-06`, `T-I01-09` | —; el resto, código heredado (origen en §3.1) | 10 pruebas distintas de sus RF (§3.2) | `PENDING` (como los de sus RF, §3.2) | `PENDING` (`docs/generada/operacion_continua.md:170`) | B (B-2) |
| **HU-007** compartir las herramientas y un expediente de ejemplo en un… | RF-024 | `T-006`, `T-016`, `T-017`, `T-I01-06`, `T-I01-09` | `T-006` `a1461b6`→`c67b045`, `T-016` `908cf97`→`a077c62`, `T-017` `3a86318`→`ad6c3bd`; el resto, código heredado (origen en §3.1) | 5 pruebas distintas de sus RF (§3.2) | `PENDING` (como los de sus RF, §3.2) | `PENDING` (`docs/generada/operacion_continua.md:170`) | A |
| **HU-008** tramitar el expediente entero en el navegador, del formular… | RF-026, RF-027 | `T-006`, `T-007`, `T-009`, `T-014`, `T-F04-03`, `T-I01-06`, `T-I01-09` | `T-006` `a1461b6`→`c67b045`, `T-007` `22e91a9`→`b70896c`, `T-009` `334b08e`→`037db92`, `T-014` `8ee2b73`→`5d5d973`, `T-F04-03` `73e21de`→`e697edf` | 18 pruebas distintas de sus RF (§3.2) | `PENDING` (plan de UAT, ESC-02/03/04/07: `docs/generada/informe_uat.md:389`; sin actas, `docs/generada/informe_uat.md:411`) | `PENDING` (`docs/generada/operacion_continua.md:170`) | B (B-1) |
| **HU-009** abrir la aplicación desplegada con un enlace, evaluar el ex… | RF-026, RF-027, RF-028 | `T-006`, `T-007`, `T-009`, `T-014`, `T-015`, `T-F04-03`, `T-I01-06`, `T-I01-09` | `T-006` `a1461b6`→`c67b045`, `T-007` `22e91a9`→`b70896c`, `T-009` `334b08e`→`037db92`, `T-014` `8ee2b73`→`5d5d973`, `T-F04-03` `73e21de`→`e697edf` | 27 pruebas distintas de sus RF (§3.2) | `PENDING` (plan de UAT, ESC-01/04/05/06/07: `docs/generada/informe_uat.md:389`; sin actas, `docs/generada/informe_uat.md:411`) | `PENDING` (`docs/generada/operacion_continua.md:170`) | B (B-4) |
| **HU-010** saber qué ha pasado en el servidor, poder guardar y restaur… | RF-028, RF-029, RF-030, RF-031 | `T-001`, `T-002`, `T-004`, `T-005`, `T-009`, `T-014`, `T-015`, `T-F04-03`, `T-I01-06`, `T-I01-09` | `T-001` `c5676e1`→`77d3cf3`, `T-002` `b1fc5e9`→`9bdff5a`, `T-004` `b49fd32`→`7b63a07`, `T-005` `68103c6`→`39e4636`, `T-009` `334b08e`→`037db92`, `T-014` `8ee2b73`→`5d5d973`, `T-F04-03` `73e21de`→`e697edf` | 33 pruebas distintas de sus RF (§3.2) | `PENDING` (plan de UAT, ESC-09: `docs/generada/informe_uat.md:389`; sin actas, `docs/generada/informe_uat.md:411`) | `PENDING` (`docs/generada/operacion_continua.md:170`) | A |

Las HU no tienen prueba propia: se verifican por sus RF. La UAT (`T-F06-06`, en `tareas/pendientes/`) es el plan que pone una HU frente a una persona; el mapa HU → escenario está en `docs/generada/informe_uat.md:389-401`. HU-004 a HU-007 no usan la aplicación desplegada o su actor queda fuera de ella, y la UAT no las cubre (`docs/generada/informe_uat.md:408`).

## 5. Requisitos no funcionales

| RNF | Tareas (mapa §4 + `requisitos` + cierre) | Commits | Pruebas o medida (`fichero:líneas`) | Despliegue | Evidencia de operación | Cadena |
|---|---|---|---|---|---|---|
| **RNF-001** Rendimiento (`docs/RESUMEN_PROYECTO.md:200`) | `T-007`, `T-011`, `T-013`, `T-F06-04` | `T-007`: ROJO `22e91a9` → VERDE `b70896c`<br>`T-011`: ROJO `e42b1b0` → VERDE `9efc532`<br>`T-013`: ROJO `fc1e5fa` → VERDE `f75e6c3`<br>`T-F06-04` (revision): `423a729` | medida fuera de la batería: `tests/performance/carrega.py:1-1130`<br>`tests/test_limits.py:341-351` `test_sixty_connections_at_once_are_not_refused` | `PENDING` **D5**; medida local, sin entorno (`Q-071`) | `PENDING` **O10** | B (B-6) |
| **RNF-002** Disponibilidad (`docs/RESUMEN_PROYECTO.md:201`) | `T-001`, `T-003`, `T-009`, `T-F04-03`, `T-F09-05`, `T-F10-03` | `T-001`: ROJO `c5676e1` → VERDE `77d3cf3`<br>`T-003`: ROJO `32c80e5`, `18c153e` → VERDE `552385d`, `645d45e`<br>`T-009`: ROJO `334b08e` → VERDE `037db92`<br>`T-F04-03`: ROJO `73e21de`, `b6fe1ce` → VERDE `e697edf`<br>`T-F09-05` (revision): `747674a`<br>`T-F10-03` (revision): `e3f9d58` | `tests/test_observabilitat.py:300-324` `test_health_answers_for_the_process_and_the_folders_without_filling_the_log`<br>`tests/test_observabilitat.py:551-562` `test_health_notices_a_folder_that_exists_but_cannot_be_written`<br>fichero entero: `tests/test_metriques.py:1-234` (10 pruebas) | `PENDING` **D4** **D7** | `PENDING` **O10** (KPI-03) | A |
| **RNF-003** Escalabilidad (`docs/RESUMEN_PROYECTO.md:202`) | `T-007`, `T-013`, `T-F06-04` | `T-007`: ROJO `22e91a9` → VERDE `b70896c`<br>`T-013`: ROJO `fc1e5fa` → VERDE `f75e6c3`<br>`T-F06-04` (revision): `423a729` | medida fuera de la batería: `tests/performance/carrega.py:1-1130`<br>`tests/test_limits.py:341-351` `test_sixty_connections_at_once_are_not_refused` | `PENDING` **D3** | `PENDING` **O10** | B (B-6) |
| **RNF-004** Seguridad (`docs/RESUMEN_PROYECTO.md:203`) | `T-003`, `T-009`, `T-011`, `T-013`, `T-F04-02`, `T-F04-04`, `T-F07-01`, `T-F07-02`, `T-F07-07`, `T-I01-07` | `T-003`: ROJO `32c80e5`, `18c153e` → VERDE `552385d`, `645d45e`<br>`T-009`: ROJO `334b08e` → VERDE `037db92`<br>`T-011`: ROJO `e42b1b0` → VERDE `9efc532`<br>`T-013`: ROJO `fc1e5fa` → VERDE `f75e6c3`<br>`T-I01-07` (revision): `5b825fd`<br>`T-F07-01` (revision): `1b09870`<br>`T-F07-02` (revision): `76046e9`<br>`T-F07-07` (revision): `e1a8e77` | `tests/test_escapament_html.py:104-107` `test_revisor_escapa_els_valors_carregats`<br>`tests/test_formulari.py:71-75` `test_no_network_dependency_is_declared`<br>`tests/test_portal.py:164-175` `test_every_link_resolves_inside_the_site_and_nothing_is_loaded_from_the_network`<br>`tests/test_desplegament.py:173-196` `test_every_answer_forbids_loading_or_sending_anything_elsewhere`<br>`tests/test_desplegament.py:247-268` `test_with_a_password_nothing_is_served_without_it`<br>`tests/test_desplegament.py:402-447` `test_nothing_but_the_files_of_the_circuit_can_be_stored`<br>`tests/test_desplegament.py:449-485` `test_a_file_is_text_of_limited_size`<br>fichero entero: `tests/test_limits.py:1-441` (27 pruebas) | `PENDING` **D3** **D4** | `PENDING` **O2** | B (B-7) |
| **RNF-005** Privacidad (`docs/RESUMEN_PROYECTO.md:204`) | `T-002`, `T-F04-03`, `T-F07-01`, `T-F07-04` | `T-002`: ROJO `b1fc5e9` → VERDE `9bdff5a`<br>`T-F04-03`: ROJO `73e21de`, `b6fe1ce` → VERDE `e697edf`<br>`T-F07-01` (revision): `1b09870`<br>`T-F07-04` (revision): `b3afad9` | `tests/test_desplegament.py:173-196` `test_every_answer_forbids_loading_or_sending_anything_elsewhere`<br>`tests/test_motor_navegador.py:324-365` `test_the_page_asks_only_for_files_of_its_own_site`<br>`tests/test_portal.py:164-175` `test_every_link_resolves_inside_the_site_and_nothing_is_loaded_from_the_network`<br>`tests/test_auditoria.py:169-185` `test_no_record_holds_what_was_stored_nor_any_credential`<br>`tests/test_observabilitat.py:279-298` `test_what_is_stored_and_the_password_never_reach_the_log` | `PENDING` **D7** | `PENDING` **O2** | B (B-8) |
| **RNF-006** Accesibilidad (`docs/RESUMEN_PROYECTO.md:205`) | `T-006`, `T-012`, `T-F06-05` | `T-006`: ROJO `a1461b6` → VERDE `c67b045`<br>`T-012`: ROJO `916ce60` → VERDE `7f20de0`<br>`T-F06-05` (revision): `f972788` | fichero entero: `tests/test_accessibilitat.py:1-1424` (23 pruebas) | `PENDING` UAT ESC-08 | `PENDING` **O11** | B (B-9) |
| **RNF-007** Compatibilidad (`docs/RESUMEN_PROYECTO.md:206`) | `T-F04-04`, `T-F06-05`, `T-F06-06` | `T-F06-05` (revision): `f972788`<br>`T-F06-06` (pendientes): `9847036` | configuración, no prueba: `.github/workflows/tests.yml:22-26`<br>`tests/test_workflows.py:97-102` `test_it_is_the_same_suite_and_tooling_as_the_tests_workflow` | `PENDING` **D5** (paso 1: navegador y versión) | `PENDING` **O11** | B (B-10) |
| **RNF-008** Mantenibilidad (`docs/RESUMEN_PROYECTO.md:207`) | `T-008`, `T-010`, `T-F04-02`, `T-F04-04`, `T-F05-01`, `T-F05-02`, `T-I01-05` | `T-008`: solo pruebas `2b15109`<br>`T-010`: ROJO `e560ac7` → VERDE `a415f0d`<br>`T-I01-05`: refactor `72eb708`<br>`T-F04-02` (revision): `e77f15f`<br>`T-F04-04` (revision): `eb078a3`<br>`T-F05-01` (revision): `4051fdb`<br>`T-F05-02` (revision): `5c089f8` | fichero entero: `tests/test_qualitat.py:1-574` (24 pruebas)<br>fichero entero: `tests/test_sbom.py:1-170` (7 pruebas)<br>fichero entero: `tests/test_workflows.py:1-281` (22 pruebas)<br>fichero entero: `tests/test_m11.py:1-355` (10 pruebas)<br>fichero entero: `tests/test_m12.py:1-293` (11 pruebas) | `N/A` propuesto: no es una propiedad del entorno desplegado; se mide en CI (no ejecutado, `Q-044`) | `PENDING` **O11** | B (B-11) |
| **RNF-009** Observabilidad (`docs/RESUMEN_PROYECTO.md:208`) | `T-001`, `T-002`, `T-009`, `T-F04-03`, `T-F08-03`, `T-F09-05` | `T-001`: ROJO `c5676e1` → VERDE `77d3cf3`<br>`T-002`: ROJO `b1fc5e9` → VERDE `9bdff5a`<br>`T-009`: ROJO `334b08e` → VERDE `037db92`<br>`T-F04-03`: ROJO `73e21de`, `b6fe1ce` → VERDE `e697edf`<br>`T-F08-03` (revision): `a1e99d7`<br>`T-F09-05` (revision): `747674a` | fichero entero: `tests/test_observabilitat.py:1-604` (27 pruebas)<br>fichero entero: `tests/test_metriques.py:1-234` (10 pruebas)<br>fichero entero: `tests/test_auditoria.py:1-344` (15 pruebas) | `PENDING` **D7** | `PENDING` **O2** | A |
| **RNF-010** Recuperación ante errores (`docs/RESUMEN_PROYECTO.md:209`) | `T-007`, `T-009` | `T-007`: ROJO `22e91a9` → VERDE `b70896c`<br>`T-009`: ROJO `334b08e` → VERDE `037db92` | `tests/test_cli.py:96-107` `test_refuses_an_existing_output_folder_and_invalid_input`<br>`tests/test_desplegament.py:402-447` `test_nothing_but_the_files_of_the_circuit_can_be_stored`<br>`tests/test_desplegament.py:449-485` `test_a_file_is_text_of_limited_size`<br>medida fuera de la batería: `tests/performance/carrega.py:1-1130` | `PENDING` **D4** | `PENDING` **O11** | A |
| **RNF-011** Copias de seguridad (`docs/RESUMEN_PROYECTO.md:210`) | `T-004`, `T-F09-04` | `T-004`: ROJO `b49fd32` → VERDE `7b63a07`<br>`T-F09-04` (revision): `f1b3635`<br>prueba de restauración en local, sin entorno: `docs/generada/backups_y_restauracion.md:58` | fichero entero: `tests/test_copia.py:1-897` (25 pruebas) | `PENDING` **DB** | `PENDING` **O7** | A |
| **RNF-012** Otros: determinismo (`docs/RESUMEN_PROYECTO.md:211`) | — | — | `tests/test_m00.py:13-22` `test_snapshot_is_deterministic_and_complete`<br>`tests/test_m05.py:90-97` `test_deterministic_and_no_mutation`<br>`tests/test_exemples.py:74-79` `test_published_outputs_match_engine`<br>`tests/test_portal.py:227-236` `test_build_is_reproducible_and_embeds_no_machine_paths` | `PENDING` **D5** | `PENDING` **O11** | A |

Las tareas salen de `docs/specs/mapa_incrementos.md:59-72` (columnas «Base», «I01» y «Cierre»), del campo `requisitos` de los ficheros de tarea y, para el cierre de fase, de la columna «Cierre» del mapa («Fase 7», «Fases 9 y 10», «Fase 5»), que se ha traducido a las tareas de esa fase que producen el documento; esa traducción es juicio de este documento. `T-003`, `T-011` y `T-013` declaran RNF-004 y RNF-002 sin que el resumen contenga el límite de peticiones: `Q-026` y `Q-042`.

### 5.1. Reglas de negocio (RN)

Las reglas no están en la lista de la tarea, pero `docs/MATRIZ_DOCUMENTAL.md` (documento n.º 7) apunta a este fichero. Cada RN hereda la cadena de los RF que el resumen le asigna (`docs/RESUMEN_PROYECTO.md:223-237`).

| RN | RF relacionados | Pruebas distintas de esos RF | Despliegue | Evidencia de operación | Cadena |
|---|---|---|---|---|---|
| **RN-001** El cálculo es determinista con la misma… | RF-001 … RF-019 (19) | 43 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | A |
| **RN-002** Un dato desconocido no es un «no»; una… | RF-002 … RF-014 (13) | 31 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | A |
| **RN-003** Una declaración del solicitante no es u… | RF-003, RF-005, RF-006, RF-022 | 12 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1) |
| **RN-004** Los casos de frontera, especiales, cont… | RF-006 … RF-014 (9) | 22 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | A |
| **RN-005** Si el paquete de reglas no coincide con… | RF-006, RF-007, RF-025, RF-026 | 15 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1, B-2, B-3) |
| **RN-006** Que una obligación sea aplicable y que… | RF-015, RF-016 | 4 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | A |
| **RN-007** M16 solo prepara una propuesta. Solo M1… | RF-017, RF-018 | 4 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | A |
| **RN-008** Un cambio de versión, de uso, de actor… | RF-019 | 2 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | A |
| **RN-009** La carpeta de salida debe ser nueva: el… | RF-020 | 2 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | A |
| **RN-010** El motor no consulta la web ni pide a u… | RF-001 … RF-026 (21) | 53 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1, B-3) |
| **RN-011** Todos los resultados se marcan como pro… | RF-020, RF-026 | 7 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1, B-3) |
| **RN-012** Una pregunta sin respuesta no se export… | RF-021 | 3 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1) |
| **RN-013** Un módulo con antecedentes declara la e… | RF-007 … RF-026 (13) | 33 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1, B-3) |
| **RN-014** En las carpetas del expediente solo cab… | RF-027, RF-030, RF-031 | 25 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1) |
| **RN-015** El servidor no ejecuta el motor ni cons… | RF-027, RF-028, RF-029, RF-031 | 43 | `PENDING` (como sus RF) | `PENDING` (como sus RF) | B (B-1) |

## 6. Resultados clave (OKR) e indicadores (KPI)

Ninguno se ha medido: el resumen los declara propuesta sin confirmar (`Q-003`) y sin valor medido (`docs/RESUMEN_PROYECTO.md:103`). El incremento que los sostiene es `I01` (`docs/specs/mapa_incrementos.md:29`).

| ID y qué mide (resumen) | Requisitos que lo sostienen | Incremento y tareas | Commits | Pruebas | Despliegue y medida | Evidencia de operación | Cadena |
|---|---|---|---|---|---|---|---|
| **OKR-01.1** módulos del expediente sintético que una persona sin perfil técnico evalúa de punta… (`docs/RESUMEN_PROYECTO.md:96`) | RF-026, RF-031 (vía KPI-01) | `I01`: `T-001`, `T-005`, `T-014`, `T-F09-05`, `T-F06-06` | `T-001` ROJO `c5676e1` → VERDE `77d3cf3`<br>`T-005` ROJO `68103c6`, `b3c48fa` → VERDE `dc402cd`, `39e4636`<br>`T-014` ROJO `8ee2b73` → VERDE `5d5d973`<br>`T-F09-05` `747674a`<br>`T-F06-06` `9847036` | fichero entero: `tests/test_fum.py:1-763` (14 pruebas)<br>`tests/test_fum.py:419-442` `test_it_says_how_many_modules_are_evaluated_and_can_require_them` | `PENDING` **D5** · UAT ESC-04: 19 de 19 sin ayuda técnica | `PENDING` **O10** | B (B-4) |
| **OKR-01.2** juristas que completan el circuito y registran sus observaciones (`docs/RESUMEN_PROYECTO.md:97`) | HU-009; RF-026, RF-027, RF-028 | `I01`: `T-F06-06` | `T-F06-06` `9847036` | — (no hay prueba automática: lo miden personas) | `PENDING`: ninguna sesión de UAT (sin actas) | `PENDING` | B (B-4) |
| **OKR-01.3** observaciones jurídicas registradas que tienen una decisión (corregida, rechazada o… (`docs/RESUMEN_PROYECTO.md:98`) | HU-009 | `I01`: `T-F06-06` | `T-F06-06` `9847036` | — (idem) | `PENDING`: sin observaciones registradas; dónde se registran, `Q-038` | `PENDING` | B (B-4) |
| **OKR-02.1** resultados e informes del navegador idénticos, byte a byte, a los de la línea de órd… (`docs/RESUMEN_PROYECTO.md:99`) | RF-026, RF-020, RN-001; RNF-012 | `I01`: `T-I01-06`, `T-014` | `T-I01-06` `1a575a6`<br>`T-014` ROJO `8ee2b73` → VERDE `5d5d973` | `tests/test_motor_navegador.py:495-518` `test_every_entry_gives_the_same_bytes_as_the_command_line`<br>`tests/test_motor_navegador.py:533-555` `test_the_file_chained_in_the_browser_gives_the_results_the_site_publishes` | `PENDING`: no depende del despliegue; el 100 % lo da la batería, no hay medida en el entorno | `PENDING` **O11** (en cada versión) | A |
| **KPI-01** módulos evaluables en el entorno desplegado (`docs/RESUMEN_PROYECTO.md:107`) | OKR-01.1, RF-026, RF-031 | `I01`: `T-001`, `T-005`, `T-F09-05`, `T-F10-03` | `T-001` ROJO `c5676e1` → VERDE `77d3cf3`<br>`T-005` ROJO `68103c6`, `b3c48fa` → VERDE `dc402cd`, `39e4636`<br>`T-F09-05` `747674a`<br>`T-F10-03` `e3f9d58` | `tests/test_fum.py:419-442` `test_it_says_how_many_modules_are_evaluated_and_can_require_them` | `PENDING` **D5**: no medido, entorno sin desplegar | `PENDING` **O10** | A |
| **KPI-02** concordancia con la decisión humana en la prueba piloto (`docs/RESUMEN_PROYECTO.md:108`) | OKR-01, RF-006, RF-007 | `I01`: **ninguna tarea** | — | — (las pruebas de RF-006 y RF-007 comprueban el cálculo, no la concordancia con una decisión humana) | `PENDING`: el piloto no existe; `Q-037` | `PENDING` **O10** | B (B-5) |
| **KPI-03** disponibilidad del entorno de validación (`docs/RESUMEN_PROYECTO.md:109`) | RNF-002, RF-028, RF-029 | `I01`: `T-001`, `T-F10-03` | `T-001` ROJO `c5676e1` → VERDE `77d3cf3`<br>`T-F10-03` `e3f9d58` | `tests/test_observabilitat.py:300-324` `test_health_answers_for_the_process_and_the_folders_without_filling_the_log` | `PENDING` **D4**: no medido; solo se mide con el entorno | `PENDING` **O10** | A |
| **KPI-04** tiempo de evaluación del expediente sintético completo en el navegador (`docs/RESUMEN_PROYECTO.md:110`) | RNF-001, RF-026 | `I01`: `T-007`, `T-013`, `T-F06-04` | `T-007` ROJO `22e91a9` → VERDE `b70896c`<br>`T-013` ROJO `fc1e5fa` → VERDE `f75e6c3`<br>`T-F06-04` `423a729` | medida fuera de la batería: `tests/performance/carrega.py:1-1130` | `PENDING`: en local, bajo `node`, 0,757 s frente a 120 s (`docs/generada/informe_rendimiento.md:10`); en un navegador y en el entorno, sin medir (`Q-069`, `Q-071`) | `PENDING` **O10** | B (B-6) |
| **KPI-05** observaciones jurídicas críticas abiertas (`docs/RESUMEN_PROYECTO.md:111`) | OKR-01.3 | `I01`: **ninguna tarea** | — | — (no hay prueba automática) | `PENDING`: sin observaciones; registro propuesto sin confirmar | `PENDING` **O10** | B (B-4) |

Los objetivos `OKR-01` (`docs/RESUMEN_PROYECTO.md:96`) y `OKR-02` (`docs/RESUMEN_PROYECTO.md:99`) se sostienen por sus resultados clave. Las tareas de cada KPI salen de su fila del resumen (columna «Relación», `docs/RESUMEN_PROYECTO.md:107-111`), del campo `requisitos` (`T-001`: KPI-01 y KPI-03; `T-005`: KPI-01; `T-007`: KPI-04) y de los documentos de operación (`docs/generada/operacion_continua.md:153-161`).

## 7. Despliegue y evidencia de operación: por qué están vacíos

- **Despliegue.** El servicio no existe en Sliplane, la rama no se ha subido y el responsable dijo «No toques el repo» (`docs/generada/evidencia_staging.md:7`). Lo que sí existe es la **definición** del despliegue, no su resultado: `railpack.json` (`railpack.json:1-21`), el flujo manual «Verifica el desplegament» (`T-F09-01`, ROJO `b83313e` → VERDE `b569296`; `.github/workflows/desplegament.yml:1-8`) y el procedimiento (`docs/generada/despliegue.md`, `docs/generada/despliegue.md:9`). Ninguno se ha ejecutado.
- **Evidencia de operación.** No hay servicio que operar; `operacion_continua.md` §10 y §11 son plantilla (`docs/generada/operacion_continua.md:153`, `docs/generada/operacion_continua.md:170`). «Ninguno se ha medido» (`docs/generada/operacion_continua.md:155`).
- **Qué hay que hacer y quién** (el resto es de personas, no de agentes):

| Eslabón | Acción | Quién | Pregunta |
|---|---|---|---|
| Pull Request y CI | Subir la rama `kodex/arranque-y-cierre` y abrir la Pull Request; que corran los cinco flujos | `ramsestein` (responsable técnico) | `Q-044` |
| Despliegue | Crear el servicio en Sliplane con `docs/generada/despliegue.md` §5.1 y rellenar `evidencia_staging.md` §1 a §7 con salida literal | `ramsestein` (USR-008) | `Q-109` |
| Prueba de humo contra el entorno | `python portal/fum.py <dirección> --escriu --exigeix-moduls 19` tras evaluar los 19 módulos en un navegador | `ramsestein` | `Q-109`, `Q-193` |
| UAT | Hacer las sesiones de `ESC-01` … `ESC-09` con al menos tres juristas y firmar las actas | Responsable funcional | `Q-038`, `Q-041` |
| Operación | Medir los KPI y rellenar el registro de revisiones | `ramsestein` | `Q-024`, `Q-125` |
| Esta matriz | Regenerarla cuando haya Pull Request, despliegue y operación | Quien lance la tarea | `Q-203` |

## 8. Requisitos con la cadena incompleta

### 8.1. Grupo A: falta solo el despliegue y la evidencia de operación

Tienen tarea, commits y prueba existentes y comprobadas; el despliegue y la operación están `PENDING` por lo dicho en §7 (y `N/A` propuesto en `RF-020` y en el despliegue de `RNF-008`, §3.2 y §5).

- **RF (25):** RF-001, RF-002, RF-003, RF-004, RF-005, RF-006, RF-007, RF-008, RF-009, RF-010, RF-011, RF-012, RF-013, RF-014, RF-015, RF-016, RF-017, RF-018, RF-019, RF-020, RF-024, RF-028, RF-029, RF-030, RF-031.
- **CA (25):** CA-001, CA-002, CA-003, CA-004, CA-005, CA-006, CA-007, CA-008, CA-009, CA-010, CA-011, CA-012, CA-013, CA-014, CA-015, CA-016, CA-017, CA-018, CA-019, CA-020, CA-024, CA-028, CA-029, CA-030, CA-031.
- **HU (5):** HU-003, HU-004, HU-005, HU-007, HU-010.
- **RNF (5):** RNF-002, RNF-009, RNF-010, RNF-011, RNF-012.
- **OKR y KPI:** OKR-02.1, KPI-01 y KPI-03.

Nota sobre RF-001 … RF-028 (salvo lo que corrigió una tarea): su eslabón «commits» es el del código heredado (origen y último cambio, §3.1) y no hay rojo → verde, porque se escribieron antes de Kodex. Se ha tratado como cadena presente; si el responsable no lo acepta, es `Q-202`.

### 8.2. Grupo B: falta además otro eslabón, o está a medias

| Marca | Requisitos | Qué falta | Evidencia | Pregunta |
|---|---|---|---|---|
| B-1 | RF-021, RF-022, RF-023, RF-026, RF-027 y sus CA; HU-001, HU-002, HU-008 | **Prueba (parcial):** ninguna prueba en un navegador real; las páginas se prueban con un DOM simulado bajo `node`. Con RF-026, CA-026 «No hay prueba automática con un navegador real» | `docs/generada/matriz_trazabilidad_tests.md:129` (H-2); `docs/RESUMEN_PROYECTO.md:295` | `Q-162` |
| B-2 | RF-025 · CA-025 (crítico); HU-006 | **Prueba (parcial):** la alteración del paquete se prueba en 7 de los 19 módulos (05, 06, 07, 08, 09, 11, 12); en los otros 12 no hay prueba | `docs/generada/matriz_trazabilidad_tests.md:128` (H-1); comprobación de este documento: ficheros `tests/test_m*.py` que esperan `PackageError`: m05, m06, m07, m08, m09, m11, m12 | `Q-162` |
| B-3 | RF-026 (crítico) | **Prueba (parcial):** el JavaScript de RF-026 no se mide con cobertura | `docs/generada/matriz_trazabilidad_tests.md:130` (H-3) | `Q-162` |
| B-4 | HU-009, OKR-01.1, OKR-01.2, OKR-01.3, KPI-05 | **Tarea ejecutada y prueba:** `T-F06-06` (UAT) está en `tareas/pendientes/` y no hay acta; lo que valida a una persona no tiene prueba automática | `docs/generada/informe_uat.md:1-3`; `docs/generada/informe_uat.md:411` | `Q-038`, `Q-041` |
| B-5 | KPI-02 | **Tarea y prueba:** ninguna tarea construye ni mide la concordancia con la decisión humana; el piloto queda fuera del alcance | `docs/RESUMEN_PROYECTO.md:108` | `Q-037` |
| B-6 | RNF-001, RNF-003, KPI-04 | **Prueba (parcial):** la medida es local (Windows, mismo equipo); `tests/performance/carrega.py` queda fuera de la batería; la parte «navegador» no es verificable como está escrita | `docs/generada/informe_rendimiento.md:8` | `Q-069`, `Q-071`, `Q-070` |
| B-7 | RNF-004 | **Prueba (parcial):** CodeQL, `gitleaks` y ZAP sin ejecutar; prueba de penetración (`T-F07-05`) en `tareas/pendientes/`; el límite de peticiones no está en el texto del requisito | `docs/generada/informe_escaneos.md:14`; `tareas/pendientes/T-F07-05_prueba_de_penetracion_o_revision_especializada.md:1-2` | `Q-026`, `Q-042` |
| B-8 | RNF-005 | **Prueba:** «solo datos ficticios» es una instrucción de uso, sin control técnico | `docs/RESUMEN_PROYECTO.md:204` | `Q-030` |
| B-9 | RNF-006 | **Prueba (parcial):** falta la revisión manual (teclado, lector de pantalla, contraste del foco, navegadores distintos de Chromium) | `docs/generada/informe_accesibilidad_compatibilidad.md:8` | `Q-061`, `Q-195` |
| B-10 | RNF-007 | **Prueba y PR:** la matriz de Python y de sistemas es la de un flujo que no se ha ejecutado; ninguna prueba la ejercita; navegadores sin probar | `.github/workflows/tests.yml:22-26`; `docs/generada/informe_accesibilidad_compatibilidad.md:9` | `Q-044`, `Q-041` |
| B-11 | RNF-008 | **PR y prueba (parcial):** las cifras de cobertura y calidad son de ejecuciones locales; el CI que las exige no se ha ejecutado; el límite de 30 para el código de pruebas no se comprueba | `docs/generada/informe_calidad.md:10` | `Q-044`, `Q-021` |

### 8.3. Lo que existe sin requisito (sentido inverso)

`T-003`, `T-011` y `T-013` construyen el límite de peticiones (ROJO → VERDE: `T-003` `32c80e5`, `18c153e` → `552385d`, `645d45e`; `T-011` `e42b1b0` → `9efc532`; `T-013` `fc1e5fa` → `f75e6c3`) y declaran RNF-004 y RNF-002, pero el texto de esos requisitos no contiene límite ni umbrales: la cadena se cierra en la tarea, no en un requisito (`docs/specs/mapa_incrementos.md:175`; `Q-026`, `Q-042`). `T-F11-01` no añade ningún requisito.

El resumen sigue llamando «a construir» a RF-029, RF-030 y RF-031 aunque existen y tienen pruebas (`docs/RESUMEN_PROYECTO.md:186-188`): `Q-194`. Esta matriz los trata como construidos.

## Nota posterior al commit de referencia: `T-017`

`T-017` («El expediente de ejemplo no se llama demostración», RF-024 · CA-024, `CT-30`) entró después de `e1a8e77` y se añade a la cadena de RF-024 igual que `T-016`. Sus citas son de los commits que se indican, no de `e1a8e77`; el resto del documento no se ha regenerado.

| Eslabón | Valor |
|---|---|
| Tarea | `tareas/revision/T-017_el_expediente_de_ejemplo_no_se_llama_demostracion.md` (entró en revisión en `cb8f2fa`) |
| Commits | creación `20c027c`; ROJO `3a86318`; VERDE `ad6c3bd` (último cambio de código) |
| Prueba | `tests/test_portal.py:281` @ `ad6c3bd`, `test_the_example_case_page_and_its_files_do_not_call_it_a_demonstration` |
| Log y puerta completa | `docs/logs/T-017_20261215-0238.md` §5: rojo con 25 fallos en `3a86318`; puerta completa con `CEDIAL_EXIGEIX_PYODIDE=1` sobre `ad6c3bd`, 547 pruebas OK, cobertura 95,0 %, código 0. Fila del informe: `docs/generada/incrementos/I01/informe_tests.md:138` @ `89078e0` |
| Despliegue y operación | `PENDING`, como el resto de RF-024 |

Con `T-017`, el último cambio de código ya no es `a077c62` sino `ad6c3bd`, con 547 pruebas; los «546 pruebas» de §1 son de la batería de `T-016`.

## Nota de la segunda ejecución (sobre `89078e0`)

Esta ejecución no regenera la matriz: actualiza la nota de `T-017` (ya en revisión, con su log), añade `T-017` a las filas de RF-024 y HU-007 y al apéndice A, y lista las ejecuciones posteriores a `e1a8e77`. Ninguna cambia código: el último cambio sigue siendo `ad6c3bd` (`git diff --stat ad6c3bd 89078e0` fuera de `docs/` y `tareas/` solo toca `GUIA-VALIDACIO.md`, documentación del producto, en `a972eb3`).

- **Tarea nueva en revisión:** `T-I01-10`, la revisión del incremento (`docs/generada/incrementos/I01/revision_incremento.md`, entró en `89078e0`). Propone adoptar I01 y pasar al cierre; la decisión es del responsable y no está tomada.
- **Despliegue y operación:** siguen vacíos en todas las filas por el mismo motivo (no hay despliegue, CI ni Pull Request).

Logs añadidos después de `e1a8e77`, con el commit que los añadió (`git log --diff-filter=A e1a8e77..89078e0 -- docs/logs/`):

| Commit | Log |
|---|---|
| `b5193c8` | `docs/logs/T-F09-06_20261215-0217.md` |
| `89772cc` | `docs/logs/T-F06-07_20261215-0229.md` |
| `cb8f2fa` | `docs/logs/T-017_20261215-0238.md` |
| `34badd5` | `docs/logs/T-F03-01_20261215-0239.md` |
| `c383c28` | `docs/logs/T-I01-05_20261215-0239.md` |
| `c0759c1` | `docs/logs/T-I01-06_20261215-0239.md` |
| `1e9e8da` | `docs/logs/T-F08-05_20261215-0240.md` |
| `a972eb3` | `docs/logs/T-015_20261215-0243.md` |
| `8055b76` | `docs/logs/T-I01-02_20261215-0244.md` |
| `e6c6642` | `docs/logs/T-I01-03_20261215-0244.md` |
| `c04ec0a` | `docs/logs/T-I01-04_20261215-0231.md` |
| `be63c13` | `docs/logs/T-I01-09_20261215-0234.md` |
| `c8d25fc` | `docs/logs/T-F05-03_20261215-0245.md` |
| `595167c` | `docs/logs/T-I01-06_20261215-0248.md` |
| `49592b9` | `docs/logs/T-F08-01_20261215-0251.md` |
| `dcd9d42` | `docs/logs/T-F08-04_20261215-0251.md` |
| `0270137` | `docs/logs/T-F08-04_20261215-0253.md` |
| `89078e0` | `docs/logs/T-I01-10_20261215-0255.md` |

## Apéndice A. Tareas de código: rojo → verde y revisión

Una fila por tarea de código de I01 y por la base `T-F04-03`. «Rojo real» y las salvedades son las del informe de tests del incremento, §5.1 (`docs/generada/incrementos/I01/informe_tests.md:117`).

| Tarea | Estado | ROJO | VERDE | Otros commits de código | Entró en revisión | Último log | Fila del informe §5.1 |
|---|---|---|---|---|---|---|---|
| `T-F04-03` | revision | `73e21de`, `b6fe1ce` | `e697edf` | — | `615ba9b` | `docs/logs/T-F04-03_20261214-2149.md` | — |
| `T-001` | revision | `c5676e1` | `77d3cf3` | — | `7fc78e7` | `docs/logs/T-001_20261214-2257.md` | `docs/generada/incrementos/I01/informe_tests.md:121` |
| `T-002` | revision | `b1fc5e9` | `9bdff5a` | — | `ec0115f` | `docs/logs/T-002_20261214-2257.md` | `docs/generada/incrementos/I01/informe_tests.md:122` |
| `T-003` | revision | `32c80e5`, `18c153e` | `552385d`, `645d45e` | — | `1ecf8ed` | `docs/logs/T-003_20261214-2257.md` | `docs/generada/incrementos/I01/informe_tests.md:123` |
| `T-004` | revision | `b49fd32` | `7b63a07` | — | `5c9c498` | `docs/logs/T-004_20261214-2333.md` | `docs/generada/incrementos/I01/informe_tests.md:124` |
| `T-005` | revision | `68103c6`, `b3c48fa` | `dc402cd`, `39e4636` | — | `f2046f5` | `docs/logs/T-005_20261214-2346.md` | `docs/generada/incrementos/I01/informe_tests.md:125` |
| `T-006` | revision | `a1461b6` | `c67b045` | — | `701b241` | `docs/logs/T-006_20261214-2315.md` | `docs/generada/incrementos/I01/informe_tests.md:126` |
| `T-007` | revision | `22e91a9` | `b70896c` | — | `1b599be` | `docs/logs/T-007_20261214-2332.md` | `docs/generada/incrementos/I01/informe_tests.md:127` |
| `T-008` | revision | — | — | `2b15109` | `d2aeba8` | `docs/logs/T-008_20261214-2258.md` | `docs/generada/incrementos/I01/informe_tests.md:128` |
| `T-009` | revision | `334b08e` | `037db92` | — | `0b6f481` | `docs/logs/T-009_20261214-2257.md` | `docs/generada/incrementos/I01/informe_tests.md:129` |
| `T-010` | revision | `e560ac7` | `a415f0d` | — | `1870b82` | `docs/logs/T-010_20261214-2337.md` | `docs/generada/incrementos/I01/informe_tests.md:130` |
| `T-011` | revision | `e42b1b0` | `9efc532` | — | `abe2784` | `docs/logs/T-011_20261214-2318.md` | `docs/generada/incrementos/I01/informe_tests.md:131` |
| `T-012` | revision | `916ce60` | `7f20de0` | — | `ac79b53` | `docs/logs/T-012_20261214-2359.md` | `docs/generada/incrementos/I01/informe_tests.md:132` |
| `T-013` | revision | `fc1e5fa` | `f75e6c3` | — | `613b803` | `docs/logs/T-013_20261214-2345.md` | `docs/generada/incrementos/I01/informe_tests.md:133` |
| `T-014` | revision | `8ee2b73` | `5d5d973` | — | `521a045` | `docs/logs/T-014_20261215-0023.md` | `docs/generada/incrementos/I01/informe_tests.md:134` |
| `T-015` | revision | — | — | — | `cfb7982` | `docs/logs/T-015_20261215-0146.md` | `docs/generada/incrementos/I01/informe_tests.md:135` |
| `T-016` | revision | `908cf97` | `a077c62` | — | `6ffd07e` | `docs/logs/T-016_20261215-0158.md` | `docs/generada/incrementos/I01/informe_tests.md:136` |
| `T-017` | revision | `3a86318` | `ad6c3bd` | — | `cb8f2fa` | `docs/logs/T-017_20261215-0238.md` | `docs/generada/incrementos/I01/informe_tests.md:138` (@ `89078e0`) |

`T-008` no tiene commit de código ni rojo (pruebas de caracterización); `T-015` no tiene rojo ni verde (solo documentación del producto); `T-007` mide, no falla. `Q-055` pregunta si eso se acepta. Los commits de rojo y de verde de `T-001` … `T-003` son anteriores al mapa, a la apertura de I01 y a la auditoría de diseño y plan (`Q-027`).

## Apéndice B. Tareas de proceso y de fase que aparecen en las filas

| Tarea | Carpeta | Último commit | Último log | Documento que produce |
|---|---|---|---|---|
| `T-F04-02` | revision | `e77f15f` | `docs/logs/T-F04-02_20261214-2136.md` | configuración de calidad |
| `T-F04-04` | revision | `eb078a3` | `docs/logs/T-F04-04_20261214-2154.md` | `.github/workflows/` |
| `T-F05-01` | revision | `4051fdb` | `docs/logs/T-F05-01_20261215-0030.md` | limpieza |
| `T-F05-02` | revision | `5c089f8` | `docs/logs/T-F05-02_20261215-0030.md` | simplificación |
| `T-F06-01` | revision | `3e10a04` | `docs/logs/T-F06-01_20261215-0144.md` | `docs/generada/matriz_trazabilidad_tests.md` |
| `T-F06-02` | revision | `337288c` | `docs/logs/T-F06-02_20261215-0149.md` | `docs/generada/informe_calidad.md` |
| `T-F06-04` | revision | `423a729` | `docs/logs/T-F06-04_20261215-0110.md` | `docs/generada/informe_rendimiento.md` |
| `T-F06-05` | revision | `f972788` | `docs/logs/T-F06-05_20261215-0046.md` | `docs/generada/informe_accesibilidad_compatibilidad.md` |
| `T-F06-06` | pendientes | `9847036` | `docs/logs/T-F06-06_20261215-0145.md` | `docs/generada/informe_uat.md` (plan) |
| `T-F06-07` | revision | `a7dee0e` | `docs/logs/T-F06-07_20261215-0131.md` | `docs/auditorias/T-F06-07.md` |
| `T-F07-01` | revision | `1b09870` | `docs/logs/T-F07-01_20261215-0128.md` | `docs/generada/revision_seguridad.md` |
| `T-F07-02` | revision | `76046e9` | `docs/logs/T-F07-02_20261215-0213.md` | `docs/generada/informe_escaneos.md` |
| `T-F07-04` | revision | `b3afad9` | `docs/logs/T-F07-04_20261215-0133.md` | `docs/generada/revision_uso_ia.md` |
| `T-F07-05` | pendientes | `6f70582` | `docs/logs/T-F07-05_20261215-0213.md` | (sin ejecutar) |
| `T-F07-07` | revision | `e1a8e77` | `docs/logs/T-F07-07_20261215-0205.md` | `docs/auditorias/T-F07-07.md` |
| `T-F08-03` | revision | `a1e99d7` | `docs/logs/T-F08-03_20261215-0210.md` | `docs/generada/observabilidad/` |
| `T-F09-01` | revision | `41b1040` | `docs/logs/T-F09-01_20261214-2349.md` | `.github/workflows/desplegament.yml` |
| `T-F09-04` | revision | `f1b3635` | `docs/logs/T-F09-04_20261215-0044.md` | `docs/generada/backups_y_restauracion.md` |
| `T-F09-05` | revision | `747674a` | `docs/logs/T-F09-05_20261215-0117.md` | `docs/generada/evidencia_staging.md` |
| `T-F09-06` | pendientes | — | — | (sin ejecutar) |
| `T-F10-03` | revision | `e3f9d58` | `docs/logs/T-F10-03_20261215-0119.md` | `docs/generada/operacion_continua.md` |
| `T-F10-04` | revision | `7ccbd53` | `docs/logs/T-F10-04_20261215-0204.md` | `docs/auditorias/T-F10-04.md` |
| `T-F11-01` | pendientes | — | — | este documento |
| `T-I01-06` | revision | `1a575a6` | `docs/logs/T-I01-06_20261215-0200.md` | `docs/generada/incrementos/I01/informe_tests.md` |
| `T-I01-09` | revision | `081190e` | `docs/logs/T-I01-09_20261215-0141.md` | `docs/auditorias/T-I01-09.md` |

**Revisión humana (documento n.º 41).** Ninguna decisión del responsable consta: en 66 de las 66 tareas de `tareas/revision/` la tabla «Revisión del responsable técnico» de su fichero está vacía, y `tareas/terminadas/` no tiene ninguna.

## Apéndice C. Origen de los ficheros de pruebas citados

Primer commit que contiene cada fichero y último que lo cambió (`git log` @ `e1a8e77`).

| Fichero | Origen | Último cambio |
|---|---|---|
| `tests/performance/carrega.py` | `22e91a9` | `b70896c` |
| `tests/test_accessibilitat.py` | `a1461b6` | `916ce60` |
| `tests/test_auditoria.py` | `b1fc5e9` | `b1fc5e9` |
| `tests/test_cli.py` | `5ecd316` | `e77f15f` |
| `tests/test_copia.py` | `b49fd32` | `b49fd32` |
| `tests/test_desplegament.py` | `646882d` | `e560ac7` |
| `tests/test_escapament_html.py` | `95d8400` | `e77f15f` |
| `tests/test_exemples.py` | `b702451` | `e77f15f` |
| `tests/test_expedient_navegador.py` | `f9b98f9` | `e77f15f` |
| `tests/test_formulari.py` | `e475ceb` | `bf4b3a3` |
| `tests/test_formulari_respostes.py` | `4855c34` | `e77f15f` |
| `tests/test_fum.py` | `68103c6` | `68103c6` |
| `tests/test_limits.py` | `32c80e5` | `fc1e5fa` |
| `tests/test_m00.py` | `e475ceb` | `e77f15f` |
| `tests/test_m01.py` | `e475ceb` | `e77f15f` |
| `tests/test_m02.py` | `e475ceb` | `e77f15f` |
| `tests/test_m03.py` | `e475ceb` | `e77f15f` |
| `tests/test_m04.py` | `e475ceb` | `e77f15f` |
| `tests/test_m05.py` | `e475ceb` | `e77f15f` |
| `tests/test_m06.py` | `e475ceb` | `e77f15f` |
| `tests/test_m07.py` | `e475ceb` | `e77f15f` |
| `tests/test_m08.py` | `e475ceb` | `e77f15f` |
| `tests/test_m09.py` | `e475ceb` | `e77f15f` |
| `tests/test_m10.py` | `e475ceb` | `e77f15f` |
| `tests/test_m11.py` | `e475ceb` | `72eb708` |
| `tests/test_m12.py` | `e475ceb` | `72eb708` |
| `tests/test_m13.py` | `e475ceb` | `e77f15f` |
| `tests/test_m14.py` | `e475ceb` | `e77f15f` |
| `tests/test_m15.py` | `e475ceb` | `e77f15f` |
| `tests/test_m16.py` | `e475ceb` | `e77f15f` |
| `tests/test_m17.py` | `e475ceb` | `e77f15f` |
| `tests/test_m18.py` | `e475ceb` | `e77f15f` |
| `tests/test_metriques.py` | `c5676e1` | `552385d` |
| `tests/test_motor_navegador.py` | `f9b98f9` | `8ee2b73` |
| `tests/test_observabilitat.py` | `73e21de` | `72eb708` |
| `tests/test_pipeline.py` | `4de2ff5` | `e77f15f` |
| `tests/test_portal.py` | `4de2ff5` | `908cf97` |
| `tests/test_qualitat.py` | `e560ac7` | `e560ac7` |
| `tests/test_revisor_actors.py` | `e475ceb` | `e77f15f` |
| `tests/test_revisor_exportacions.py` | `4855c34` | `e77f15f` |
| `tests/test_sbom.py` | `e560ac7` | `e560ac7` |
| `tests/test_workflows.py` | `c67f7c8` | `b83313e` |

## 9. Comprobaciones

Dos guiones de solo lectura, en la carpeta de trabajo fuera del repositorio: `genera_trazabilidad.py` escribe este documento y `verifica_citas.py` lo vuelve a leer desde cero, sin reutilizar nada del generador. Los dos leen el commit `e1a8e77` con `git show`, `git log` y `git cat-file`.

| Comprobación | Resultado |
|---|---|
| Citas `ruta:líneas` (el fichero existe en el commit y las líneas caben en él) | 295 comprobadas, 0 fallan |
| Pruebas citadas con su nombre (la línea citada es el `def` de ese nombre) | 144 comprobadas, 0 fallan |
| Rutas de fichero citadas sin líneas (existen en el commit) | 136 comprobadas, 0 fallan |
| Commits citados (`git cat-file -e`) | 96 comprobados, 0 fallan |
| Preguntas `Q-nnn` citadas (existen en `docs/PREGUNTAS.md` o en el resumen) | 24 comprobadas, 0 fallan |
| Tareas `T-…` citadas (tienen fichero en `tareas/`) | 44 comprobadas, 0 fallan |
| Requisitos del resumen con fila en este documento | 108 de 108 |

Pruebas leídas en el commit: 546 en 46 ficheros (la batería de `T-016` ejecutó 546).

