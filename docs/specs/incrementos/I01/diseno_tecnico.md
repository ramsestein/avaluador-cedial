# Incremento I01 — Diseño técnico

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-I01-02`, petición `P-001`).
> **Alcance:** `docs/specs/incrementos/I01/alcance.md`. **Diseño funcional:** `docs/specs/incrementos/I01/diseno_funcional.md`.
> **Base que sigue:** `docs/specs/arquitectura.md`, `modelo_datos.md`, `api/`, `seguridad/modelo_amenazas.md`, `observabilidad.md`, `estrategia_testing.md` y ADR-001 … ADR-010.
> **Citas:** comprobadas el 2026-12-14 contra el commit `77d3cf3`.

## 1. Punto de partida

En `77d3cf3` el servidor ya tiene la base que construyó `T-F04-03` y las métricas de `T-001`:

| Pieza | Dónde | Tarea |
|---|---|---|
| Catálogo de errores: código → estado y nivel | `portal/serveix.py:153-171` | `T-F04-03` (`MTR-405`: `T-001`) |
| Log: una línea JSON por hecho | `Registre`, `portal/serveix.py:227-262` | `T-F04-03` |
| Identificadores de la petición | `portal/serveix.py:543-553` | `T-F04-03` |
| Anotación de cada respuesta, ya enviada | `Peticio.anota`, `portal/serveix.py:583-608` | `T-F04-03`, `T-001` |
| Salud que mira las carpetas | `portal/serveix.py:405-407`, `:672-677` | `T-F04-03` |
| Contadores y su publicación | `Metriques`, `portal/serveix.py:265-371`; `:666-670` | `T-001` |
| Qué es una autenticación fallida: una credencial enviada que no es la esperada; pedir sin credencial no lo es | `portal/serveix.py:653-664` | `T-F04-03` |

**El log, la correlación, los códigos de error y la salud no son tareas de este incremento:** son de la base (`T-F04-03`). I01 construye sobre ellos.

**Tres tareas se implementaron, una de ellas en parte, mientras se escribía este diseño:** `T-001` (commits `c5676e1`, test en rojo, y `77d3cf3`, código), `T-002` (`b1fc5e9` y `9bdff5a`) y el límite de `T-003` (`32c80e5` y `552385d`). Sus apartados (§5.1, §5.2 y §5.3) describen lo implementado, comprobado leyendo el código y los nombres de sus pruebas, no ejecutándolo. Las citas de líneas son de `77d3cf3`: `T-002` cambia después `portal/serveix.py` y las desplaza.

**Decisiones base que cambian:** ninguna. El incremento añade códigos al catálogo (`MTR-405`, `AUD-500`, `LIM-429`, `PET-408`), ya recogidos en `docs/specs/api/README.md` §5, y no necesita ningún ADR nuevo: sus decisiones caben en ADR-006 (carpetas), ADR-007 (solo biblioteca estándar) y ADR-008 (observabilidad en un proceso).

## 2. Ficheros que toca cada tarea

| Tarea | Crea | Modifica |
|---|---|---|
| `T-001` | `tests/test_metriques.py`, `tests/servidor_de_prova.py` | `portal/serveix.py` |
| `T-002` | `portal/auditoria.py`, `tests/test_auditoria.py` | `portal/serveix.py` |
| `T-003` | `tests/test_limits.py` | `portal/serveix.py` |
| `T-004` | `portal/copia.py`, `tests/test_copia.py` | — |
| `T-005` | `portal/fum.py`, `tests/test_fum.py` | — |
| `T-006` | `tests/test_accessibilitat.py` | Las páginas que incumplan: `index.html`, `demo/`, `formulari/`, `revisor/`, `pipeline/`, `motor/` |
| `T-007` | `tests/performance/carrega.py` | — |
| `T-008` | — | `tests/test_m11.py`, `tests/test_m12.py` |

Reglas comunes: solo biblioteca estándar (ADR-007); nombres, mensajes y comentarios del producto en catalán (`AGENTS.md` §17); ninguna tarea toca `motor_cedial/` (ADR-004); las órdenes nuevas toman la lista cerrada, el límite de tamaño y el formato de `portal/serveix.py` (`CARPETES`, `LIMIT`, `FORMAT_CARPETES`, `portal/serveix.py:84-93`) y no los repiten.

## 3. Entidades

Las definiciones están en `docs/specs/modelo_datos.md` §3. Aquí, lo que el incremento precisa.

| Entidad | Dónde vive | Campos | RF |
|---|---|---|---|
| Registro de auditoría | `<carpeta de datos>/.auditoria/registre.jsonl`, una línea por registro, solo se añade | `n`, `timestamp`, `actor`, `origen`, `accio`, `recurs`, `resultat`, `estat`, `abans_sha256`, `despres_sha256`, `mida`, `correlation_id`, `anterior`, `empremta` (`modelo_datos.md` §3.2) | RF-029 |
| Copia del expediente | Un fichero zip que elige quien la hace | `manifest.json` (`format: cedial-copia-1.0`, `creada`, `origen`, `fitxers: [{ruta, mida, sha256}]`) y `dades/<carpeta>/<fichero>` (`modelo_datos.md` §3.3) | RF-030 |
| Contadores | Memoria del proceso; se reinician con él | §5.1 | RF-029 |
| Ventanas del límite | Memoria del proceso | Por dirección de cliente: instantes de las escrituras del último minuto y de los fallos de credencial de los últimos 5 minutos. Como máximo 10 000 direcciones | — (`Q-026`) |

Integridad del registro de auditoría: `n` correlativo desde 1; `anterior` es la `empremta` del registro anterior (64 ceros en el primero); `empremta` es el SHA-256 del JSON canónico del registro sin ese campo (claves ordenadas, separadores `,` y `:`, UTF-8).

Ninguna de las cuatro entra en la lista cerrada del expediente ni se sirve por HTTP, salvo los contadores, que se publican en `/metriques`.

## 4. Endpoints

| Ruta | Métodos | Qué cambia | Tarea | RF |
|---|---|---|---|---|
| `/metriques` | `GET`, `HEAD` (`PUT` y `DELETE`: `405`, `MTR-405`) | Nueva | `T-001` | RF-029 |
| `/dades/{carpeta}/{fitxer}` | `PUT`, `DELETE` | Respuestas nuevas: `429` (`LIM-429`) y `500` por `AUD-500`; cada petición deja un registro de auditoría | `T-002`, `T-003` | RF-029 |
| `/dades/` | `DELETE` | Ídem | `T-002`, `T-003` | RF-029 |
| Cualquiera, con una credencial no válida | Todos | `429` (`LIM-429`) tras 10 fallos en 5 minutos; cada `401` por credencial no válida deja un registro de auditoría | `T-002`, `T-003` | RF-029 |
| Cualquiera | Todos | `408` (`PET-408`) si la petición no llega entera en 30 s | `T-003` | — |

No hay más rutas nuevas: la auditoría no se sirve, y la copia, la restauración y la prueba de humo usan las rutas existentes.

### Fragmento OpenAPI

Extraído de `docs/specs/api/openapi.yaml` con un guion, de modo que no puede diferir del contrato base: la ruta de métricas, y las respuestas nuevas de la escritura de un fichero con los componentes que necesitan.

```yaml
openapi: "3.0.3"
info:
  title: "Avaluador CEDIAL: lo que construye el incremento I01"
  version: "1.0.0"
