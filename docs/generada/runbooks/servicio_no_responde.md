# Runbook: el servicio no responde

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alertas que cubre: `AL-01` (crítica) y `AL-13` (`docs/specs/observabilidad.md:195`, `:207` @ 5c089f8). Marco general: [manual de operación](../manual_operacion.md).

## Síntomas

- El navegador no carga la aplicación, o la plataforma marca el servicio como caído (qué muestra Sliplane: **no verificado**, no hay despliegue).
- `python portal/fum.py` termina con código 1; la primera línea es la cabecera «Prova de fum de …» (`portal/fum.py:592 @ 5c089f8`) y la comprobación que falla sale como `FALLA Salut:` seguida de una causa; las demás comprobaciones salen `OMESA … el servei no respon` (`portal/fum.py:522-531 @ 5c089f8`).
- `AL-13`: el servicio se ha reiniciado sin que haya habido un despliegue (`cedial_engegat_segons` baja; línea `servei.engega` en el log).

## Cómo confirmarlo

1. Prueba de humo desde fuera. La credencial, si el servicio la pide, va en variables de entorno (nunca en la orden ni en la dirección: `portal/fum.py:9-11 @ 5c089f8`):

   ```sh
   read -r CEDIAL_USUARI; read -rs CEDIAL_CONTRASENYA; export CEDIAL_USUARI CEDIAL_CONTRASENYA
   python portal/fum.py https://<dirección del servicio>
   ```

   Causas que distingue la primera línea (`portal/fum.py:95-103 @ 5c089f8`): «no hi ha cap servei que escolti en aquesta adreça», «no ha respost a temps», «no es troba cap servei amb aquest nom», «el certificat de la connexió segura (https) no és vàlid». Si la línea dice `el servei diu que no pot desar l'expedient`, no es esta situación: siga [`salut_falla.md`](salut_falla.md).
