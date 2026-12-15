# Incremento I01 — Diseño funcional

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-I01-02`, petición `P-001`). Actualizado en la segunda ejecución de la tarea, cerrada el 2026-12-15, tras el dictamen `docs/auditorias/T-I01-04.md` (§4, §5.3, §5.5, §6 y las citas), y en la tercera, tras su repetición (H-14 … H-19): `T-014` en §3, §4, §6 y §8, `T-012` como ejecutada, y el número de las preguntas ya registradas (`Q-084`); y `T-015`, que solo cambia las dos guías del producto (§4, §8). En la cuarta, tras la tercera auditoría de `T-I01-04` (H-24, H-25): la fila de `T-015` de §4 con sus tres celdas, y el texto de `PET-408`, que la base ya recoge. En la quinta, `T-016`, que cambia el texto de una nota de la página del expediente sintético (§4, §8). En la sexta, `T-017`, que cambia lo que la página del expediente de ejemplo dice de sí misma (§4, §8). El estado de las tareas es el del commit `cb8f2fa`.
> **Alcance:** `docs/specs/incrementos/I01/alcance.md`. **Diseño técnico:** `docs/specs/incrementos/I01/diseno_tecnico.md`.
> **Citas:** toda cita `ruta:líneas` es del commit `aa306fe`. Comprobadas con un guion el 2026-12-15.

## 1. Qué diseña este documento

I01 tiene dos partes (alcance §1):

- **Lo heredado (RF-001 … RF-028):** ya funciona. Aquí se describe como es, para que el incremento pueda verificarlo; no se rediseña.
- **Lo nuevo (RF-029 … RF-031 y calidad):** se diseña aquí. No añade ninguna pantalla: son una ruta para quien opera, registros que escribe el servidor y tres órdenes de línea de órdenes.

## 2. Quién usa qué

La aplicación no tiene cuentas ni permisos por usuario (resumen §3; ADR-006): quien entra, con la credencial compartida si la hay, puede hacer todo lo que la aplicación ofrece por HTTP. Los perfiles del resumen se distinguen por lo que hacen, no por lo que el sistema les permite.

| Perfil | Qué hace en la aplicación | Qué añade I01 para él |
|---|---|---|
| USR-001 Solicitante | Rellena el formulario | Nada visible; mensajes de límite si lo supera (§6) |
| USR-002 Revisor de hechos | Revisa en el revisor y evalúa M04–M06 | Ídem |
| USR-003 Responsable regulador, USR-005, USR-006, USR-007 | Leen resultados e informes en la página del expediente | Ídem |
| USR-004 Responsable técnico | Ejecuta el motor por línea de órdenes | Nada |
| USR-010 Validador externo | Recorre el circuito con el expediente sintético | Ídem que USR-001 |
| USR-008 Administrador del entorno | Configura variables y volumen | **Todo lo nuevo:** métricas, auditoría y su verificación, copia y restauración, prueba de humo (HU-010) |
| USR-009 Cuentas técnicas (plataforma, CI) | Consultan `/salut`; construyen y prueban | Pueden leer `/metriques` y lanzar la prueba de humo |

| Recurso | Sin credencial | Con la credencial compartida | Solo con acceso al volumen o al equipo |
|---|---|---|---|
| `/salut` | Sí | Sí | — |
| Sitio y carpetas del expediente | No (si hay credencial configurada) | Leer, guardar, quitar, vaciar | — |
| `/metriques` | No | Leer | — |
| Auditoría (`.auditoria/registre.jsonl`) | No | **No:** no se sirve por HTTP | Leer y verificar (USR-008) |
| Órdenes `copia.py`, `fum.py`, `auditoria.py` | — | Necesitan la credencial en variables de entorno si actúan por HTTP | Ejecutarlas (USR-008, USR-009) |

Si el servicio se despliega sin credencial, todo lo de la segunda columna queda abierto, también `/metriques`: es el riesgo A-01 del modelo de amenazas, y la prueba de humo lo avisa (§5.5).

## 3. Flujo heredado: del formulario al expediente (HU-001 … HU-009)

```mermaid
flowchart LR
  F["Formulario<br/>formulari/index.html<br/>RF-021"] -->|"guarda formulari.json<br/>(RF-027)"| C[("Carpetas del<br/>expediente")]
  C -->|"lo recoge al abrirse"| R["Revisor<br/>revisor/index.html<br/>RF-022"]
  R -->|"evalúa M04, M05, M06<br/>en el navegador (RF-026)"| C
  C --> E["Página del expediente<br/>motor/index.html<br/>RF-026"]
  E -->|"evalúa el resto de módulos<br/>con sus antecedentes"| C
  P["Pipeline<br/>pipeline/index.html<br/>RF-023"] -.->|"orienta el siguiente paso"| E
  L["Línea de órdenes<br/>python -m motor_cedial<br/>RF-020"] -.->|"mismo resultado,<br/>byte a byte (OKR-02.1)"| E
