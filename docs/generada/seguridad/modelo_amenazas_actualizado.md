# Modelo de amenazas actualizado — Avaluador CEDIAL

> **Tarea:** `T-F07-01` · **Control:** CT-45 (modelo actualizado) · **Documentos de la matriz:** n.º 10 y 65.
> **Estado:** propuesto, pendiente de aprobación del responsable. Nada está aprobado.
> **Describe:** el código de `5c089f8` (rama `kodex/arranque-y-cierre`; último cambio de código `44207d0`). Sustituye entero al borrador del 2026-12-06.
> **Parte de:** `docs/specs/seguridad/modelo_amenazas.md` tal como está en `5c089f8` (amenazas `A-01` a `A-23`, requisitos `RS-01` a `RS-14`, riesgos `R-014` a `R-019` propuestos) y de `docs/specs/incrementos/I01/diseno_tecnico.md` §6 (`A-24` a `A-32`). Otro agente está reescribiendo la base ahora mismo: este documento no la lee y puede diferir en los números nuevos.
> **Método:** el de la base (activos, fronteras, STRIDE). Cada control se ha buscado en el código y se cita `ruta:líneas @ 5c089f8`. **No se ha lanzado ninguna prueba contra ningún servicio.** «Construido» significa que está en el código y tiene prueba en la batería (545 pruebas, todas bien en `44207d0`, dato del agente que coordina); no significa que funcione en el entorno desplegado, que no existe.
> **Supuesto S-001, S-002:** entorno de validación con datos ficticios, sin producción. **Con datos reales este modelo no vale.**
> **Revisión que lo acompaña:** `docs/generada/revision_seguridad.md` (hallazgos `HS-nn`). Excepciones: `docs/generada/seguridad/excepciones.md` (`EX-nn`). Los números `R-020` a `R-026` son provisionales.
> **Segunda ejecución (2026-12-15):** corrige AU-04 y AU-11 de `docs/auditorias/T-F07-07.md` @ `b1ab940`: añade la amenaza **A-36** (el flujo `Verifica el desplegament` envía los secretos del repositorio a la dirección que escribe quien lo lanza) y el riesgo R-026, y da una excepción propuesta a A-18 (`EX-18`) y A-23 (`EX-19`), que solo remitían a R-001 y R-012. Los documentos citados van `@ b1ab940`; el código, `@ 5c089f8`.

## 1. Qué ha cambiado desde la base

| Cambio | Detalle |
|---|---|
| Controles que eran «a construir» y ya están | Auditoría (`portal/auditoria.py`), métricas, límite de escrituras y de credenciales, tiempo máximo por petición, cola de escucha, copia y restauración (`portal/copia.py`), prueba de humo (`portal/fum.py`), `/salut` que escribe |
| Defecto de la base corregido | A-13: el `500` ya no devuelve el texto del sistema (`portal/serveix.py:1150-1156`) |
| Riesgo de la base reducido | R-018 (acciones por etiqueta): todas fijadas por huella y la imagen de ZAP por resumen (`tests/test_workflows.py:246-266`) |
| Amenazas nuevas del incremento I01 | A-24 a A-32 (§4) |
| Amenazas nuevas de esta revisión | A-33, A-34, A-35 (§4) y, en la segunda ejecución, **A-36** (AU-04) |
| Frontera nueva | ⑧ Herramientas de operación (`copia.py`, `fum.py`) en la máquina del operador → servicio, con la credencial en una variable de entorno |
| Activo nuevo | AC-12: la credencial en las variables del operador y del CI (`secrets.CEDIAL_USUARI`, `secrets.CEDIAL_CONTRASENYA`, `.github/workflows/desplegament.yml:47-48`) |
| Amenaza que sigue sin control | A-17 (cambio sin revisión) y A-14 (datos reales por error): dependen de decisiones del responsable |

## 2. Activos y fronteras

Los activos AC-01 a AC-11 de la base siguen vigentes. AC-05 (auditoría), AC-06 (log y métricas) y AC-07 (copias) ya existen en código: `portal/auditoria.py:39`, `portal/serveix.py:287-354`, `portal/copia.py`.