paths:
  /metriques:
    get:
      tags:
        - "operación"
      operationId: "metriques"
      summary: "Métricas del servicio en el formato de texto de Prometheus"
      description: "Protegida por la misma credencial que el resto. El catálogo de métricas está en docs/specs/observabilidad.md, apartado 4. PUT y DELETE sobre esta ruta responden 405 con Allow: GET, HEAD y el código MTR-405. Las lecturas correctas se registran con nivel DEBUG."
      x-estado: "a construir en T-001 (I01): en el commit 73e21de esta ruta responde 404; implementada despues, en el commit 77d3cf3"
      x-operation: "metriques"
      parameters:
        - $ref: "#/components/parameters/X-Correlation-ID"
        - $ref: "#/components/parameters/traceparent"
      responses:
        "200":
          description: "Métricas, una por línea, con sus líneas HELP y TYPE."
          headers:
            X-Correlation-ID:
              $ref: "#/components/headers/X-Correlation-ID"
          content:
            "text/plain; version=0.0.4; charset=utf-8":
              schema:
                type: "string"
              example: "# HELP cedial_peticions_total Respostes enviades, per mètode i estat.\n# TYPE cedial_peticions_total counter\ncedial_peticions_total{metode=\"GET\",estat=\"200\"} 42\n"
        "401":
          $ref: "#/components/responses/NoAutorizado"
        "500":
          $ref: "#/components/responses/ErrorInterno"
    head:
      tags:
        - "operación"
      operationId: "metriquesSinCuerpo"
      summary: "Como GET, sin cuerpo"
      x-estado: "a construir en T-001 (I01): en el commit 73e21de esta ruta responde 404; implementada despues, en el commit 77d3cf3"
      x-operation: "metriques"
      parameters:
        - $ref: "#/components/parameters/X-Correlation-ID"
        - $ref: "#/components/parameters/traceparent"
      responses:
        "200":
          description: "Métricas, una por línea, con sus líneas HELP y TYPE."
          headers:
            X-Correlation-ID:
              $ref: "#/components/headers/X-Correlation-ID"
        "401":
          $ref: "#/components/responses/NoAutorizado"
        "500":
          $ref: "#/components/responses/ErrorInterno"
  /dades/{carpeta}/{fitxer}:
    put:
      operationId: "carpetesDesa"
      summary: "Guarda un fichero del expediente"
      parameters:
        - $ref: "#/components/parameters/carpeta"
        - $ref: "#/components/parameters/fitxer"
        - $ref: "#/components/parameters/X-Correlation-ID"
        - $ref: "#/components/parameters/traceparent"
        - $ref: "#/components/parameters/Content-Length"
      responses:
        "429":
          $ref: "#/components/responses/Limitado"
        "500":
          description: "El servidor no ha podido escribir el fichero (DAD-500), no ha podido dejar el registro de auditoría y por eso no ha hecho la acción (AUD-500), o ha fallado de forma inesperada (INT-500). El cuerpo no incluye el texto del error del sistema: va al log."
          x-error-codes:
            - "DAD-500"
            - "AUD-500"
            - "INT-500"
          x-estado: "El 500 existe y hoy devuelve el texto del error del sistema; DAD-500 e INT-500 sin ese texto, a construir en T-F04-03 (base); AUD-500, a construir en T-002 (I01)"
          headers:
            X-Error-Code:
              $ref: "#/components/headers/X-Error-Code"
            X-Correlation-ID:
              $ref: "#/components/headers/X-Correlation-ID"
          content:
            "text/plain; charset=utf-8":
              schema:
                $ref: "#/components/schemas/MensajeDeError"