2. Mire el log de la plataforma (acceso: **no verificado**). Busque la última línea con `"operation": "servei.engega"` o `"servei.atura"` (`portal/serveix.py:1233-1249 @ 5c089f8`) y cualquier línea con `"error_code": "ENG-001"`: es el arranque fallido, sale por la salida de errores y el proceso termina con código 2 (`portal/serveix.py:1221-1228 @ 5c089f8`).
3. **Si el servicio se reinició sin despliegue (`AL-13`):** compare el campo `audit_records` de la nueva línea `servei.engega` con el de la anterior (`portal/serveix.py:1241 @ 5c089f8`; diseño: `docs/specs/observabilidad.md:212 @ e8d12cc`). Si es menor y nadie ha rotado el registro (al rotar vuelve a 0: [`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md)), el fichero de auditoría se ha perdido o se ha cambiado: verifíquelo con ese runbook y trátelo como `AL-12`. Si además las carpetas del expediente salen vacías, el volumen no está montado (abajo, «Datos»).
4. Compare con el último despliegue: si la construcción falló, Sliplane deja en marcha la versión anterior (`portal/README.md:80 @ 5c089f8`); si el servicio está caído, el fallo es de arranque o del proceso, no de la construcción.

## Pasos

| Si el log dice… | Causa | Qué hacer |
|---|---|---|
| `ENG-001` «no conté el lloc construït» (`portal/serveix.py:246-250 @ 5c089f8`) | La construcción no dejó `_site/` | Revisar el log de construcción y volver a desplegar |
| `ENG-001` «La variable PORT ha de ser un número de port» (`portal/serveix.py:708-714 @ 5c089f8`) | `PORT` mal escrito | Corregir la variable (vale 1 a 65535) |
| `ENG-001` «La variable CEDIAL_ESCRIPTURES_PER_MINUT ha de ser un número enter entre 1 i 100000» (`portal/serveix.py:717-724 @ 5c089f8`) | Límite de escrituras mal escrito | Corregir o quitar la variable |
| `ENG-001` «La variable CEDIAL_NIVELL ha de ser una de: DEBUG, INFO, WARN, ERROR» (`portal/serveix.py:534-538 @ 5c089f8`) | Nivel de log inválido | Corregir o quitar la variable |
| `ENG-001` «Per demanar contrasenya calen les dues variables» o «no pot contenir dos punts» (`portal/serveix.py:690-700 @ 5c089f8`) | Solo una de las dos variables de la credencial, o `:` en el usuario | Fijar las dos (o ninguna) y quitar el `:` del usuario |
| `ENG-001` «No es pot escriure a la carpeta de l'expedient» (`portal/serveix.py:551-567 @ 5c089f8`) | Volumen no montado, de solo lectura, lleno, o `CEDIAL_DADES` con una ruta que no es la del volumen | [`disco_o_volumen_lleno.md`](disco_o_volumen_lleno.md); comprobar la ruta de `CEDIAL_DADES` |
| `ENG-001` «El registre d'auditoria no es pot continuar» (`portal/auditoria.py:151-154 @ 5c089f8`) | El último registro de auditoría no está entero o fue alterado | **No borrar el fichero.** [`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md) y, si hay indicios de manipulación, [incidente de seguridad](../respuesta_incidentes.md) |
| Ninguna línea de arranque ni de error | El proceso no llegó a arrancar o lo mataron desde fuera | Reiniciar el servicio desde el panel (cómo: **no verificado**). Mirar CPU y memoria en el panel (`AL-05`) |

Si tras corregir sigue sin arrancar, o el fallo apareció con un despliegue nuevo: desplegar el último commit bueno (procedimiento en [`../rollback.md`](../rollback.md) y [`../despliegue.md`](../despliegue.md)).

Datos: con volumen y `CEDIAL_DADES`, el expediente sobrevive al reinicio; sin volumen, un contenedor nuevo arranca con las carpetas vacías (`portal/README.md:120 @ 5c089f8`). Si el expediente se ha perdido: [`restaurar_expediente.md`](restaurar_expediente.md).

## Cómo comprobar que está resuelto

- `python portal/fum.py https://<dirección>` termina con código 0 (`portal/fum.py:598-602 @ 5c089f8`), o al menos `BÉ Salut`.
- Existe una línea `Servei engegat a …` y su campo `access` dice `amb contrasenya` (si dijera `obert`, es `AL-14`: [`cambiar_contrasena.md`](cambiar_contrasena.md)) (`portal/serveix.py:1231-1242 @ 5c089f8`).
- Si hubo un despliegue: ejecutar el flujo «Verifica el desplegament» (`.github/workflows/desplegament.yml:10-52 @ 5c089f8`) o la prueba de humo a mano, y pedir a los validadores que vuelvan a pulsar «Avalua tots els mòduls que tenen entrada» si el expediente se vació.
- Las métricas se reinician con el proceso (`portal/serveix.py:402-403 @ 5c089f8`): un `cedial_engegat_segons` pequeño es normal tras el arreglo.

## A quién avisar

- `ramsestein`, único responsable de operación (resumen §13): **riesgo R-010**, no hay suplente.
- Canal: incidencias del repositorio en GitHub (resumen §13). El repositorio es **público**: no escribir en ellas credenciales, el contenido del expediente ni la dirección del servicio si no se quiere publicar.
- Validadores: no hay canal definido para avisarles (`Q-125`; `Q-131` y `Q-135` son duplicadas de ella).
- Plazos y severidad: [`../respuesta_incidentes.md`](../respuesta_incidentes.md). `AL-01` es crítica.

## Lo que no está verificado

Qué hace Sliplane cuando el proceso cae (reinicio automático, avisos, comprobación de salud sobre `/salut`), cómo se reinicia a mano y cómo se leen los logs: no hay despliegue (`docs/specs/observabilidad.md:183`, `:272 @ 5c089f8`). Las órdenes de este runbook se probaron en local el 2026-12-15 (ver el log de `T-F10-01`), no en el entorno de validación.
