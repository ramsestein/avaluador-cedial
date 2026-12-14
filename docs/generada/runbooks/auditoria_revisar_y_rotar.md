# Runbook: revisar y rotar el registro de auditoría

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alertas: `AL-12` (crítica: la verificación termina con 1, o la última huella no coincide con la guardada fuera), `AL-06` (más de 100 000 registros) y `AL-11` (vaciado) (`docs/specs/observabilidad.md:200`, `:205-206 @ 5c089f8`).

## Qué es

`<CEDIAL_DADES>/.auditoria/registre.jsonl`: una línea JSON por acción sensible (`desa`, `treu`, `buida`, `autenticacio_fallida`), encadenada con la huella del registro anterior. Campos: `n`, `timestamp`, `actor`, `origen` (la dirección que ve el proceso), `accio`, `recurs`, `resultat`, `estat`, `abans_sha256`, `despres_sha256`, `mida`, `correlation_id`, `anterior`, `empremta` (`portal/auditoria.py:39-59 @ 5c089f8`). Nunca lleva contenido ni credenciales. No se sirve por HTTP, no se escribe por HTTP y vaciar el expediente no la toca (`portal/auditoria.py:7-9 @ 5c089f8`). Detecta la alteración; no la impide, y no puede decir que han quitado los últimos registros o el fichero entero si la última huella no se guardó fuera (`portal/auditoria.py:16-19 @ 5c089f8`).

La segunda copia está en el log de la plataforma: cada registro sale como una línea con `"audit": true` y sus campos `n` y `empremta`, **sin** `origen` (`portal/serveix.py:201-202`, `:885-896 @ 5c089f8`).

## Verificar (revisión periódica y ante `AL-12`)

Con acceso a la carpeta de datos (cómo en Sliplane: **no verificado**, `Q-124`; en local, la de `--dades` o `CEDIAL_DADES`):

```sh
python portal/auditoria.py verifica <carpeta de datos>
```

