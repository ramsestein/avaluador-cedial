# Registro de defectos e informe de regresión — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 53
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Alcance y fuentes

Este registro no inventa defectos: recoge solo los que constan en fuentes verificables.

- **Pull requests** n.º 1, 2 y 3 del repositorio: título, descripción, commits y estado, leídos con `gh pr view <n> -R ailabclinic/avaluador-cedial --json title,body,commits,state,mergedAt`. Se citan como «GitHub, PR #n, consultado el 2026-12-06».
- **Mensajes de commit**, leídos con `git log` en el clon local (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0). Se citan por su hash corto.
- **Código y tests del commit `4de2ff5`**, para comprobar si el defecto sigue presente y qué test lo cubre.
- **Regresión:** la ejecución completa de la batería en este commit (§7).

Lo que el repositorio no tiene y condiciona este registro:

- Gestor de incidencias o registro de defectos propio: No encontrado en el código ni en specs. El repositorio tiene las *issues* desactivadas y ninguna de las tres PR enlaza una (GitHub, API del repositorio, consultado el 2026-12-06).
- Escala de severidad: No encontrado en el código ni en specs. La de §2 es de quien redacta.
- Identificadores de requisito (RF) a los que asociar cada defecto: No encontrado en el código ni en specs.
- Tareas de corrección de Kodex: No encontrado en el código ni en specs. En su lugar se indica el commit y la PR.