```mermaid
flowchart LR
  subgraph F0["Internet — no fiable"]
    ANON["Cualquiera con la dirección"]
    VAL["Validador con la contraseña"]
    OTRO["Página de otro origen en el navegador del validador"]
  end
  subgraph F1["Plataforma — proveedor"]
    PROXY["Proxy HTTPS (no verificado)"]
    subgraph F2["Proceso: portal/serveix.py"]
      SRV["Servidor, límites, auditoría"]
    end
    VOL[("Volumen: expediente y .auditoria")]
    VARS["Variables con la credencial"]
  end
  subgraph F3["Cadena de construcción"]
    GH["GitHub: código y Actions"]
    RP["Railpack"]
    PYO["Publicaciones de Pyodide"]
  end
  subgraph F4["Navegador del usuario"]
    PAG["Páginas + motor en Pyodide"]
  end
  subgraph F5["Máquina del operador"]
    OPS["copia.py, fum.py, auditoria.py verifica"]
  end
  ANON -- "① HTTPS" --> PROXY
  VAL -- "① HTTPS + credencial" --> PROXY
  OTRO -. "A-33: script src" .-> PROXY
  PROXY -- "② HTTP" --> SRV
  SRV -- "③ ficheros" --> VOL
  VARS -- "④" --> SRV
  GH -- "⑤" --> RP --> SRV
  PYO -- "⑥ verificado" --> RP
  SRV -- "⑦ sitio y estado" --> PAG
  OPS -- "⑧ http o https + credencial" --> PROXY
```

| Frontera | Qué la cruza | Control construido (`ruta:líneas @ 5c089f8`) | Lo que falta |
|---|---|---|---|
| ① Internet → plataforma | Toda petición | Credencial opcional (`portal/serveix.py:1000-1011`); `noindex` (`portal/serveix.py:161`) | HTTPS y no servir `http://`: sin verificar (`T-F09-05`) |
| ② Proxy → proceso | HTTP; la dirección es la del proxy | Rutas, métodos, tamaños, tiempo y credencial validados en el proceso (`portal/serveix.py:814-843`, `portal/serveix.py:1097-1145`) | Qué dirección ve el proceso: Q-022 |
| ③ Proceso → volumen | Texto de la lista cerrada | Lista cerrada, UTF-8, 1 MiB, escritura atómica (`portal/serveix.py:592-597`, `portal/serveix.py:632-644`) | — |
| ④ Plataforma → proceso | Credencial y configuración | Variables; no se registran (`portal/serveix.py:91`, `portal/serveix.py:690-700`) | Longitud de la contraseña sin comprobar (HS-07) |
| ⑤ GitHub → despliegue | El código que se ejecuta; los secretos del repositorio, que el flujo `Verifica el desplegament` pasa a `fum.py` (`.github/workflows/desplegament.yml:47-52`) | Batería en la construcción (`railpack.json:9-16`); permisos de solo lectura en los flujos | **Rama principal sin proteger, sin segunda revisión** (R-003, R-010); la dirección a la que `fum.py` envía la credencial la escribe quien lanza el flujo (A-36) |
| ⑥ Pyodide → construcción | El intérprete | Tamaño y SHA-256 contra el `lock` (`portal/obte_pyodide.py:77-111`) | Sin escaneo de vulnerabilidades del intérprete (A-35) |
| ⑦ Servidor → navegador | Código y datos guardados por terceros | CSP, tipos exactos, JSON ASCII, escapado, huellas del motor (`portal/serveix.py:140-162`, `portal/serveix.py:683-687`, `motor/executor.mjs:77-99`) | Inclusión de `expedient.js` desde otro origen (A-33); `'unsafe-inline'` |
| ⑧ Operador → servicio | Credencial en una cabecera; el zip de la copia | Variables de entorno, dirección sin `usuario@` (`portal/copia.py:325-339`, `portal/fum.py:145-149`) | `http` a una dirección no local: `copia.py` no avisa, `fum.py` avisa y envía (Q-065, Q-073). Nada comprueba que la dirección sea la del servicio (`portal/fum.py:135-154`; A-36) |

