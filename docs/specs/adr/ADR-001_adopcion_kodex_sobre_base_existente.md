# ADR-001 — Adopción de Kodex sobre una base ya construida

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | Q-001 y Q-017 del resumen (§16); RF-001 … RF-028 (ya construidos); controles CT-01 y CT-30 |

## Contexto

El proyecto adopta Kodex con la petición `P-001` del 2026-12-14 (`docs/peticiones/P-001_20261214-2108.md:19`). En ese momento la aplicación ya estaba construida: el commit `12c2ff5` contiene el motor, las páginas, el servidor y 338 pruebas, y el commit `f2ad4d4` solo añade la capa de Kodex (`git log --oneline`). El trabajo anterior a `P-001` no tiene peticiones, tareas ni logs (`docs/peticiones/P-001_20261214-2108.md:14`).

## Problema

Kodex supone que un proyecto nace de su plantilla (CT-01) y que cada comportamiento se implementa con el test escrito antes que el código, con evidencia en el log de la tarea (CT-30, `AGENTS.md` §10). Ninguna de las dos cosas puede demostrarse hacia atrás para el código heredado.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Rehacer la aplicación desde la plantilla, tarea a tarea | Cumpliría CT-01 y CT-30 al pie de la letra | Tira un producto que funciona y está probado; cambia las huellas de todos los resultados (ADR-004); no aporta nada a la validación jurídica (OKR-01) |
| B. Aplicar Kodex solo a lo nuevo y no mirar lo heredado | Barata | Deja sin diseño, sin revisión de seguridad y sin trazabilidad el 90 % del producto |
| **C. Kodex rige desde `P-001`; la base heredada se audita una vez, dentro del incremento I01** | Todo el producto queda con diseño, pruebas trazadas, revisión de seguridad y documentación; lo que no puede reconstruirse queda declarado | Dos controles no se cumplen tal como están escritos |

## Decisión

Se propone la opción C:

1. Kodex rige todo cambio desde el 2026-12-14 (petición `P-001`).
2. La base heredada (`12c2ff5`) se regulariza una sola vez en el incremento `I01` (`docs/specs/mapa_incrementos.md`): RF-001 … RF-028 se auditan y se verifican contra sus criterios de aceptación; no se reescriben.
3. **CT-01** (el repositorio nace de la plantilla, es privado y tiene la rama principal protegida): no puede reconstruirse el origen. La visibilidad y la protección de la rama las decide el responsable (Q-019); mientras tanto el control figura como incumplido.
4. **CT-30** (test primero): se evalúa solo sobre las tareas de implementación ejecutadas desde la adopción (`T-F04-03` y `T-001` … `T-008`), cuyo log lleva el apartado 5.1 con el test en rojo y en verde. Para el código heredado se registra esta excepción: existe el test, no la evidencia de que se escribiera antes.

## Justificación

El objetivo del proyecto es que juristas externos validen las reglas con la aplicación desplegada (resumen §2, OKR-01). Rehacer el producto no acerca ese objetivo y obligaría a publicar una versión nueva del motor sin que cambie ninguna regla. Auditar lo heredado da la misma garantía sobre el estado final —diseño, pruebas, seguridad, documentación— sin fingir un historial que no existió.

## Consecuencias

- El incremento `I01` es mixto: verificación de lo existente más construcción de lo que falta (RF-029 … RF-031 y carencias de calidad).
- Los documentos de `docs/specs/` describen el sistema tal como es y separan siempre «existente» de «a construir».
- CT-01 queda incumplido y CT-30 queda con alcance reducido hasta que el responsable técnico apruebe o rechace esta excepción. Si la rechaza, hay que volver a la opción A o B.
- Los borradores antiguos de `docs/generada/` (descriptivos del commit `4de2ff5`) se sustituyen en la fase 8.