components:
  securitySchemes:
    credencialCompartida:
      type: "http"
      scheme: "basic"
      description: "Autenticación básica con una única credencial compartida (CEDIAL_USUARI y CEDIAL_CONTRASENYA). Si las variables no están, el servidor es abierto y no pide credencial. No hay perfiles ni permisos: quien entra puede leer, cambiar y vaciar el expediente."
  parameters:
    X-Correlation-ID:
      name: "X-Correlation-ID"
      in: "header"
      required: false
      description: "Identificador de correlación del llamante. Se acepta si cumple el patrón; si no, se usa el trace_id. A construir en T-F04-03."
      schema:
        type: "string"
        pattern: "^[A-Za-z0-9._-]{8,64}$"
    traceparent:
      name: "traceparent"
      in: "header"
      required: false
      description: "Cabecera W3C Trace Context. Si llega y es válida, su identificador de traza (32 dígitos hexadecimales) es el trace_id del log; si no, se genera uno. A construir en T-F04-03."
      schema:
        type: "string"
      example: "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    carpeta:
      name: "carpeta"
      in: "path"
      required: true
      description: "Carpeta del expediente: una por etapa del circuito."
      schema:
        type: "string"
        enum:
          - "formulari"
          - "revisio"
          - "M00"
          - "M01"
          - "M02"
          - "M03"
          - "M04"
          - "M05"
          - "M06"
          - "M07"
          - "M08"
          - "M09"
          - "M10"
          - "M11"
          - "M12"
          - "M13"
          - "M14"
          - "M15"
          - "M16"
          - "M17"
          - "M18"
    fitxer:
      name: "fitxer"
      in: "path"
      required: true
      description: "Fichero de la carpeta. formulari admite formulari.json y pendent-de-revisio.txt; revisio, revisio.json; M00 a M18, entrada.json, resultat.json, informe.md y resum.txt. Cualquier otra combinación responde 404."
      schema:
        type: "string"
        enum:
          - "formulari.json"
          - "pendent-de-revisio.txt"
          - "revisio.json"
          - "entrada.json"
          - "resultat.json"
          - "informe.md"
          - "resum.txt"
    Content-Length:
      name: "Content-Length"
      in: "header"
      required: true
      description: "Tamaño del cuerpo en bytes. Obligatorio al guardar."
      schema:
        type: "integer"
        minimum: 0
        maximum: 1048576
  headers:
    X-Correlation-ID:
      description: "Identificador de correlación de la petición; el mismo que queda en el log. Se devuelve siempre. A construir en T-F04-03."
      schema:
        type: "string"
    X-Error-Code:
      description: "Código del catálogo de errores; el mismo valor que queda en el log. Solo en respuestas de error. A construir en T-F04-03."
      schema:
        $ref: "#/components/schemas/CodigoDeError"
    WWW-Authenticate:
      description: "Basic realm=\"Avaluador CEDIAL\", charset=\"UTF-8\""
      schema:
        type: "string"
    Retry-After:
      description: "Segundos que faltan para poder repetir la petición."
      schema:
        type: "integer"
        minimum: 1
  responses:
    NoAutorizado:
      description: "Falta la credencial o no es válida. Solo ocurre si el servidor tiene usuario y contraseña configurados."
      x-error-codes:
        - "AUT-401"
      x-estado: "El 401 existe; las cabeceras X-Error-Code y X-Correlation-ID, a construir en T-F04-03 (base)"
      headers:
        X-Error-Code:
          $ref: "#/components/headers/X-Error-Code"
        X-Correlation-ID:
          $ref: "#/components/headers/X-Correlation-ID"
        WWW-Authenticate:
          $ref: "#/components/headers/WWW-Authenticate"
      content:
        "text/plain; charset=utf-8":
          schema:
            $ref: "#/components/schemas/MensajeDeError"
          example: "Cal l’usuari i la contrasenya que t’han donat amb l’adreça.\n"
    ErrorInterno:
      description: "Error interno inesperado. El cuerpo no dice nada interno: el detalle va solo al log (campo detail)."
      x-error-codes:
        - "INT-500"
      x-estado: "a construir en T-F04-03 (base)"
      headers:
        X-Error-Code:
          $ref: "#/components/headers/X-Error-Code"
        X-Correlation-ID:
          $ref: "#/components/headers/X-Correlation-ID"
      content:
        "text/plain; charset=utf-8":
          schema:
            $ref: "#/components/schemas/MensajeDeError"
    Limitado:
      description: "Demasiadas peticiones desde la misma dirección: más de 300 escrituras en un minuto, o más de 10 autenticaciones fallidas en cinco minutos."
      x-error-codes:
        - "LIM-429"
      x-estado: "a construir en T-003 (I01)"
      headers:
        X-Error-Code:
          $ref: "#/components/headers/X-Error-Code"
        X-Correlation-ID:
          $ref: "#/components/headers/X-Correlation-ID"
        Retry-After:
          $ref: "#/components/headers/Retry-After"
      content:
        "text/plain; charset=utf-8":
          schema:
            $ref: "#/components/schemas/MensajeDeError"
  schemas:
    MensajeDeError:
      type: "string"
      description: "Texto breve en catalán, acabado en salto de línea, sin detalles internos. Las páginas lo muestran tal cual."
    CodigoDeError:
      type: "string"
      enum:
        - "AUT-401"
        - "LLOC-404"
        - "DAD-404"
        - "DAD-411"
        - "DAD-413"
        - "DAD-400-INCOMPLET"
        - "DAD-400-UTF8"
        - "DAD-500"
        - "SAL-405"
        - "SAL-503"
        - "MTR-405"
        - "MET-501"
        - "INT-500"
        - "PET-400"
        - "PET-408"
        - "PET-414"
        - "PET-431"
        - "PET-505"
        - "LIM-429"
        - "AUD-500"
      description: "Catálogo completo, con nivel de log y tarea que lo construye, en docs/specs/api/README.md. ENG-001 (el servicio no arranca) no es HTTP y solo aparece en el log."
