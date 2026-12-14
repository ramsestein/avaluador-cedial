# Pruebas de aceptación de usuario (UAT) — Avaluador CEDIAL

> **Tarea:** `T-F06-06` · **Control:** CT-40 · **Documento n.º 56** de `docs/MATRIZ_DOCUMENTAL.md`.
> **Estado:** `PENDING`. **Nadie ha ejecutado la UAT.** Este documento es el plan, listo para usar, y la plantilla del acta con las casillas vacías. No contiene ningún resultado.
> **Por qué no hay resultados:** la UAT la hacen personas en el entorno de validación con datos ficticios, y ese entorno todavía no está desplegado (`docs/RESUMEN_PROYECTO.md:384`).
> **Describe:** `ramsestein/avaluador-cedial`, rama `kodex/arranque-y-cierre`, commit `0b6f481`, leído el 2026-12-14.
> **Citas:** `ruta:líneas`, leídas con `git show` en `0b6f481`. Un guion las comprobó antes de cerrar; el recuento está en el log de la tarea.
> **Todo es una propuesta**, pendiente de aprobación del responsable.

## 1. Qué falta y de quién depende

| N.º | Qué falta | Quién | Bloquea |
|---|---|---|---|
| 1 | Decidir dónde se registran las observaciones, quién las clasifica como críticas y quién anota la decisión | Responsable funcional: Q-038 (`docs/PREGUNTAS.md:37`). **Esta pregunta bloquea la tarea** | Toda la UAT |
| 2 | Desplegar el entorno de validación y verificarlo, con volumen para los datos y con contraseña | Responsable de operación, como administrador (USR-008): `T-F09-05` | Toda la UAT |
| 3 | Que la versión que se quiere probar esté en la rama que se despliega. El servicio se crea a partir de `main` (`portal/README.md:88`) y la rama de trabajo no está subida (Q-044, `docs/PREGUNTAS.md:43`) | Responsable técnico | Toda la UAT |
| 4 | Código congelado y auditado. La tarea depende de `T-F05-03`, que no está terminada | Responsable técnico | El cierre de la tarea |
| 5 | Decidir en qué navegadores se prueba: la guía promete cuatro y el resumen compromete dos | Responsable funcional: Q-041 (`docs/PREGUNTAS.md:40`) | Dar el enlace a los juristas |
| 6 | Nombrar a los participantes: al menos tres juristas externos (OKR-01.2) y fijar las fechas | Responsable funcional | Las sesiones de los juristas |
| 7 | Decidir si la tarea se cierra con la sesión del responsable funcional o espera a los tres juristas | Responsable del proyecto: `Q-088` | El cierre de CT-40 |
| 8 | Decidir dónde se guarda la lista con los nombres de los participantes: el repositorio es público | Responsable del proyecto: `Q-089` | Rellenar el acta |
| 9 | Ejecutar las sesiones, rellenar un acta por sesión y registrar las observaciones | Los participantes y quien organiza | CT-40 |
| 10 | Dar la conformidad, con nombre y fecha | Responsable funcional | CT-40 |
| 11 | Comprobar en un navegador real, con la contraseña puesta, que el motor llega a «Motor a punt.». Ver la nota que sigue | Responsable técnico: `T-014` (el aviso se confirmó en un navegador y está corregido; no se registra como pregunta) | ESC-03, ESC-04, ESC-06 y ESC-07 |

Mientras tanto, el control CT-40 sigue en `PENDING`.

**Nota a la fila 11. Leído en el código, no probado.** El hilo del motor pide sus ficheros indicando al navegador que no envíe credenciales (`motor/treballador.mjs:14`), y la página del expediente pide igual las entradas del expediente sintético (`motor/index.html:381`). Con contraseña, el servidor responde `401` a toda petición que no la lleve (`portal/serveix.py:980-981`). Si el navegador cumple lo que se le indica, el motor no llegará a cargarse en el entorno desplegado y el botón «Posa-hi l’expedient sintètic» no encontrará las entradas. Las pruebas del servidor piden los ficheros con la credencial puesta (`tests/test_desplegament.py:246`), y ninguna prueba automática usa un navegador real (`docs/specs/estrategia_testing.md:15`): el caso no está cubierto. Se comprueba en un minuto en el primer despliegue con contraseña, o en local con las dos variables puestas, siguiendo la verificación del despliegue (`portal/README.md:96`).

## 2. Qué se quiere comprobar

- **Objetivo:** que una persona sin perfil técnico puede usar la aplicación desplegada para comprobar las reglas, sin instalar nada y sin ayuda (HU-009, `docs/RESUMEN_PROYECTO.md:257`; OKR-01, `docs/RESUMEN_PROYECTO.md:96-98`).
- **Qué no se decide aquí:** si las reglas son correctas en derecho. Las reglas están pendientes de aprobación, y quien las aprueba es el CEDIAL, fuera del proyecto (`docs/RESUMEN_PROYECTO.md:69`). La UAT recoge las observaciones de los juristas; no las resuelve.
- **Por qué hace falta:** los criterios de aceptación del resumen se comprueban con pruebas automáticas y ninguno es de tipo UAT (`docs/RESUMEN_PROYECTO.md:302`). Ninguna prueba automática usa un navegador real (`docs/specs/estrategia_testing.md:15`).
- **De dónde sale este plan:** de la propuesta de la estrategia de pruebas (`docs/specs/estrategia_testing.md:112-127`) y de la guía que reciben los validadores (`GUIA-VALIDACIO.md:1-92`).

