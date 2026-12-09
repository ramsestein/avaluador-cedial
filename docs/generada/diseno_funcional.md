# Diseño funcional implementado — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 13
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Alcance

Se describe lo que hoy hacen las cuatro piezas con las que trabaja una persona: el formulario, el revisor, el pipeline (tres páginas HTML) y la CLI del motor. La página de entrada del portal las presenta como cuatro pasos consecutivos, cada uno con su actor (`index.html:56-84`). Las tres páginas HTML funcionan en el navegador y no envían datos a ningún servidor (`index.html:57`); la CLI no se ejecuta en el portal y requiere una copia del repositorio y Python (`index.html:74`).

Vocabulario común a las cuatro piezas: un hecho revisado tiene uno de los estados `verificat`, `declarat`, `desconegut` o `contradictori` (`motor_cedial/m05.py:76`). El revisor los explica así: la falta de información es «desconegut», nunca «No» por defecto; «Verificat» exige evidencia, revisor, fecha y justificación; «declarat» conserva una afirmación pendiente de contraste (`revisor/index.html:36`).

Identificadores de requisitos funcionales (RF), historias de usuario, maquetas o wireframes y criterios de aceptación por pantalla: «No encontrado en el código ni en specs». Por eso las pantallas se describen por su código y no se enlazan a requisitos.

## 2. Formulario (`formulari/index.html`)

Propósito: recoger declaraciones del solicitante; no calcula calificaciones, clases, ámbito, riesgo ni obligaciones (`formulari/README.md:5-7`).

### 2.1 Pantalla y secciones

| Zona | Contenido | Fuente |
|---|---|---|
| Cabecera | Enlace al portal, título «Preparació d’expedient CEDIAL» y advertencia de que las respuestas no son un dictamen | `formulari/index.html:83-85` |
| Aviso inicial | «Abans de començar»: sin datos identificativos de pacientes; los datos solo quedan en el navegador hasta exportarlos | `formulari/index.html:88` |
| Barra de acciones | «Desa en aquest navegador», «Descarrega l’expedient», «Importa un expedient», «Imprimeix el resum», «Buida el formulari» y una línea de estado | `formulari/index.html:89-96` |
| Índice | Enlaces a las secciones | `formulari/index.html:97-99` |
| 1. Identificació de l’expedient | Ocho campos obligatorios (expediente, fecha, identificador de unidad, solución, versión, función, finalidad, contexto de uso) y dos opcionales (solicitante y organización) | `formulari/index.html:102-106`, `formulari/index.html:179-185` |
| 2–10. Un bloque desplegable por módulo, de M05 a M13 | Cada bloque tiene una nota de módulo y sus preguntas; solo el de M05 aparece abierto | `formulari/index.html:108-156` |
| 11. Compleció i següent pas | Resumen de preparación, notas para el revisor y campos de revisor y fecha de revisión | `formulari/index.html:158-171` |
| Pie | Versión y fecha del formulario | `formulari/index.html:173` |

Preguntas por bloque (tuplas definidas en el script): M05, 20 (`formulari/index.html:186-201`); M06, 15 (`formulari/index.html:202-212`); M07, 7 básicas y 13 de uso interno (`formulari/index.html:213-226`); M08, 13 (`formulari/index.html:227-241`); M09, 16 (`formulari/index.html:242-259`); M10, 12 (`formulari/index.html:260-273`); M11, 4 (`formulari/index.html:274-279`); M12, 4 (`formulari/index.html:280-285`); M13, 11 (`formulari/index.html:286-298`).

Cada pregunta muestra su identificador y campo, el enunciado, un panel «Ajuda per respondre», el control de respuesta (botones de opción, casillas si es múltiple o texto libre) y un campo «Documents o evidències» (`formulari/index.html:392-399`). La pregunta M06-Q12 es solo informativa: no pide respuesta porque el cribado de reglas lo genera el revisor (`formulari/index.html:386-391`). Los textos de ayuda se toman, entre otras fuentes, del catálogo de hechos que el formulario carga desde la carpeta del revisor (`formulari/index.html:175-176`, `formulari/index.html:378`).

### 2.2 Flujos