```

| Paso | Pantalla | Qué hace la persona | Qué guarda | RF, HU |
|---|---|---|---|---|
| 1 | Formulario | Responde y pulsa «Continua al revisor» | `formulari/formulari.json` | RF-021, RF-027; HU-001, HU-008 |
| 2 | Revisor | Contrasta cada hecho, registra su estado y evalúa M04, M05 y M06 | `revisio/revisio.json`; entrada, resultado e informe de cada módulo | RF-003 … RF-007, RF-022, RF-026; HU-002 |
| 3 | Expediente | Evalúa un módulo o «todos los que tienen entrada»; lee resultados e informes | `Mnn/entrada.json`, `resultat.json`, `informe.md`, `resum.txt` | RF-001 … RF-019, RF-025, RF-026; HU-003 … HU-005, HU-009 |
| 4 | Expediente | Sube una entrada JSON, quita un fichero o vacía las carpetas | Lo que corresponda | RF-027; HU-008 |
| — | Pipeline | Carga una entrada o un resultado y ve qué módulos siguen | Nada | RF-023; HU-002 |
| — | Línea de órdenes | Ejecuta un módulo sobre una entrada | Carpeta de salida nueva | RF-020; HU-006 |
| — | Portal | Abre las herramientas y el expediente de ejemplo | Nada | RF-024, RF-028; HU-007 |

**Estados de una carpeta de módulo** (los que la aplicación distingue; `portal/serveix.py:106-110`):

```mermaid
stateDiagram-v2
  [*] --> Vacia
  Vacia --> ConEntrada: se guarda entrada.json
  ConEntrada --> Evaluada: el motor escribe resultat.json e informe.md
  Evaluada --> Evaluada: se vuelve a evaluar
  Evaluada --> ConEntrada: se quitan el resultado y el informe
  ConEntrada --> Vacia: se quita la entrada
  Evaluada --> Vacia: «Buida les carpetes»
  ConEntrada --> Vacia: «Buida les carpetes»
```

El estado de cada resultado (resuelto o no, qué falta) lo define el motor en cada módulo y no cambia en este incremento (ADR-004). «Módulo evaluado», para KPI-01 y para la métrica `cedial_moduls_avaluats`, significa que su carpeta tiene `resultat.json` (`portal/serveix.py:666-674`).

**Cómo verifica I01 este flujo.** Sin cambiarlo: cada criterio CA-001 … CA-028 se enlaza con sus tests y su resultado en el informe de `T-I01-06`; `T-006` comprueba la accesibilidad de las pantallas; `T-007`, que el circuito aguanta la carga prevista (resumen §3.2: 5 personas a la vez, 20 evaluaciones completas al día). Con contraseña, el circuito se rompía en el navegador (el motor no se cargaba) y `T-014` lo corrige; ninguna prueba de la batería recorre el circuito con contraseña, solo la comprobación manual de su log (`diseno_tecnico.md` §5.15; `Q-161`).

## 4. Pantallas

**No hay pantallas nuevas.** Lo que cambia en las existentes:

| Cambio | Dónde se ve | Tarea |
|---|---|---|
| Un mensaje nuevo cuando el servidor limita, no puede auditar o corta una petición que tarda demasiado (§6): las páginas ya muestran el texto que devuelve el servidor cuando una escritura falla (`motor/expedient.js:186-194`) | Formulario, revisor y expediente, en su zona de avisos | `T-002`, `T-003`, `T-011` |
| Correcciones de accesibilidad: atributos (`lang`, `title`, `alt`, nombre accesible de los controles) y nombre de los grupos de opciones. Sin cambios de disposición ni de identidad. Lo único visible: el ancla de la primera sección del formulario pasa de `#expedient` a `#identificacio` (`Q-080`) | Todas las páginas del sitio: el HTML publicado (`T-006` corrigió dos controles) y lo que el JavaScript del formulario crea al usarlas (`T-012` corrigió los campos de texto libre y los grupos de opciones; el revisor no tenía incumplimientos) | `T-006`, `T-012` |
| Con usuario y contraseña activados, la página del expediente y el hilo del motor piden sus ficheros con la credencial que ya tiene el navegador. Antes no la enviaban, el servidor respondía `401` y el motor se paraba con «El motor s’ha aturat: No s’ha pogut llegir paquet.json (401).». Sin contraseña no cambia nada | Página del expediente (`motor/index.html`) y su hilo del motor (`motor/treballador.mjs`) | `T-014` |
| Las dos guías del producto, `portal/README.md` (quien despliega) y `GUIA-VALIDACIO.md` (quien valida), dicen lo que el servidor hace desde I01: la auditoría que solo ve quien administra, los límites y el aviso «Massa peticions seguides», cómo comprobar un despliegue y cómo copiar y restaurar el expediente | Ninguna pantalla: las dos guías (`portal/README.md` y `GUIA-VALIDACIO.md`); no cambia el código | `T-015` |
| La nota de los módulos M14, M15 y M16 de la página del expediente de ejemplo dice «aquesta versió no té cap paquet d’obligacions aprovat», sin llamar «prototip» a la aplicación. Lo que escribe el motor en sus resultados no cambia | Página del expediente de ejemplo (`demo/index.html`) | `T-016` |
| El expediente de ejemplo no se llama «demostració» en nada de lo que publica: el aviso de la página cuando la copia no está construida dice «Aquesta còpia no té l’expedient d’exemple generat» y el caso ficticio dice «cas d’exemple» (en la memoria técnica, la hipótesis y las cabeceras). El identificador del caso, `EXP-DEMO-2026-001`, y la ruta `/demo/` siguen igual (`Q-206`) | Página del expediente de ejemplo (`demo/index.html`) y los ficheros que publica en `demo/` | `T-017` |

