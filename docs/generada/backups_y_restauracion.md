# Copias de seguridad y restauración

> **Tarea:** `T-F09-04` · **Control:** CT-67 · **Documento n.º 83** (y parte del 89 y 90) de `docs/MATRIZ_DOCUMENTAL.md`.
> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`ramsestein`).
> **Describe:** `portal/copia.py` y `portal/serveix.py` del commit `5c089f8` (T-004). Las citas `ruta:líneas` son de ese commit.
> **Datos:** el entorno de validación solo tiene datos ficticios (ADR-009, S-001).

## 1. Qué se copia

El **expediente**: los ficheros de la lista cerrada `serveix.CARPETES`: `formulari/` (`formulari.json`, `pendent-de-revisio.txt`), `revisio/` (`revisio.json`) y `M00/`…`M19/` (`entrada.json`, `resultat.json`, `informe.md`, `resum.txt`; `M19/` además `dictamen.md`, `orientacio.md`, `dictamen-signat.md` y `signatura.json`, ADR-012), hasta 87 ficheros, cada uno texto UTF-8 de hasta 1 MiB (`portal/serveix.py:115-123`; `portal/copia.py:74`; `docs/specs/adr/ADR-006_expediente_en_carpetas_compartidas.md:30-31`).

**No se copia:**
- el registro de auditoría (`.auditoria/registre.jsonl`) (`portal/copia.py:20-21`);
- el borrador del formulario, que está en el navegador de cada persona (`portal/README.md:50`);
- el sitio construido ni el código: salen del repositorio.

Un fichero del volumen que no sea de la lista se ignora (`portal/copia.py:161-163`); si no es UTF-8 o pasa de 1 MiB, la copia falla (`portal/copia.py:139-150`).

**Qué es una copia:** un zip con `manifest.json` (`format: cedial-copia-1.0`, fecha UTC, origen y, de cada fichero, ruta, tamaño y SHA-256) y los ficheros en `dades/<carpeta>/<fichero>`. **No va cifrada** (`portal/copia.py:20-21`; `docs/specs/modelo_datos.md` §3.3). El campo `origen` del manifiesto guarda la dirección del servicio o, si se copió desde una carpeta, la ruta de esa carpeta (`portal/copia.py:345-352`): no subas copias a un lugar público.

## 2. Cómo se hace y se restaura (resumen)

Desde la raíz del repositorio, con Python. Si el servicio pide contraseña, ponla en las variables de entorno **de tu terminal** (las dos o ninguna); nunca en la orden ni dentro de la dirección, y la orden no la escribe nunca (`portal/copia.py:24-27`).

```sh
#   PowerShell:  $env:CEDIAL_USUARI='...'; $env:CEDIAL_CONTRASENYA='...'
#   macOS/Linux: export CEDIAL_USUARI='...'; export CEDIAL_CONTRASENYA='...'
python portal/copia.py desa     --origen https://NOMBRE.sliplane.app --sortida copia-AAAAMMDD.zip
python portal/copia.py comprova copia-AAAAMMDD.zip
python portal/copia.py restaura --copia copia-AAAAMMDD.zip --desti https://NOMBRE.sliplane.app [--substitueix]
```

- La dirección es la del servicio y nada más; también vale la carpeta de datos de un servidor **parado** (`portal/copia.py:307-341`).
- `desa` no sobrescribe: si el fichero de salida existe, se niega (código 2) (`portal/copia.py:363-371`).
- `comprova` verifica la copia sin tocar nada: manifiesto, entradas sin repetidas ni de más, rutas de la lista cerrada, tamaño, SHA-256 y UTF-8 (`portal/copia.py:454-478`).
- `restaura` **sustituye todo el expediente** del destino. Si ya hay uno, no escribe nada sin `--substitueix`. Comprueba la copia entera antes de tocar el destino, vacía, escribe y vuelve a leer para comprobar que coincide; si algo falla o se corta con Ctrl-C, intenta dejar lo que había (`portal/copia.py:494-524`, `portal/copia.py:547-572`).
- Contra una dirección pasa por la misma API que las páginas: la restauración queda en el registro y en la auditoría del servicio (con un identificador `copia-…` que la orden imprime) y **cuenta para el límite de escrituras**: una restauración completa son hasta 80 (una de vaciado y 79 ficheros). Ante un `429` espera lo que diga `Retry-After` (de 1 a 60 s) y repite hasta 5 veces (`portal/copia.py:96-100`, `portal/copia.py:279-295`; `Q-072`).
- Códigos de salida: 0 bien; 1 copia incorrecta u operación fallida; 2 orden mal escrita (`portal/copia.py:600-612`; `Q-074`).