1. **Abrir.** Si hay un borrador en `localStorage`, se aplica y se informa (`formulari/index.html:464`); la fecha de preparación se inicializa con la fecha local (`formulari/index.html:308-310`).
2. **Responder.** Cada cambio programa un guardado automático a los 250 ms y actualiza el resumen (`formulari/index.html:457-458`); «Desa en aquest navegador» guarda al instante (`formulari/index.html:459`).
3. **Preguntas condicionales.** Las 13 preguntas de uso interno solo se ven si la vía solicitada es `in_house`; M06-Q03 y M06-Q39 se ocultan si la relación declarada en M06-Q02 es `independent` o `accessori` (`formulari/index.html:415-422`).
4. **Descargar.** Genera `<expedient>-preparacio.json`; si no hay identificador usa `expedient-cedial` (`formulari/index.html:460`).
5. **Importar.** Valida el fichero, vacía el formulario, aplica identidad y respuestas, guarda el borrador y lista las respuestas que no corresponden a ninguna pregunta u opción (`formulari/index.html:437-447`, `formulari/index.html:461`).
6. **Vaciar.** Pide confirmación, restablece el formulario y borra el borrador (`formulari/index.html:462`).
7. **Imprimir.** Llama a la impresión del navegador (`formulari/index.html:463`); la hoja de impresión oculta barra, índice, avisos, evidencias y bloque de revisión (`formulari/index.html:77`).

### 2.3 Estados

- El expediente exportado lleva siempre `estat: declaracions_pendents_de_revisio` y una revisión `no_validada`, aunque se rellenen los campos de revisor y fecha (`formulari/index.html:435`).
- Una pregunta puede estar respondida, sin respuesta, oculta por una respuesta anterior o ser informativa; el resumen cuenta campos esenciales rellenados y preguntas visibles respondidas (`formulari/index.html:448-454`).
- La línea de estado refleja la última operación (guardado, importación, vaciado o recuperación de borrador) (`formulari/index.html:456`, `formulari/index.html:461-464`).

### 2.4 Validaciones

- El formulario se declara con `novalidate` (`formulari/index.html:101`). Los campos esenciales se marcan como `required` (`formulari/index.html:305`), pero la descarga serializa los datos sin comprobar nada antes (`formulari/index.html:460`).
- Una opción no elegida no tiene valor: nunca se toma la primera del grupo (`formulari/index.html:411-412`).
- Al importar se exige `format` igual a `cedial-formulari-preparacio-1.0` y que `identitat` y `respostes` sean objetos (`formulari/index.html:438-439`). La validación ocurre antes de vaciar el formulario (`formulari/index.html:440-441`).
- Una respuesta importada cuya pregunta no existe, o cuya opción no figura entre las del control, se anota como no reconocida (`formulari/index.html:442-446`).
- Los valores insertados como HTML se escapan (`formulari/index.html:301`).

### 2.5 Mensajes

| Mensaje (literal) | Cuándo aparece | Fuente |
|---|---|---|
| «Desat localment.» | Guardado correcto | `formulari/index.html:456` |
| «No s’ha pogut desar en aquest navegador. Descarrega l’expedient per conservar-lo.» | Falla `localStorage` | `formulari/index.html:456` |
| «S’ha recuperat el darrer esborrany local.» | Al abrir con borrador guardado | `formulari/index.html:464` |
| «Expedient importat.» (con la lista de respuestas no reconocidas, si las hay) | Importación aceptada | `formulari/index.html:461` |
| «El fitxer no és un expedient d’aquest formulari.» | `format` distinto del esperado | `formulari/index.html:438` |
| «El fitxer no té l’estructura d’un expedient d’aquest formulari.» | `identitat` o `respostes` no son objetos | `formulari/index.html:439` |
| Alerta «No s’ha pogut importar el fitxer: » + motivo | JSON ilegible o rechazado por las dos reglas anteriores | `formulari/index.html:461` |
| Alerta «No s’ha pogut llegir el fitxer.» | Error de lectura del fichero | `formulari/index.html:461` |
| Confirmación «S’esborraran totes les respostes desades en aquest navegador. …» | Antes de vaciar | `formulari/index.html:462` |
| «Formulari buit.» | Tras vaciar | `formulari/index.html:462` |

