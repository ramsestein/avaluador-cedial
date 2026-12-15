# Diseño funcional — Avaluador CEDIAL (tal como está construido)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (tarea `T-F08-04`, control `CT-61`).
> **Qué describe:** pantallas y flujos implementados en el commit congelado **`5c089f8`**. Toda cita `ruta:líneas` es `@ 5c089f8`. Se compara con `docs/specs/incrementos/I01/diseno_funcional.md` y `docs/RESUMEN_PROYECTO.md` leídos en ese commit.
> **Cambios de esta ejecución (nueva ejecución de `T-F08-04`, TP-1 de `docs/auditorias/T-F08-05.md`):** solo el §4 y el §5, rehechos contra el resumen, las specs y el código de `1e9e8da`, y esta nota y la última frase del §6. El resto no se ha tocado y sigue siendo `@ 5c089f8`; el §2 tiene un defecto conocido (F-D3, §5.1) que no se corrige aquí. **Ejecución siguiente:** corrige ese defecto del §2 y nada más.
> **No hay usuarios con cuentas ni permisos por usuario:** una credencial compartida (ADR-006). Las reglas del motor están pendientes de aprobación y cada resultado lo dice (`mode: prototip_no_aprovat`).
> Nombres de botones y mensajes, tal como están en las páginas (catalán).
> **Cambio de `T-021` (`P-002`):** la fila del pipeline del §1, el §2.2 y el §2.4 describen las correcciones `T-019` y `T-020`. Sus citas son `@ 346b4bf`.

## 1. Mapa de pantallas

```mermaid
flowchart LR
  IDX["Portal (index.html)"] --> F["Formulari"]
  IDX --> R["Revisor"]
  IDX --> M["Motor y expediente (motor/)"]
  IDX --> PL["Pipeline"]
  IDX --> D["Demo"]
  F -->|"Continua al revisor →"| R
  R -->|"Avalua M05 / M06 / M04"| M
  M <-->|"carpetes del servidor"| SRV[("Expediente compartido")]
```

La barra del circuito la añade `motor/pont.js` a las páginas del recorrido.

## 2. Pantallas

| Pantalla | Ruta | Para qué sirve | RF |
|---|---|---|---|
| Portal | `index.html` | Explica el circuito y lista los módulos con enlaces | RF-024, RF-028 |
| Formulari | `formulari/index.html` | Preparar las declaraciones del solicitante | RF-021, RN-012 |
| Revisor | `revisor/index.html` | Revisar hechos y evidencias, y avanzar a la evaluación | RF-022 |
| Pipeline | `pipeline/index.html` | En el sitio con el motor, el recorrido del expediente y el enlace para evaluar los módulos siguientes; con un fichero del motor, los módulos que siguen y la orden de terminal. No ejecuta Python | RF-023, RF-026 |
| Motor y expediente | `motor/index.html` | Evaluar los módulos y ver el estado del expediente | RF-026, RF-027 |
| Expedient d’exemple | `demo/index.html` | Resultados del motor sobre un expediente sintético, generados al construir | RF-024 |

### 2.1. Formulari

Botones: «Desa en aquest navegador», «Descarrega l’expedient», «Importa un expedient», «Imprimeix el resum», «Buida el formulari». El puente añade «Continua al revisor →», «Carrega el formulari sintètic» y «Recupera el formulari de l’expedient» (`motor/pont.js`). El borrador vive en el navegador (`localStorage`, `cedial-formulari-preparacio`, `formulari/index.html:460`). Una pregunta sin responder no se exporta como respuesta (RN-012). El formato exportado es `cedial-formulari-preparacio-1.0` (`formulari/index.html:440-443`).

### 2.2. Revisor

Botones: «Carrega JSON», «Desa supervisió», cuatro de exportación y el panel «M06 desde M05». El puente añade «Avalua M05», «Munta l’entrada M06 amb aquest M05», «Avalua M06», «Avalua M04» y «Torna a carregar el motor». Guarda `revisio/revisio.json` en el expediente a los 1,5 s de cada cambio (`motor/pont.js:405-413`). El registro de supervisión que descarga lleva `tipus: registre-supervisio-cedial-1.0` (`revisor/index.html:409`). Con las carpetas del servidor, «Desa supervisió» guarda la revisión en `revisio/revisio.json`, espera a que el servidor la tenga y lo dice. La descarga del registro pasa a «Exporta el registre de supervisió», que el puente añade al lado (`motor/pont.js:237-254 @ 346b4bf`). En la pestaña, el botón sigue descargando.

### 2.3. Motor y expediente