**Estado de las PR** (GitHub, PR #1, PR #2 y PR #3, consultado el 2026-12-06): la n.º 1 y la n.º 2 están fusionadas en `main` (2026-12-05); la n.º 3 está **abierta**. Por tanto, lo corregido en la PR n.º 3 existe en la rama `feat/portal-web` y **no** en `main`.

## 2. Escala de severidad usada

| Nivel | Criterio |
|---|---|
| Crítica | Produce sin aviso un resultado de gobernanza o una declaración falsos, o permite alterar lo que se exporta como verificado. |
| Alta | Impide usar un componente en una plataforma soportada, o hace que una exportación presentada como correcta sea rechazada por el motor o lleve datos equivocados. |
| Media | Degradación con solución manual; ejemplos o documentos que fallan o no son reproducibles; trazabilidad incompleta. |
| Baja | Etiquetas, textos, ejemplos o configuración sin efecto sobre los resultados. |

Atenuante común a todos: el motor se declara prototipo no aprobado y marca cada resultado como no habilitado para dictámenes (`motor_cedial/m05.py:295-296`, `README.md:38`).

## 3. Resumen

| Grupo | Número | IDs |
|---|---:|---|
| **Abiertos** en `4de2ff5` | **7** | DEF-031 a DEF-037 |
| Corregidos e integrados en `main` | 13 | DEF-001 a DEF-013 |
| Corregidos solo en la rama `feat/portal-web` (PR n.º 3 abierta) | 17 | DEF-014 a DEF-030 |
| **Total registrado** | **37** | |

| Severidad | Abiertos | Corregidos en `main` | Corregidos solo en la rama |
|---|---:|---:|---:|
| Crítica | 0 | 3 (DEF-006, DEF-008, DEF-009) | 1 (DEF-014) |
| Alta | 2 (DEF-031, DEF-037) | 4 | 9 |
| Media | 4 | 2 | 6 |
| Baja | 1 | 4 | 1 |

**Lectura respecto a `main`:** los 17 de la última columna, incluido el crítico DEF-014 y nueve altos, siguen sin corregir en la rama principal hasta que la PR n.º 3 se fusione.

## 4. Defectos ABIERTOS

Ninguno tiene corrección en el repositorio. La columna «Tipo» distingue un defecto de software de una carencia funcional o de una decisión pendiente, porque las PR los listan juntos como «Pendent».

| ID | Descripción | Tipo | Componente | Severidad y motivo | Cómo se detectó | Estado en `4de2ff5` | Test |
|---|---|---|---|---|---|---|---|
| DEF-031 | El hecho `mateixa_unitat` es una sola fila en el revisor para las preguntas de M07, M09, M10, M11, M12 y M13: declaraciones distintas «queden en un únic valor». | Defecto | Formulario y revisor | **Alta**: un único valor alimenta la entrada de seis módulos. Atenúa que el revisor debe verificar cada hecho. | Revisión del circuito en navegador; es el único de los 24 defectos que la PR da por no resuelto (GitHub, PR #3, consultado el 2026-12-06). | Abierto. Seis preguntas comparten la clave: `formulari/index.html:214`, `formulari/index.html:243`, `formulari/index.html:261`, `formulari/index.html:275`, `formulari/index.html:281`, `formulari/index.html:287`; el revisor la repite por módulo en `revisor/index.html:130-134`. | No encontrado en el código ni en specs. |
| DEF-032 | Ninguna herramienta monta las entradas a partir de M06: hay que incorporar a mano la entrada del módulo anterior y la huella de su resultado. | Carencia funcional | Revisor y pipeline | **Media**: paso manual propenso a error, con solución conocida. | Declarado como «Pendent» (GitHub, PR #3, consultado el 2026-12-06). | Abierto. Solo lo hace un script de demostración (`portal/expedient_demo.py:104-116`); el pipeline indica qué falta pero no lo construye (`tests/test_pipeline.py:96-103`). | No aplica (no hay función que probar). |
| DEF-033 | El formulario de ejemplo está desactualizado: cuatro respuestas de texto libre corresponden a preguntas que ahora son cerradas, y el cribado M06-Q12 ya no lo declara el peticionario. | Defecto (datos de ejemplo) | Ejemplos | **Baja**: afecta a un ejemplo sintético; el formulario avisa al importarlo. | Declarado como «Pendent» (GitHub, PR #3, consultado el 2026-12-06). | Abierto. Las cinco claves siguen en el ejemplo: `exemples/formulari-peticionari-complet-sintetic.json:150`, `exemples/formulari-peticionari-complet-sintetic.json:475`, `exemples/formulari-peticionari-complet-sintetic.json:507`, `exemples/formulari-peticionari-complet-sintetic.json:543`, `exemples/formulari-peticionari-complet-sintetic.json:599`. | El aviso de importación sí se prueba (`tests/test_formulari_respostes.py:114-117`); el ejemplo en sí no se corrige. |
| DEF-034 | Los scripts `build_*_dictamen.py` dependen de rutas de la máquina del autor y de la caché de un conector externo. | Defecto | Scripts de la raíz | **Media**: no son ejecutables en otra máquina ni reproducibles; fuera del motor y del CI. | Declarado «Fora d’abast (queden pendents)» (GitHub, PR #1, consultado el 2026-12-06). | Abierto. Rutas absolutas en `build_patient_discovery_dictamen.py:14`, `build_patient_discovery_dictamen.py:18`, `build_veuclin_cat_dictamen.py:13` y `build_veuclin_cat_dictamen.py:16`. | No encontrado en el código ni en specs (ningún test los importa). |
| DEF-035 | El código cita las políticas P-M10-001, P-M11-001 y P-M12-001, pero esos documentos no existen en `disseny/decisions/`. | Defecto de trazabilidad | Motor M10–M12 | **Media**: los resultados declaran una política sin documento que la respalde. | Declarado «Fora d’abast (queden pendents)» (GitHub, PR #1, consultado el 2026-12-06). | Abierto. Citas en `motor_cedial/m10.py:57`, `motor_cedial/m11.py:176` y `motor_cedial/m12.py:171`; `ls disseny/decisions` no lista ningún fichero con esos identificadores (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0). | No encontrado en el código ni en specs. |
| DEF-036 | La interpretación de M11 para los productos *in house* no está documentada como decisión. | Decisión pendiente | Motor M11 | **Media**: criterio regulatorio aplicado sin registro de decisión. | Declarado «Fora d’abast (queden pendents)» (GitHub, PR #1, consultado el 2026-12-06). | Abierto según la PR. No verificado de forma independiente más allá de la ausencia de P-M11-001 (DEF-035). | No encontrado en el código ni en specs. |
| DEF-037 | La política P-M06-003 deriva automáticamente como no aplicables las reglas 1–10, 12, 14 y 16–21, incluidas las 9 y 10, que el mismo documento marca pendientes de validación experta. | Decisión pendiente | Motor M06 | **Alta**: puede afectar a la clase propuesta; atenúa que las filas se marcan como derivadas y no verificadas. | Declarado «Fora d’abast (queden pendents)» (GitHub, PR #1, consultado el 2026-12-06). | Abierto. La derivación está en `disseny/decisions/P-M06-003-cribratge-derivat.md:13` y la validación pendiente en `disseny/decisions/P-M06-003-cribratge-derivat.md:29-31`. | No aplica hasta que haya decisión. |

**Defectos críticos abiertos en `4de2ff5`: ninguno, según la escala de §2.** DEF-031 y DEF-037 son de severidad alta y tocan la corrección regulatoria del resultado; requieren una decisión explícita antes de cualquier uso que no sea de prototipo. **En `main` sí queda un defecto crítico sin corregir, DEF-014** (§6), porque su arreglo está en una PR abierta.

## 5. Defectos corregidos e integrados en `main`

Detección de DEF-001 a DEF-010: «una revisió del repositori» y la ejecución de la batería en un clon de Windows (GitHub, PR #1, consultado el 2026-12-06). Detección de DEF-012 y DEF-013: «En executar un expedient sintètic complet M00–M18 amb la CLI» (GitHub, PR #2, consultado el 2026-12-06).

| ID | Descripción | Componente | Severidad y motivo | Corregido en | Test que lo cubre |
|---|---|---|---|---|---|
| DEF-001 | En Windows, Git convertía los ficheros a CRLF, cambiaban las huellas SHA-256 de los paquetes y el motor se detenía con «El paquet ha canviat». | Motor (paquetes) | **Alta**: motor inutilizable en Windows. La PR cifra el efecto en 7 fallos y 351 errores contando subtests; el commit, en 154 errores de test. | `b702451`, PR n.º 1. Arreglo: `.gitattributes:1-3`. | La batería entera en ejecutores Windows (`.github/workflows/tests.yml:18-19`, `.github/workflows/tests.yml:24`); detección de cambios en `tests/test_m05.py:142-153`. |
| DEF-002 | Las lecturas sin `encoding` usaban cp1252 en Windows y aparecían errores como `KeyError: 'traça'`. | Motor y CLI | **Alta**: mismo efecto que DEF-001. | `b702451`, PR n.º 1. Lecturas y escrituras con UTF-8: `motor_cedial/m05.py:107`, `motor_cedial/__main__.py:69-71`, `motor_cedial/__main__.py:80`. | La batería en Windows (`.github/workflows/tests.yml:24`, `.github/workflows/tests.yml:26`). Test específico: No encontrado en el código ni en specs. |
| DEF-003 | Los cinco ejemplos de M07 fallaban con «Empremta M06 diferent del resultat recalculat» y las salidas M06 publicadas eran anteriores a P-M06-003. | Ejemplos y salidas | **Media**: ejemplos documentados que no se ejecutaban. | `b702451`, PR n.º 1. | `tests/test_exemples.py:11-19` y `tests/test_exemples.py:25-30`. |
| DEF-004 | `exemples/M05/plantilla-pendent.json` declaraba `schema_version` «1.0» y el motor la rechazaba. | Ejemplos | **Baja**: una plantilla de ejemplo. | `b702451`, PR n.º 1. | `tests/test_exemples.py:11-19`. |
| DEF-005 | Los informes M05 enlazaban rutas absolutas de la máquina del autor. | Motor M05 (informe) | **Media**: salidas no reproducibles y con datos del entorno. | `b702451`, PR n.º 1. | `tests/test_exemples.py:32-36`. |
| DEF-006 | M14 devolvía `resolt`, sin bloqueo y con la matriz de obligaciones vacía, si la entrada declaraba el paquete como `aprovat`. | Motor M14 | **Crítica**: una puerta de gobernanza se abría con una autodeclaración. | `5ffe580`, PR n.º 1. Arreglo: `motor_cedial/m14.py:32-43`. | `tests/test_m14.py:25-32`, `tests/test_m14.py:34-43`. |
| DEF-007 | M15 no recalculaba M14 y la entrada podía añadir obligaciones. | Motor M15 | **Alta**: el antecedente no se comprobaba. | `5ffe580`, PR n.º 1. Arreglo: `motor_cedial/m15.py:94-95`. | `tests/test_m15.py:33-41`. |
| DEF-008 | M16 aceptaba un resultado M15 «conforme» escrito a mano y una política y una plantilla autodeclaradas como aprobadas. | Motor M16 | **Crítica**: permitía preparar una propuesta sobre datos no comprobados. | `5ffe580`, PR n.º 1. Arreglo: `motor_cedial/m16.py:40-41`, `motor_cedial/m16.py:47-48`. | `tests/test_m16.py:35-50`. |
| DEF-009 | XSS en el revisor: valores del JSON cargado se insertaban sin escapar en `innerHTML`; un JSON manipulado «podia executar codi a la pàgina del revisor i alterar el que s’exporta com a verificat» (commit `95d8400`). | Revisor | **Crítica**: seguridad; afecta a lo exportado como verificado. | `95d8400`, PR n.º 1. Los valores pasan por la función de escape de `revisor/index.html:237`. | `tests/test_escapament_html.py:52-55`. |
| DEF-010 | XSS en el pipeline: el módulo, el estado, el expediente y los módulos siguientes se insertaban sin escapar. | Pipeline | **Alta**: seguridad; la página no exporta datos verificados. | `95d8400`, PR n.º 1. Función de escape en `pipeline/index.html:35`. | `tests/test_escapament_html.py:57-60`. |
| DEF-011 | La combinación Python 3.9 en `ubuntu-latest` fallaba antes de ejecutar ningún test. | CI | **Baja**: configuración de CI; introducido en `b350c8d` y corregido en la misma PR. Detectado por la ejecución fallida del CI sobre `b350c8d` (GitHub, API de Actions del repositorio, consultado el 2026-12-06). | `19b09bd`, PR n.º 1. Arreglo: `.github/workflows/tests.yml:20-25`. | El propio CI (verde sobre `19b09bd`). |
| DEF-012 | El resumen por consola de la CLI etiquetaba M00–M04 como «AI Act». | CLI | **Baja**: etiqueta. | `9f1aed7`, PR n.º 2. La etiqueta está hoy en `motor_cedial/__main__.py:64-66`. | No encontrado en el código ni en specs (ningún test comprueba «base comuna»). |
| DEF-013 | Los límites de M07 decían «M04 encara no és executable». | Motor M07 (texto) | **Baja**: texto desactualizado. | `9f1aed7`, PR n.º 2. Arreglo: `motor_cedial/m07.py:187`. | Sin test del texto; `tests/test_exemples.py:25-30` solo garantiza que las salidas publicadas coinciden con el motor. |

Nota: la PR n.º 1 listaba como pendiente que el pipeline solo reconocía el esquema «1.0» de M05; se corrige en la PR n.º 3 y figura abajo como DEF-027.

## 6. Defectos corregidos solo en la rama `feat/portal-web` (PR n.º 3, abierta)

Todos se corrigen en el commit `4855c34`. **Su arreglo no está en `main`** mientras la PR no se fusione. Detección común: revisión del circuito formulario → revisor → motor → pipeline «en un navegador real», pasando cada exportación por el motor (GitHub, PR #3, consultado el 2026-12-06; commit `4855c34`).

| ID | Descripción | Componente | Severidad y motivo | Test que lo cubre |
|---|---|---|---|---|
| DEF-014 | Una pregunta cerrada sin respuesta se exportaba con la primera opción: un formulario en blanco declaraba 62 respuestas, 57 de ellas «si». | Formulario | **Crítica**: declaraciones que nadie hizo. Riesgo residual declarado: «Els esborranys i JSON generats abans d’aquest canvi poden contenir respostes que ningú no va marcar». | `tests/test_formulari_respostes.py:95-98`; comportamiento documentado en `MANUAL-CEDIAL.md:293`. |
| DEF-015 | Importar un expediente lo mezclaba con el que había. | Formulario | **Alta**: datos de dos expedientes mezclados. | `tests/test_formulari_respostes.py:114-121`. |
| DEF-016 | Respuestas de preguntas condicionales ocultas: unas se exportaban y otras se perdían. | Formulario | **Media**: inconsistencia en el borrador. | `tests/test_formulari_respostes.py:106-112`. |
| DEF-017 | La exportación M05 exigía datos de un dispositivo inexistente. | Revisor | **Alta**: exportación imposible. | `tests/test_revisor_exportacions.py:128-144`. |
| DEF-018 | Las declaraciones de texto libre bloqueaban las exportaciones. | Revisor | **Media**. | `tests/test_revisor_exportacions.py:125-126`. |
| DEF-019 | Los hechos que el peticionario dejaba en blanco no tenían fila de revisión. | Revisor | **Media**. | `tests/test_revisor_exportacions.py:146-150`. |
| DEF-020 | La exportación M06 decía «exportat» y el motor la rechazaba tras guardar y recargar, o con hechos pendientes. | Revisor | **Alta**: exportación rechazada por el motor. | `tests/test_revisor_exportacions.py:152-162`. |
| DEF-021 | La exportación M04 no validaba la lista de evidencias y el motor la rechazaba. | Revisor | **Alta**. | `tests/test_revisor_exportacions.py:192-195`. |
| DEF-022 | Los metadatos de revisión de un hecho cargado no se conservaban y la fecha de evaluación podía quedar antes de la última revisión, que el motor rechaza. | Revisor | **Alta**. | `tests/test_revisor_exportacions.py:171-183`. |
| DEF-023 | El cribado M06 no se recalculaba al cambiar los hechos, y una derivación automática se convertía en excepción al recargar. | Revisor | **Alta**: el cribado exportado no seguía los hechos. | `tests/test_revisor_exportacions.py:164-169`. |
| DEF-024 | La comparación de identidad (M06-Q01) no se guardaba. | Revisor | **Media**. | No encontrado en el código ni en specs. |
| DEF-025 | Un fichero que fallaba a medio cargar dejaba mezclados dos expedientes; no se podía volver a elegir el mismo fichero. | Revisor | **Alta**: sesión corrupta. | `tests/test_revisor_exportacions.py:185-190`. |
| DEF-026 | Error al marcar una excepción en la matriz. | Revisor | **Media**. | Sin test añadido con el arreglo; la matriz con excepciones se ejercita en `tests/test_formulari_revisor.py:172-190`, anterior a él. |
| DEF-027 | El pipeline no reconocía la entrada M05 (esquema «2.0») que exporta el revisor. | Pipeline | **Alta**: el circuito se cortaba. | `tests/test_pipeline.py:68-75`. |
| DEF-028 | El pipeline proponía pasos con resultados no resueltos o fuera de alcance. | Pipeline | **Alta**: pasos falsos. | `tests/test_pipeline.py:77-94`. |
| DEF-029 | El pipeline presentaba como entrada del motor el formulario y los registros del revisor, y no entrecomillaba los nombres de fichero con espacios. | Pipeline | **Media**. | `tests/test_pipeline.py:105-113`. |
| DEF-030 | El pipeline no decía qué antecedentes debe incorporar la entrada del módulo siguiente. | Pipeline | **Baja**: carencia informativa. | `tests/test_pipeline.py:96-103`. |

**Correspondencia con «24 defectes».** La PR afirma que «23 dels 24 defectes trobats ja no es reprodueixen» sin numerarlos (GitHub, PR #3, consultado el 2026-12-06). Aquí se individualizan 18 a partir de las viñetas del commit `4855c34` (17 corregidos y DEF-031 abierto). La lista completa de los 24: No encontrado en el código ni en specs.

**Cambios del mismo ámbito no registrados como defecto**, porque la fuente no describe un fallo sino una mejora: la CLI muestra la huella del resultado (commit `5ecd316`; test en `tests/test_cli.py:21-37`), el botón para vaciar el formulario y la fecha local por defecto, y los mensajes de exportación junto a los botones (commit `4855c34`).

**Riesgos declarados que no son defectos** (GitHub, PR #3, consultado el 2026-12-06): un sitio de GitHub Pages es público aunque el repositorio sea privado, y el formulario de ejemplo sitúa el piloto en un hospital real (`portal/README.md:21-22`); la publicación real en GitHub Pages figura como «No verificat».

## 7. Informe de regresión

Regresión ejecutada sobre el commit candidato `4de2ff5`:

```sh
python -m unittest discover -s tests -v
```

| Métrica | Valor |
|---|---|
| Tests ejecutados | 195 |
| Pasados / fallidos / errores / omitidos | 195 / 0 / 0 / 0 |
| Duración | 94,323 s |
| Resultado | `OK` |

Fuente: ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0. La salida completa se guardó fuera del repositorio (`<tmp>/agente-calidad/tests_v.txt`) y no está versionada; el desglose por fichero está en el informe de calidad (documento n.º 48–52 de la matriz, en esta misma carpeta).

Otras ejecuciones que constan:

- **CI sobre `4de2ff5`:** las cuatro combinaciones de «Proves» en `SUCCESS` (GitHub, PR #3, consultado el 2026-12-06); matriz en `.github/workflows/tests.yml:22-26`.
- **CI sobre `main` tras cada fusión:** en verde para los commits de fusión `85252f1` y `bba3021` (GitHub, API de Actions del repositorio, consultado el 2026-12-06).
- **Evolución declarada de la batería:** 147 tests antes de la PR n.º 1, 164 después (GitHub, PR #1, consultado el 2026-12-06) y 195 con la PR n.º 3, «164 anteriors + 31 nous» (GitHub, PR #3, consultado el 2026-12-06). El recuento local coincide con 195.

Lo que la regresión **no** cubre: de los 30 defectos corregidos, DEF-002, DEF-012, DEF-013, DEF-024 y DEF-026 no tienen un test específico identificado; si reaparecieran, la batería podría seguir en verde. Los tests de las herramientas HTML usan un DOM simulado, no un navegador (`tests/test_revisor_exportacions.py:3-4`).

## 8. Comparación con lo que pide Kodex

| Criterio (tarea T-F06-03, control CT-37) | Situación | Dictamen propuesto |
|---|---|---|
| Cada defecto tiene ID, severidad, RF afectado, estado y tarea de corrección | ID, severidad y estado: asignados en este documento. RF afectado y tarea de corrección: No encontrado en el código ni en specs. | `FAIL` |
| No quedan defectos críticos abiertos, o se indica explícitamente | En `4de2ff5`: ninguno crítico abierto según la escala de §2; dos altos abiertos (DEF-031, DEF-037). En `main`: un crítico (DEF-014) y nueve altos sin corregir hasta que se fusione la PR n.º 3. La escala no está aprobada por nadie. | `PENDING` |
| La regresión se ha ejecutado sobre el commit candidato y su resultado está enlazado | Ejecutada: 195 de 195. La salida en bruto no está versionada ni existe como artefacto de CI. | Ejecutada, sin formalizar; `PENDING` en la evidencia enlazada |
| Los arreglos están integrados | 13 en `main`; 17 solo en una PR abierta. | `PENDING` |

## 9. No verificado

- Que los defectos corregidos se reprodujeran antes del arreglo: no se han ejecutado las versiones anteriores; consta por las PR y los commits.
- La afirmación de que las tres herramientas se probaron «en un navegador real» y que 23 de 24 defectos ya no se reproducen (GitHub, PR #3, consultado el 2026-12-06): no hay evidencia versionada de esa prueba.
- DEF-036: solo consta por la descripción de la PR n.º 1.
- Defectos no documentados en PR ni en commits: quedan fuera de este registro por definición.