security:
  - credencialCompartida: []
```

## 5. Diseño de cada tarea

### 5.1. `T-001` — Métricas (RF-029, RNF-002, RNF-009; CA-029)

Implementada en `77d3cf3`.

| Decisión | Dónde |
|---|---|
| Cada respuesta se cuenta al terminar de enviarse, en el mismo punto en que se escribe su línea de log: método, estado, duración y, si los hay, código de error, tipo de escritura y fallo de credencial | `portal/serveix.py:583-608`, `:281-293` |
| Formato de texto de Prometheus 0.0.4, con `HELP` y `TYPE` | `portal/serveix.py:178`, `:295-371` |
| Métricas: `cedial_info{versio,entorn}`, `cedial_engegat_segons`, `cedial_peticions_total{metode,estat}`, `cedial_durada_segons` (cubos 0,05, 0,1, 0,25, 0,5, 1, 2,5 y +Inf), `cedial_errors_total{codi}`, `cedial_escriptures_total{operacio}`, `cedial_autenticacions_fallides_total`, `cedial_fitxers_expedient`, `cedial_moduls_avaluats` | `portal/serveix.py:309-370` |
| Ninguna etiqueta lleva algo escrito por quien hace la petición: un método desconocido es `altres`; versión y entorno se limpian | `portal/serveix.py:180`, `:283`, `:308` |
| Misma credencial que el sitio; solo lectura (`MTR-405`); las lecturas correctas van al log con nivel `DEBUG` | `portal/serveix.py:666-670`, `:175`, `:590-591` |
| Las dos medidas del expediente miran qué ficheros existen, no su contenido, y no existen si el servidor no guarda expediente | `portal/serveix.py:453-461`, `:357` |

Quedan para tareas posteriores, porque miden lo que ellas construyen: `cedial_errors_registre_total{desti}` y `cedial_auditoria_registres` (`T-002`); `cedial_peticions_limitades_total` (`T-003`).

Tests: `tests/test_metriques.py`, diez pruebas con peticiones HTTP reales.

### 5.2. `T-002` — Auditoría de las acciones sensibles (RF-029, RNF-005, RNF-009; CA-029)

Implementada en `9bdff5a`, después de `77d3cf3`.

**Módulo nuevo `portal/auditoria.py`**, con dos usos:

- Como biblioteca, para el servidor: una clase que abre o crea `<carpeta de datos>/.auditoria/registre.jsonl`, lee el último registro para continuar la cadena y añade registros.
- Como orden: `python portal/auditoria.py verifica <carpeta de datos>`. Recorre el fichero entero; imprime el número de registros y la última `empremta`; código 0 si la cadena es íntegra; 1 si no lo es o no se puede leer (dice qué registro no encaja y por qué); 2 si los argumentos no valen.

**Qué se audita** (`docs/specs/observabilidad.md` §7.1):

| Acción | Cuándo | `resultat` |
|---|---|---|
| `desa` | Un `PUT` a un fichero de la lista que ha pasado la credencial y el límite | `ok` si se guarda; `error` si se rechaza (`411`, `413`, `400`) o falla (`500`) |
| `treu` | Un `DELETE` de un fichero de la lista | `ok` o `error` |
| `buida` | `DELETE /dades/` | `ok` o `error` |
| `autenticacio_fallida` | Una petición, a cualquier ruta, con una credencial que no es la esperada y que recibe `401` | `error` |

No se auditan: las lecturas; las escrituras a rutas de fuera de la lista (`DAD-404`: no hay recurso; quedan en el log); las peticiones que el límite rechaza con `429` (quedan en el log y en su métrica: así una ráfaga no puede llenar la auditoría).

**Orden de las operaciones en una escritura** (`Peticio.canvia`, `portal/serveix.py:735-783`), todo bajo el cerrojo de las carpetas (`portal/serveix.py:392`), para que el orden de los registros sea el de los cambios:

1. Calcular `abans_sha256` del fichero (en `buida`, del conjunto).
2. Preparar el cambio sin hacerlo efectivo: el contenido nuevo se escribe en el fichero provisional que ya usa `Magatzem.desa` (`portal/serveix.py:423-428`).
3. **Añadir el registro de auditoría** y forzar su escritura a disco.
4. Hacer efectivo el cambio (sustituir, quitar o vaciar).
5. Si el paso 4 falla, añadir un segundo registro con `resultat: error` y el mismo `correlation_id`, y responder `DAD-500`.

Si falla el paso 3, **la acción no se hace**: se descarta el provisional y se responde `500` con `AUD-500` («No s’ha pogut registrar l’acció i no s’ha fet.»), nivel `ERROR`. Es la decisión que RF-029 dejaba al diseño.

Una petición rechazada antes de escribir (`411`, `413`, `400`) o una autenticación fallida se responde igual aunque no pueda auditarse: no había nada que impedir. El fallo no se calla: sale por la salida de errores y suma en `cedial_errors_registre_total{desti="auditoria"}`.

**Otros puntos:**

| Punto | Decisión | Motivo |
|---|---|---|
| `actor` | El usuario configurado, si la petición entró con la credencial; si no, `anonim`. Nunca lo que envió quien falló | No guardar una contraseña mal tecleada como usuario (RNF-005) |
| `origen` | La dirección del otro extremo de la conexión. No se lee `X-Forwarded-For`. **Solo en el fichero de auditoría, nunca en el log** | `AGENTS.md` §17; pregunta propuesta `Q-022` |
| Copia en el log | Cada registro deja además una línea con `"audit": true` y operación `auditoria`: la acción, el recurso, el resultado, `n` y la `empremta`; sin `origen` y sin contenido | Que quede algo fuera del volumen (amenaza A-12) |
| Arranque | Se lee el último registro y se comprueba su huella. Si no se puede, el servidor no arranca (`ENG-001`, código 2) | No continuar una cadena rota sin que nadie lo sepa |
| Fallo al escribir el **log** | `Registre.escriu` (`portal/serveix.py:241-262`) no puede dejar caer la petición: el fallo sale por la salida de errores y suma en `cedial_errors_registre_total{desti="log"}` | RF-029: «no se ignora en silencio: queda en la salida de errores y en una métrica» |
| Métrica | `cedial_auditoria_registres`: número del último registro | RNF-009 |
| Sin carpetas | Si el servidor se arranca sin expediente (solo en pruebas), no hay fichero de auditoría | — |

Tests (`tests/test_auditoria.py`, quince pruebas en `9bdff5a`): un registro por cada acción con sus campos; la cadena; alterar, quitar y reordenar un registro; ninguna credencial, cuerpo ni consulta en el fichero; `AUD-500` con la auditoría sin poder escribirse (y el fichero del expediente intacto); el `401` que no puede auditarse; el arranque con el último registro ilegible; `vaciar` no toca la auditoría y la auditoría no se sirve.

### 5.3. `T-003` — Límite de peticiones, tiempo máximo y origen (RNF-004; RS-07, RS-08, RS-12)

| Regla | Valor | Respuesta |
|---|---|---|
| Escrituras (`PUT`, `DELETE` bajo `/dades/`) que han pasado la credencial, por dirección | 300 por minuto, ventana deslizante | `429`, `LIM-429`, `Retry-After` con los segundos que faltan (mínimo 1) |
| Credenciales no válidas, por dirección | Las 10 primeras en 5 minutos reciben `401`; las siguientes, `429` hasta que pasa la ventana | `429`, `LIM-429`, `Retry-After` |
| Petición que no llega entera | 30 s por conexión | `408`, `PET-408` y cierre, si ya se conoce la versión de HTTP; si no ha llegado ni la primera línea, cierre sin respuesta. Siempre, una línea `WARN` con operación `peticio` |
| `/salut`, `/metriques` y las lecturas | Sin límite | — |

- **Orden de las comprobaciones en una escritura:** ruta de solo lectura → credencial → **límite** → lista cerrada → auditoría y cambio. El límite va antes que la auditoría (§5.2).
- **Una petición sin credencial** no cuenta como fallo (es lo que hace un navegador antes de preguntarla); una con la credencial correcta se atiende también durante el bloqueo (`Q-023`).
- **Qué cuenta:** una escritura que se rechaza por su contenido (`400`, `411`, `413`) cuenta como escritura, porque también se audita. Una petición rechazada con `429` no cuenta: insistir no alarga la espera. Un `429` no lleva `WWW-Authenticate`, para que el navegador no vuelva a preguntar la contraseña.
- **Tabla de direcciones:** como máximo 10 000; al llenarse se descartan primero las ventanas vencidas y después la dirección que lleva más tiempo sin actividad.
- **Valores:** constantes del módulo. El servidor los recibe como parámetro al construirse (igual que el registro, `portal/serveix.py:788`), para que las pruebas usen ventanas cortas y `T-007` pueda desactivar el límite de escrituras.
- **Tiempo máximo:** en Python 3.9 el error de tiempo agotado de un `socket` no es `TimeoutError`; hay que capturar `socket.timeout`, que vale en todas las versiones de la matriz (`.github/workflows/tests.yml:22-26`). Hoy una conexión que se queda a medias acabaría como `INT-500` (`portal/serveix.py:536-539`): debe ser `PET-408`, nivel `WARN`.
- **Origen:** ninguna respuesta lleva `Access-Control-Allow-Origin`, tampoco a una petición con cabecera `Origin`; `OPTIONS` sigue respondiendo `501`.
- **Métrica:** `cedial_peticions_limitades_total`. Un intento rechazado con `429` suma también en `cedial_autenticacions_fallides_total` y en `cedial_errors_total{codi="LIM-429"}`.

Estado a las 22:29 del 2026-12-14: el límite está implementado en los commits `32c80e5` (once pruebas en `tests/test_limits.py`, en rojo) y `552385d` (código); el tiempo máximo y la comprobación del origen no están en esos commits.

Tests (`tests/test_limits.py`): la escritura que supera el límite y la que llega al pasar la ventana; el intento que supera los fallos, la credencial correcta durante el bloqueo y la petición sin credencial; `Retry-After`; lecturas y salud sin límite; la conexión a medias; ninguna cabecera de otro origen; la métrica.

### 5.4. `T-004` — Copia y restauración (RF-030, RNF-011, RN-014; CA-030)

`portal/copia.py`, con tres órdenes (`diseno_funcional.md` §5.4):

| Orden | Pasos |
|---|---|
| `desa --origen <dirección o carpeta> --sortida <fichero>` | Lee el expediente (por HTTP, `GET /dades/expedient.js`; en una carpeta, los ficheros de la lista cerrada). Escribe el zip con el manifiesto y los ficheros. No sobrescribe un fichero que ya exista |
| `comprova <fichero>` | El zip se abre; tiene `manifest.json` con `format: cedial-copia-1.0`; sus entradas son exactamente el manifiesto y un `dades/<ruta>` por cada fichero declarado, sin repetidos; cada ruta está en la lista cerrada; cada tamaño es el declarado y no pasa de 1 MiB; cada huella coincide; cada fichero es texto UTF-8 |
| `restaura --copia <fichero> --desti <dirección o carpeta> [--substitueix]` | 1) `comprova`. 2) Lee y guarda en memoria lo que hay en el destino; si no está vacío y falta `--substitueix`, termina sin escribir. 3) Vacía (`DELETE /dades/`). 4) Escribe cada fichero (`PUT`). 5) Vuelve a leer el destino y comprueba que es exactamente el manifiesto. 6) Si algo falla en 3–5, vuelve a dejar lo guardado en el paso 2 y termina con código 1 |

- **«Sin escribir nada» ante una copia mala** (CA-030, RS-11): la comprobación entera va antes de la primera escritura.
- **«No deja las carpetas a medias»** (RF-030): pasos 2 y 6. Si tampoco se puede volver atrás, la orden dice qué ficheros faltan; es el único caso en que el destino queda distinto de como estaba y de la copia.
- **El zip no se extrae nunca a disco:** cada entrada se lee en memoria, con tope de 1 MiB, y se escribe solo en una ruta de la lista cerrada. Así una ruta con `..` o un tamaño falso no pueden escribir fuera ni agotar la memoria.
- **Por HTTP** la restauración pasa por la misma API que las páginas: se le aplican la lista cerrada, la auditoría (queda constancia de quién restauró) y el límite (80 peticiones de escritura como mucho: un vaciado y hasta 79 ficheros; 160 si hay que volver atrás: por debajo de 300).
- **Contra una carpeta**, con el servidor parado: la orden no comparte el cerrojo del servidor.
- **Credencial:** `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, las dos o ninguna; nunca en la línea de órdenes ni en la salida. Una dirección con usuario y contraseña dentro se rechaza.
- **La copia no incluye la auditoría y no va cifrada:** contiene el expediente entero, que es ficticio. Excepción a registrar en `T-F07-03`.
- Códigos de salida: 0 correcto; 1 la copia o la restauración no son correctas; 2 argumentos o entorno.