## 3. Participantes y perfiles

La aplicación no tiene cuentas: quien entra puede usar todas las páginas (`docs/RESUMEN_PROYECTO.md:121`). Los perfiles dicen qué papel hace cada persona durante la prueba.

| Perfil | Quién es | Qué prueba | Cuántos |
|---|---|---|---|
| USR-010, validador externo | Jurista que usa la aplicación desplegada con el expediente sintético (`docs/RESUMEN_PROYECTO.md:134`) | ESC-01 a ESC-07 | Al menos 3 (OKR-01.2, `docs/RESUMEN_PROYECTO.md:97`) |
| Responsable funcional | `ramsestein` (`docs/RESUMEN_PROYECTO.md:62`). Hace la primera sesión y da la conformidad (`docs/specs/estrategia_testing.md:125`) | Todos los escenarios | 1 |
| USR-001, solicitante | Usa el formulario (`docs/RESUMEN_PROYECTO.md:125`) | ESC-02. Lo puede cubrir un validador | El mismo |
| USR-002, revisor de hechos | Usa el revisor y evalúa M04, M05 y M06 (`docs/RESUMEN_PROYECTO.md:126`) | ESC-03. Lo puede cubrir un validador | El mismo |
| USR-003, responsable regulador | Lee resultados e informes y evalúa el resto de módulos (`docs/RESUMEN_PROYECTO.md:127`) | ESC-04 y ESC-05. Lo puede cubrir un validador | El mismo |
| USR-008, administrador | Tiene la cuenta de la plataforma, fija la contraseña y decide el volumen (`docs/RESUMEN_PROYECTO.md:132`) | Precondiciones, ESC-07 parte C y ESC-09 | 1 (`ramsestein`) |
| Quien organiza | Prepara la sesión, observa sin ayudar y rellena el acta | — | 1 por sesión. Propuesta: el responsable funcional |

- USR-004 a USR-007 y USR-009 no tienen un escenario propio: su uso previsto queda fuera de la aplicación desplegada, o es leer resultados, que ya cubre ESC-05 (`docs/RESUMEN_PROYECTO.md:128-131`, `:133`).
- **En el acta los participantes van con un código** (`J-01`, `J-02`…), no con su nombre: el repositorio es público (`docs/RESUMEN_PROYECTO.md:53`). Dónde se guarda la lista de nombres está por decidir (`Q-089`).

## 4. Precondiciones

Las comprueba quien organiza antes de cada sesión y las marca en el acta. Si falta una, la sesión no empieza.

| N.º | Precondición | Cómo se comprueba | Fuente |
|---|---|---|---|
| P1 | El entorno está desplegado y responde | Abrir la dirección; la página de entrada muestra el circuito y la etiqueta «Regles pendents d’aprovació» | `portal/README.md:96`; `index.html:59` |
| P2 | El motor se carga con la contraseña puesta, y se sabe qué versión está desplegada | Entrar con la credencial, abrir «Obre l’expedient» y esperar a «Motor a punt.». Anotar el commit desplegado, que da el administrador, y el texto que aparece debajo de «Motor a punt.» | `motor/index.html:232-234`; nota a la fila 11 de §1 |
| P3 | El acceso pide usuario y contraseña | Abrir la dirección en una ventana privada: debe pedirlos. El administrador los fija en la plataforma | `portal/README.md:93`, `portal/README.md:106` |
| P4 | Cada participante ha recibido el enlace, el usuario y la contraseña por un canal que no sea el repositorio | Lo confirma quien organiza. **No se escriben en el acta** | RS-03 (`docs/specs/seguridad/modelo_amenazas.md:122`) |
| P5 | Los datos se conservan entre despliegues: el servicio tiene un volumen | Lo confirma el administrador. Sin volumen, cada despliegue vacía el expediente | `portal/README.md:94`, `portal/README.md:119`; R-012 (`docs/RESUMEN_PROYECTO.md:444`) |
| P6 | Solo hay datos ficticios, y cada participante lo sabe | Leer con el participante «Abans de començar» de la guía | `GUIA-VALIDACIO.md:5-9`; S-002 (`docs/RESUMEN_PROYECTO.md:460`) |
| P7 | Nadie más usa el entorno durante la sesión. El expediente es único y compartido: lo que guarda una persona sustituye lo de otra | Sesiones por turnos, una persona cada vez. Avisar al resto | `GUIA-VALIDACIO.md:18`; `portal/README.md:122` |
| P8 | No hay ningún despliegue previsto durante la sesión. Un servicio con volumen deja de responder unos momentos al cambiar de versión | Lo confirma el administrador | `portal/README.md:119` |
| P9 | El expediente está vacío al empezar | Quien organiza pulsa «Buida les carpetes» en «Obre l’expedient» antes de que entre el participante | `motor/index.html:209`, `motor/index.html:599-604` |
| P10 | El participante tiene la guía y un navegador de los acordados | Entregar `GUIA-VALIDACIO.md`. Qué navegadores: por decidir (Q-041). El resumen compromete Chrome y Edge | RNF-007 (`docs/RESUMEN_PROYECTO.md:206`); `GUIA-VALIDACIO.md:13` |
| P11 | Está decidido dónde se anotan las observaciones | Respuesta a Q-038 | `docs/PREGUNTAS.md:37` |

