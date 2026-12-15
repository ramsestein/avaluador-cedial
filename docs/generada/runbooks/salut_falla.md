# Runbook: `/salut` falla (`503`, `SAL-503`)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alerta: `AL-02` (crítica; `docs/specs/observabilidad.md:196 @ 5c089f8`). Si `/salut` ni siquiera contesta, es [`servicio_no_responde.md`](servicio_no_responde.md).

## Qué mide `/salut`

`/salut` responde sin credencial (`portal/serveix.py:1026-1030 @ 5c089f8`). Responde `200 ok` si el proceso atiende y, cuando hay carpetas de expediente, si **ahora mismo** puede guardar; si no, `503` con el código `SAL-503` (`portal/serveix.py:1019-1024 @ 5c089f8`). «Poder guardar» son dos cosas: que existan las 21 carpetas de la lista cerrada y que se pueda crear y borrar un fichero vacío en la carpeta de datos (`portal/serveix.py:569-590 @ 5c089f8`). El resultado se recuerda 5 segundos (`MEMORIA_SALUT`, `portal/serveix.py:224-226 @ 5c089f8`): tras arreglar el fallo, `/salut` puede tardar hasta 5 s en volver a `200`.

## Síntomas

- `GET /salut` devuelve `503` con la cabecera `X-Error-Code: SAL-503` y el texto «El servidor no pot desar l'expedient.» (`portal/serveix.py:175-196`, `:1023 @ 5c089f8`).
- La plataforma, si usa `/salut` como comprobación (es lo que recomienda el despliegue: `portal/README.md:91 @ 5c089f8`), puede reiniciar o marcar caído el servicio; qué hace exactamente Sliplane: **no verificado**.
- `python portal/fum.py <dirección>` muestra `FALLA Salut: el servei diu que no pot desar l'expedient` (`portal/fum.py:287-293 @ 5c089f8`).
- En el log, una línea `ERROR` con `"operation": "salut"` y `"error_code": "SAL-503"` (el nivel lo da el catálogo: `SAL-503` está en `portal/serveix.py:187`, `:880-884 @ 5c089f8`). Las respuestas correctas a `/salut` solo se escriben con `CEDIAL_NIVELL=DEBUG`.

## Cómo confirmarlo

1. `python portal/fum.py https://<dirección>` (con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` en el entorno si el servicio las pide). Si el servicio no responde, es el otro runbook; si responde `503`, la línea `Salut` dice `el servei diu que no pot desar l'expedient`.
2. En el panel de la plataforma: uso del volumen y estado del montaje (**no verificado** qué métricas ofrece el plan: `docs/specs/observabilidad.md:136 @ 5c089f8`).
3. Si hay acceso al log: buscar `SAL-503` y, en peticiones de escritura que hayan fallado a la vez, `DAD-500` con su campo `detail` (la causa real: «No space left on device», permiso, solo lectura). `detail` solo va al log, nunca a la respuesta (`portal/serveix.py:1150-1156 @ 5c089f8`).

## Pasos

| Causa probable | Cómo reconocerla | Qué hacer |
|---|---|---|
| Volumen lleno | `detail` con falta de espacio; uso del volumen ≥ 100 % | [`disco_o_volumen_lleno.md`](disco_o_volumen_lleno.md) |
| Volumen no montado o de solo lectura, o `CEDIAL_DADES` apunta a otra ruta | `detail` con permiso o solo lectura; la variable no coincide con el punto de montaje (`portal/README.md:120 @ 5c089f8`) | Corregir el montaje o la variable y reiniciar |
| Carpetas del expediente borradas bajo el proceso | `/salut` falla pero el espacio es suficiente: `disponible` exige las 21 carpetas (`portal/serveix.py:588-590 @ 5c089f8`); solo se crean al arrancar (`portal/serveix.py:559-562 @ 5c089f8`) | Reiniciar el servicio: al arrancar las vuelve a crear. Si el expediente se perdió, [`restaurar_expediente.md`](restaurar_expediente.md) |
| Volumen nuevo y vacío tras un cambio de servicio | Expediente sin ficheros; `cedial_fitxers_expedient` en 0 | [`restaurar_expediente.md`](restaurar_expediente.md) |

Mientras dure el fallo: ninguna escritura funciona (`DAD-500`), pero las lecturas del sitio siguen. No reiniciar en bucle: si la causa es el disco, el reinicio fallará con `ENG-001` y dejará el servicio caído (`portal/serveix.py:1221-1228 @ 5c089f8`).

## Cómo comprobar que está resuelto

- `GET /salut` devuelve `200 ok` (esperar hasta 5 s tras el arreglo).
- `python portal/fum.py https://<dirección> --escriu` termina con código 0 y la línea `BÉ Cicle desa–llegeix–treu` (`portal/fum.py:482-505 @ 5c089f8`): esa comprobación escribe de verdad un fichero (`formulari/pendent-de-revisio.txt`) y lo quita, y solo lo hace si no existía. Si existía, sale `OMESA`: el fichero es de alguien que usa la aplicación (`portal/fum.py:26-29 @ 5c089f8`).
- `cedial_errors_registre_total` no sube (`portal/serveix.py:501-509 @ 5c089f8`).

## A quién avisar

`ramsestein` (único responsable de operación; riesgo R-010) por las incidencias del repositorio en GitHub (público: sin credenciales ni datos). `AL-02` es crítica: plazos en [`../respuesta_incidentes.md`](../respuesta_incidentes.md). A los validadores: sin canal definido (`Q-125`; `Q-131` y `Q-135` son duplicadas de ella).

## Lo que no está verificado

La reacción de Sliplane a un `503` de la comprobación de salud (reinicio, aviso, retirada del tráfico); el comportamiento de un volumen real lleno; el tiempo que tarda en volver `200` en el entorno desplegado.
