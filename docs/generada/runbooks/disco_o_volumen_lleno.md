# Runbook: disco o volumen lleno

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alertas: `AL-06` (volumen > 80 % o más de 100 000 registros de auditoría), `AL-07` (`cedial_errors_registre_total` > 0) y `AL-03` en lo que toca a `DAD-500` (`docs/specs/observabilidad.md:197`, `:200-201 @ 5c089f8`).

## Qué ocupa el volumen

- **El expediente:** como máximo 87 ficheros (2 de `formulari/`, 1 de `revisio/`, 4 por módulo de `M00/` a `M19/` y 4 más en `M19/`), cada uno de hasta 1 MiB: unos 87 MiB (`portal/serveix.py:115-123`; ADR-012).
- **La auditoría:** `<CEDIAL_DADES>/.auditoria/registre.jsonl`, un registro por escritura, borrado, vaciado o intento de entrada fallido, de menos de 1 kB cada uno (`portal/auditoria.py:4-7`, `:60 @ 5c089f8`). Solo crece; 100 000 registros son menos de 100 MB. Es lo único que crece sin tope.
- El log del proceso no va al volumen: va a la salida estándar y lo guarda la plataforma (`docs/specs/observabilidad.md:98 @ 5c089f8`).

## Síntomas

- `PUT`/`DELETE` devuelven `500` con `X-Error-Code: DAD-500` y el texto genérico «El servidor no ha pogut escriure a les carpetes de l'expedient.»; la causa real (por ejemplo «No space left on device») solo está en `detail` del log (`portal/serveix.py:1146-1156 @ 5c089f8`).
- Si lo que no se puede escribir es la auditoría: `500` con `AUD-500`, y **la acción no se hace** (`portal/serveix.py:1144-1145 @ 5c089f8`; `portal/auditoria.py:174-196 @ 5c089f8`).
- `/salut` pasa a `503` en pocos segundos ([`salut_falla.md`](salut_falla.md)).
- `cedial_errors_registre_total{desti="auditoria"}` o `{desti="log"}` > 0 (`AL-07`).
- Reiniciar no ayuda: el arranque falla con `ENG-001` si no puede escribir (`portal/serveix.py:559-567 @ 5c089f8`).

## Cómo confirmarlo

1. `python portal/fum.py https://<dirección> --escriu`: falla el «Cicle desa–llegeix–treu» y/o `Salut` (`portal/fum.py:482-505 @ 5c089f8`).
2. Uso del volumen en el panel de la plataforma (**no verificado** qué ofrece el plan).
3. En el log, `DAD-500` / `AUD-500` y su `detail`.
4. Tamaño de la auditoría: `cedial_auditoria_registres` en `/metriques` (con credencial) (`portal/serveix.py:510-516 @ 5c089f8`).

## Pasos

1. **No dejar que los usuarios sigan intentando guardar:** cada intento fallido de escritura es ruido. Con el disco lleno, `desa` falla al escribir el fichero provisional `.nou` antes de anotar nada (`portal/serveix.py:637-639 @ 5c089f8`), así que lo normal es un solo registro de auditoría con `estat` 500 (`portal/serveix.py:1146-1149 @ 5c089f8`); si el propio fichero de auditoría tampoco se puede escribir, no queda ninguno y sale `AUD-500`. Una pareja `ok` + `error` solo aparece si falla un paso posterior a la anotación (p. ej. `treu` o `buida`).
2. **Hacer sitio.**
   - Primero, ampliar el volumen o liberar espacio ajeno al proyecto (cómo: **no verificado**, `Q-124`).
   - Si el hueco lo hace la auditoría, rotarla siguiendo [`auditoria_revisar_y_rotar.md`](auditoria_revisar_y_rotar.md) (con el servicio parado; verificar antes de archivar).
   - Antes de tocar nada, guardar una copia: `python portal/copia.py desa --origen https://<dirección> --sortida copia_antes.zip` (el fichero de salida no debe existir) (`portal/copia.py:527-537 @ 5c089f8`). La copia no incluye la auditoría (`portal/copia.py:20-21 @ 5c089f8`).
3. Si un fichero quedó a medias: no puede. `desa` escribe a un `.nou` y lo mueve al sitio, y lo borra si falla (`portal/serveix.py:632-644 @ 5c089f8`). Quedaría, como mucho, un `.<fichero>.nou` perdido si el proceso muere en ese instante.
4. Reiniciar el servicio si ya no arranca o si `/salut` sigue en `503` tras liberar espacio (la comprobación se recuerda 5 s).
5. Si el expediente se ha perdido o está dañado: [`restaurar_expediente.md`](restaurar_expediente.md).

## Cómo comprobar que está resuelto

- `python portal/fum.py https://<dirección> --escriu` termina con 0 (con `BÉ Salut` y `BÉ Cicle desa–llegeix–treu`).
- `cedial_errors_registre_total` no vuelve a subir.
- Si se rotó la auditoría: `python portal/auditoria.py verifica <carpeta de datos>` termina con 0 y cuenta los registros nuevos.

## A quién avisar

`ramsestein` (único responsable; R-010), incidencias del repositorio (público). Si la pérdida de espacio tiene un origen que no se explica por el uso normal (auditoría disparada por intentos fallidos), tratar también como [incidente de seguridad](../respuesta_incidentes.md). Prevención: revisión del volumen en [`../operacion_continua.md`](../operacion_continua.md).

## Lo que no está verificado

Cómo se amplía el volumen de Sliplane y cómo se accede a sus ficheros; qué avisos da la plataforma al 80 %.