Tests (`tests/test_copia.py`): copia y restauración contra una carpeta y contra un servidor local, idénticas byte a byte; copia con un fichero alterado, con una ruta de fuera, con una entrada de más, con un tamaño falso; destino no vacío sin `--substitueix`; fallo a mitad y vuelta atrás; la credencial no aparece en la salida.

### 5.5. `T-005` — Prueba de humo (RF-031, RN-014, RN-015; CA-031)

`python portal/fum.py <dirección> [--escriu] [--exigeix-moduls N]`. Las ocho comprobaciones de `diseno_funcional.md` §5.5 y una novena: **métricas**, `/metriques` responde `200` y trae `cedial_info`; la línea dice la versión y el entorno que responden.

- Una línea por comprobación: `BÉ`, `AVÍS`, `OMESA` o `FALLA`, y el motivo. Código 0 si ninguna falla; 1 si alguna falla; 2 por argumentos o entorno.
- Cada petición lleva un `X-Correlation-ID` propio (`fum-…`), para encontrar la prueba en el log del servidor.
- Los módulos evaluados se cuentan en `/dades/expedient.js`, que la prueba ya ha pedido.
- **No destruye el expediente** (`diseno_funcional.md` §5.5): sin `--escriu` no escribe; con `--escriu`, solo `formulari/pendent-de-revisio.txt` y solo si no existe.
- Misma regla de credencial que `T-004`. Tiempo máximo de 30 s por petición.
- La prueba no evalúa módulos: el motor se ejecuta en el navegador (RN-015). «19 de 19» exige haber pulsado antes «Avalua tots els mòduls que tenen entrada».