## 5. Reglas de la sesión

- **Sin ayuda técnica.** El participante trabaja con la guía. Quien organiza observa y solo interviene si el participante se queda bloqueado; entonces lo anota como ayuda en el acta. Es lo que mide OKR-01.1 (`docs/RESUMEN_PROYECTO.md:96`).
- **Solo casos ficticios.** No se escribe nada que identifique a un paciente ni un expediente real (`GUIA-VALIDACIO.md:8-9`).
- **Lo que se ve se anota tal cual.** Si un mensaje no se entiende, se copia el texto que sale en pantalla.
- **Una observación, una fila.** Cada cosa que el participante echa en falta, no entiende o cree incorrecta se anota como una observación `OBS-nn` (§8).
- **Orden propuesto:** ESC-01 a ESC-07, seguidos. ESC-08 y ESC-09 los hace el responsable funcional en su sesión.
- **Al terminar:** el participante pulsa «Desa l’expedient en un fitxer» (`motor/index.html:112`) y entrega el fichero a quien organiza. Contiene las entradas evaluadas, todas ficticias (`motor/index.html:560`).

## 6. Escenarios

Los textos entre comillas angulares son los que aparecen en pantalla, en catalán. Cada escenario dice qué requisito comprueba.

### ESC-01 — Entrar y orientarse

- **Comprueba:** HU-009; RF-028; CA-028 (`docs/RESUMEN_PROYECTO.md:297`).
- **Pasos:**
  1. Abre en el navegador el enlace que te han dado.
  2. Si pide usuario y contraseña, escribe los que te han dado, con las mismas mayúsculas (`GUIA-VALIDACIO.md:15`, `GUIA-VALIDACIO.md:86`).
  3. Mira la página de entrada. Localiza las tres partes del circuito, «Formulari», «Revisió» y «Expedient i avaluació» (`index.html:89-105`), y el apartado «Expedient d’exemple» (`index.html:114-117`).
  4. Pulsa «Mostra l’expedient d’exemple» (`index.html:117`). Abre dos módulos cualesquiera y lee su informe.
- **Resultado esperado:** la aplicación se abre sin instalar nada. Arriba se lee «Regles pendents d’aprovació» (`index.html:59`). El expediente de ejemplo muestra los 19 módulos con su informe (`GUIA-VALIDACIO.md:26`).
- **Criterio de aceptación:** el participante entra y encuentra las cuatro cosas del paso 3 sin ayuda, y dice con sus palabras que los resultados no son un dictamen aprobado.

### ESC-02 — Formulario

- **Comprueba:** HU-001 (`docs/RESUMEN_PROYECTO.md:249`); RF-021; CA-021 (`docs/RESUMEN_PROYECTO.md:290`).
- **Pasos:**
  1. En la página de entrada, pulsa «Obre el formulari» (`index.html:92`).
  2. Lee el aviso «Abans de començar» (`formulari/index.html:93`).
  3. Pulsa «Carrega el formulari sintètic» (`motor/pont.js:159`): rellena el formulario con un caso ficticio.
  4. Recorre las preguntas y cambia dos respuestas a tu criterio. Anota cuáles.
  5. Pulsa «Continua al revisor →» (`motor/pont.js:157`).
- **Resultado esperado:** el formulario se rellena con el caso ficticio. Al continuar, aparece «Desant el formulari a l’expedient…» (`motor/pont.js:122`) y se abre el revisor con el formulario ya cargado, sin descargar ni cargar ningún fichero (`GUIA-VALIDACIO.md:58`).
- **Criterio de aceptación:** el participante pasa del formulario al revisor sin ayuda, y el revisor muestra las dos respuestas que cambió.

### ESC-03 — Revisor

- **Comprueba:** HU-002 (`docs/RESUMEN_PROYECTO.md:250`); RF-022; CA-022 (`docs/RESUMEN_PROYECTO.md:291`).
- **Pasos:**
  1. En el revisor, mira tres declaraciones. Para cada una, indica el valor, si está verificada, con qué evidencia y por qué (`GUIA-VALIDACIO.md:58`).
  2. En el panel «Avaluació en aquest navegador» (`motor/pont.js:208`), pulsa «Avalua M05» (`motor/pont.js:188`).
  3. Lee el mensaje que aparece y el resultado. Despliega «Informe».
  4. Pulsa «Munta l’entrada M06 amb aquest M05» (`motor/pont.js:189`) y después «Avalua M06» (`motor/pont.js:190`).
  5. Pulsa «Continua a l’expedient: mòduls següents →» (`motor/pont.js:196`).
