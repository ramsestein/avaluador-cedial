# Runbook: respuestas `429` por el límite de peticiones

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alerta: `AL-10` (`docs/specs/observabilidad.md:204 @ 5c089f8`). La decisión de subir el límite es del responsable (`Q-070`).

## Qué límites hay

| Límite | Valor | Se fija |
|---|---|---|
| Escrituras (`PUT`, `DELETE`) por dirección | 300 por 60 s por defecto (`portal/serveix.py:208 @ 5c089f8`) | Al arrancar, con `CEDIAL_ESCRIPTURES_PER_MINUT`, entero de 1 a 100 000 (`portal/serveix.py:97-99`, `:717-724 @ 5c089f8`) |
| Intentos con credencial no válida por dirección | 10 por 300 s (`portal/serveix.py:209 @ 5c089f8`) | No configurable |

Lo que pasa el límite recibe `429`, código `LIM-429`, cabecera `Retry-After` en segundos; **no se hace y no se anota en la auditoría**; leer no se limita, ni tampoco entra con la credencial buena (`portal/serveix.py:44-48`, `:974-981`, `:1117-1119 @ 5c089f8`). Lo refusado no cuenta: insistir no alarga la espera (`portal/serveix.py:373 @ 5c089f8`). Evaluar un expediente entero son unas 76 escrituras. La «dirección» es la que ve el proceso: detrás del proxy de la plataforma todas las personas pueden compartirla (`Q-022`, no verificado). El estado está en memoria y se pierde al reiniciar (`portal/serveix.py:360-362 @ 5c089f8`).

## Síntomas

- Un usuario ve que guardar o evaluar falla (el motor evalúa en el navegador pero cada resultado se guarda por `PUT`).
- Log: línea `WARN` con `"error_code": "LIM-429"` y `"status": 429`.
- Métricas: sube `cedial_peticions_limitades_total` (y `cedial_errors_total{codi="LIM-429"}`) (`portal/serveix.py:495-500 @ 5c089f8`).
- **También es `AL-10`** (diseño ampliado: `docs/specs/observabilidad.md:209 @ e8d12cc`): sube `cedial_errors_total{codi="PET-408"}`. Es una conexión que envió la primera línea y no terminó la petición a tiempo; recibe `408` y se cierra (`portal/serveix.py:191`, `:870-872 @ 5c089f8`; `tests/test_limits.py:225-237`). Si no llegó ni la primera línea, no hay respuesta ni métrica: solo una línea `WARN` de `peticio` en el log (`portal/serveix.py:858-860 @ 5c089f8`; `tests/test_limits.py:241-246`). El límite de peticiones no frena esto: solo cuenta escrituras e intentos fallidos.
- La orden `portal/copia.py` imprime «… demana esperar N segons, perquè s'hi han fet massa canvis seguits» (`portal/copia.py:288-293 @ 5c089f8`).

## Cómo confirmarlo

- Con el log: filtrar por `LIM-429`. **La operación no distingue los dos límites**: en una escritura (`PUT`, `DELETE`) la operación (`carpetes.desa`, `carpetes.treu`, `carpetes.buida`) se fija antes de comprobar la credencial (`portal/serveix.py:1114-1116 @ 5c089f8`), y el límite de intentos fallidos responde `LIM-429` desde ahí mismo (`portal/serveix.py:983-988 @ 5c089f8`): un `LIM-429` con `carpetes.desa` también puede ser de intentos fallidos. Lo que los distingue es `user_id`, que solo lleva la petición que entró con la credencial buena (`portal/serveix.py:1006-1007`, `:907 @ 5c089f8`) y es la única a la que se le aplica el límite de escrituras (`portal/serveix.py:1115-1119 @ 5c089f8`):
  - `LIM-429` **con** `user_id`: límite de escrituras.
  - `LIM-429` **sin** `user_id`, con contraseña configurada (`access: amb contrasenya` en la línea de arranque): límite de intentos fallidos ([`autenticaciones_fallidas.md`](autenticaciones_fallidas.md)); la petición pudo ser de lectura (`lloc.llegeix`, …) o de escritura.
  - Sin contraseña configurada no hay intentos fallidos posibles (`portal/serveix.py:1001-1003 @ 5c089f8`): todo `LIM-429` es del límite de escrituras y no lleva `user_id`.
  - Las métricas no los separan: ambos suben `cedial_peticions_limitades_total`, que cuenta cualquier `LIM-429` (`portal/serveix.py:431 @ 5c089f8`).
- Contra un servicio local con `CEDIAL_ESCRIPTURES_PER_MINUT=40`, 45 escrituras seguidas dieron 35 `200` (10 se habían gastado antes) y 10 `429` con `Retry-After: 58` y `X-Error-Code: LIM-429`.
- No existe una orden del proyecto que muestre qué límite está en vigor: ni la línea de arranque ni ninguna métrica lo dicen (`Q-086`, `portal/serveix.py:1233-1242 @ 5c089f8`); hay que mirar la variable en la configuración del servicio.

## Pasos

1. **Esperar** `Retry-After` segundos (lo que diga la cabecera; en la prueba, 58). No insistir.
2. **Identificar la causa:** una persona o un script con un bucle (el límite hace su trabajo); o varias personas evaluando a la vez desde la misma dirección. Cuatro evaluaciones completas en el mismo minuto desde una dirección ya superan 300.
3. **Si es legítimo y recurrente:** subir `CEDIAL_ESCRIPTURES_PER_MINUT` en las variables del servicio y reiniciar (el valor se lee al arrancar: `portal/serveix.py:1214 @ 5c089f8`). Es una decisión del responsable (`Q-070`); sin cifra aprobada, no subirla por iniciativa propia. Un valor inválido deja el servicio sin arrancar con `ENG-001` ([`servicio_no_responde.md`](servicio_no_responde.md)).
4. Apuntar el valor fijado en el registro de cambios del despliegue (no queda en ningún otro sitio: `Q-086`).
5. **Si suben los `PET-408`:** muchos y seguidos indican un cliente que retiene conexiones (`docs/specs/observabilidad.md:209 @ e8d12cc`). El log no guarda la dirección (`AGENTS.md` §17); mirar en el panel de la plataforma de dónde vienen (acceso: **no verificado**) y, si es un ataque, tratarlo como [incidente](../respuesta_incidentes.md). Uno suelto suele ser una red lenta.
6. Si es un cliente descontrolado: identificar el origen en la auditoría (`origen` solo está en `.auditoria/registre.jsonl`, no en el log: [`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md)); detrás del proxy puede ser la dirección del proxy y no informar.

## Cómo comprobar que está resuelto

- Una escritura vuelve a dar `200`, o `python portal/fum.py https://<dirección> --escriu` termina con 0.
- `cedial_peticions_limitades_total` deja de crecer.
- Si se subió el límite, `ENG-001` no aparece y el servicio arrancó (línea `Servei engegat`).

## A quién avisar

`ramsestein` (único responsable; R-010), incidencias del repositorio (público). `AL-10` es de gravedad media. Usuarios afectados: sin canal definido (`Q-125`; `Q-131` y `Q-135` son duplicadas de ella).

## Lo que no está verificado

Qué dirección ve el proceso detrás de Sliplane (`Q-022`); el comportamiento del límite con varias personas reales.