Tests (`tests/test_fum.py`): contra un servidor local sano, con y sin `--escriu`, con y sin credencial; contra servidores de prueba que fallan en una sola cosa (sin una cabecera, formato de carpetas distinto, salud caída); el fichero de la prueba ya existe; `--exigeix-moduls`.

### 5.6. `T-006` — Accesibilidad (RNF-006)

`tests/test_accessibilitat.py`, con el analizador de HTML de la biblioteca estándar, sobre las páginas que publica el constructor (`portal/construeix.py:44-61`, `:65-71`), de modo que una página nueva queda cubierta sin tocar el test:

| Comprobación | Criterio WCAG 2.1 |
|---|---|
| `<html lang>` declarado | 3.1.1 |
| `<title>` no vacío | 2.4.2 |
| Cada `<img>` tiene `alt` | 1.1.1 |
| Cada `input`, `select` y `textarea` tiene nombre accesible: `label` asociado, `aria-label`, `aria-labelledby` o `title` | 1.3.1, 4.1.2 |
| Cada `button` y cada enlace tienen texto o `aria-label` | 4.1.2, 2.4.4 |
| Contraste ≥ 4,5:1 de cada color de texto de la paleta sobre cada fondo claro con el que se usa | 1.4.3 |
| Ningún color que no llega a 4,5:1 se usa como color de texto | 1.4.3 |