- **Resultado esperado:** tras el paso 2, el mensaje empieza por «M05 avaluat i desat» y propone montar la entrada M06 (`motor/pont.js:271`, `motor/pont.js:307`). Si el motor no puede evaluar, el mensaje dice por qué (`motor/pont.js:259`, `motor/pont.js:267`). Tras el paso 4, primero «Entrada M06 muntada» (`motor/pont.js:343`) y después el resultado de M06. Un hecho que no se ha verificado no cuenta como verificado: el módulo puede quedar en «pendent d’informació», y eso es lo previsto (`GUIA-VALIDACIO.md:65`).
- **Criterio de aceptación:** el participante evalúa M05 y M06 sin ayuda y entiende el estado que da cada uno. Al llegar a la página del expediente, M05 y M06 ya figuran evaluados (`GUIA-VALIDACIO.md:60`).

### ESC-04 — Evaluación de los 19 módulos

- **Comprueba:** HU-008 (`docs/RESUMEN_PROYECTO.md:256`), HU-009; RF-026; CA-026 (`docs/RESUMEN_PROYECTO.md:295`); OKR-01.1; KPI-01 (`docs/RESUMEN_PROYECTO.md:107`); KPI-04 (`docs/RESUMEN_PROYECTO.md:110`).
- **Pasos:**
  1. En la página de entrada, pulsa «Obre l’expedient» (`index.html:104`). Espera a que diga «Motor a punt.» (`motor/index.html:232`). La primera vez puede tardar unos segundos (`GUIA-VALIDACIO.md:16`).
  2. Pulsa «Posa-hi l’expedient sintètic» (`motor/index.html:111`). Si pregunta si quieres sustituir las entradas que ya hay, acepta (`motor/index.html:537`).
  3. Cuando diga que cada módulo tiene su entrada (`motor/index.html:545`), mira la hora y pulsa «Avalua tots els mòduls que tenen entrada» (`motor/index.html:110`).
  4. Cuando termine, mira la hora otra vez. Lee el mensaje final y la tabla «Expedient».
- **Resultado esperado:** el mensaje final empieza por «El motor ha avaluat» y nombra los módulos (`motor/index.html:528`). En la tabla, los 19 módulos, de M00 a M18, tienen la situación «avaluat» (`motor/index.html:249`) y la columna «Carpeta» enlaza `entrada.json`, `resultat.json` e `informe.md` (`motor/index.html:280-281`).
- **Criterio de aceptación:** 19 de 19 módulos evaluados sin ayuda técnica y sin mensajes de error. Tiempo entre el paso 3 y el paso 4: 120 segundos como máximo (KPI-04). Se anotan los dos datos en el acta.

### ESC-05 — Expediente: leer un resultado

- **Comprueba:** HU-003 (`docs/RESUMEN_PROYECTO.md:251`), HU-009; RF-027; lo que la guía pide mirar (`GUIA-VALIDACIO.md:62-69`).
- **Pasos:**
  1. En la tabla «Expedient», elige tres módulos. Propuesta: M05, M06 y uno de los del AI Act, de M08 a M13.
  2. En cada uno, pulsa «Mostra» (`motor/index.html:269`) y lee el apartado «Resultat» y su «Informe» (`motor/index.html:141-149`).
  3. En cada uno, busca: la regla aplicada, los hechos usados y la fuente, con su artículo o apartado.
  4. Abre el enlace `informe.md` de la columna «Carpeta» de uno de ellos.
  5. Abre una fuente como dice la guía, añadiendo la ruta a la dirección (`GUIA-VALIDACIO.md:73-79`).
  6. Busca en la tabla un módulo que no esté resuelto y lee qué dice que falta.
- **Resultado esperado:** cada resultado dice la regla, los hechos y la fuente (`GUIA-VALIDACIO.md:64`). Un hecho desconocido no se convierte en un «no» (`GUIA-VALIDACIO.md:65`). Los estados posibles son los seis que lista la guía (`GUIA-VALIDACIO.md:69`).
- **Criterio de aceptación:** en los tres módulos el participante localiza la regla, los hechos y la fuente sin ayuda, y puede abrir la fuente. Cada cosa que no encuentre o no entienda es una observación.

### ESC-06 — Carga de una entrada propia

- **Comprueba:** HU-009 («una entrada propia», `docs/RESUMEN_PROYECTO.md:257`); RF-027; `GUIA-VALIDACIO.md:51-53`.
- **Pasos:**
  1. En la tabla «Expedient», abre el enlace `entrada.json` de M05 y guarda el fichero en tu ordenador.
  2. Ábrelo con un editor de texto, cambia el valor de un hecho y guárdalo. Anota qué has cambiado.
  3. En «Avalua un mòdul», elige M05 y, en «Puja una entrada (JSON)» (`motor/index.html:125`), elige tu fichero.
  4. Si pregunta si quieres sustituir la entrada ya evaluada, acepta (`motor/index.html:364`).
  5. Pulsa «Avalua» (`motor/index.html:135`) y lee el resultado.
  6. Mira en la tabla qué ha pasado con los módulos que dependían de M05.
  7. Sube ahora un fichero que no sea una entrada válida: por ejemplo, uno con extensión `.json` que solo contenga una frase. Pulsa «Avalua».