`docs/generada/despliegue.md` §5.2 (paso 2) pide la copia antes de cada despliegue, y `docs/generada/rollback.md` §5 antes de cada vuelta atrás; la copia se guarda según §3 de este documento.

## 3. Política propuesta

Todo es **propuesta**: el RPO no está fijado (`Q-032`, `ABIERTA`) y nada de esto está aprobado.

| Aspecto | Propuesta | Fuente / estado |
|---|---|---|
| **RPO** | Sin máximo fijado: los datos son ficticios y se regeneran con el expediente sintético; la copia cubre lo que los validadores quieran conservar | `docs/RESUMEN_PROYECTO.md` §13 (RNF-011); `Q-032` pide decidir si ese trabajo se puede perder |
| **RTO** | 1 día laborable | `docs/RESUMEN_PROYECTO.md` §13 |
| **Frecuencia** | (1) Antes de cada despliegue y antes de cada rollback; (2) al terminar cada sesión de validación con juristas; (3) mientras haya sesiones, una vez por semana laborable. Sin sesiones, solo (1) | **Propuesta de este documento**, a confirmar con `Q-032`. No hay automatización: la ejecuta una persona |
| **Retención** | Las dos últimas copias semanales, la de antes de cada despliegue durante 30 días y las de fin de sesión hasta que el responsable cierre la validación; después se borran | **Propuesta**, sin base en el resumen |
| **Dónde se guarda** | Fuera del repositorio (es público) y fuera del servicio y su volumen, en un almacenamiento del responsable al que no accede el servicio. Cuál: «No encontrado en el código ni en specs» | `Q-107` |
| **Cifrado** | La orden no cifra. Antes de dejarla en un almacenamiento compartido, cifrar el zip con una herramienta que elija el responsable; con datos ficticios se propone registrar la excepción en `T-F07-03` | `docs/specs/modelo_datos.md` §6 (fila «Copias»); `Q-108` |
| **Aislamiento y protección contra borrado** | Nada en el código lo garantiza: el zip es un fichero normal. Dependen del almacenamiento elegido (versionado o copia de solo lectura) | Sin evidencia: «No encontrado en el código ni en specs» |
| **Acceso** | Solo el responsable técnico (USR-008 administrador). Quien tenga la credencial del servicio puede leer y restaurar el expediente por la API | `docs/RESUMEN_PROYECTO.md:132`; `portal/README.md:105` |
| **Integridad** | Cada copia lleva SHA-256 por fichero y `comprova` la verifica. No firma el conjunto: quien edite zip y manifiesto a la vez no se detecta | `portal/copia.py:421-478` |

## 4. Prueba de restauración en local (2026-12-15)

**Qué es y qué no es:** una prueba del ciclo copia → pérdida → restauración **contra un servidor propio en local**, no contra el entorno de validación, que no existe. Fecha: 2026-12-15, Windows 11, Python 3.12.10. Servidor: `python portal/serveix.py --lloc <sitio mínimo> --dades <carpeta temporal> --port 0` con credencial generada por el guion (no se imprime) y `CEDIAL_ENTORN=proves`; parado al terminar (se terminó con el proceso, que acabó con código 1 en Windows al cortarlo, sin relevancia para la prueba). Guion: fuera del repositorio. Expediente de prueba: 79 ficheros (19 módulos × 4 + 3), contenido ficticio. Las rutas de carpetas temporales se han sustituido por `<tmp>`.