### 2.6 Qué importa y qué exporta

- **Importa:** un JSON exportado por el propio formulario (`formulari/index.html:438`) y el borrador guardado bajo la clave `cedial-formulari-preparacio` (`formulari/index.html:455`).
- **Exporta:** un JSON con `format`, `creat_localment`, `estat`, `identitat`, `respostes` (cada una con `declaracio` y `evidencies_declarades`), `notes`, `revisio` y un aviso de que no es una entrada ejecutable del motor (`formulari/index.html:432-435`).
- Las preguntas ocultas no se exportan pero sí se conservan en el borrador local (`formulari/index.html:427-430`). Se exporta una pregunta si tiene respuesta o texto de evidencias; M06-Q03 y M06-Q39 se exportan siempre que estén visibles (`formulari/index.html:431-432`).

## 3. Revisor (`revisor/index.html`)

Propósito: «Supervisió humana entre el formulari de preparació i el motor determinista» (`revisor/index.html:17`).

### 3.1 Pantalla y secciones

| Zona | Contenido | Fuente |
|---|---|---|
| Barra de acciones | «Carrega JSON», «Desa supervisió», «Exporta tots els fets revisats», «Exporta entrada del motor M05», «Exporta entrada del motor M06», «Exporta actors i rols per a M04» | `revisor/index.html:18-25` |
| Línea de estado y área de mensajes | Estado de carga; resultado de cada exportación | `revisor/index.html:26-27` |
| 1. Identificació de la revisió | Revisor, fecha y un aviso con las reglas de revisión | `revisor/index.html:30-37` |
| 2. Identitat de la unitat | Seis campos editables: ID, solución, versión, función, finalidad y contexto de uso | `revisor/index.html:39-47` |
| 3. Evidències | Filas con ID, referencia y localizador; botones para añadir y eliminar | `revisor/index.html:49`, `revisor/index.html:279` |
| 4. Fets revisats | Una fila por hecho, generada a partir del JSON cargado | `revisor/index.html:50` |
| 5. Notes | Observaciones generales | `revisor/index.html:51` |

Cada fila de hecho muestra la pregunta del formulario, una guía de extracción, la declaración del peticionario, el control de valor, un selector de estado (`verificat`, `declarat`, `desconegut`, `contradictori`, `derivat`), las evidencias y la justificación (`revisor/index.html:284`). Si el solicitante declaró documentos, se añaden como «pendents de contrast» (`revisor/index.html:389-398`). El control de valor depende del tipo de hecho (`revisor/index.html:275`):

- Booleano: «Desconegut / sense valor», «Sí», «No». Enumerado: desplegable con las opciones del catálogo. Resto: texto estructurado.
- Q02 (actores y roles): editor con filas de actor y de rol por régimen, cada una con estado, evidencias y justificación (`revisor/actors-rols.js:8-14`).
- Identidad heredada de M05 (hecho `unitat`): se muestra en modo lectura con un selector «Pendent de comprovar», «Coincident» o «Discrepància» (`revisor/index.html:274`).
- Cribado MDR: matriz «Cribratge MDR calculat: 22 regles, 24 criteris», con una fila por criterio y las opciones «Automàtic», «Pendent», «Aplicable (excepció)», «No aplicable (excepció)» y «Contradictòria» (`revisor/index.html:269-271`).

### 3.2 Flujos

1. **Cargar.** Acepta un objeto JSON; si es un registro de supervisión, extrae su `entrada_revisada` (`revisor/index.html:292`). Reconoce `fets`, `respostes` y `preguntes_pendents` (`revisor/README.md:22`). Cada respuesta del formulario pasa a ser un hecho `declarat` con la justificación «Declaració pendent de contrast documental.»; las preguntas pendientes y los hechos sin respuesta se crean como `desconegut` (`revisor/index.html:293`). Antes de cargar, un script auxiliar une la declaración Q01 a M06-Q01 y crea filas `declarat` para tres hechos de M05 que proceden de varias respuestas narrativas (`revisor/identitat-m06.js:7-37`).
2. **Revisar.** La persona registra valor, estado, evidencias y justificación de cada hecho; la fecha y el revisor de la cabecera se aplican a los hechos editados y se conservan los metadatos de los hechos que siguen como se cargaron (`revisor/index.html:62-64`, `revisor/index.html:299`).
3. **Cribado.** Se recalcula cuando cambian los hechos y antes de cada exportación; solo se mantienen las filas marcadas como excepción (`revisor/index.html:287-289`).
4. **Guardar la supervisión.** Descarga `registre-supervisio.json` con el original cargado y el estado actual (`revisor/index.html:336`).
5. **Exportar.** Cuatro salidas, descritas en el apartado 3.6.