Tabla de los 19 módulos con su estado (`avaluat`, `desfasat`, `a_punt`, `falten`) y botones «Avalua tots els mòduls que tenen entrada», «Posa-hi l’expedient sintètic», «Desa l’expedient en un fitxer», «Carrega un expedient desat» y «Buida l’expedient» (`motor/index.html`). Panel de evaluación de un módulo (incorpora el antecedente cuando hace falta) y panel de resultado. Una evaluación se corta a los 120 s (`motor/expedient.js:25`). Un expediente guardado en un fichero (`cedial-expedient-desat-1.0`, máximo 20 MiB) se vuelve a evaluar al cargarlo (`motor/expedient.js:373-402`).

### 2.4. Pipeline, demo y portal

El pipeline no ejecuta nada. Con un fichero del motor, dice qué módulos siguen e imprime las órdenes para ejecutarlos por línea de órdenes. En el sitio con el motor recibe además el puente (`portal/construeix.py:91 @ 346b4bf`). Al abrirse muestra:

- los módulos evaluados en el expediente, con su estado o el motivo por el que están desfasados;
- los siguientes que declaran los resultados vigentes (`pipeline/index.html:129-150 @ 346b4bf`);
- un enlace para evaluarlos en la página del expediente.

La orden de terminal queda plegada (`motor/pont.js:440-495 @ 346b4bf`). La demo es el resultado de `expedient_demo.executa()` fijado al construir (`portal/construeix.py:166-192`). El portal enlaza todo y dice que las reglas están pendientes de aprobación.

## 3. Flujos implementados

| Flujo | Pasos | Dónde |
|---|---|---|
| F-01 Preparar y enviar el formulario | Rellenar → «Continua al revisor →» → el formulario y la marca `pendent-de-revisio.txt` quedan en el expediente | `motor/pont.js:111-118` |
| F-02 Revisar | El revisor recoge el formulario, quita la marca, guarda `revisio.json` | `motor/pont.js:226-232` |
| F-03 Evaluar un módulo | Entrada (o antecedentes incorporados) → hilo de trabajo → resultado → comprobación → guardado | `docs/generada/arquitectura.md` §6.1 |
| F-04 Evaluar todos | «Avalua tots…» recorre los módulos con entrada por orden de dependencia | `motor/expedient.js` |
| F-05 Vigencia | Si cambia un antecedente, los dependientes pasan a `desfasat` | `motor/expedient.js:286-327` |
| F-06 Guardar y cargar en fichero | «Desa l’expedient en un fitxer» / «Carrega un expedient desat» | `motor/expedient.js:373-402` |
| F-07 Vaciar | «Buida l’expedient» → `DELETE /dades/`, auditado | `portal/serveix.py:1097-1158` |
| F-08 Operar | Salud, métricas, auditoría, copia y restauración, prueba de humo | `docs/generada/api.md` §7 |

## 4. Cobertura de requisitos

> **Sección rehecha en la nueva ejecución de `T-F08-04` (TP-1 de `docs/auditorias/T-F08-05.md` §6, B-3).** La versión anterior asignaba mal RF-020 y RF-023 y daba por no localizados RF-024 y RF-028. Los identificadores y su texto son los de `docs/RESUMEN_PROYECTO.md` §4 (leído en `1e9e8da`); las citas de código son `@ 1e9e8da`, que en estos ficheros es el mismo código que `5c089f8`.

Esta tabla relaciona los RF del resumen con lo que se ha implementado; el estado de cada RF lo decide el responsable técnico y no se cambia aquí.