```text
Servei de prova engegat: "Servei engegat a http://127.0.0.1:<puerto>/: 2 fitxers, amb contrasenya.", environment proves
Expedient de prova posat al servei: 79 fitxers en 1.47 s
Empremta de l’estat abans (SHA-256 de GET /dades/expedient.js): d68fbc60…971ef9

$ python portal/copia.py desa --origen <servei> --sortida copia1.zip
Còpia desada a <tmp>/copia1.zip: 79 fitxers de http://127.0.0.1:<puerto>.            [codi 0; 0,33 s]
$ python portal/copia.py comprova copia1.zip
Còpia correcta: 79 fitxers, tots com diu el manifest.                                [codi 0; 0,31 s]   (zip de 16155 octets)
$ python portal/copia.py desa ... --sortida copia1.zip        (el fitxer ja existeix)
El fitxer de sortida ja existeix i no s’ha tocat. Tria un altre nom per a la còpia.  [codi 2]

Pèrdua simulada: DELETE /dades/ -> 200; l’estat ja no coincideix amb l’anterior.

$ python portal/copia.py restaura --copia copia1.zip --desti <servei>
Restauració feta: 79 fitxers a http://127.0.0.1:<puerto>, i s’ha comprovat que hi són com diu la còpia.
Al registre i a l’auditoria del servei, les peticions d’aquesta restauració són copia-08df842d36331bd2.
                                                                                     [codi 0; 1,37 s]
Empremta de l’estat després: d68fbc60…971ef9   -> coincideix amb la d’abans: True

$ python portal/copia.py restaura ... (destí no buit, sense --substitueix)
A http://127.0.0.1:<puerto> ja hi ha 79 fitxers de l’expedient, i restaurar els substitueix tots: el que hi ha es perdria. [...] No s’ha escrit res.   [codi 1]
  estat intacte després de la negativa: True
$ python portal/copia.py restaura ... --substitueix                                  [codi 0; 1,94 s]  coincideix: True

$ python portal/copia.py desa --origen <servei>        (sense credencial a l’entorn)
No s’ha pogut llegir l’expedient: http://127.0.0.1:<puerto> demana usuari i contrasenya, [...] No s’ha fet cap còpia.   [codi 1]

$ python portal/copia.py comprova dolenta.zip          (un octet canviat)
La còpia no és correcta. L’entrada «dades/M12/entrada.json» no es pot llegir: el fitxer de la còpia està malmès.   [codi 1]
$ python portal/copia.py restaura --copia dolenta.zip --substitueix
La còpia no és correcta. [...] No s’ha escrit res.                                  [codi 1]   estat intacte: True

Registre d’auditoria del servei: 240 línies; accions: buida, desa

Mode carpeta (servidor parat):
desa --origen <carpeta de dades> -> 79 fitxers [codi 0]; comprova -> correcta; restaura --desti <carpeta buida> -> 79 fitxers [codi 0]
Els 79 fitxers de la carpeta nova són idèntics als de l’original: True
```

**Resultado:** el expediente restaurado es idéntico al de antes (misma huella del estado servido, y fichero a fichero en el modo carpeta). Una copia corrupta se rechaza sin escribir; un destino con expediente exige `--substitueix`.

**Duración frente al RTO:** la restauración tardó 1,4 s (1,9 s con `--substitueix`), incluido arrancar Python, con 79 ficheros ficticios por HTTP local. El RTO propuesto es de 1 día laborable. **Esa cifra no es el tiempo de recuperación real:** no incluye localizar la copia, descifrarla, ni la latencia de Sliplane, y el volumen y el límite de escrituras reales pueden cambiarla. Contra un servicio con límite por defecto (300 por minuto), 80 escrituras caben; si ya se ha escrito mucho desde la misma dirección, la orden espera (`Q-072`).

**Lo que esta prueba no cubre** (de `docs/logs/T-004_20261214-2333.md` §8 y de este documento): Python 3.9, HTTPS contra un servidor con TLS, Linux, el proxy y el volumen de Sliplane, esperas reales de 60 s ante un `429`, que el proceso muera a mitad de una restauración (queda el destino a medias), otra persona escribiendo a la vez (no hay transacción), y los ficheros que no son UTF-8 en el volumen (por HTTP no se ven).

## 5. Prueba de restauración en el entorno de validación

| Campo | Valor |
|---|---|
| Fecha | `PENDING` |
| Quién | `PENDING` (el responsable técnico, cuando exista el servicio) |
| Copia usada (nombre, nº de ficheros, tamaño) | `PENDING` |
| Pasos | `desa` → `comprova` → vaciar el expediente desde la aplicación o con la API → `restaura` → comparar con la copia |
| Duración total, incluyendo localizar y descifrar la copia | `PENDING` |
| Resultado frente al RTO de 1 día laborable | `PENDING` |

## 6. Estado propuesto de CT-67

`PENDING`. Cubierto: orden de copia, comprobación y restauración con integridad por fichero y prueba local con fecha, duración y resultado (§4). **No cubierto:** cifrado, aislamiento y protección contra borrado (nada en el código; depende del almacenamiento que se elija), frecuencia y retención sin aprobar (el RPO es `Q-032`), y restauración probada en el entorno de validación (§5). La fila actual de `docs/CHECKLIST_TECNICO.md` proponía `N/A` por no haber servidor; ya no aplica, porque el expediente está en el servidor (RNF-011, `docs/RESUMEN_PROYECTO.md` §13).

Preguntas relacionadas: `Q-032`, `Q-072`, `Q-073` (la credencial viaja por `http://` si se le da esa dirección), `Q-074`, `Q-075`; propuestas: `Q-107` (dónde se guardan las copias y quién accede), `Q-108` (cifrado: con qué herramienta, o excepción por datos ficticios).