El revisor no guarda nada en el navegador: no contiene ninguna referencia a `localStorage` (búsqueda textual; no hay línea citable). Para retomar una revisión se vuelve a cargar el registro de supervisión (`revisor/index.html:292`).

### 3.3 Estados

- **Hecho:** `verificat`, `declarat`, `desconegut` o `contradictori`; cualquier otro estado se rechaza al exportar (`revisor/index.html:352`). El selector ofrece además `derivat` (`revisor/index.html:284`), que la validación solo admite para el cribado (`revisor/index.html:366`).
- **Fila del cribado:** la opción elegida se traduce a estado: «Automàtic» conserva la derivación, «Pendent» es `desconegut`, «Contradictòria» es `contradictori` y las dos excepciones son `verificat` con `manual_override` (`revisor/index.html:283`); las etiquetas mostradas se calculan a partir de estado y valor (`revisor/index.html:286`).
- **Identidad:** marcar «Discrepància» sobre un hecho `verificat` lo convierte en `contradictori` (`revisor/index.html:285`).
- **Q02:** el estado se calcula: `contradictori` si alguna fila lo es, `verificat` si todos los actores tienen rol y todas las filas están verificadas, y `declarat` en otro caso (`revisor/index.html:299`).
- **Revisión:** `supervisada` si todos los hechos están `verificat` o `derivat`; si no, `parcial` (`revisor/index.html:299`).
- **Sesión:** una carga fallida limpia la sesión para no mezclar expedientes (`revisor/index.html:290-292`).

### 3.4 Validaciones

- **Comunes a las exportaciones** (`revisor/index.html:348-384`): evidencias completas y sin ID duplicado; estado válido; evidencias enlazadas existentes; un hecho `verificat` necesita valor, revisor, fecha, justificación y evidencia; el valor debe ser del tipo del control (booleano, opción del desplegable, objeto, lista de objetos o texto); el cribado debe estar en estado `derivat`, tener todas las filas, y una fila derivada no puede llevar evidencias, revisor ni fecha.
- **Entrada M05:** lista de comprobación previa por hecho requerido (estado `verificat`, valor, evidencia, justificación, revisor y fecha); los hechos del dispositivo solo se exigen en las rutas que los usan (`revisor/index.html:338-343`).
- **Entrada M06:** exige haber cargado una entrada `M06-2.0` con expediente, entrada M05 y huella de 64 caracteres hexadecimales, tener el cribado generado y una fecha no anterior a la de M05 (`revisor/index.html:302-308`).
- **Entrada M04:** inventario estructurado, actores completos y sin duplicar, roles válidos para el régimen, evidencias existentes y revisión completa con fecha válida (`revisor/actors-rols.js:28-35`); además, expediente, fecha e identidad completos (`revisor/index.html:347`).

### 3.5 Mensajes