Dato de partida, calculado en `T-I01-01` con la fórmula de WCAG sobre `marca/clinic.css:10-37`: sobre blanco, los colores de texto dan entre 5,02 (`--green-dark`, `--ok`) y 16,83 (`--ink`); `--green` (1,96) e `--indigo-soft` (1,75) no sirven como color de texto.

Corrección de lo que el test encuentre: atributos en las páginas, sin cambiar la disposición ni los colores de la identidad. **No medido todavía:** cuántos incumplimientos hay.

Límite: el test lee el HTML tal como se publica. Los controles que el JavaScript crea al usar la página no los ve; quedan para la revisión manual de `T-F06-05`.

### 5.7. `T-007` — Rendimiento, carga, estrés y concurrencia (RNF-001, RNF-003; KPI-04)

`tests/performance/carrega.py`, fuera de la batería (no se llama `test_*.py` y su carpeta no es un paquete) y fuera del despliegue. Arranca un servidor local con el sitio construido y el límite de escrituras desactivado: mide capacidad, no el límite.

| Escenario | Qué hace | Umbral |
|---|---|---|
| Carga | 20 clientes a la vez, mezcla de página principal, estado del expediente y escrituras | p95 ≤ 500 ms y 0 errores (RNF-001, RNF-003) |
| Estrés | 100 clientes a la vez | Sin umbral en el resumen: informa de p95, errores y de si `/salut` responde al acabar |
| Concurrencia | 20 clientes escriben el mismo fichero con contenidos distintos mientras otros lo leen | Cada lectura devuelve uno de los contenidos, entero; al final el fichero es exactamente uno de ellos (RNF-010) |
| Motor por línea de órdenes | Cada módulo del expediente sintético | ≤ 5 s por módulo (RNF-001) |
| Expediente completo | Las 19 entradas con el intérprete real bajo `node`, con el motor ya cargado | ≤ 120 s (KPI-04). Es una aproximación: no es un navegador |

Salida: una tabla y un informe JSON; código 1 si se incumple un umbral. Los tiempos dependen de la máquina: el informe dice en cuál se midió.

### 5.8. `T-008` — Cobertura de M11 y M12 (RNF-008)

- Hoy: `motor_cedial/m11.py` 88,0 % y `motor_cedial/m12.py` 88,1 % (líneas y ramas; medido en `T-F04-02`), con tres pruebas cada uno (`tests/test_m11.py:88-107`, `tests/test_m12.py:35-52`). Por eso `python scripts/qualitat.py cobertura` no pasa.
- Se añaden pruebas en esos dos ficheros para las ramas sin cubrir, hasta ≥ 90 % en cada módulo. Cada prueba comprueba un comportamiento (regla aplicada, estado, motivo), no solo que la línea se ejecuta.
- **No se toca `motor_cedial/`** (ADR-004). Si una rama no se puede alcanzar, o una prueba descubre un defecto del motor, no se corrige aquí: se registra y se pregunta.
- Test primero: no hay comportamiento nuevo, así que las pruebas nuevas pasan al escribirse. La evidencia en rojo es la comprobación de cobertura antes de añadirlas, y en verde, después.

## 6. Amenazas

El modelo base (`docs/specs/seguridad/modelo_amenazas.md` §5) ya recoge las amenazas que este incremento trata. Control que construye cada tarea:

| Amenaza base | Control de I01 | Tarea | Requisito |
|---|---|---|---|
| A-02 Fuerza bruta contra la contraseña | Límite de credenciales no válidas; auditoría de cada fallo; métrica y alerta AL-09. Lo frena, no lo impide (`Q-023`) | `T-002`, `T-003` | RS-07 |
| A-04, A-11 Cambios sin constancia | Auditoría encadenada | `T-002` | RS-06 |
| A-09 Agotamiento de recursos | Límite de escrituras; tiempo máximo por conexión | `T-003` | RS-07, RS-12 |
| A-10 El bloqueo deja fuera a usuarios legítimos | La credencial correcta pasa durante el bloqueo | `T-003` | — |
| A-12 Alteración de la auditoría | Cadena de huellas, verificación y copia de cada registro en el log | `T-002` | RS-06 |
| A-16 Petición desde otro sitio | Ninguna respuesta habilita otro origen | `T-003` | RS-08 |
| A-19 Copia alterada o que escribe fuera | Comprobación completa antes de escribir; lista cerrada | `T-004` | RS-11 |
| A-20 La prueba de humo destruye trabajo | Solo escribe con `--escriu`, un fichero propio y si no existe | `T-005` | — |
| A-23 El volumen se pierde | Copia y restauración | `T-004` | RNF-011 |

Amenazas nuevas, propias de lo que construye el incremento (a incorporar al modelo base en la revisión del incremento):

