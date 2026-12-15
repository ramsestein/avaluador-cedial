# ADR-011 — La corrección de las reglas se guarda como una serie de cambios md que solo crece

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-15 |
| Tarea | `T-024` (petición `P-005`) |
| Commit de referencia | `6210268`: las citas `ruta:líneas` se refieren a ese commit |
| Requisitos y restricciones | HU-009; OKR-01.3; KPI-05; RN-014; RF-027; ADR-006, que esta decisión amplía; ADR-007 |

## Contexto

`P-005` pide que los juristas comenten y aprueben las reglas en la aplicación, y que «cada cambio de esto debe guardarse como un md que incluya lo que ha hecho el abogado revisor para poder rescatarlo desde la plataforma».

El servidor solo guarda los ficheros de una lista cerrada de nombres fijos (`portal/serveix.py:111-115` (`CARPETES = {`), RN-014). Cada nombre es un solo fichero y gana la última escritura (ADR-006). Con nombres fijos, guardar un cambio sustituye el anterior.

## Problema

Hay que decidir dónde y cómo se guarda cada cambio de la corrección de las reglas, de forma que:
- no se pierda ninguno;
- dos personas que guardan a la vez no se pisen;
- la corrección se pueda reconstruir en cualquier punto.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Un fichero fijo con la corrección entera (`regles/correccio.md`) | Cabe en la lista cerrada sin cambiarla | Cada cambio borra el anterior; no hay historial y gana la última escritura |
| B. Un fichero fijo con el historial acumulado | Un solo fichero | Dos escrituras a la vez pierden una; el fichero crece sin límite y se reescribe entero en cada cambio |
| **C. Una serie numerada `regles/canvi-NNNN.md` que solo crece** | Un fichero por cambio; nada se sobrescribe; el número detecta que otra persona ha guardado antes | Amplía la lista cerrada con un patrón; la página tiene que reconstruir la corrección leyendo la serie |

## Decisión

Se propone la opción C:

- **Patrón cerrado.** La carpeta `regles/` solo admite nombres `canvi-0001.md` … `canvi-9999.md`. Cualquier otro nombre responde `404`, como fuera de la lista cerrada.
- **Solo crece.** Se guarda el cambio que lleva el número siguiente al último. Un número que ya existe o que deja un hueco responde `409` (`DAD-409`) y no escribe nada. Un cambio no se quita (`DAD-405`). Vaciar el expediente no toca la serie: la corrección de las reglas no es parte del expediente.
- **Los mismos límites** que los demás ficheros: texto UTF-8, hasta 1 MiB, escritura atómica, auditoría de cada escritura y límite de escrituras por dirección.
- **Lectura.** `GET /dades/regles.js` deja la serie entera en `window.CEDIAL_CANVIS_REGLES`, con el formato `cedial-canvis-regles-1.0`. Las otras páginas no la cargan: `dades/expedient.js` no cambia.
- **Contenido.** Cada cambio es un md que una persona puede leer: quién, cuándo y qué ha hecho. Al final lleva la operación en JSON, dentro de un comentario, para reconstruir la corrección. La página la reconstruye aplicando los cambios en orden.

## Justificación

Es la única opción que cumple la petición sin una base de datos (ADR-006, ADR-007): cada cambio queda como un md que se puede abrir. El número de cambio hace de control de concurrencia: quien llega tarde recibe `409`, recoge los cambios nuevos y guarda el suyo con el número siguiente. Nada se pierde.

## Consecuencias

- **Sin disco persistente, cada despliegue vacía la serie**, como el expediente (decisión del 2026-12-15, `P-002`). La corrección descargada en md se puede volver a cargar en la página.
- **La copia (`portal/copia.py`, RF-030) no incluye la serie.** Lleva la lista cerrada de ADR-006. Incluirla es una tarea aparte, si se pide.
- **Sin identidad.** El nombre de la persona revisora lo escribe ella misma; la aplicación no tiene cuentas (ADR-006).
- **Límite de 9 999 cambios** por despliegue. Llegar al límite responde `409`.
- **Formato versionado.** Un cambio de formato sube la versión (`cedial-canvi-regles-1.1`) y la página tiene que seguir leyendo los cambios anteriores.
