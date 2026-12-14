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
- La orden `portal/copia.py` imprime «… demana esperar N segons, perquè s'hi han fet massa canvis seguits» (`portal/copia.py:288-293 @ 5c089f8`).

## Cómo confirmarlo

- Con el log: filtrar por `LIM-429`. Si `operation` es `carpetes.desa`, `carpetes.treu` o `carpetes.buida` es el límite de escrituras; si es otra operación (`lloc.llegeix`, …) y hay `401` previos, es el de intentos fallidos ([`autenticaciones_fallidas.md`](autenticaciones_fallidas.md)).
- Contra un servicio local con `CEDIAL_ESCRIPTURES_PER_MINUT=40`, 45 escrituras seguidas dieron 35 `200` (10 se habían gastado antes) y 10 `429` con `Retry-After: 58` y `X-Error-Code: LIM-429`.
- No existe una orden del proyecto que muestre qué límite está en vigor: ni la línea de arranque ni ninguna métrica lo dicen (`Q-086`, `portal/serveix.py:1233-1242 @ 5c089f8`); hay que mirar la variable en la configuración del servicio.

## Pasos

1. **Esperar** `Retry-After` segundos (lo que diga la cabecera; en la prueba, 58). No insistir.
2. **Identificar la causa:** una persona o un script con un bucle (el límite hace su trabajo); o varias personas evaluando a la vez desde la misma dirección. Cuatro evaluaciones completas en el mismo minuto desde una dirección ya superan 300.
3. **Si es legítimo y recurrente:** subir `CEDIAL_ESCRIPTURES_PER_MINUT` en las variables del servicio y reiniciar (el valor se lee al arrancar: `portal/serveix.py:1214 @ 5c089f8`). Es una decisión del responsable (`Q-070`); sin cifra aprobada, no subirla por iniciativa propia. Un valor inválido deja el servicio sin arrancar con `ENG-001` ([`servicio_no_responde.md`](servicio_no_responde.md)).
4. Apuntar el valor fijado en el registro de cambios del despliegue (no queda en ningún otro sitio: `Q-086`).
5. Si es un cliente descontrolado: identificar el origen en la auditoría (`origen` solo está en `.auditoria/registre.jsonl`, no en el log: [`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md)); detrás del proxy puede ser la dirección del proxy y no informar.

## Cómo comprobar que está resuelto

- Una escritura vuelve a dar `200`, o `python portal/fum.py https://<dirección> --escriu` termina con 0.
- `cedial_peticions_limitades_total` deja de crecer.
- Si se subió el límite, `ENG-001` no aparece y el servicio arrancó (línea `Servei engegat`).

## A quién avisar

`ramsestein` (único responsable; R-010), incidencias del repositorio (público). `AL-10` es de gravedad media. Usuarios afectados: sin canal definido (`Q-125`).

## Lo que no está verificado

Qué dirección ve el proceso detrás de Sliplane (`Q-022`); el comportamiento del límite con varias personas reales.