| Mensaje (literal) | Cuándo aparece | Fuente |
|---|---|---|
| «Expedient carregat: N fets detectats. Revisa les dades i exporta quan la supervisió estigui completa.» | Carga correcta | `revisor/index.html:293` |
| «Error llegint …» / «No s’ha pogut llegir …» | JSON inválido o error de lectura | `revisor/identitat-m06.js:45-47` |
| «el fitxer no conté un objecte JSON d’un expedient.» | El JSON no es un objeto | `revisor/index.html:292` |
| «Registre de supervisió desat: …» | Tras guardar la supervisión | `revisor/index.html:336` |
| «Primer has de carregar un JSON.» / «No es pot exportar: » + errores | Exportación sin fichero o con errores de validación | `revisor/index.html:337` |
| «No es pot habilitar l’exportació M05. Falta completar:» + lista | Lista de comprobación M05 incompleta | `revisor/index.html:343` |
| «Per exportar M06, carrega una entrada M06-2.0 amb l’entrada M05 i la seva empremta.» | Exportar M06 sin esa entrada cargada | `revisor/index.html:302` |
| «Falta generar el cribratge Q12 de les 22 regles MDR.» | Exportar M06 sin cribado | `revisor/index.html:306` |
| «La data M06 ha de ser vàlida i no anterior a M05.» | Fecha incoherente | `revisor/index.html:308` |
| «Completa expedient, data de revisió i identitat de la unitat.» | Exportar M04 con cabecera incompleta | `revisor/index.html:347` |
| «Evidència incompleta o duplicada: », «: estat invàlid», «: evidència inexistent», «: falta valor», «: cal Sí o No», «: valor fora del desplegable», «: revisió incompleta» | Errores por hecho | `revisor/index.html:350-361` |
| «: el cribratge s’ha de generar, no verificar com un fet manual», «: falta fila», «: una derivació no pot presentar-se com a revisió humana» | Errores del cribado | `revisor/index.html:366-375` |
| «Q02: cal un inventari estructurat d’actors i rols», «Q02: actor incomplet o duplicat» | Errores de actores y roles | `revisor/actors-rols.js:30-32` |

Nota: el manejador de carga de `revisor/index.html:334` (mensaje «Fitxer carregat: …») queda sustituido por el que instala `revisor/identitat-m06.js:38-51`, cargado al final de la página (`revisor/index.html:404`). Deducido de la lectura del código; no verificado en un navegador.

### 3.6 Qué importa y qué exporta

| Dirección | Fichero | Contenido | Fuente |
|---|---|---|---|
| Importa | JSON del formulario, entrada o resultado de un módulo, o registro de supervisión | Se detectan hechos, respuestas y preguntas pendientes | `revisor/index.html:292-293` |
| Exporta | `registre-supervisio.json` | `tipus`, `font` (original) y `entrada_revisada` | `revisor/index.html:336` |
| Exporta | `<id>-entrada-revisada.json` | Todos los hechos revisados, con las declaraciones originales | `revisor/index.html:337` |
| Exporta | `<id>-M05-entrada.json` | Entrada con `schema_version` igual a `2.0` y solo los hechos ejecutables de M05 | `revisor/index.html:300`, `revisor/index.html:337` |
| Exporta | `<expedient>-M06-entrada.json` | Entrada `M06-2.0` con la entrada M05 y su huella, los hechos de M06 y el cribado | `revisor/index.html:313-316`, `revisor/index.html:346` |
| Exporta | `<expedient>-M04-entrada.json` | Entrada `M04-1.0` con actores, evidencias y roles | `revisor/actors-rols.js:37`, `revisor/index.html:347` |

El revisor no exporta entradas de otros módulos: para ellos hay que completar los antecedentes y comprobar el contrato correspondiente (`revisor/README.md:20`).

## 4. Pipeline (`pipeline/index.html`)

Propósito: cargar el resultado de un módulo, o una entrada preparada por el revisor, e identificar los pasos siguientes (`pipeline/index.html:15`).

### 4.1 Pantalla y secciones

Cabecera con «Carrega JSON», «Neteja» y línea de estado (`pipeline/index.html:12-19`); un resumen oculto hasta cargar (`pipeline/index.html:20`); «Recorregut proposat» (`pipeline/index.html:21-24`) y «Com continuar», con el comando propuesto y la nota de que la carpeta de salida debe ser nueva (`pipeline/index.html:25-30`). El resumen muestra módulo cargado, estado, expediente y si hay traza (`pipeline/index.html:76`).

### 4.2 Flujos

