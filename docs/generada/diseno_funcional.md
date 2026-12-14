# Diseño funcional — Avaluador CEDIAL (tal como está construido)

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (tarea `T-F08-04`, control `CT-61`).
> **Qué describe:** pantallas y flujos implementados en el commit congelado **`5c089f8`**. Toda cita `ruta:líneas` es `@ 5c089f8`. Se compara con `docs/specs/incrementos/I01/diseno_funcional.md` y `docs/RESUMEN_PROYECTO.md` leídos en ese commit.
> **No hay usuarios con cuentas ni permisos por usuario:** una credencial compartida (ADR-006). Las reglas del motor están pendientes de aprobación y cada resultado lo dice (`mode: prototip_no_aprovat`).
> Nombres de botones y mensajes, tal como están en las páginas (catalán).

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
| Portal | `index.html` | Explica el circuito y lista los módulos con enlaces | RF-023 |
| Formulari | `formulari/index.html` | Preparar las declaraciones del solicitante | RF-021, RN-012 |
| Revisor | `revisor/index.html` | Revisar hechos y evidencias, y avanzar a la evaluación | RF-022 |
| Pipeline | `pipeline/index.html` | Muestra la orden del motor por línea de órdenes; no ejecuta Python | RF-023 |
| Motor y expediente | `motor/index.html` | Evaluar los módulos y ver el estado del expediente | RF-026, RF-027 |
| Demo | `demo/index.html` | Resultados del motor sobre un expediente sintético, generados al construir | RF-023 |

### 2.1. Formulari

Botones: «Desa en aquest navegador», «Descarrega l’expedient», «Importa un expedient», «Imprimeix el resum», «Buida el formulari». El puente añade «Continua al revisor →», «Carrega el formulari sintètic» y «Recupera el formulari de l’expedient» (`motor/pont.js`). El borrador vive en el navegador (`localStorage`, `cedial-formulari-preparacio`, `formulari/index.html:460`). Una pregunta sin responder no se exporta como respuesta (RN-012). El formato exportado es `cedial-formulari-preparacio-1.0` (`formulari/index.html:440-443`).

### 2.2. Revisor

Botones: «Carrega JSON», «Desa supervisió», cuatro de exportación y el panel «M06 desde M05». El puente añade «Avalua M05», «Munta l’entrada M06 amb aquest M05», «Avalua M06», «Avalua M04» y «Torna a carregar el motor». Guarda `revisio/revisio.json` en el expediente a los 1,5 s de cada cambio (`motor/pont.js:405-413`). El registro de supervisión que descarga lleva `tipus: registre-supervisio-cedial-1.0` (`revisor/index.html:409`).

### 2.3. Motor y expediente

Tabla de los 19 módulos con su estado (`avaluat`, `desfasat`, `a_punt`, `falten`) y botones «Avalua tots els mòduls que tenen entrada», «Posa-hi l’expedient sintètic», «Desa l’expedient en un fitxer», «Carrega un expedient desat» y «Buida l’expedient» (`motor/index.html`). Panel de evaluación de un módulo (incorpora el antecedente cuando hace falta) y panel de resultado. Una evaluación se corta a los 120 s (`motor/expedient.js:25`). Un expediente guardado en un fichero (`cedial-expedient-desat-1.0`, máximo 20 MiB) se vuelve a evaluar al cargarlo (`motor/expedient.js:373-402`).

### 2.4. Pipeline, demo y portal

El pipeline imprime las órdenes para ejecutar el motor por línea de órdenes y no ejecuta nada. La demo es el resultado de `expedient_demo.executa()` fijado al construir (`portal/construeix.py:166-192`). El portal enlaza todo y dice que las reglas están pendientes de aprobación.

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

Esta tabla relaciona los RF del resumen con lo que se ha implementado; el estado de cada RF lo decide el responsable técnico y no se cambia aquí.

| RF | Implementado en | Observación |
|---|---|---|
| RF-001 … RF-020 (módulos M00-M18) | `motor_cedial/mNN.py` y `contracte-mNN.md` | Las reglas están pendientes de aprobación jurídica |
| RF-021 Formulario | `formulari/index.html` | |
| RF-022 Revisor | `revisor/index.html`, `revisor/antecedents.js` | |
| RF-023 Portal, pipeline y demo | `index.html`, `pipeline/`, `demo/` | |
| RF-025 Paquete de reglas con huella | `motor_cedial/paquet-mNN.lock.json` | |
| RF-026 Motor en el navegador | `motor/` | |
| RF-027 Expediente en el servidor | `portal/serveix.py`, `motor/expedient.js` | |
| RF-029, RF-030, RF-031 Operación | `portal/auditoria.py`, `portal/copia.py`, `portal/fum.py`, `/metriques` | No probado en un despliegue |

Los RF sin entrada propia aquí (RF-024, RF-028 y los que no he podido localizar) no se cubren en este documento: No encontrado en el código ni en specs que lo asocie a una pantalla. Pendiente de que el responsable técnico confirme el reparto.

## 5. Diferencias con las specs

| N.º | Spec | Implementado | Efecto |
|---|---|---|---|
| F-D1 | `incrementos/I01/diseno_funcional.md` describe parte de la operación como «a construir» | Existe (auditoría, copia, métricas, prueba de humo) | Spec desfasada |
| F-D2 | La spec no recoge el estado `desfasat` de la tabla del motor ni el aviso de evaluación atascada a 120 s | Implementados (`motor/expedient.js:25`, `:286-327`) | No descrito |

## 6. Estado propuesto

`CT-61` (diseño funcional): `PENDING` con «Propuesto `PASS`»: pantallas y flujos salen del código y se relacionan con los RF. La relación RF-024 y RF-028 queda sin localizar.