## 3. Actores

| Actor | Capacidad | Motivación |
|---|---|---|
| Anónimo en Internet | Conoce la dirección; sin credencial | Curiosidad, vandalismo, automatismos |
| Persona con la contraseña | Leer, cambiar y vaciar todo el expediente | Error; mala fe, menos probable |
| Página de otro origen visitada por un validador | Pedir al navegador del validador recursos del servicio (A-16, A-33) | Ataque oportunista |
| Quien accede a la cuenta de GitHub o de Sliplane | Cambiar código, variables o volumen | Ataque dirigido |
| Tercero en la cadena de suministro | Alterar un artefacto de construcción | Ataque oportunista |
| El propio equipo (una persona) | Desplegar sin segunda revisión (R-003, R-010) | Error |

## 4. Amenazas y su control verificado

«Estado» es lo que dice el código: **Construido** (en código y con prueba), **Parcial**, **Sin control técnico**, **No verificable** (depende de la plataforma). Impacto y probabilidad: A, M, B. El residual es una propuesta.

| ID | STRIDE | Amenaza (resumen) | Control verificado (`ruta:líneas @ 5c089f8`) | Estado | Residual | R / HS / EX |
|---|---|---|---|---|---|---|
| A-01 | S | Sitio abierto por no configurar la credencial | Una sola variable → no arranca (`portal/serveix.py:693-699`; `tests/test_desplegament.py:589-599`); línea de arranque «obert» (`portal/serveix.py:1232-1239`); la prueba de humo avisa (`portal/fum.py:325-332`; `tests/test_fum.py:575-618`) | Construido | M: abrir es una opción legítima | R-011, R-005; EX-04 |
| A-02 | S | Fuerza bruta contra la contraseña compartida | `compare_digest` (`portal/serveix.py:1006`); 10 fallos por 5 min y `429` (`portal/serveix.py:209`, `portal/serveix.py:983-998`; `tests/test_limits.py:100-118`); auditoría y métrica de cada fallo (`portal/serveix.py:489-494`, `portal/serveix.py:990-991`). La credencial correcta pasa durante el bloqueo (Q-023); no se comprueba la longitud (Q-142; Q-156 es la misma pregunta) | Parcial | M | R-016; HS-07; EX-03 |
| A-03 | I | La credencial se expone: sin HTTPS, en un log, en el repositorio | Nunca en el log ni en la auditoría (`tests/test_observabilitat.py:279-299`, `tests/test_auditoria.py:169-186`); herramientas leen variables de entorno y rechazan `usuario@` (`portal/copia.py:325-339`; `tests/test_copia.py:726`); gitleaks en el CI (`.github/workflows/qualitat.yml:54-65`, no ejecutado). **Las herramientas envían la credencial por `http` a direcciones no locales** (`portal/copia.py:225-229`, `portal/fum.py:241-242`). HTTPS: no verificable | Parcial | M (antes B) | R-016, R-021; HS-01; EX-05 |
| A-04 | T | Alguien con acceso cambia o vacía el expediente | Auditoría con huellas antes y después (`portal/auditoria.py:173-198`; `tests/test_auditoria.py:67-115`); copia y restauración (`portal/copia.py`; `tests/test_copia.py:228-305`); límite de escrituras (`portal/serveix.py:1117-1119`) | Construido | M: se detecta y se recupera, no se impide | R-011; EX-03 |
| A-05 | T, E | Escritura o lectura fuera de la lista cerrada | Dos tramos, ambos en la lista (`portal/serveix.py:592-597`); el sitio sale de memoria (`portal/serveix.py:246-264`, `portal/serveix.py:1040-1048`); `tests/test_desplegament.py:156-172`, `tests/test_desplegament.py:402-448` | Construido | B | — |
| A-06 | T, E | Texto guardado que se ejecuta en otro navegador (XSS almacenado) | Estado en JSON ASCII (`portal/serveix.py:683-687`; `tests/test_desplegament.py:487-510`); tipos exactos y `nosniff` (`portal/serveix.py:120-134`, `portal/serveix.py:159`); escapado en revisor, pipeline y actores (`revisor/index.html:269`, `pipeline/index.html:42`, `revisor/actors-rols.js:4`; `tests/test_escapament_html.py:104-133`); CSP sin orígenes externos (`portal/serveix.py:140-153`). **`'unsafe-inline'`**; formulario y demo sin prueba de valor hostil propia. La función de escapado está copiada seis veces (`demo/index.html:91`, `formulari/index.html:305`, `pipeline/index.html:42`, `revisor/index.html:269`, `revisor/actors-rols.js:4`, `revisor/objectes-m06.js:25`); la del formulario no escapa la comilla simple (`formulari/index.html:305`). La auditoría leyó las 21 líneas de inserción y no halló un valor sin escapar (`docs/auditorias/T-F07-07.md:72-76` @ `b1ab940`); es una lectura, no una prueba | Parcial | M | R-005; HS-08 |
| A-07 | T | Un fichero del motor llega alterado | Huella de cada fichero contra el manifiesto antes de montarlo; rutas sin `..`; solo ficheros del origen (`motor/executor.mjs:63-99`; `motor/treballador.mjs:9-18`; `tests/test_motor_navegador.py:578`). No protege frente a un servidor comprometido | Construido | B frente a corrupción; no frente a servidor comprometido | HS-10; EX-14 |
| A-08 | T | Un artefacto de construcción se altera | Pyodide por tamaño y SHA-256 (`portal/obte_pyodide.py:77-111`); herramientas con `--require-hashes` (`.github/workflows/qualitat.yml:33-34`); acciones por huella e imagen de ZAP por resumen (`tests/test_workflows.py:246-266`); SBOM. Versiones de Python y Node no exactas; Railpack sin fijar; imagen de un tercero | Parcial | B/M | R-014, R-018 (reducido), R-023; HS-12; EX-T06 |
| A-09 | D | Agotamiento de recursos | 1 MiB y cuerpo mayor no leído (`portal/serveix.py:108`, `portal/serveix.py:1106-1108`); 30 s para recibir la petición entera (`portal/serveix.py:737-764`; `tests/test_limits.py:219-294`); 300 escrituras por minuto; cola de 128 (`portal/serveix.py:1165`). **Sin tope de hilos; cuerpo leído antes de autenticar; descarga lenta sin tope total; las peticiones sin cabecera `Authorization` no cuentan** | Parcial | M | R-015, R-022; HS-03, HS-04; EX-07 |
| A-10 | D | El bloqueo deja fuera a legítimos que comparten dirección | La credencial correcta entra durante el bloqueo; sin credencial no cuenta (`portal/serveix.py:1000-1011`; `tests/test_limits.py:100-118`) | Construido | B | — |
| A-11 | R | Nadie sabe quién cambió algo | Auditoría con actor (usuario compartido o `anonim`), origen, momento y correlación (`portal/auditoria.py:173-198`). Origen = dirección del proxy (Q-022) | Parcial | M: se sabe qué y cuándo, no quién | R-011, R-024; EX-03, EX-15 |
| A-12 | T, R | Alteración o borrado de la auditoría | Cadena de huellas; verificación con código 1; el fichero no se sirve ni lo borra «vaciar» (`portal/auditoria.py:16-27`, `portal/auditoria.py:114-130`; `tests/test_auditoria.py:116-168`, `tests/test_auditoria.py:280-289`). Borrar el fichero entero no se detecta si la última huella no está fuera | Parcial | M | R-017; HS-11; EX-13 |
| A-13 | I | Un error revela detalles internos | Catálogo de errores; texto fijo; el detalle va solo al log (`portal/serveix.py:175-196`, `portal/serveix.py:934-951`, `portal/serveix.py:1150-1156`; `tests/test_observabilitat.py:186-255`); `Server` sin versión (`portal/serveix.py:769-770`) | Construido (corregido) | B | — |
| A-14 | I | Datos personales o de pacientes reales en un expediente compartido y sin cifrar | Solo avisos de uso (`formulari/index.html:93`; `GUIA-VALIDACIO.md:8-9`); «vaciar» lo borra para todos | Sin control técnico | A/M | R-005; EX-08 |
| A-15 | E, D | Una entrada hace que el motor ejecute algo o bloquee el navegador | Claves repetidas, números no finitos, más de 100 niveles rechazados (`motor_cedial/__main__.py:10-14`, `motor_cedial/__main__.py:58-70`); 5 MiB; 120 s; hilo aparte (`motor/executor.mjs:10`, `motor/expedient.js:25`); el servidor no interpreta lo guardado | Construido | B | — |
| A-16 | S, T | CSRF y clickjacking | Solo `PUT` y `DELETE`; `OPTIONS` → `501`; ninguna cabecera `Access-Control-*` (`portal/serveix.py:868-869`; `tests/test_limits.py:417-438`); `form-action 'none'`, `frame-ancestors 'none'`, `X-Frame-Options: DENY` (`portal/serveix.py:150-151`, `portal/serveix.py:160`) | Construido | B | — |
| A-17 | T, E | Un cambio llega a la rama desplegada sin revisión | Ni el CI ni la construcción publican con la batería en rojo (`railpack.json:13`; `tests/test_workflows.py:53-95`); permisos mínimos; CodeQL (no ejecutado). **Rama sin proteger; una sola persona** | Sin control técnico | A | R-003, R-010; HS-05, HS-06; EX-01, EX-02 |
| A-18 | T | Un resultado guardado se presenta como calculado por el motor | La página solo da un módulo por evaluado si el resultado corresponde a su entrada: comprueba el módulo y la huella de la entrada (`motor/expedient.js:70-84`); `KPI-01` cuenta ficheros sin comprobar autenticidad (`portal/serveix.py:673-681`). Quien tiene la credencial puede escribir un `resultat.json` coherente con una entrada que él mismo ha escrito; el motor marca cada resultado como no aprobado | Parcial | M | R-001; **EX-18** (propuesta, AU-11) |
| A-19 | T, I | Copia alterada, o que escribe fuera de la lista al restaurar | Todo se valida antes de escribir; solo rutas de la lista; sin extraer a disco; sin nombres repetidos; tope 1 MiB por entrada (`portal/copia.py:382-440`; `tests/test_copia.py:306-332`, `tests/test_copia.py:362-452`). Sin cifrar: quien altere la copia puede rehacer el manifiesto | Construido | M | EX-08 |
| A-20 | T | La prueba de humo destruye trabajo | Solo escribe con `--escriu`, un fichero, si no existe, y lo borra pase lo que pase (`portal/fum.py:445-500`; `tests/test_fum.py:444-574`) | Construido | B | — |
| A-21 | T | Inyección en el log | Una línea JSON ASCII; ruta a 200 y método a 16 caracteres; identificador solo con patrón (`portal/serveix.py:170`, `portal/serveix.py:305-321`, `portal/serveix.py:897-899`; `tests/test_observabilitat.py:137-153`, `tests/test_observabilitat.py:591-600`) | Construido | B | — |
| A-22 | T | Fuente normativa obsoleta | Fuera del software: revisión semestral (`referencies/README.md:3`) | Fuera del código | El del resumen | R-006 |
| A-23 | D, T | El volumen se pierde y cada despliegue vacía el expediente | `/salut` responde `503` si no se puede escribir (`portal/serveix.py:569-590`, `portal/serveix.py:1019-1024`; `tests/test_observabilitat.py:539-590`); copia y restauración (`portal/copia.py`); aviso (`portal/README.md:120`). El volumen real: sin verificar | Parcial | M | R-012; **EX-19** (propuesta, AU-11); `T-F09-05` |
| A-24 | I | `/metriques` revela actividad, versión y entorno | Misma credencial que el sitio; etiquetas sin texto del cliente; versión y entorno limpiados (`portal/serveix.py:445-446`, `portal/serveix.py:1013-1017`; `tests/test_metriques.py:142-155`, `tests/test_metriques.py:194-208`). **Con el sitio abierto, también abierto** | Construido | B/M | EX-04 |
| A-25 | D, T | Zip preparado | Ver A-19 | Construido | B | — |
| A-26 | I | La credencial queda en la terminal, en una salida o viaja sin cifrar | Solo por variables; la salida no la imprime (`tests/test_copia.py:726`, `tests/test_fum.py:619`). Por `http` no local: ver A-03 | Parcial | M | R-021; HS-01 |
| A-27 | D | La tabla de direcciones o la auditoría crecen sin fin | 10 000 direcciones como máximo y las más viejas se olvidan (`portal/serveix.py:211`, `portal/serveix.py:388-399`; `tests/test_limits.py:167-187`); las peticiones limitadas no se auditan (`portal/serveix.py:985-988`); alerta AL-06 sin sistema que la evalúe. El registro de auditoría solo crece, sin rotación ni retención, y guarda la dirección de red (`portal/auditoria.py:200-215`, `portal/auditoria.py:44-48`; H-10 de `docs/generada/revision_codigo.md:65` @ `b1ab940`; Q-122, Q-150) | Parcial | B | R-015; **EX-17** (propuesta, AU-11) |
| A-28 | T | Restaurar una copia antigua borra trabajo | Con el destino lleno, se exige `--substitueix` (`portal/copia.py:554-557`, `portal/copia.py:595`; `tests/test_copia.py:453-483`) | Construido | M | — |
| A-29 | D | `/salut` escribe en el volumen | Lo visto vale 5 s; el fichero es vacío y se borra (`portal/serveix.py:224-228`, `portal/serveix.py:569-590`; `tests/test_observabilitat.py:564-590`) | Construido; plataforma sin verificar | B | — |
| A-30 | D | Una línea de log crece sin límite | `retalla` y `MAXIM_METODE`, `MAXIM_DETALL` (`portal/serveix.py:230`, `portal/serveix.py:275-277`; `tests/test_observabilitat.py:591-600`) | Construido | B | — |
| A-31 | D | El límite de escrituras mal configurado | Entero de 1 a 100 000 o no arranca (`portal/serveix.py:717-724`; `tests/test_limits.py:385-410`). La línea de arranque no dice el límite en vigor | Construido | B | — |
| A-32 | D | Conexiones simultáneas rechazadas en silencio | Cola de 128 (`portal/serveix.py:1165`; `tests/test_limits.py:341-352`); no hay medida de las no aceptadas | Parcial | B/M | — |
| **A-33** | I, T | **Nueva.** Una página de otro origen incluye `GET /dades/expedient.js` con una etiqueta `script` y lee todo el expediente, si el navegador envía la credencial recordada (PP-14) | Ninguno: ninguna cabecera limita quién incluye el recurso (`portal/serveix.py:155-162`, `portal/serveix.py:1068-1069`). CORS no lo cubre (no es una lectura con `fetch`). Leído en el código, no probado | **Sin control** | M | R-020; HS-02; Q-094; EX-06 |
| **A-34** | I | **Nueva.** En un equipo compartido quedan datos en el navegador: borrador del formulario en `localStorage` y respuestas con `no-cache` (que revalida pero no impide guardar); la autenticación básica no se cierra | Ninguno técnico (`formulari/index.html:460-469`; `portal/serveix.py:156`). Aviso de uso | Sin control técnico | B (datos ficticios) | R-005; HS-08, HS-09; EX-09, EX-10 |
| **A-35** | T | **Nueva.** Una vulnerabilidad en un componente que nada escanea: Pyodide, el Python y el Node de la plataforma, la imagen | `pip-audit` solo cubre las herramientas de desarrollo (`scripts/qualitat.py:289-290`); el intérprete se verifica por huella, no por vulnerabilidades (`portal/obte_pyodide.py:77-111`); alertas de dependencias del repositorio desactivadas (medido en `45703f0`, `docs/generada/repositorio.md` §6) | Sin control | M | R-023; HS-12; EX-T06 |
| **A-36** | I, S | **Nueva (segunda ejecución, AU-04).** Quien lanza a mano el flujo `Verifica el desplegament` escribe la dirección; el flujo la pasa a `portal/fum.py` junto con `secrets.CEDIAL_USUARI` y `secrets.CEDIAL_CONTRASENYA`, y un servicio que no es el del proyecto y responde `401` a la portada recibe la credencial, también por `http` (H-01 de `revision_codigo.md`; Q-148) | **Existentes:** solo lo lanza quien tiene permiso de escritura en el repositorio (regla de GitHub, no verificable desde el código: la rama no se ha subido); la dirección y las opciones llegan por entorno y no dentro de la orden (`.github/workflows/desplegament.yml:39-52`; `tests/test_workflows.py:151-165`); `fum.py` solo envía la credencial a un servicio que la pide (`portal/fum.py:9-11`, `portal/fum.py:223-224`, `portal/fum.py:302-309`), no sigue redirecciones (`portal/fum.py:236-237`), rechaza `usuario@` en la dirección (`portal/fum.py:145-149`) y no la imprime. **Faltan:** ninguna comprobación de que la dirección sea la del servicio (`portal/fum.py:135-154`); el trabajo no declara `environment:` ni condición (`.github/workflows/desplegament.yml:30-52`); por `http` solo hay un aviso (`portal/fum.py:320-322`) | Parcial | M (impacto A, probabilidad B) | R-026; HS-15; Q-148; EX-16 |