| ID | STRIDE | Amenaza | Impacto | Prob. | Control propuesto | Tarea |
|---|---|---|---|---|---|---|
| A-24 | I | `/metriques` revela actividad, versión y entorno a quien no debe; si el servicio está abierto, a cualquiera | B | M | Misma credencial que el sitio; ninguna etiqueta con datos de quien pide; versión y entorno limpiados; la prueba de humo avisa si el servicio responde sin credencial | `T-001`, `T-005` |
| A-25 | D, T | Un zip preparado: rutas con `..`, entradas repetidas, tamaños declarados falsos | M | B | No se extrae a disco; lectura en memoria con tope de 1 MiB por entrada; entradas iguales al manifiesto, sin repetidos; rutas solo de la lista cerrada | `T-004` |
| A-26 | I | La credencial queda en el historial de la terminal, en la salida de una orden o en el log de un workflow | A | M | Solo por variables de entorno; se rechaza una dirección con usuario y contraseña; la salida no la imprime nunca | `T-004`, `T-005` |
| A-27 | D | La tabla de direcciones del límite, o el fichero de auditoría, crecen sin fin | M | B | Tabla acotada a 10 000 direcciones; las peticiones limitadas no se auditan; como mucho 10 registros de fallo por dirección cada 5 minutos; métrica `cedial_auditoria_registres` y alerta AL-06 | `T-002`, `T-003` |
| A-28 | T | Restaurar una copia antigua sobre el expediente en uso borra trabajo de los validadores | M | M | `--substitueix` obligatorio si el destino no está vacío; la restauración queda auditada; antes de restaurar se hace una copia de lo que hay (procedimiento de `T-F09-04`) | `T-004` |

## 7. Observabilidad del incremento

Sigue `docs/specs/observabilidad.md`; el responsable de todas las alertas es `ramsestein` (resumen §13) y el canal, las incidencias del repositorio.

| Qué | Nombre | Umbral y alerta | Tarea |
|---|---|---|---|
| Métricas de tráfico, latencia y errores | `cedial_peticions_total`, `cedial_durada_segons`, `cedial_errors_total` | AL-03: alguna respuesta `5xx` en 15 minutos. AL-04: menos del 95 % por debajo de 0,5 s en 15 minutos | `T-001` |
| Estado del expediente | `cedial_moduls_avaluats`, `cedial_fitxers_expedient` | AL-08: menos de 19 tras evaluar el expediente sintético en un despliegue | `T-001`, `T-005` |
| Arranques | `cedial_engegat_segons`, `cedial_info` | AL-13: baja sin que haya habido despliegue | `T-001` |
| Fallos de credencial | `cedial_autenticacions_fallides_total`; registros `autenticacio_fallida` | AL-09: 10 o más en 5 minutos | `T-001`, `T-002` |
| Peticiones limitadas | `cedial_peticions_limitades_total` | AL-10: aumenta | `T-003` |
| Auditoría | `cedial_auditoria_registres`; líneas de log con `"audit": true` | AL-06: más de 100 000 registros. AL-11: un vaciado. AL-12: la verificación termina con código 1 | `T-002` |
| Fallos al registrar | `cedial_errors_registre_total{desti}` | AL-07: mayor que 0 | `T-002` |

Eventos de log nuevos: la línea `"audit": true` de cada registro (nivel `INFO`, operación `auditoria`); las respuestas `LIM-429`, `PET-408` y `MTR-405` (`WARN`) y `AUD-500` (`ERROR`), con el formato de la base. Ninguno lleva cuerpos, credenciales, consultas ni la dirección de quien se conecta.

## 8. Trazabilidad

| RF / RNF | CA | Diseño | Tarea | Tests |
|---|---|---|---|---|
| RF-001 … RF-028 | CA-001 … CA-028 | `diseno_funcional.md` §3 | Verificación: `T-I01-06` | Los existentes (`docs/specs/estrategia_testing.md` §3) |
| RF-029 (log, códigos) | CA-029 | `docs/specs/observabilidad.md` §2, §3 | Base: `T-F04-03` | `tests/test_observabilitat.py` |
| RF-029 (métricas) | CA-029 | §5.1 | `T-001` | `tests/test_metriques.py` |
| RF-029 (auditoría) | CA-029 | §5.2 | `T-002` | `tests/test_auditoria.py` |
| RF-030, RNF-011 | CA-030 | §5.4 | `T-004` | `tests/test_copia.py` |
| RF-031 | CA-031 | §5.5 | `T-005` | `tests/test_fum.py` |
| RNF-004 | — (`Q-026`) | §5.3 | `T-003` | `tests/test_limits.py` |
| RNF-006 | — | §5.6 | `T-006` | `tests/test_accessibilitat.py` |
| RNF-001, RNF-003 | — | §5.7 | `T-007` | `tests/performance/carrega.py` |
| RNF-008 | — | §5.8 | `T-008` | `tests/test_m11.py`, `tests/test_m12.py` |

## 9. Puntos abiertos

| Punto | Dónde se decide |
|---|---|
| El límite de peticiones no tiene requisito en el resumen | Pregunta propuesta `Q-026` |
| Guardar la dirección del cliente, y de dónde tomarla detrás del proxy | Pregunta propuesta `Q-022` |
| Bloqueo permisivo o estricto | Pregunta propuesta `Q-023` |
| Las peticiones limitadas no se auditan | Decisión de este diseño; revísala |
| El registro de auditoría se escribe antes de hacer efectivo el cambio, con un segundo registro si el cambio falla | Decisión de este diseño; revísala |
| El fragmento OpenAPI no se ha validado con un linter estándar | No hay ninguno disponible sin instalar; pendiente |