| RF | Qué es (resumen) | Implementado en | Observación |
|---|---|---|---|
| RF-001 … RF-019 | Los módulos M00 … M18, uno por requisito: RF-001 es M00 y RF-019 es M18 (`docs/RESUMEN_PROYECTO.md:158` → «M00: fijar fecha, versiones, expediente y huellas»; `:176` → «M18: hacer seguimiento») | `motor_cedial/m00.py` … `m18.py`; contratos `motor_cedial/contracte-m00.md` … `contracte-m18.md`, salvo M05, cuyo contrato es `motor_cedial/contracte-entrada.md` (no hay `contracte-m05.md`) | Las reglas están pendientes de aprobación jurídica |
| RF-020 | Ejecutar un módulo por línea de órdenes y conservar entrada, resultado e informe (`docs/RESUMEN_PROYECTO.md:177` → «Ejecutar un módulo por línea de órdenes») | `motor_cedial/__main__.py:144-164` (`def main`; termina con código 2 ante una entrada inválida) | No es un módulo ni una pantalla: es el punto de entrada `python -m motor_cedial`; el pipeline la menciona (§2.4) |
| RF-021 | Formulario | `formulari/index.html` | |
| RF-022 | Revisor | `revisor/index.html`, `revisor/antecedents.js` | |
| RF-023 | Orientar el siguiente paso de un expediente a partir de un fichero del motor (`docs/RESUMEN_PROYECTO.md:180` → «Orientar el siguiente paso de un expediente») | `pipeline/index.html` (`pipeline/index.html:20` → «Pipeline CEDIAL») | Solo el pipeline. El portal y el expediente de ejemplo no son RF-023 |
| RF-024 | Construir la aplicación web como un sitio de ficheros estáticos: herramientas, motor para el navegador y expediente de ejemplo (`docs/RESUMEN_PROYECTO.md:181` → «Construir la aplicación web como un sitio de ficheros estáticos») | `portal/construeix.py:44-61` (`PUBLICAT`, lista cerrada), `:166-192` (`def fitxers_demo`: el expediente de ejemplo, calculado con `portal/expedient_demo.py` `def executa`), `:213-242` (`def construeix`) | El portal (`index.html`) y la página del expediente de ejemplo (`demo/index.html`, ruta `/demo/`: `Q-206`) son lo que esta construcción publica. Localizado: responde a `Q-117` |
| RF-025 | Detener el cálculo si el paquete de reglas ha cambiado (`docs/RESUMEN_PROYECTO.md:182`) | `motor_cedial/paquet-m00.lock.json` … `paquet-m18.lock.json`; la comprobación en `motor_cedial/m05.py:109-123` (`El paquet ha canviat`) | |
| RF-026 | Motor en el navegador | `motor/` | |
| RF-027 | Expediente en el servidor | `portal/serveix.py` (`class Magatzem`, `:548`; `def canvia`, `:1097`), `motor/expedient.js` | |
| RF-028 | Servir la aplicación desplegada: el sitio construido, `/salut` siempre abierta, cabeceras de seguridad y acceso opcional con usuario y contraseña (`docs/RESUMEN_PROYECTO.md:185` → «Servir la aplicación desplegada») | `portal/serveix.py`: `def carrega` (`:246`, el sitio a memoria), `def salut` (`:1019`), `CAPCALERES` (`:155`), `def autoritzada` (`:1000`) | Localizado: responde a `Q-117`. Es el servidor; no tiene pantalla propia |
| RF-029, RF-030, RF-031 | Operación: registro y auditoría, copia y restauración, prueba de humo | `portal/serveix.py` (`class Registre`, `:287`; `class Metriques`, `:402`), `portal/auditoria.py:163` (`class Auditoria`), `portal/copia.py:527`, `:547` (`def desa`, `def restaura`), `portal/fum.py:522` (`def comprovacions`) | No probado en un despliegue |

Todos los RF del resumen, de RF-001 a RF-031, tienen entrada en esta tabla. Ninguno queda «sin localizar».

## 5. Diferencias con las specs

> **Sección rehecha en la nueva ejecución de `T-F08-04`.** Compara con `docs/specs/incrementos/I01/diseno_funcional.md` leído en `1e9e8da` (`git show 1e9e8da:docs/specs/incrementos/I01/diseno_funcional.md`). Propuestas a la persona que decide.

### 5.1. Diferencias que siguen

| N.º | Spec (`@ 1e9e8da`) | Implementado o documento (`@ 1e9e8da`) | Efecto | Pregunta |
|---|---|---|---|---|
| F-D2 | La spec no recoge el estado `desfasat` de la tabla del motor ni el corte de una evaluación a los 120 s (0 coincidencias de «desfasat», «a_punt», «falten» y «120» en el fichero) | Implementados: `motor/expedient.js:25` → «const ESPERA_MAXIMA = 120000;»; `motor/expedient.js:288` → ««desfasat» : és a la sessió, però es va avaluar amb un antecedent que ha canviat» | No descrito | `Q-212` |
| F-D3 | `docs/specs/incrementos/I01/diseno_funcional.md:57` → «RF-023» para el pipeline; `:59` → «RF-024, RF-028» para el portal | `docs/generada/diseno_funcional.md` §2 asigna `RF-023` al portal y a la página del expediente de ejemplo | La columna RF de la tabla del §2 contradice al §4 corregido. **Corregida** en la ejecución de las 02:53 de `T-F08-04` (sobre `dcd9d42`): el portal es RF-024 y RF-028, y la página del expediente de ejemplo, RF-024, como en el §4 y en `docs/specs/incrementos/I01/diseno_funcional.md:59` | — |

### 5.2. Diferencias de la versión anterior que ya no existen

- **F-D1** (la spec describe parte de la operación como «a construir»): `git grep -i "a construir" 1e9e8da -- docs/specs/incrementos/I01/diseno_funcional.md` devuelve 0 coincidencias; la spec describe auditoría, copia, métricas y prueba de humo en sus §5.1, §5.2, §5.4 y §5.5.

`Q-117` (RF-024 y RF-028 sin asociar) queda respondida por los hechos: el §4 los localiza en `portal/construeix.py` y `portal/serveix.py`. Se propone al responsable darla por respondida. Detalle en el log de esta ejecución (`docs/logs/T-F08-04_20261215-0251.md`).

## 6. Estado propuesto

`CT-61` (diseño funcional): `PENDING` con «Propuesto `PASS`»: pantallas y flujos salen del código y se relacionan con los RF. RF-024 y RF-028 están localizados (§4).
