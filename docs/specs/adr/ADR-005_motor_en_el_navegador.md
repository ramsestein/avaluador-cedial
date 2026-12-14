# ADR-005 — El motor se ejecuta en el navegador; el servidor no calcula nada

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** (documenta una decisión ya implementada en `12c2ff5`) |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit |
| Requisitos y restricciones | RF-026; RN-010; RN-015; RNF-005; RNF-012; INT-004; OKR-02.1; HU-008 y HU-009 |

## Contexto

Los validadores son juristas que no instalan nada ni usan una terminal (HU-009). El motor es Python con solo la biblioteca estándar. La aplicación ejecuta ese mismo código, sin modificar, dentro del navegador con Pyodide 314.0.8 (`portal/pyodide.lock.json`), en un hilo de trabajo (`motor/treballador.mjs:20` (`async function prepara`), `motor/executor.mjs:103` (`export function avalua`)). El servidor no ejecuta nada (`portal/serveix.py:25` (`El servidor no executa res ni consulta cap altre servei`)).

## Problema

Hay que decidir dónde se ejecuta el cálculo cuando la aplicación está desplegada, sin perder la igualdad byte a byte con la línea de órdenes ni abrir una superficie de ataque en el servidor.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Ejecutar el motor en el servidor (una API de evaluación) | Arranque más rápido en el cliente | El servidor pasa a ejecutar código sobre entradas de terceros; exige colas, límites y aislamiento; contradice RN-015 y el alcance (resumen §2) |
| B. Reescribir el motor en JavaScript | Sin intérprete que descargar | Dos implementaciones de las mismas reglas: la reproducibilidad dejaría de ser demostrable |
| **C. El mismo código Python en el navegador, con Pyodide servido desde el propio sitio** | Una sola implementación; el servidor solo sirve ficheros y guarda texto; resultado idéntico al de la línea de órdenes | Primera carga pesada (el archivo del intérprete, 6,8 MB, `portal/pyodide.lock.json`); exige WebAssembly y módulos en hilos de trabajo |

## Decisión

Se mantiene la opción C, ya implementada antes de Kodex:

- El sitio publica el paquete del motor con un manifiesto de huellas (`portal/construeix.py:139` (`def lloc_motor`)); el navegador verifica cada fichero antes de montarlo (`motor/executor.mjs:79` (`export async function munta`)) y solo pide ficheros de su propio origen (`motor/treballador.mjs:10-15` (`adreca.origin !== BASE.origin`)).
- El intérprete se descarga una vez, en la construcción, y se verifica por tamaño y huella (`portal/obte_pyodide.py:65` (`def verifica`)); quien usa la aplicación no descarga nada de terceros.
- La política de contenido prohíbe cargar o enviar nada a otro origen (`portal/serveix.py:140-150` (`connect-src 'self'`)).
- El servidor no tiene ninguna ruta de cálculo: solo el sitio, el expediente, `/salut` y `/metriques` (`portal/serveix.py:772-781` (`def do_GET`, `def do_PUT`)).
- Una evaluación que tarda más de 120 s se detiene y el hilo se descarta (`motor/expedient.js:25` (`ESPERA_MAXIMA = 120000`), `motor/expedient.js:419` (`fil.terminate()`)).

## Justificación

Es la única opción que cumple a la vez RN-010 (mismo código, sin red), RN-015 (el servidor no ejecuta el motor) y OKR-02.1 (resultados idénticos byte a byte, `tests/test_motor_navegador.py:495` (`test_every_entry_gives_the_same_bytes_as_the_command_line`)). Además mantiene el servidor en algo que se audita leyendo dos ficheros de la biblioteca estándar: `portal/serveix.py` (1254 líneas en `5c089f8`) y `portal/auditoria.py` (236).

## Consecuencias

- El rendimiento de la evaluación depende del equipo de cada persona: RNF-001 y KPI-04 fijan ≤ 120 s para el expediente completo con el motor cargado. `T-007` lo midió en local bajo `node`, no en un navegador (`Q-069`); en el entorno, `T-F06-04`.
- El servidor no sabe si una evaluación ha ido bien: solo ve los ficheros que el navegador guarda. KPI-01 se mide contando los `resultat.json` (`docs/specs/observabilidad.md` §5.3).
- El motor del navegador pide los ficheros con la misma credencial que la página: la carga del paquete usa `credentials: 'same-origin'`, y sin credencial el servicio con contraseña respondería `401` (`motor/treballador.mjs:13-15` (`credentials: 'same-origin'`); `T-014`).
- No hay prueba automática con un navegador real (`motor/README.md:86` (`No hi ha cap prova automàtica amb un navegador`)): RNF-007 se comprueba a mano en `T-F06-05` y en la UAT (R-019, R-028).
- Actualizar Pyodide cambia la versión de Python del navegador: exige cambiar el `lock` y volver a comprobar la igualdad con la línea de órdenes.