- **Resultado esperado:** tras el paso 3, un mensaje dice que el fichero se ha guardado en la carpeta del módulo (`motor/index.html:443`). Tras el paso 5, el resultado corresponde a la entrada nueva. Los módulos que se evaluaron con el resultado anterior quedan marcados «desfasat» hasta que se vuelven a evaluar (`motor/index.html:249`, `motor/index.html:493`; `GUIA-VALIDACIO.md:53`). Tras el paso 7, el fichero se guarda igualmente y es el motor quien lo rechaza al evaluarlo, con un mensaje y sin escribir ningún resultado (`motor/index.html:353`, `motor/index.html:487`).
- **Criterio de aceptación:** el participante consigue ver qué hace la regla con otro hecho, y entiende por qué otros módulos quedan desfasados. El rechazo del paso 7 se entiende.
- **Aviso:** una entrada propia no se regenera con el expediente sintético. Si se pierde, se pierde (Q-032, `docs/PREGUNTAS.md:31`).

### ESC-07 — Reinicio: vaciar, volver a empezar y continuidad

- **Comprueba:** RF-027; CA-027 (`docs/RESUMEN_PROYECTO.md:296`); CA-026; R-012.
- **Parte A — Continuidad al volver.** Pasos:
  1. Con el expediente evaluado, recarga la página.
  2. Cierra el navegador, ábrelo de nuevo y entra otra vez con el enlace. Si puedes, entra desde otro ordenador.
  - **Resultado esperado:** el expediente está como lo dejaste (`GUIA-VALIDACIO.md:17`).
- **Parte B — Guardar, vaciar y recuperar.** Pasos:
  1. Pulsa «Desa l’expedient en un fitxer» (`motor/index.html:112`). Se descarga un fichero.
  2. Pulsa «Buida les carpetes» (`motor/index.html:209`). Lee el aviso antes de aceptar: dice que se borra para todas las personas que usan la dirección (`motor/index.html:600-601`).
  3. Comprueba que la tabla queda vacía y que el mensaje dice «Carpetes buides.» (`motor/index.html:604`).
  4. Pulsa «Carrega un expedient desat» (`motor/index.html:113`) y elige el fichero del paso 1.
  5. Lee el mensaje final.
  - **Resultado esperado:** el motor vuelve a evaluar cada entrada del fichero y dice si los resultados coinciden con los que había (`motor/index.html:594-596`). No se da por bueno ningún resultado guardado (`motor/index.html:160`).
- **Parte C — Continuidad tras un despliegue.** La hace el administrador (USR-008) con quien organiza, no el jurista. Pasos:
  1. Con el expediente evaluado, el administrador vuelve a desplegar o reinicia el servicio.
  2. Cuando responda de nuevo, se abre «Obre l’expedient».
  - **Resultado esperado:** con volumen, el expediente sigue ahí; sin volumen, se ha vaciado (`portal/README.md:119`).
- **Criterio de aceptación:** A y B, sin ayuda y sin perder nada que el participante no haya borrado a propósito. C, el expediente se conserva. Si C falla, es un defecto del despliegue, no de la aplicación: falta el volumen (precondición P5).

### ESC-08 — Uso solo con el teclado

- **Comprueba:** RNF-006 (`docs/RESUMEN_PROYECTO.md:205`). Lo hace el responsable funcional.
- **Pasos:** repetir ESC-02, ESC-03 y ESC-04 sin tocar el ratón: tabulador para moverse, Intro o espacio para pulsar.
- **Resultado esperado y criterio de aceptación:** el circuito completo se recorre solo con el teclado (`docs/specs/estrategia_testing.md:123`). Cada control al que no se llegue, o en el que no se vea dónde está el foco, es una observación.
- **Límite:** no sustituye a una revisión con lector de pantalla (`docs/specs/estrategia_testing.md:154`).

### ESC-09 — Administrador

- **Comprueba:** HU-010 (`docs/RESUMEN_PROYECTO.md:258`); RF-028, RF-029. Lo hace el administrador (USR-008); no es para un jurista.
- **Pasos y resultado esperado:**
  1. Abrir la ruta `/salut` sin credencial: responde «ok» (`portal/serveix.py:963-968`).
  2. Abrir la ruta `/metriques` con la credencial: muestra los contadores del servicio (`portal/serveix.py:957-961`). Tras ESC-04, el contador `cedial_moduls_avaluats` debe valer 19 (`portal/serveix.py:516-519`).
  3. Con acceso a la carpeta de datos, ejecutar la verificación de la auditoría: termina con código 0 si el registro está íntegro (`portal/auditoria.py:24-27`).
