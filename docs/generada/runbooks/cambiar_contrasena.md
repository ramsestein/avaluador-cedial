# Runbook: cambiar la contraseña del entorno de validación

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alerta: `AL-14` (acceso abierto) y, como respuesta, a `AL-09` (`docs/specs/observabilidad.md:203`, `:208 @ 5c089f8`). Requisito: la contraseña tiene al menos 20 caracteres aleatorios, no está en el repositorio y se cambia cuando alguien deja de validar o hay sospecha de filtración (`RS-03`, `docs/specs/seguridad/modelo_amenazas.md:122 @ 5c089f8`).

## Qué es la credencial

Una sola pareja usuario–contraseña compartida por todas las personas; no identifica a nadie (`portal/README.md:107 @ 5c089f8`). Se fija con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` en las variables del servicio; las dos o ninguna (con una sola, el servicio no arranca); el usuario no puede llevar `:` (`portal/serveix.py:690-700 @ 5c089f8`). Se lee **solo al arrancar** (`portal/serveix.py:1215 @ 5c089f8`). Sin las dos, el servicio queda abierto a quien tenga la dirección.

## Cuándo cambiarla

- Sospecha de filtración, o alguien deja de validar (`RS-03`).
- Fin de la ronda de validación (`Q-090`).
- Respuesta a un [incidente de seguridad](../respuesta_incidentes.md) o a `AL-09` con indicios.
- `AL-14`: el arranque dice `access: obert` (ver «Si el servicio está abierto», más abajo).

## Pasos

1. Generar una contraseña aleatoria, sin guardarla en el repositorio, en un fichero compartido ni en el chat (hay que cubrir los 20 caracteres de `RS-03`):

   ```sh
   python -c "import secrets; print(secrets.token_urlsafe(24))"
   ```
2. En el panel de la plataforma, cambiar `CEDIAL_USUARI` (si procede) y `CEDIAL_CONTRASENYA`. Dónde y cómo: **no verificado**.
3. Cambiar los **secretos del repositorio** `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, que usa el flujo «Verifica el desplegament» (`.github/workflows/desplegament.yml:40-48 @ 5c089f8`), y las variables de entorno de quien ejecute `fum.py`, `copia.py` o la medida de carga.
4. Reiniciar o volver a desplegar el servicio para que lea el valor nuevo. Un reinicio con volumen interrumpe el servicio unos momentos (`portal/README.md:120 @ 5c089f8`): hacerlo fuera del horario de servicio (resumen §13), salvo urgencia.
5. Entregar la contraseña nueva a los validadores **por un canal que no sea el repositorio** (`Q-090`; el repositorio es público).

## Cómo comprobar que está resuelto

- Con las variables nuevas: `python portal/fum.py https://<dirección>` da `BÉ Accés: el servei demana usuari i contrasenya, i els de les variables hi entren.`
- Con la contraseña **vieja**, una sola vez: `FALLA Accés: el servei no accepta l'usuari i la contrasenya de …` (`portal/fum.py:296-322 @ 5c089f8`). Es un intento fallido: cuenta para el límite de 10 en 5 minutos y queda en la auditoría como `autenticacio_fallida` (`portal/serveix.py:983-991 @ 5c089f8`); no repetirlo.
- La línea `Servei engegat…` dice `amb contrasenya` (`portal/serveix.py:1231-1242 @ 5c089f8`).
- Los navegadores abiertos reciben `401` y vuelven a preguntar. Si se usa el navegador con la contraseña guardada, borrarla.

## Si el servicio está abierto

`access: obert` en la línea de arranque, o una línea `AVÍS Accés` en `fum.py` («el servei respon sense demanar credencial») (`portal/fum.py:325-332 @ 5c089f8`): cualquiera con la dirección puede leer, cambiar y vaciar el expediente. Fijar las dos variables y reiniciar; después, revisar la auditoría desde el último arranque ([`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md)). Los datos son ficticios, pero es una desviación de `RS-03`: dejar constancia ([`../respuesta_incidentes.md`](../respuesta_incidentes.md)).

## A quién avisar

`ramsestein` (único responsable; R-010). Validadores: lo que dice el paso 5, y sin canal definido para avisos (`Q-125`; `Q-131` y `Q-135` son duplicadas de ella).

## Lo que no está verificado

Cómo edita Sliplane las variables y si reinicia solo al cambiarlas; que la contraseña no aparece en ningún log de plataforma (el código no la escribe nunca: `portal/serveix.py:290-291 @ 5c089f8`, pero la plataforma puede mostrar sus propias variables).