Lo demás nuevo se usa desde una terminal o desde la plataforma (§5).

## 5. Flujos nuevos: operar el entorno (HU-010)

### 5.1. Ver qué pasa: métricas (RF-029, `T-001`)

1. El administrador, o una vigilancia programada, pide `GET /metriques` con la credencial.
2. Recibe un texto con contadores y medidas: respuestas por método y estado, duración, errores por código, escrituras, autenticaciones fallidas, ficheros del expediente, módulos evaluados, tiempo en marcha, versión y entorno.
3. Los compara con los umbrales de `docs/specs/observabilidad.md` §6.

Los valores se reinician con el proceso. No hay historial: el historial es el log.

### 5.2. Saber quién cambió qué: auditoría (RF-029, `T-002`)

1. Alguien guarda, quita o vacía, o envía una credencial que no es la esperada.
2. El servidor deja un registro: qué acción, sobre qué fichero, con qué resultado, cuándo, con qué credencial (`actor`), desde qué dirección (`origen`) y las huellas de antes y de después. Nunca el contenido.
3. Cada registro encadena con el anterior.
4. El administrador verifica la cadena: `python portal/auditoria.py verifica <carpeta de datos>`. Si alguien alteró, quitó o reordenó un registro, la orden lo dice y termina con código 1.

**Límite funcional, que el resumen ya declara (RF-029, R-011):** el actor es el usuario de la credencial compartida o `anonim`. La auditoría dice qué pasó y cuándo, no qué persona lo hizo.

**Si no se puede dejar el registro, la acción no se hace:** quien intentaba guardar ve «No s’ha pogut registrar l’acció i no s’ha fet.» y puede reintentarlo.

### 5.3. Que nadie sature el servicio: límites (`T-003`, `T-011`, `T-013`)

1. Una dirección hace más de 300 escrituras en un minuto, o envía credenciales no válidas más de 10 veces en 5 minutos.
2. El servidor responde `429` con el tiempo que falta (`Retry-After`) y el mensaje «Massa peticions seguides. Torna-ho a provar d’aquí a una estona.».
3. Al acabar la ventana, vuelve a atender con normalidad.

Las lecturas no se limitan: una página pide todo el expediente al abrirse. Evaluar el expediente sintético completo son 76 escrituras (cuatro ficheros por cada uno de los 19 módulos, `portal/serveix.py:109`): una persona queda muy por debajo del límite. El límite es por dirección: si todas las personas comparten una detrás del proxy del despliegue, cuatro evaluaciones completas en un minuto lo superan (`Q-022`); desde `T-013` el administrador puede subir el límite al desplegar, con la variable `CEDIAL_ESCRIPTURES_PER_MINUT` (`Q-070`). Además, cada petición tiene 30 s para llegar entera; si no llega, recibe `408` con el mensaje «La petició ha trigat massa a arribar.» y la conexión se cierra (`diseno_tecnico.md` §5.11; `Q-052`).

### 5.4. No perder el trabajo: copia y restauración (RF-030, `T-004`)