1. **Clasificar el fichero.** Registro del revisor, formulario del peticionario, entrada de un módulo (por `schema_version`) o resultado (por `modul`) (`pipeline/index.html:52-54`).
2. **Entrada sin ejecutar.** Muestra el módulo, indica que aún no se ha ejecutado y propone el comando con el nombre del fichero cargado (`pipeline/index.html:78-83`).
3. **Resultado.** Calcula los módulos siguientes: prevalece `seguent_modul` del propio resultado; para M05 se usan sus `derivacions`; tras M18 solo hay nuevo ciclo si se pide reevaluación; en otro caso, una tabla fija (`pipeline/index.html:56-65`, `pipeline/index.html:36`). Por cada módulo siguiente indica qué antecedentes y qué campo de huella debe incorporar su entrada (`pipeline/index.html:40`, `pipeline/index.html:66`) y un comando por módulo (`pipeline/index.html:91`).
4. **Limpiar.** Restablece la pantalla (`pipeline/index.html:95`).

### 4.3 Estados

- Entrada: «entrada pendent d’executar» (`pipeline/index.html:76`).
- Resultado bloqueado: `pendent_informacio` o `revisio_experta`; se avisa de que los módulos que lo incorporan quedarían igualmente detenidos (`pipeline/index.html:42`, `pipeline/index.html:87`).
- Recorrido cerrado: `fora_abast` o `fora_cobertura` (`pipeline/index.html:44`, `pipeline/index.html:88`).
- Sin paso siguiente: «No hi ha cap pas següent automàtic.» (`pipeline/index.html:89`).

### 4.4 Validaciones

Solo comprueba que el JSON sea un objeto (`pipeline/index.html:72`). Los nombres de módulo y estado leídos del fichero se consultan como claves propias (`pipeline/index.html:45-46`), todo valor del fichero se escapa antes de insertarlo (`pipeline/index.html:34-35`) y un nombre de fichero con espacios se entrecomilla en el comando (`pipeline/index.html:67-68`). No valida el contrato de la entrada: eso lo hace el motor al ejecutarla (`pipeline/index.html:80`).

### 4.5 Mensajes

| Mensaje (literal) | Cuándo aparece | Fuente |
|---|---|---|
| «Carregat: …» / «No s’ha pogut carregar …» / «No s’ha pogut llegir …» | Resultado de la carga | `pipeline/index.html:94` |
| «el fitxer no conté un objecte JSON d’un resultat o d’una entrada del motor.» | El JSON no es un objeto | `pipeline/index.html:72` |
| «Aquest fitxer és un registre de revisió del revisor, no una entrada del motor. …» | Se carga un registro del revisor | `pipeline/index.html:77` |
| «Aquest fitxer és el formulari del peticionari. …» | Se carga el JSON del formulario | `pipeline/index.html:77` |
| «No puc identificar el mòdul. …» | Formato no reconocido | `pipeline/index.html:77` |
| «El pipeline no fabrica entrades: prepara la de cada mòdul següent segons el seu contracte i executa-la. …» | Hay módulos siguientes | `pipeline/index.html:90` |

### 4.6 Qué importa y qué exporta

Importa un fichero JSON (`pipeline/index.html:16`). No exporta ficheros ni ejecuta el motor: su salida es el texto en pantalla, incluido el comando para copiar (`pipeline/index.html:27-28`). No contiene código de descarga ni de almacenamiento en el navegador (búsqueda textual; no hay línea citable).

## 5. CLI del motor (`python -m motor_cedial`)

### 5.1 Interfaz

| Argumento | Significado | Fuente |
|---|---|---|
| `entrada` | Ruta del fichero JSON de entrada | `motor_cedial/__main__.py:75` |
| `--modul` | Uno de M00 a M18; por defecto M05 | `motor_cedial/__main__.py:8`, `motor_cedial/__main__.py:76` |
| `--sortida` | Obligatorio: carpeta nueva para entrada, resultado e informe | `motor_cedial/__main__.py:77` |

Ejemplo de uso documentado en `motor_cedial/README.md:43-47`. Otros subcomandos, modo interactivo, fichero de configuración o variables de entorno: «No encontrado en el código ni en specs».

### 5.2 Flujo