- **Lo que queda fuera por ahora:** la copia y la restauración (RF-030) y la prueba de humo (RF-031). Su código no está en el commit que describe este documento: el resumen las da como «a construir» (`docs/RESUMEN_PROYECTO.md:187-188`). Sus tareas, `T-004` y `T-005`, se han ejecutado después de ese commit y esperan aprobación: se añaden a este escenario cuando estén aprobadas.
- **Criterio de aceptación:** los tres pasos dan el resultado esperado.

## 7. Criterio de aceptación de la UAT

Propuesta, a partir de la estrategia de pruebas (`docs/specs/estrategia_testing.md:123`) y de los indicadores del resumen:

| Criterio | Umbral | De dónde sale |
|---|---|---|
| Módulos del expediente sintético evaluados de punta a punta sin ayuda técnica | 19 de 19, en cada sesión | OKR-01.1; KPI-01 |
| Tiempo de evaluación del expediente completo, con el motor ya cargado | 120 s como máximo | KPI-04 |
| Circuito recorrido solo con el teclado | Completo, en la sesión del responsable funcional | RNF-006 |
| Escenarios ESC-01 a ESC-07 | Todos con resultado `PASS` en cada sesión, o con sus observaciones registradas y decididas | CA-021, CA-022, CA-026, CA-027, CA-028 |
| Observaciones críticas sin decisión | 0 al cierre | KPI-05 (`docs/RESUMEN_PROYECTO.md:111`) |
| Juristas que completan el circuito y registran sus observaciones | Al menos 3 | OKR-01.2 |

- **Quién acepta:** el responsable funcional (`docs/specs/estrategia_testing.md:125`).
- **Dos momentos.** La estrategia propone que la tarea pueda cerrarse con la sesión del responsable y dejar constancia de que la de los validadores está pendiente, porque el plazo de los juristas es posterior a la entrega (`docs/specs/estrategia_testing.md:127`; OKR-01.2, 2027-03-31). Es una propuesta sin decidir: `Q-088`.

## 8. Cómo se registran las observaciones y quién decide

**Está abierto.** Q-038 pregunta dónde se registran, quién las clasifica como críticas y quién anota la decisión (`docs/PREGUNTAS.md:37`). Lo que sigue es una propuesta para que la respuesta sea rápida; no se aplica hasta que el responsable funcional conteste.

Lo que ya dicen las fuentes, y no coincide:

- El resumen propone como registro las incidencias del repositorio en GitHub, «a confirmar» (KPI-05, `docs/RESUMEN_PROYECTO.md:111`). Son públicas.
- La estrategia de pruebas propone un acta por sesión y una incidencia por observación (`docs/specs/estrategia_testing.md:124`).
- La guía dice al validador que envíe los ficheros, sin decir a quién (`GUIA-VALIDACIO.md:90`).

Propuesta:

| Paso | Qué | Quién |
|---|---|---|
| 1 | Durante la sesión, cada observación se anota en el acta con un número `OBS-nn`: escenario, módulo, qué esperaba el participante, qué ha visto y el texto literal del mensaje, si lo hay | Quien organiza, con el participante |
| 2 | Si la observación es sobre un resultado, se adjuntan `entrada.json` y `resultat.json` del módulo, o el fichero de «Desa l’expedient en un fitxer»: llevan la entrada, la regla aplicada y la huella del motor (`GUIA-VALIDACIO.md:90`) | El participante |
| 3 | Se propone un tipo: `aplicación` (algo no funciona o no se entiende), `regla` (el jurista discrepa de una regla, de una fuente o de un resultado), `guía` (la guía no coincide con lo que se ve) o `mejora` | Quien organiza |
| 4 | Se clasifica la gravedad: `crítica` (impide terminar un escenario, o puede hacer que alguien tome una propuesta equivocada por buena), `mayor` (se termina con ayuda o con un rodeo), `menor` | **Por decidir (Q-038).** Propuesta: el responsable funcional |
| 5 | Se copia al registro de observaciones, sin el nombre del participante | **Por decidir (Q-038).** Propuesta del resumen: una incidencia por observación |
| 6 | Se anota la decisión: corregida, rechazada o aplazada (OKR-01.3, `docs/RESUMEN_PROYECTO.md:98`). Una observación de tipo `aplicación` que se corrige necesita su tarea de corrección | **Por decidir (Q-038).** Propuesta: el responsable del proyecto. Las de tipo `regla` necesitan además a quien tiene autoridad sobre las reglas (`docs/RESUMEN_PROYECTO.md:69`) |

Un defecto de la aplicación encontrado en la UAT se registra además donde se registran los demás defectos (`docs/generada/registro_defectos.md`).

## 9. Plantilla del acta

Una copia por sesión. Las copias rellenadas se añaden al final de este documento, en §11. Los resultados usan `PASS`, `FAIL`, `N/A` o `PENDING` (no ejecutado). **No se escribe en el acta ni el usuario ni la contraseña del entorno, ni el nombre de los participantes.**

### Acta de la sesión n.º ____

**Datos de la sesión**