| Orden | Qué hace | Resultado |
|---|---|---|
| `python portal/copia.py desa --origen <dirección o carpeta> --sortida copia.zip` | Lee todas las carpetas y escribe un zip con un manifiesto (ruta, tamaño y huella de cada fichero) | El fichero de copia; una línea con cuántos ficheros lleva |
| `python portal/copia.py comprova copia.zip` | Comprueba que el contenido coincide con el manifiesto y que solo hay ficheros de la lista | «Còpia correcta», o qué no coincide |
| `python portal/copia.py restaura --copia copia.zip --desti <dirección o carpeta>` | Comprueba la copia; si es correcta, deja las carpetas exactamente como dice el manifiesto | Las carpetas restauradas; o, si la copia no es correcta, nada escrito |

Restaurar **sustituye** el expediente compartido: lo que hubiera se pierde. Por eso, si el destino no está vacío, la orden se detiene, dice cuántos ficheros hay y no escribe nada, salvo que se le pase `--substitueix`.

### 5.5. Saber si un despliegue está bien: prueba de humo (RF-031, `T-005`)

`python portal/fum.py <dirección> [--escriu]` escribe una línea por comprobación y termina con 0 si todas pasan:

| # | Comprobación | Falla si |
|---|---|---|
| 1 | Salud | `/salut` no responde `200` «ok» |
| 2 | Acceso | Avisa (no falla) si el sitio responde sin credencial, o si la dirección no es `https` ni local |
| 3 | Página principal | No responde `200` con HTML |
| 4 | Cabeceras de seguridad | Falta la política de contenido, `X-Content-Type-Options`, `X-Frame-Options` o `Referrer-Policy` |
| 5 | Carpetas del expediente | `/dades/expedient.js` no trae el formato `cedial-carpetes-1.0` |
| 6 | Ficheros del motor | Alguno no llega con su tipo exacto |
| 7 | Módulos evaluados | Solo informa: «n de 19» (KPI-01). Con `--exigeix-moduls 19`, falla si son menos |
| 8 | Ciclo guardar–leer–quitar (solo con `--escriu`) | Lo leído no es lo guardado, o el fichero no desaparece |

**Cómo no destruye el expediente compartido** (lo dejaba al diseño RF-031): sin `--escriu` no escribe nada. Con `--escriu` usa un único fichero, `formulari/pendent-de-revisio.txt`, y solo si no existe: si existe, la comprobación se omite, lo dice y no cuenta como fallo. Nunca vacía las carpetas.

**Límite de esa garantía.** Ese fichero no es propio de la prueba: es el aviso con el que el producto dice que hay un formulario nuevo sin recoger (`motor/expedient.js:32-33`, `:155`). Mientras dura el ciclo, una página que se abra puede tomar por nuevo un formulario que no lo es; si el revisor carga el formulario en ese momento, quita el fichero y la prueba puede fallar sin que el servicio falle; y si el aviso ya existía, que es lo normal entre enviar un formulario y revisarlo, la prueba termina con 0 sin haber probado la escritura. El análisis está en `diseno_tecnico.md` §5.5. Aceptarlo como limitación o reservar un fichero que el producto no use (cambia la lista cerrada, RN-014) lo decide el responsable: `Q-057`, `Q-066`.

**Lo que la ejecución de `T-005` hizo distinto de esta tabla,** pendiente de decisión: con `http` a una dirección que no es local avisa, como dice la fila 2, pero envía la credencial sin cifrar (`Q-065`); y «Acceso» falla, en vez de avisar, cuando el servicio pide credencial y las variables faltan o no valen (`Q-067`). Además añade la comprobación de `/metriques` de `diseno_tecnico.md` §5.5.

## 6. Validaciones y mensajes nuevos

Mensajes en catalán, como el resto del producto. El formato de los errores HTTP es el de la base (`docs/specs/api/README.md` §4).

