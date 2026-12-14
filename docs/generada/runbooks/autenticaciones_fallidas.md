# Runbook: autenticaciones fallidas (`AUT-401`)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alerta: `AL-09` (alta): 10 o más autenticaciones fallidas en 5 minutos (`docs/specs/observabilidad.md:203 @ 5c089f8`).

## Qué cuenta como fallo

Una petición que **envía** una credencial que no es la esperada. Una petición sin cabecera `Authorization` (lo que hace un navegador antes de preguntar) responde `401` pero no cuenta como intento (`portal/serveix.py:1000-1011 @ 5c089f8`). Cada intento fallido: se limita (10 por 300 s y dirección; más allá, `429`); queda en la auditoría como `autenticacio_fallida` (los refusados con `429` no); suma en `cedial_autenticacions_fallides_total` (`portal/serveix.py:209`, `:983-998 @ 5c089f8`). Quien envíe la credencial buena entra igualmente durante el bloqueo, así que el límite no frena a quien acabe acertando (`Q-023`).

## Síntomas

- `cedial_autenticacions_fallides_total` sube rápido; líneas `WARN` con `AUT-401` y, después, `LIM-429`.
- Un validador legítimo dice que «no le deja entrar» (contraseña cambiada, mal escrita, o el navegador guardó la vieja).

## Cómo confirmarlo

1. Auditoría: registros `autenticacio_fallida` con su `timestamp`, `origen` y `recurs` ([`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md)). Detrás del proxy, `origen` puede ser siempre la dirección del proxy (`Q-022`): no distingue personas.
2. Log: `AUT-401` con `path`. Muchas rutas distintas desde un mismo ritmo de peticiones sugiere un barrido; la misma ruta y pocos intentos, una persona equivocada.
3. ¿Hubo un cambio de contraseña reciente? Entonces es lo esperado ([`cambiar_contrasena.md`](cambiar_contrasena.md)).

## Pasos

1. **Probable error legítimo:** confirmar con el validador, darle la credencial vigente por el canal acordado, y que borre la guardada en el navegador.
2. **Indicios de ataque** (muchos intentos, rutas variadas, a deshoras): cambiar la contraseña ([`cambiar_contrasena.md`](cambiar_contrasena.md)), revisar la auditoría desde el inicio del episodio por cualquier `desa`, `treu` o `buida` (si hubo acceso con la contraseña buena, también entrarían en la auditoría) y abrir un [incidente de seguridad](../respuesta_incidentes.md).
3. Comprobar que el servicio no esté abierto por error (`access: obert`).

## Cómo comprobar que está resuelto

La métrica deja de subir; `python portal/fum.py https://<dirección>` da `BÉ Accés` con la credencial vigente.

## A quién avisar

`ramsestein` (R-010); en caso de indicios, incidente de seguridad con severidad alta.

## Lo que no está verificado

La dirección real de origen detrás de Sliplane; si la plataforma bloquea o avisa de barridos por su cuenta.