1. Lee la entrada como UTF-8 y rechaza claves JSON duplicadas (`motor_cedial/__main__.py:80`).
2. Importa el módulo pedido y llama a `evaluate` y `report` (`motor_cedial/__main__.py:18-22`). Dentro, el módulo valida la entrada y comprueba su paquete bloqueado (`motor_cedial/m05.py:127-130`).
3. Solo si la evaluación termina, crea la carpeta de salida; si ya existe, falla (`motor_cedial/__main__.py:81-82`).
4. Escribe `entrada.json`, `resultat.json` e `informe.md` (`motor_cedial/__main__.py:83-85`), en UTF-8 con finales LF y JSON de claves ordenadas (`motor_cedial/__main__.py:24-25`, `motor_cedial/__main__.py:69-71`).
5. Imprime una línea con estado, conclusión y régimen, terminada en «Prototip no aprovat.», y otra con la huella SHA-256 del resultado (`motor_cedial/__main__.py:86-89`).

### 5.3 Estados

- **Código de salida:** 0 si se completó; 2 ante un error de entrada, de paquete, de sistema de ficheros, de codificación o de JSON (`motor_cedial/__main__.py:90-93`).
- **Estado del resultado** (primera palabra de la línea impresa): depende del módulo. Ejemplos: `resolt`, `pendent_informacio` y `revisio_experta` (`motor_cedial/m04.py:79`); `fora_abast` (`motor_cedial/m05.py:206`); `sistema_ia` y `no_sistema_ia` (`motor_cedial/m08.py:128-136`); `proposta_preparada` (`motor_cedial/m16.py:56`); `registre_preparat` (`motor_cedial/m17.py:29`); `reavaluacio_requerida` o `seguiment_actiu` (`motor_cedial/m18.py:48`).
- **Conclusión mostrada:** se deriva por módulo: fija para M00, por estado para M01–M04 y M14–M17, por campo booleano para M08, M11 y M12, y por campo del resultado para el resto; cuando no hay conclusión se muestra «pendent/revisió» o «pendent/no aplicable» (`motor_cedial/__main__.py:28-39`, `motor_cedial/__main__.py:41-67`).

### 5.4 Validaciones

- **Sintaxis:** claves duplicadas (`motor_cedial/__main__.py:10-16`); `--modul` limitado a la lista de módulos (`motor_cedial/__main__.py:76`).
- **Contrato de entrada del módulo.** En M05: campos raíz admitidos, `schema_version`, fecha ISO, unidad con seis campos, evidencias con ID único, hechos de nombre conocido y, para un hecho `verificat`, valor, evidencia, revisor, justificación y fecha no posterior a la evaluación (`motor_cedial/m05.py:54-86`). En M04: campos raíz exactos, actores sin duplicar y roles admitidos por el catálogo del régimen (`motor_cedial/m04.py:41-66`).
- **Paquete bloqueado:** versión, inventario y SHA-256 de cada fichero (`motor_cedial/m05.py:105-123`).
- **Antecedentes:** el módulo descendiente recalcula el antecedente incorporado y compara la huella declarada (`motor_cedial/m06.py:157-158`); la fecha no puede preceder a la del antecedente (`motor_cedial/m06.py:78`).

### 5.5 Mensajes de error

Todos se imprimen en stderr tras el prefijo «No s’ha completat l’avaluació: » (`motor_cedial/__main__.py:91`). Ejemplos:

| Mensaje (literal) | Causa | Fuente |
|---|---|---|
| «Clau JSON duplicada: » + clave | Clave repetida en la entrada | `motor_cedial/__main__.py:14` |
| «Camp arrel desconegut.» | Campo raíz no admitido en M05 | `motor_cedial/m05.py:56` |
| «schema_version ha de ser 2.0.» | Versión de esquema de M05 incorrecta | `motor_cedial/m05.py:57` |
| «…: un fet verificat necessita valor i evidència.» | Hecho verificado incompleto | `motor_cedial/m05.py:84` |
| «El paquet ha canviat; cal revisió i nou versionat: » + ruta | Fichero del paquete modificado | `motor_cedial/m05.py:123` |
| «M04: camps arrel invàlids.» | Entrada M04 con campos de más o de menos | `motor_cedial/m04.py:44` |
| «M06 no pot precedir M05.» | Fecha de M06 anterior a la de M05 | `motor_cedial/m06.py:78` |
| «L’empremta no correspon al resultat M05 recalculat.» | Huella del antecedente incorrecta | `motor_cedial/m06.py:158` |
| «M11: cadena d’antecedents alterada.» | Alguna huella de M07, M09 o M10 no coincide | `motor_cedial/m11.py:99-100` |

