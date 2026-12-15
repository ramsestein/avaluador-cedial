# Runbook: respuestas `5xx` (`DAD-500`, `AUD-500`, `INT-500`)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alerta: `AL-03` (alta): alguna respuesta `5xx` en 15 minutos (`docs/specs/observabilidad.md:197 @ 5c089f8`). `SAL-503` tiene su propio runbook: [`salut_falla.md`](salut_falla.md).

## Códigos

| Código | Estado | Qué es | Dónde mirar |
|---|---|---|---|
| `DAD-500` | 500 | El sistema no deja escribir en las carpetas (disco lleno, permiso, solo lectura) (`portal/serveix.py:183`, `:1146-1156 @ 5c089f8`) | [`disco_o_volumen_lleno.md`](disco_o_volumen_lleno.md) |
| `AUD-500` | 500 | La acción no se pudo anotar en la auditoría y por eso **no se hizo** (`portal/serveix.py:184`, `:1144-1145 @ 5c089f8`) | [`disco_o_volumen_lleno.md`](disco_o_volumen_lleno.md); si no es espacio, [`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md) |
| `INT-500` | 500 | Fallo inesperado del servidor: la respuesta dice «El servidor ha tingut un error intern.» (`portal/serveix.py:195`, `:939-951 @ 5c089f8`) | Pasos de abajo |
| `SAL-503` | 503 | `/salut` no puede guardar (`portal/serveix.py:187 @ 5c089f8`) | [`salut_falla.md`](salut_falla.md) |

La respuesta nunca dice el motivo; este va solo al log, en `detail` (`portal/serveix.py:935-937 @ 5c089f8`).

## Síntomas

- Un usuario ve un error al guardar o al abrir una página; la respuesta lleva `X-Error-Code` y `X-Correlation-ID` (`portal/serveix.py:849-853`, `:934-937 @ 5c089f8`).
- Log: línea `ERROR` con `error_code` (`portal/serveix.py:175-196 @ 5c089f8`). `cedial_errors_total{codi="INT-500"}` y `cedial_peticions_total{estat="500"}` suben.

## Cómo confirmarlo y diagnosticar

1. Con el `X-Correlation-ID` de la respuesta (o buscando `"level": "ERROR"` en el periodo), localizar la línea. Campos útiles: `operation`, `path`, `status`, `error_code` y `detail`.
2. Para `INT-500`, `detail` tiene el tipo de excepción, su texto (acotado a 400 caracteres) y el fichero y línea donde ocurrió, p. ej. `OSError: … (serveix.py:633)` (`portal/serveix.py:280-284 @ 5c089f8`). Una fallada que ocurre cuando la respuesta ya había empezado deja la línea con `INT-500` y «La resposta s'ha interromput» (`portal/serveix.py:949-951 @ 5c089f8`).
3. Una conexión que se rompe fuera de una petición deja una `WARN` «Una connexió s'ha tancat amb un error» (`portal/serveix.py:1186-1190 @ 5c089f8`): no es un 5xx.
4. `python portal/fum.py https://<dirección> --escriu` para saber si la escritura y la lectura siguen funcionando.

## Pasos

1. `DAD-500`/`AUD-500`: runbook de disco.
2. `INT-500`: reproducir con la misma ruta y método si se puede; recoger `detail`, el commit desplegado y la hora. Es un defecto del código: abrir una incidencia en el repositorio **sin contenido del expediente ni credenciales** (es público), y, si es repetible y bloquea el trabajo, volver al último commit bueno ([`../rollback.md`](../rollback.md)). El código está congelado: corregirlo exige una tarea de corrección (`AGENTS.md` §4).
3. Si hay `INT-500` sostenido con picos de CPU o memoria, revisar el panel de la plataforma (`AL-05`).

## Cómo comprobar que está resuelto

Sin nuevas líneas `ERROR` durante 15 minutos (la ventana de `AL-03`) y `fum.py --escriu` con código 0.

## A quién avisar

`ramsestein`; `AL-03` es de gravedad alta: [`../respuesta_incidentes.md`](../respuesta_incidentes.md).

## Lo que no está verificado

Nada de esto se ha visto en el entorno desplegado. Los `INT-500` reales dependerán de un fallo que hoy no se conoce.