| Campo | Valor |
|---|---|
| Fecha | ____ |
| Hora de inicio y de fin | ____ / ____ |
| Modalidad (presencial o a distancia) | ____ |
| Versión probada: commit desplegado | ____ |
| Versión probada: texto que aparece debajo de «Motor a punt.» | ____ |
| Navegador y versión | ____ |
| Sistema operativo | ____ |
| Quién organiza y rellena el acta | ____ |

**Participantes**

| Código | Perfil (USR-nnn o responsable funcional) | ¿Había usado antes la aplicación? | ¿Sabe que solo se usan datos ficticios? |
|---|---|---|---|
| ____ | ____ | [ ] Sí [ ] No | [ ] Sí |
| ____ | ____ | [ ] Sí [ ] No | [ ] Sí |

**Precondiciones (§4)**

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 | P9 | P10 | P11 |
|---|---|---|---|---|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

**Resultado por escenario**

| Escenario | ¿Ejecutado? | Resultado | ¿Hizo falta ayuda? | Observaciones (`OBS-nn`) |
|---|---|---|---|---|
| ESC-01 Entrar y orientarse | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-02 Formulario | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-03 Revisor | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-04 Evaluación de los 19 módulos | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-05 Expediente: leer un resultado | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-06 Carga de una entrada propia | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-07 A Continuidad al volver | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-07 B Guardar, vaciar y recuperar | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-07 C Continuidad tras un despliegue | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-08 Uso solo con el teclado | [ ] | ____ | [ ] Sí [ ] No | ____ |
| ESC-09 Administrador | [ ] | ____ | [ ] Sí [ ] No | ____ |

**Medidas de ESC-04**

| Medida | Valor | Umbral |
|---|---|---|
| Módulos con situación «avaluat» al terminar | ____ de 19 | 19 |
| Segundos entre pulsar «Avalua tots els mòduls que tenen entrada» y el mensaje final | ____ | 120 como máximo |
| Mensaje final, copiado | ____ | — |

**Los 19 módulos (ESC-04 y ESC-05)**

| Módulo | ¿Evaluado sin error? | Estado que muestra | ¿Se leen la regla, los hechos y la fuente? (solo los revisados en ESC-05) | Observaciones |
|---|---|---|---|---|
| M00 Context reproduïble | [ ] | ____ | ____ | ____ |
| M01 Admissió | [ ] | ____ | ____ | ____ |
| M02 Fets | [ ] | ____ | ____ | ____ |
| M03 Classificacions prèvies | [ ] | ____ | ____ | ____ |
| M04 Actors i rols | [ ] | ____ | ____ | ____ |
| M05 Qualificació MDR | [ ] | ____ | ____ | ____ |
| M06 Classificació MDR | [ ] | ____ | ____ | ____ |
| M07 Via reguladora | [ ] | ____ | ____ | ____ |
| M08 Sistema d’IA | [ ] | ____ | ____ | ____ |
| M09 Àmbit AI Act | [ ] | ____ | ____ | ____ |
| M10 Prohibicions | [ ] | ____ | ____ | ____ |
| M11 Alt risc per producte | [ ] | ____ | ____ | ____ |
| M12 Alt risc per ús | [ ] | ____ | ____ | ____ |
| M13 Transparència/GPAI | [ ] | ____ | ____ | ____ |
| M14 Obligacions | [ ] | ____ | ____ | ____ |
| M15 Evidències | [ ] | ____ | ____ | ____ |
| M16 Proposta | [ ] | ____ | ____ | ____ |
| M17 Validació | [ ] | ____ | ____ | ____ |
| M18 Seguiment | [ ] | ____ | ____ | ____ |

Los nombres de los módulos son los que muestra la página (`motor/index.html:174`).

**Resultado por criterio de aceptación del resumen**

| CA | Escenario que lo ejercita | Resultado | Observaciones |
|---|---|---|---|
| CA-021 Formulario | ESC-02 | ____ | ____ |
| CA-022 Revisor | ESC-03 | ____ | ____ |
| CA-026 Expediente completo en el navegador | ESC-04, ESC-07 B | ____ | ____ |
| CA-027 Carpetas del expediente | ESC-06, ESC-07 A y C | ____ | ____ |
| CA-028 Servicio y acceso | ESC-01, ESC-09 | ____ | ____ |

**Observaciones y defectos**

| N.º | Escenario | Módulo | Qué esperaba | Qué ha visto (texto literal) | Tipo | Gravedad | Ficheros adjuntos | Decisión y fecha |
|---|---|---|---|---|---|---|---|---|
| OBS-__ | ____ | ____ | ____ | ____ | ____ | ____ | ____ | ____ |
| OBS-__ | ____ | ____ | ____ | ____ | ____ | ____ | ____ | ____ |

**Cierre de la sesión**

| Campo | Valor |
|---|---|
| ¿Se entregó el fichero de «Desa l’expedient en un fitxer»? | [ ] Sí [ ] No |
| ¿Se vació el expediente al terminar? | [ ] Sí [ ] No |
| Incidencias de la sesión (caídas, esperas, interrupciones) | ____ |

**Conformidad del responsable funcional**

