# Runbook: restaurar el expediente desde una copia (`portal/copia.py`)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-01`). Código citado @ `5c089f8`. Alerta asociada: `AL-11` (vaciado del expediente) y `AL-02` si el volumen se perdió. Política de copias, dónde se guardan y cada cuánto: [`../backups_y_restauracion.md`](../backups_y_restauracion.md). Qué es una copia: un zip con `manifest.json` y los ficheros bajo `dades/`; no lleva la auditoría y no va cifrada (`portal/copia.py:20-21 @ 5c089f8`).

## Cuándo restaurar

- El expediente se vació, se corrompió o se perdió (volumen nuevo, despliegue sin volumen: `portal/README.md:120 @ 5c089f8`).
- `AL-11`: la auditoría muestra `accio: buida` (`docs/specs/observabilidad.md:205 @ 5c089f8`). **Primero** confirmar con los validadores si fue voluntario; si lo fue, no se restaura.

Si los datos son los del expediente sintético, puede ser más rápido volver a ponerlo con el botón de la aplicación que el resumen cita (R-012; `GUIA-VALIDACIO.md:89`). Solo se restaura lo que los validadores quieran conservar (resumen §13, RPO).

## Síntomas

- Carpetas vacías (`cedial_fitxers_expedient` = 0; `cedial_moduls_avaluats` = 0), módulos «pendents d'avaluar» que estaban hechos, o un `buida` inesperado en la auditoría.

## Antes de empezar

- `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` en el entorno (nunca en la orden ni en la dirección: se rechaza una dirección con `@`) (`portal/copia.py:33-36`, `:325-331 @ 5c089f8`).
- La dirección es la del servicio y nada más: `https://nombre-del-servicio` (`portal/copia.py:307-339 @ 5c089f8`).
- Pedir a los validadores que no escriban durante la restauración: el servidor no tiene transacción, y otra escritura simultánea puede dejar el destino a medias (`docs/logs/T-004_20261214-2333.md` §8).

## Pasos

1. **Comprobar la copia** (no toca nada):

   ```sh
   python portal/copia.py comprova copia.zip
   ```

   Esperado, código 0: `Còpia correcta: N fitxers, tots com diu el manifest.` Si no lo es, código 1 y dice el primer defecto (`portal/copia.py:540-544`, `:481-488 @ 5c089f8`). No usar una copia que no pase.
2. **Guardar lo que hay ahora**, por si la restauración no era lo que se necesitaba (el fichero de salida no puede existir: código 2 si ya existe, `portal/copia.py:363-369 @ 5c089f8`):

   ```sh
   python portal/copia.py desa --origen https://<dirección> --sortida estado_antes.zip
   ```
3. **Restaurar.** Si el destino ya tiene ficheros, sin `--substitueix` no escribe nada y dice cuántos se perderían:

   ```sh
   python portal/copia.py restaura --copia copia.zip --desti https://<dirección> --substitueix
   ```

   Esperado, código 0: `Restauració feta: N fitxers a <dirección>, i s'ha comprovat que hi són com diu la còpia.`, y el identificador `copia-<hex>` que lleva `X-Correlation-ID` en el log y la auditoría (`portal/copia.py:547-572 @ 5c089f8`). La orden vacía el destino y escribe los ficheros uno a uno por la API de las páginas; la restauración queda en la auditoría y cuenta para el límite de escrituras (`portal/copia.py:15-19 @ 5c089f8`).
4. **Si falla a mitad:** código 1 y `La restauració ha fallat…`. La orden vuelve a dejar lo que había (`S'ha tornat a deixar el que hi havia`); si tampoco puede, imprime `ATENCIÓ:` con los ficheros que faltan: en ese caso el destino no es ni el anterior ni la copia, y hay que repetir con la misma copia (`portal/copia.py:503-524`, `:561-566 @ 5c089f8`). Una interrupción con Ctrl-C se trata como un fallo (`Q-075`); si muere el proceso, no hay vuelta atrás automática.
5. **Si hay `429`:** la orden espera lo que diga `Retry-After` (solo si es de 1 a 60 s) y repite hasta 5 veces cada escritura (`portal/copia.py:96-100`, `:279-295 @ 5c089f8`). Con el límite por defecto, restaurar 79 ficheros y deshacerlo caben en 300 por minuto (`docs/logs/T-004_20261214-2333.md` §5.1, fila 17); con `CEDIAL_ESCRIPTURES_PER_MINUT` bajo, tardará (`Q-072`).
6. **Servicio parado y carpeta de datos accesible:** `--desti` puede ser la carpeta de `CEDIAL_DADES`. En ese modo la orden no pasa por el servidor: **no deja registros en la auditoría** (`portal/copia.py:15-16`, `:184-188 @ 5c089f8`). Cómo acceder al volumen de Sliplane: **no verificado** (`Q-124`).

Códigos de salida de la orden: 0 bien; 1 copia incorrecta u operación fallida; 2 orden mal escrita, copia o carpeta inexistente, fichero de salida existente, o solo una de las dos variables de credencial (`portal/copia.py:37-40`, `:600-612 @ 5c089f8`).

## Cómo comprobar que está resuelto

- La propia orden vuelve a leer el destino y compara byte a byte antes de decir «Restauració feta» (`portal/copia.py:494-500 @ 5c089f8`).
- `python portal/fum.py https://<dirección> --escriu` termina con 0.
- Pedir a un validador que abra la página del expediente: los módulos restaurados aparecen evaluados. (Cada página comprueba que cada resultado es el de su entrada; si no, el módulo consta como pendiente: `portal/README.md:122 @ 5c089f8`.)
- En el log/la auditoría, las peticiones con el identificador `copia-<hex>`: un `buida` y un `desa` por fichero.

## A quién avisar

`ramsestein` (único responsable; R-010) y los validadores (sin canal definido: `Q-125`; `Q-131` y `Q-135` son duplicadas de ella), porque lo que escribieron después de la copia se pierde (RPO sin máximo fijado: resumen §13; `Q-032`). Una restauración después de un vaciado no explicado es un [incidente](../respuesta_incidentes.md).

## Lo que no está verificado

Restauración contra el servicio desplegado, con HTTPS y el proxy de Sliplane; que la restauración quepa en el tiempo (RTO de un día laborable, resumen §13) con copias reales: lo cierra `T-F09-04`.
