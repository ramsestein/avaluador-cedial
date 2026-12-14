# Runbook: el motor no carga en el navegador (con y sin contraseña)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alerta: `AL-08` (`docs/specs/observabilidad.md:202 @ 5c089f8`). El motor se ejecuta en el navegador con Pyodide; el servidor solo sirve sus ficheros (resumen RN-015).

## Síntomas

- La página `motor/` (o el panel del revisor / de la página del expediente) se queda con la insignia «carregant» (`motor/index.html:94`, `:223-229 @ 5c089f8`) o pasa a «aturat» con un mensaje de error (`motor/index.html:238 @ 5c089f8`). Lo normal es «Motor a punt.» (`motor/index.html:232 @ 5c089f8`).
- El mensaje típico es `No s'ha pogut llegir <ruta> (<estado>).` (`motor/treballador.mjs:16 @ 5c089f8`): `401` apunta a la credencial; `404` a un sitio construido sin motor.
- Mientras el motor carga no hay tiempo máximo: si no responde ni falla, el panel se queda en «carregant» con los botones desactivados (`Q-083`).
- Tras un despliegue, `cedial_moduls_avaluats` < 19 después de evaluar el expediente sintético (`AL-08`).

## Cómo confirmarlo

1. `python portal/fum.py https://<dirección>` con la credencial en el entorno si el servicio la pide. La comprobación 6, «Fitxers del motor», pide con `HEAD` las páginas del motor, `motor/paquet.json` y cada fichero de `motor/pyodide/` y exige su tipo exacto (`portal/fum.py:390-411 @ 5c089f8`). Salida real contra un sitio construido con `--sense-motor`: `FALLA Fitxers del motor: motor/index.html: respon 404 (LLOC-404); … i 8 més.` y código de salida 1.
   - **Límite importante:** la prueba de humo manda la cabecera `Authorization` por su cuenta; un navegador cuyo `fetch` use `credentials: 'omit'` no la manda. Por eso `fum.py` puede pasar y el motor seguir sin cargar (así era el defecto de `T-014`). Tampoco mira los ficheros de `motor/paquet/`. La prueba definitiva es abrir la página en un navegador.
2. En el navegador (herramientas de desarrollo → Red): estado de `motor/paquet.json`, `motor/pyodide/*` y `motor/paquet/*`; en Consola, errores de política de contenido.
3. En el log, peticiones con `"path"` bajo `/motor/` y `"error_code": "AUT-401"`. **Rasgo del defecto de contraseña:** sube `cedial_errors_total{codi="AUT-401"}` pero no `cedial_autenticacions_fallides_total`, porque una petición sin cabecera `Authorization` no cuenta como intento fallido (`portal/serveix.py:1010`, `:983-991 @ 5c089f8`).

## Pasos: con contraseña (`CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`)

1. **El navegador no tiene la credencial** (se cerró o canceló el diálogo): recargar la página e introducirla.
2. **Versión anterior a `T-014`:** hasta `5d5d973` los `fetch` del motor usaban `credentials: 'omit'` y, con contraseña, el motor nunca cargaba (`docs/logs/T-014_20261215-0023.md`). En el código @ `5c089f8` es `'same-origin'` (`motor/treballador.mjs:15`, `motor/index.html:381 @ 5c089f8`). Si el servicio desplegado es anterior, desplegar una versión posterior ([`../despliegue.md`](../despliegue.md)). Cómo saber qué commit sirve el servicio: `cedial_info{versio=…}` es `CEDIAL_VERSIO` si está definida y, si no, una huella del sitio (`lloc-<12 hex>`), que no dice el commit (`portal/serveix.py:267-272`, `:534-545 @ 5c089f8`). Recomendado: fijar `CEDIAL_VERSIO` al commit al desplegar (`Q-126`).
3. Confirmar que, con la credencial correcta, `fum.py` da `BÉ Accés`; si da `FALLA Accés` el problema es la credencial, no el motor: [`cambiar_contrasena.md`](cambiar_contrasena.md).

## Pasos: sin contraseña (o con ella, si lo anterior no explica el fallo)

| Causa | Cómo reconocerla | Qué hacer |
|---|---|---|
| Sitio construido sin motor (`--sense-motor`) o sin Pyodide | `404` en `motor/…`; `fum.py` falla en «Fitxers del motor» (`portal/README.md:55-58 @ 5c089f8`) | Reconstruir con `python portal/obte_pyodide.py` y `python portal/construeix.py` (es lo que hace `railpack.json:12-14 @ 5c089f8`); volver a desplegar |
| Tipo de fichero incorrecto (`.mjs`, `.wasm`) | `fum.py` dice «arriba com a … i hauria de ser …» | El servidor fija los tipos (`portal/serveix.py:117-134 @ 5c089f8`); si otro intermediario los cambia, es del intermediario |
| Política de contenido | Consola: bloqueo de `worker-src`, `script-src` o `wasm-unsafe-eval` | La política permite `'self'`, `blob:` y `wasm-unsafe-eval` (`portal/serveix.py:140-153 @ 5c089f8`); un proxy que la sustituya rompe el motor |
| Caché del navegador con ficheros viejos | Tras un error la página vuelve a pedir todo con `cache: 'reload'` (`motor/treballador.mjs:13-15 @ 5c089f8`) | Recargar con Ctrl+F5 |
| Navegador no admitido | Firefox y Safari: no probado (`docs/logs/T-014_20261215-0023.md`) | Probar en Chrome o Edge |

## Cómo comprobar que está resuelto

- La página `motor/` muestra «Motor a punt.».
- Evaluar un módulo con la entrada del expediente sintético; recargar la página: el módulo sigue evaluado (`portal/README.md:97 @ 5c089f8`).
- `python portal/fum.py https://<dirección> --exigeix-moduls 19` termina con 0 una vez evaluados los 19 (`portal/fum.py:415-431 @ 5c089f8`); para ello alguien debe pulsar antes «Avalua tots els mòduls que tenen entrada» (`portal/fum.py:31-32 @ 5c089f8`).

## A quién avisar

`ramsestein` (único responsable; R-010) por incidencias del repositorio (público: sin credenciales). Si `AL-08` salta tras un despliegue: **no avisar a los validadores** hasta resolverlo (`docs/specs/observabilidad.md:202 @ 5c089f8`). Severidad y plazos: [`../respuesta_incidentes.md`](../respuesta_incidentes.md).

## Lo que no está verificado

Que el motor cargue en el entorno de Sliplane (con o sin contraseña), en Firefox y Safari, y detrás del proxy de la plataforma.