Amenazas base que ya no tienen un control pendiente de construir: A-04, A-09 (parte), A-12, A-13, A-16, A-19, A-20, A-21, A-24, A-25, A-27, A-28.

## 5. Requisitos de seguridad: estado

| ID | Requisito (resumen) | Verificación en `5c089f8` | Estado |
|---|---|---|---|
| RS-01 | Cabeceras en el 100 % de las respuestas | `tests/test_desplegament.py:173-197`; `tests/test_fum.py:355-376` | Construido |
| RS-02 | 0 ficheros fuera de la lista o de más de 1 MiB | `tests/test_desplegament.py:402-486` | Construido |
| RS-03 | Contraseña de 20 caracteres aleatorios, fuera del repositorio, rotada | **El código no la comprueba** (`portal/serveix.py:690-700`); gitleaks sin ejecutar | Parcial (HS-07) |
| RS-04 | 0 credenciales, cuerpos o consultas en el log y la auditoría | `tests/test_observabilitat.py:279-299`; `tests/test_auditoria.py:169-186` | Construido |
| RS-05 | Todo error lleva código del catálogo y ningún detalle interno | `tests/test_observabilitat.py:186-255` | Construido |
| RS-06 | Toda acción sensible deja registro de auditoría y la alteración se detecta | `tests/test_auditoria.py:67-168` | Construido |
| RS-07 | Escrituras y autenticaciones fallidas limitadas por dirección | `tests/test_limits.py:60-118` | Construido (dirección = proxy, Q-022) |
| RS-08 | Solo `PUT` y `DELETE` cambian el estado y ninguna respuesta habilita otro origen | `tests/test_limits.py:417-438` | Construido |
| RS-09 | 0 hallazgos críticos o altos sin excepción en SAST, dependencias y secretos | `ruff` con reglas `S` y `pip-audit`: verdes en `44207d0` (dato del agente que coordina); CodeQL, gitleaks y ZAP: **sin ejecutar** | `PENDING` |
| RS-10 | Intérprete y paquete del motor solo si coinciden con sus huellas | `tests/test_motor_navegador.py:578`; `portal/obte_pyodide.py:86-111` | Construido |
| RS-11 | Una restauración no escribe nada si la copia no coincide | `tests/test_copia.py:306-452` | Construido |
| RS-12 | Ninguna conexión inactiva retiene un hilo más de 30 s | `tests/test_limits.py:219-294` | Construido (recepción) |
| RS-13 | Solo HTTPS | `portal/fum.py` avisa (`portal/fum.py:301`, `portal/fum.py:320-322`); el servicio no lo comprueba | No verificable (`T-F09-05`) |
| RS-14 | Ningún valor cargado llega a una página sin escapar; nada de otro origen | `tests/test_escapament_html.py:104-133`; `tests/test_portal.py:164` | Parcial: sin prueba propia en formulario y demo |