| Campo | Valor |
|---|---|
| Decisión | [ ] Aceptada [ ] Aceptada con condiciones [ ] No aceptada |
| Condiciones, si las hay | ____ |
| Nombre | ____ |
| Fecha | ____ |

## 10. De cada escenario a su requisito

| Escenario | HU | RF | CA | Objetivo o indicador | Otros |
|---|---|---|---|---|---|
| ESC-01 | HU-009 | RF-028, RF-024 | CA-028 | — | — |
| ESC-02 | HU-001, HU-008 | RF-021, RF-027 | CA-021 | — | — |
| ESC-03 | HU-002, HU-008 | RF-022, RF-026 | CA-022 | — | — |
| ESC-04 | HU-008, HU-009 | RF-026 | CA-026 | OKR-01.1, KPI-01, KPI-04 | RNF-001 |
| ESC-05 | HU-003, HU-009 | RF-027 | — | OKR-01.2 | — |
| ESC-06 | HU-009 | RF-027 | CA-027 | — | Q-032 |
| ESC-07 | HU-008, HU-010 | RF-027, RF-026 | CA-027, CA-026 | — | R-012 |
| ESC-08 | — | — | — | — | RNF-006 |
| ESC-09 | HU-010 | RF-028, RF-029 | CA-028, CA-029 | KPI-03 | — |

Lo que la UAT no cubre:

- **Si las reglas son correctas.** Las observaciones de tipo `regla` se recogen, pero su decisión no es de este proyecto (§2).
- **El rendimiento con varias personas a la vez.** Las sesiones son por turnos. La carga es de `T-F06-04`.
- **La accesibilidad más allá del teclado y la compatibilidad entre navegadores.** Son de `T-F06-05`.
- **HU-004 a HU-007.** No usan la aplicación desplegada, o su actor queda fuera de ella (`docs/RESUMEN_PROYECTO.md:252-255`).
- **La concordancia con decisiones humanas** (KPI-02). Depende de una prueba piloto que no forma parte de esta UAT (`docs/RESUMEN_PROYECTO.md:108`).

## 11. Actas

No hay ninguna: no se ha hecho ninguna sesión.

## 12. Preguntas

Ya registradas, que esta tarea necesita respondidas:

| Pregunta | Qué decide | Cita |
|---|---|---|
| Q-038 | Dónde se registran las observaciones, quién las clasifica y quién decide. **Bloquea esta tarea** | `docs/PREGUNTAS.md:37` |
| Q-041 | En qué navegadores se prueba | `docs/PREGUNTAS.md:40` |
| Q-032 | Si el trabajo de los validadores, incluidas sus entradas propias, se puede perder | `docs/PREGUNTAS.md:31` |
| Q-044 | Si se sube la rama de trabajo: sin eso, lo desplegado no es lo que describe este plan | `docs/PREGUNTAS.md:43` |
| Q-069 | Si KPI-04 se mide en un navegador real sobre el entorno desplegado. Se registró después del commit que describe este plan. ESC-04 ya lo mide, a mano | Registro de preguntas, en un commit posterior |

Propuestas por esta tarea. Las registra quien coordina, con su número definitivo. Antes se comprobó que no repiten ninguna de Q-001 a Q-075, las registradas hasta el commit `a415f0d`.

| Clave | Pregunta | Bloquea | Responsable |
|---|---|---|---|
| `Q-088` | La estrategia de pruebas propone cerrar `T-F06-06` con la sesión del responsable funcional y dejar la de los juristas como pendiente (su plazo es el 2027-03-31). ¿CT-40 se da por cumplido con esa sesión, o espera a que al menos tres juristas completen el circuito? Si no espera, ¿qué tarea recoge las actas de los juristas? | El cierre de `T-F06-06`; CT-40 | Responsable del proyecto |
| `Q-089` | El acta pide los participantes y la conformidad con nombre y fecha, y el repositorio es público. ¿Se identifica a los juristas con un código en el acta y se guarda la lista de nombres fuera del repositorio? ¿Dónde, y quién la custodia? ¿Hace falta su consentimiento por escrito para participar? | Rellenar el acta de `T-F06-06` | Responsable del proyecto |
| `Q-090` | ¿Quiénes son los juristas externos, quién los convoca y en qué fechas? ¿Cómo reciben el enlace, el usuario y la contraseña sin que pasen por el repositorio, y cuándo se cambia la contraseña al terminar (RS-03)? | Las sesiones de `T-F06-06` | Responsable funcional |
| `T-014` (el aviso se confirmó en un navegador y está corregido; no se registra como pregunta) | Leído en el código, no probado: el hilo del motor y la carga del expediente sintético piden sus ficheros sin enviar credenciales (`motor/treballador.mjs:14`, `motor/index.html:381`), y con contraseña el servidor responde `401` a lo que no la lleva. ¿Se ha visto alguna vez «Motor a punt.» en un navegador con la contraseña puesta? Si no carga, ¿se abre una tarea de corrección, con su prueba, antes de desplegar? | Las sesiones de `T-F06-06`; la verificación del despliegue de `T-F09-05` | Responsable técnico |