Las pruebas comprueban que una carpeta existente y una clave duplicada devuelven código 2 sin dejar ficheros (`tests/test_cli.py:39-50`).

### 5.6 Qué importa y qué exporta

Importa un único fichero JSON (`motor_cedial/__main__.py:80`). Exporta tres ficheros en la carpeta de salida: `entrada.json` (la entrada, reserializada), `resultat.json` e `informe.md` (`motor_cedial/__main__.py:83-85`), y dos líneas por la salida estándar (`motor_cedial/__main__.py:87-89`). El informe de M05 tiene las secciones «Per què?», «Informació o revisió pendent», «Reproducció», «Límits» y «Fonts fixades del paquet» (`motor_cedial/m05.py:317-336`); los de M03 y M04 son un resumen de pocas líneas (`motor_cedial/m03.py:79-80`, `motor_cedial/m04.py:91-92`).

## 6. Páginas del portal

- **Página de entrada** (`index.html`): aviso de prototipo no aprobado (`index.html:54`), los cuatro pasos con enlace a cada herramienta y el comando del motor (`index.html:58-84`), acceso al expediente de ejemplo y a un formulario sintético descargable (`index.html:86-91`) y una tabla de módulos (`index.html:93-96`).
- **Visor de la demostración** (`demo/index.html`): si no hay datos generados muestra cómo construirlos (`demo/index.html:67-70`, `demo/index.html:144-145`); si los hay, presenta la unidad evaluada, una navegación por módulo con distintivo de estado y, para cada módulo, estado, conclusión, régimen, enlaces a los tres ficheros y el informe (`demo/index.html:131-140`, `demo/index.html:159-168`). Los distintivos cubren ocho estados (`demo/index.html:124-127`). El módulo mostrado se refleja en el fragmento de la URL (`demo/index.html:153`, `demo/index.html:172`).

## 7. No encontrado

«No encontrado en el código ni en specs»: inicio de sesión, perfiles o permisos de usuario en las herramientas (el manual los exige para un despliegue real, `MANUAL-CEDIAL.md:291`); envío de expedientes entre herramientas sin intervención manual; notificaciones; versiones de la interfaz en otro idioma; identificador de versión del revisor y del pipeline.

## 8. Discordancias detectadas

Se describen sin resolver; el documento refleja lo que hace el código.

1. **Pie del formulario.** El pie dice «Fonts, preguntes i límits: M05–M10 del projecte» (`formulari/index.html:173`); el formulario tiene bloques hasta M13 (`formulari/index.html:152-156`) y su README dice que recoge las preguntas M05–M13 (`formulari/README.md:5`).
2. **«Cada pas produeix un fitxer JSON que és l’entrada del pas següent».** Así lo afirma la página de entrada (`index.html:57`). En el código, el formulario declara que su JSON no es una entrada ejecutable del motor (`formulari/index.html:435`), el revisor solo exporta entradas de M04, M05 y M06 (`revisor/index.html:22-24`) y el pipeline «no fabrica entrades» (`pipeline/index.html:90`).
3. **«Una pregunta sense resposta no s’exporta».** Lo afirma el manual (`MANUAL-CEDIAL.md:293`). El código exporta además una pregunta sin respuesta si tiene texto de evidencias, y M06-Q03 y M06-Q39 siempre que estén visibles (`formulari/index.html:431-432`).
4. **«És un únic fitxer».** Lo afirma el README del formulario (`formulari/README.md:3`); la página carga dos scripts de la carpeta del revisor (`formulari/index.html:175-176`).
5. **Borrador en el navegador.** El README del portal dice que «les eines desen l’esborrany només al navegador» (`portal/README.md:23`); en el código solo el formulario usa `localStorage` (`formulari/index.html:455-456`); en el revisor y el pipeline no hay ninguna referencia (búsqueda textual; no hay línea citable).