## 6. Riesgos: propuesta para el registro del resumen (§15)

Se proponen sin aprobar. Los números son provisionales. R-014 a R-019 son los de la base de amenazas, aún no en el resumen.

| ID | Riesgo | Estado propuesto | Imp. | Prob. | Tratamiento |
|---|---|---|---|---|---|
| R-014 | La imagen la produce Railpack y no se inspecciona | Sin cambio | M | B | Verificar usuario y versión en `T-F09-05` |
| R-015 | Nadie evalúa las alertas | Sin cambio | M | M | Revisión manual semanal; Q-024 |
| R-016 | Credencial compartida débil, filtrada o sin rotar | Cambiado: el código no comprueba la longitud | M | M | CP-04 (aviso); rotación en `T-F10-02` |
| R-017 | Auditoría perdida entera | Sin cambio | M | M | Guardar la última huella fuera |
| R-018 | Acciones fijadas por etiqueta | **Reducido**: todas por huella | B | B | Proponer cerrarlo; queda la imagen de Railpack (R-014) |
| R-019 | Sin prueba automática en navegador real | Sin cambio | M | M | Revisión manual |
| R-020 | `expedient.js` incluible desde otro origen (A-33) | Nuevo | M | B | CP-02 o `EX-06` |
| R-021 | Las herramientas envían la credencial por `http` a direcciones no locales (A-03, A-26) | Nuevo | A | B | CP-01 o `EX-05` |
| R-022 | Cuerpo leído antes de autenticar y sin tope de hilos (A-09) | Nuevo | M | B | `EX-07` o CP-03 |
| R-023 | Componentes sin escaneo de vulnerabilidades: intérprete del navegador, Python y Node de la plataforma, imagen (A-35) | Nuevo | M | B | Propuesta a `T-F07-02`; `EX-T06` |
| R-024 | La dirección del cliente es la del proxy: límites y auditoría no distinguen personas (Q-022) | Nuevo | M | A | Verificar en `T-F09-05`; `EX-15` |
| R-025 | Ningún análisis del CI se ha ejecutado: se desconocen sus resultados | Nuevo | M | M | Subir la rama (decisión del responsable) |
| R-026 | El flujo `Verifica el desplegament` envía los secretos del repositorio a la dirección que escribe quien lo lanza (A-36) | Nuevo | A | B | CP-05 (acotar la dirección) o `EX-16` |
| R-011 | Cambios sin constancia de quién | Cambiado: auditoría y copia ya construidas | M | A | Actualizar el tratamiento; sigue sin identidad individual |
| R-012 | Un despliegue sin volumen vacía el expediente | Cambiado: copia construida; volumen sin hacer | M | A | `T-F09-05` |
| R-003, R-010 | Rama sin proteger; una sola persona | Sin cambio | A | A | `EX-01`, `EX-02` |

## 7. IA

Sin cambio respecto de la base: la aplicación no incorpora modelos ni llamadas a servicios de IA (`portal/serveix.py:25`; resumen §11.2), y el análisis de amenazas específicas de IA es `N/A` propuesto. En el desarrollo, el código lo escribe un agente de IA a petición del responsable (R-010); el control es el test primero, el CI, las auditorías y la revisión del responsable, y el agente no recibe credenciales ni datos reales (resumen §11.1).

## 8. Lo que no se ha verificado

Que la plataforma termina HTTPS y no sirve `http://`; qué dirección de cliente ve el proceso; el tiempo máximo y los límites de conexiones del proxy; el usuario con el que corre el proceso; la retención de los logs; la región de alojamiento; que el navegador envíe la credencial recordada a una etiqueta `script` de otro origen (A-33); cualquier resultado de CodeQL, gitleaks o ZAP; el rendimiento en el entorno desplegado. Que quien lanza `desplegament.yml` necesita permiso de escritura y qué más puede hacer con él (A-36). Todo ello pasa a `T-F09-05` y a la prueba de penetración (`T-F07-05`, `PENDING`: nadie la ha hecho).
