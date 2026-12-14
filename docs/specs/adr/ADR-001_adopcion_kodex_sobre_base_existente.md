# ADR-001 — Adopción de Kodex sobre una base ya construida

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit |
| Requisitos y restricciones | Q-001 y Q-017 del resumen (§16); RF-001 … RF-028 (ya construidos); controles CT-01 y CT-30 |

## Contexto

El proyecto adopta Kodex con la petición `P-001` del 2026-12-14 (`docs/peticiones/P-001_20261214-2108.md:19` (`revisa el repositorio kodex`)). En ese momento la aplicación ya estaba construida: el commit `12c2ff5` contiene el motor, las páginas y el servidor, y el trabajo anterior no tiene peticiones, tareas ni logs (`docs/peticiones/P-001_20261214-2108.md:14` (`Ninguna registrada`)). Después, dentro de Kodex, se han ejecutado `T-F04-03` y las catorce tareas de implementación de I01 (`T-001` … `T-014`), todas en `tareas/revision/` en `5c089f8`.

## Problema

Kodex supone que un proyecto nace de su plantilla (CT-01) y que cada comportamiento se implementa con el test escrito antes que el código, con evidencia en el log (CT-30, `AGENTS.md` §10). Ninguna de las dos cosas puede demostrarse hacia atrás para el código heredado.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Rehacer la aplicación desde la plantilla, tarea a tarea | Cumpliría CT-01 y CT-30 al pie de la letra | Tira un producto que funciona y está probado; cambia las huellas de todos los resultados (ADR-004); no aporta nada a la validación jurídica (OKR-01) |
| B. Aplicar Kodex solo a lo nuevo y no mirar lo heredado | Barata | Deja sin diseño, revisión de seguridad ni trazabilidad la mayor parte del producto |
| **C. Kodex rige desde `P-001`; la base heredada se audita una vez, dentro del incremento I01** | Todo el producto queda con diseño, pruebas trazadas, revisión de seguridad y documentación; lo que no puede reconstruirse queda declarado | Dos controles no se cumplen tal como están escritos |

## Decisión

Se propone la opción C:

1. Kodex rige todo cambio desde el 2026-12-14 (petición `P-001`).
2. La base heredada (`12c2ff5`) se regulariza una sola vez en `I01` (`docs/specs/mapa_incrementos.md`): RF-001 … RF-028 se auditan y se verifican contra sus criterios (`T-I01-06`, `T-I01-09`); no se reescriben.
3. **CT-01** (el repositorio nace de la plantilla, es privado y tiene la rama principal protegida): el origen no puede reconstruirse. La visibilidad y la protección de la rama las decide el responsable (Q-019); mientras tanto el control figura como incumplido.
4. **CT-30** (test primero): se evalúa sobre las tareas de implementación ejecutadas desde la adopción (`T-F04-03` y `T-001` … `T-014`), cuyo log lleva el test en rojo y en verde. Para el código heredado se registra esta excepción: existe el test, no la evidencia de que se escribiera antes. Qué evidencia vale cuando una prueba describe código que ya existe: `Q-055`.

## Justificación

El objetivo del proyecto es que juristas externos validen las reglas con la aplicación desplegada (resumen §2, OKR-01). Rehacer el producto no acerca ese objetivo y obligaría a publicar una versión nueva del motor sin que cambie ninguna regla. Auditar lo heredado da la misma garantía sobre el estado final sin fingir un historial que no existió.

## Consecuencias

- `I01` es mixto: verificación de lo existente más construcción de lo que faltaba (RF-029 … RF-031 y carencias de calidad).
- Los documentos de `docs/specs/` describen el sistema del commit que declaran y dicen qué tarea añadió cada pieza (`Q-062`).
- El código de `T-001` … `T-003` se escribió antes del mapa de incrementos y de la auditoría de diseño y plan de I01: el orden de Kodex no se siguió para esas tareas (`Q-027`). Esta excepción no lo cubre; lo decide el responsable.
- CT-01 queda incumplido y CT-30 con alcance reducido hasta que el responsable apruebe o rechace esta excepción. Si la rechaza, hay que volver a la opción A o B.