- Código 0: `El registre d'auditoria és íntegre: N registres.` y `Darrera empremta: <sha256>`. **Anotar esa huella fuera del servidor** (fuera del volumen y del repositorio público si se quiere que valga) junto con la fecha: es lo que permite detectar más adelante que han quitado los últimos (`portal/auditoria.py:218-232 @ 5c089f8`). Dónde se guardan: `Q-127`.
- Código 1: `El registre d'auditoria NO és íntegre.` y la línea que no cuadra («no és un registre sencer o s'ha canviat» o «no és la que segueix l'anterior: se n'ha tret o mogut algun registre») (`portal/auditoria.py:98-111 @ 5c089f8`). Es `AL-12`: **conservar el fichero tal cual** (copiarlo antes de tocar nada) y abrir un [incidente de seguridad](../respuesta_incidentes.md). Comprobado en local: cambiar `"accio":"desa"` por `"treu"` en el primer registro da código 1 y señala la línea 1.
- Cruzar con la plataforma: el último `n` y `empremta` de las líneas `"audit": true` del log deben coincidir con el último registro del fichero.

**Verificar un archivo rotado (paso manual).** `verifica` solo recibe la carpeta de datos y siempre lee `<carpeta>/.auditoria/registre.jsonl` (`portal/auditoria.py:84-85`, `:222`, `:225 @ 44207d0`); no admite un fichero ni cambia nada, solo lee (`portal/auditoria.py:114-130 @ 44207d0`). Un `registre-<AAAAMMDD>.jsonl` no se puede verificar tal cual. Se puede copiándolo, con el nombre que espera, en una carpeta temporal con esa estructura, **nunca** dentro de la carpeta de datos del servicio:

```sh
mkdir -p <tmp>/.auditoria
cp <ruta>/registre-<AAAAMMDD>.jsonl <tmp>/.auditoria/registre.jsonl
python portal/auditoria.py verifica <tmp>
```

Debe dar código 0 y `N registres`, con `Darrera empremta` igual a la anotada al rotar (paso 3 de «Rotar»). Es fiable porque un archivo entero es una cadena completa que empieza en `n = 1` con `anterior` = 64 ceros, que es lo que `comprova` exige al empezar (`portal/auditoria.py:119`, `:98-111 @ 44207d0`); la comprobación no depende del nombre del fichero ni de la carpeta. Si la carpeta temporal no tiene `.auditoria/registre.jsonl`, `verifica` da «íntegre: 0 registres» (`portal/auditoria.py:122-123 @ 44207d0`): comprobar que `N` es el esperado, no solo el código 0. Borrar la carpeta temporal al acabar (puede contener `origen`, dato personal). Si se prefiere una orden que acepte un fichero, es otra tarea: `Q-171`.

## Revisar (qué mirar)

El fichero se lee con cualquier visor de texto. Para contar acciones, **solo lectura** (no es una orden del proyecto):

```sh
python -c "import json,collections,sys;c=collections.Counter((r['accio'],r['resultat']) for r in map(json.loads,open(sys.argv[1],encoding='utf-8')));print(sorted(c.items()))" <carpeta de datos>/.auditoria/registre.jsonl
```

Mirar: cualquier `buida` (`AL-11`: ¿fue voluntario?); ráfagas de `autenticacio_fallida` y sus `origen` y horas ([`autenticaciones_fallidas.md`](autenticaciones_fallidas.md)); parejas `ok` + `error` de la misma acción y la misma `correlation_id` (la acción estaba anotada y no se pudo hacer: `portal/auditoria.py:21-22 @ 5c089f8`); escrituras fuera del horario de validación. Detrás del proxy, `origen` puede ser la dirección del proxy y no informar (`Q-022`). `origen` puede ser un dato personal (`docs/specs/modelo_datos.md` §5): no copiar el fichero a sitios públicos.

## Rotar (archivar y empezar una cadena nueva)

Cuándo: `AL-06` (volumen > 80 % o más de 100 000 registros) o fin de la validación (`docs/specs/observabilidad.md:247 @ 5c089f8`). No hay rotación automática.

1. **Parar el servicio.** (Inferencia del código: el proceso lleva en memoria el número y la huella del último registro y sigue escribiendo ahí: si se renombra el fichero con el servicio en marcha, la cadena nueva empezaría con un `n` que no es 1 y no verificaría: `portal/auditoria.py:163-198`, `:114-130 @ 5c089f8`.)
2. Verificar (arriba). Si da 1, no rotar: es `AL-12`.
3. Anotar la última huella fuera del servidor.
4. Renombrar `registre.jsonl` a `registre-<AAAAMMDD>.jsonl` (en la misma carpeta `.auditoria/` o fuera del volumen, según el espacio) (`docs/specs/observabilidad.md:247 @ 5c089f8`).
5. Arrancar. Con el fichero ausente el servidor empieza en `n = 1` con `anterior` = 64 ceros (`portal/auditoria.py:133-145`, `:41 @ 5c089f8`); la línea de arranque dice `audit_records: 0` (`portal/serveix.py:1241 @ 5c089f8`).
6. Verificar el archivo con el paso manual de «Verificar un archivo rotado», y la cadena nueva (`verifica <carpeta de datos>`) tras el primer uso.

**Ejecutado en local** con datos de prueba, en un servidor local sin contraseña (`docs/logs/T-F10-01_20261215-0210.md` §5): los pasos 1 a 6 dan lo que dicen. Tras rotar, la línea de arranque dice `audit_records: 0`. La cadena nueva verifica con 1 registro. El archivo, copiado a una carpeta temporal, da `íntegre: 3 registres` con la misma huella anotada. El mismo archivo con un registro cambiado da código 1 en la línea 1. La carpeta temporal sin fichero da `0 registres`. **No se ha hecho en el entorno desplegado** (acceso al volumen: `Q-124`).

Si el servicio **no arranca** por la auditoría (`ENG-001`: «El registre d'auditoria no es pot continuar: el seu darrer registre no és sencer o s'ha canviat»), no borrar nada: el propio mensaje pide verificarlo y archivarlo antes de arrancar (`portal/auditoria.py:149-154 @ 5c089f8`); copiar el fichero, verificarlo, abrir el incidente, y solo después archivarlo para que arranque.

## Cómo comprobar que está resuelto

- `verifica <carpeta de datos>` da 0 sobre el fichero activo, y el paso manual de «Verificar un archivo rotado» da 0 sobre el archivado, con la misma última huella que se anotó.
- `cedial_auditoria_registres` coincide con el `n` del último registro (`portal/serveix.py:510-516 @ 5c089f8`).
- La huella anotada fuera del servidor está fechada.

## A quién avisar

`ramsestein`; si `AL-12` o un `buida` sin explicar, también [respuesta a incidentes](../respuesta_incidentes.md) (`AL-12` es S1, crítica: `docs/generada/respuesta_incidentes.md:21`). Sin segunda persona que revise (R-010, `Q-018`).

## Lo que no está verificado

Rotación en el volumen de Sliplane; el tamaño real del fichero tras semanas de uso; que el log de la plataforma conserve las copias el tiempo necesario (retención sin verificar: `docs/specs/observabilidad.md:98 @ 5c089f8`).