| Situación | Respuesta | Mensaje | Qué queda guardado |
|---|---|---|---|
| Más de 300 escrituras por minuto desde una dirección | `429`, `LIM-429`, `Retry-After` | «Massa peticions seguides. Torna-ho a provar d’aquí a una estona.» | Nada |
| Credencial no válida tras 10 fallos en 5 minutos | `429`, `LIM-429`, `Retry-After` | El mismo | Nada |
| No se puede dejar el registro de auditoría de una escritura | `500`, `AUD-500` | «No s’ha pogut registrar l’acció i no s’ha fet.» | Nada |
| `PUT` o `DELETE` sobre `/metriques` | `405`, `MTR-405`, `Allow: GET, HEAD` | «Aquesta ruta només es pot llegir.» | Nada |
| La petición no llega entera en 30 s (`T-003`, `T-011`) | `408`, `PET-408`, y se cierra la conexión | «La petició ha trigat massa a arribar.» (`portal/serveix.py:855`; el catálogo de la base re-sincronizada ya trae este mismo texto, `docs/specs/api/README.md:84` @ `42f4619`, y `Q-084` sigue registrada) | Nada |
| La longitud declarada no son de 1 a 10 cifras, o la dirección no se puede descomponer (`T-009`) | `400`, `PET-400`, y se cierra la conexión | «El servidor no ha pogut llegir la petició.» (`portal/serveix.py:857`) | Nada |
| `/salut` cuando no se puede escribir en la carpeta de datos, aunque las carpetas existan (`T-009`) | `503`, `SAL-503` | «El servidor no pot desar l’expedient.» (`portal/serveix.py:1006`) | Nada |
| `copia.py`: la copia no coincide con su manifiesto, trae una ruta de fuera de la lista, un fichero de más de 1 MiB o que no es texto UTF-8 | Código de salida 1 | Qué fichero y por qué | Nada |
| `copia.py`: falla una escritura a mitad de la restauración | Código de salida 1 | Qué fichero; y que se ha vuelto a dejar lo que había | Lo que había antes |
| `copia.py restaura`: el destino no está vacío y no se ha pasado `--substitueix` | Código de salida 1 | Cuántos ficheros hay en el destino | Lo que había |
| `copia.py`, `fum.py`: argumentos incorrectos, dirección con usuario y contraseña dentro, o falta una de las dos variables de la credencial | Código de salida 2 | Cómo se usa | Nada |
| `fum.py`: una comprobación falla | Código de salida 1 | Una línea por comprobación, con `FALLA` y el motivo | Nada |
| `auditoria.py verifica`: cadena rota | Código de salida 1 | Número del primer registro que no encaja y por qué | Nada |

## 7. Estados nuevos

```mermaid
stateDiagram-v2
  state "Dirección de cliente" as D {
    [*] --> Normal
    Normal --> LimitadaEscrituras: escritura 301 en un minuto
    LimitadaEscrituras --> Normal: pasa la ventana
    Normal --> LimitadaAcceso: fallo 10 de credencial en 5 minutos
    LimitadaAcceso --> Normal: pasa la ventana
  }
  state "Copia" as K {
    [*] --> Creada: desa
    Creada --> Comprobada: comprova (coincide)
    Creada --> Rechazada: comprova (no coincide)
    Comprobada --> Restaurada: restaura
  }
  state "Cadena de auditoría" as A {
    [*] --> Integra
    Integra --> Integra: registro nuevo
    Integra --> Rota: alguien altera el fichero
    Rota --> Archivada: el administrador la archiva y empieza otra
  }
```

Durante `LimitadaAcceso`, una petición con la credencial correcta se atiende: el bloqueo solo afecta a los intentos con credencial no válida (`Q-023`). La escritura 301 es la del límite por defecto, que desde `T-013` se puede cambiar al desplegar.

## 8. Cobertura del alcance

| RF | Dónde está diseñado |
|---|---|
| RF-001 … RF-019 | §3, paso 3 (verificación; el diseño de cada módulo es el heredado: `disseny/` y `motor_cedial/contracte-m*.md`) |
| RF-020 | §3, línea de órdenes |
| RF-021 | §3, paso 1; §4 (accesibilidad) |
| RF-022 | §3, paso 2; §4 |
| RF-023 | §3, pipeline; §4 |
| RF-024 | §3, portal; `docs/specs/arquitectura.md` §4; la nota de la página del expediente de ejemplo, §4 (`T-016`); su nombre, §4 (`T-017`) |
| RF-025 | §3, paso 3 |
| RF-026 | §3, pasos 2 y 3; §4 (`T-014`: con contraseña el motor se carga) |
| RF-027 | §3, pasos 1 a 4; estados de la carpeta |
| RF-028 | §2 (acceso); §3, portal; §4 (`T-014`, `T-015`) |
| RF-029 | §5.1, §5.2, §6; el log base, en `docs/specs/observabilidad.md` §2; la guía, §4 (`T-015`) |
| RF-030 | §5.4, §6; la guía, §4 (`T-015`) |
| RF-031 | §5.5, §6; la guía, §4 (`T-015`) |

| HU | Flujo |
|---|---|
| HU-001 … HU-009 | §3 |
| HU-010 | §5.1 … §5.5 |
