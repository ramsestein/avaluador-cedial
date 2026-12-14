# ADR-005 — El motor se ejecuta en el navegador; el servidor no calcula nada

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** (documenta una decisión ya implementada en `12c2ff5`) |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | RF-026; RN-010; RN-015; RNF-005; RNF-012; INT-004; OKR-02.1; HU-008 y HU-009 |

## Contexto

Los validadores son juristas que no instalan nada ni usan una terminal (HU-009). El motor es Python con solo la biblioteca estándar (`MANUAL-CEDIAL.md:229`). La aplicación ejecuta ese mismo código, sin modificar, dentro del navegador con Pyodide 314.0.8 (`portal/pyodide.lock.json`), en un hilo de trabajo (`motor/treballador.mjs:19-43`, `motor/executor.mjs:103-130`). El servidor declara que «no executa res ni consulta cap altre servei» (`portal/serveix.py:25`).

## Problema

Hay que decidir dónde se ejecuta el cálculo cuando la aplicación está desplegada, sin perder la igualdad byte a byte con la línea de órdenes ni abrir una superficie de ataque en el servidor.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Ejecutar el motor en el servidor (una API de evaluación) | Arranque más rápido en el cliente; un solo sitio de ejecución | El servidor pasa a ejecutar código sobre entradas de terceros; exige colas, límites y aislamiento; contradice RN-015 y el alcance (resumen §2, «Fuera del alcance») |
| B. Reescribir el motor en JavaScript | Sin intérprete que descargar | Dos implementaciones de las mismas reglas: la reproducibilidad dejaría de ser demostrable |
| **C. El mismo código Python en el navegador, con Pyodide servido desde el propio sitio** | Una sola implementación; el servidor solo sirve ficheros y guarda texto; el resultado es idéntico al de la línea de órdenes | Primera carga pesada (el archivo del intérprete pesa 6,8 MB (6 759 200 bytes), `portal/pyodide.lock.json`); depende de que el navegador admita WebAssembly y módulos en hilos de trabajo |

## Decisión

Se mantiene la opción C, ya implementada:

- El sitio publica el paquete del motor con un manifiesto de huellas (`portal/construeix.py:139-163`); el navegador verifica cada fichero antes de montarlo (`motor/executor.mjs:79-99`) y solo pide ficheros de su propio origen (`motor/treballador.mjs:10-17`).
- El intérprete se descarga una vez, en la construcción, y se verifica por tamaño y huella (`portal/obte_pyodide.py:65-83`); quien usa la aplicación no descarga nada de terceros.
- La política de contenido prohíbe cargar o enviar nada a otro origen (`portal/serveix.py:102-115`).
- El servidor no tiene ninguna ruta de cálculo: solo lectura del sitio y lectura y escritura de texto en las carpetas del expediente (`portal/serveix.py:311-397`).
- Una evaluación que tarda más de 120 s se detiene y el hilo se descarta (`motor/expedient.js:25`, `motor/expedient.js:471`).

## Justificación

Es la única opción que cumple a la vez RN-010 (mismo código, sin red), RN-015 (el servidor no ejecuta el motor) y OKR-02.1 (resultados idénticos byte a byte, comprobados en `tests/test_motor_navegador.py`). Además reduce el servidor a algo que se puede auditar leyendo un fichero de 456 líneas.

## Consecuencias

- El rendimiento de la evaluación depende del equipo de cada persona, no del servidor: RNF-001 y KPI-04 fijan ≤ 120 s para el expediente completo con el motor ya cargado, y se miden en `T-007` y `T-F06-04`.
- El servidor no puede saber si una evaluación ha ido bien: solo ve los ficheros que el navegador guarda. Por eso KPI-01 se mide contando los `resultat.json` (`docs/specs/observabilidad.md` §5).
- No hay prueba automática con un navegador real (`motor/README.md:86`): las pruebas ejecutan el intérprete real con `node` y un DOM simulado. La compatibilidad de navegadores (RNF-007) se comprueba a mano en `T-F06-05` y en la UAT.
- Actualizar Pyodide cambia la versión de Python del navegador: exige cambiar el `lock` y volver a comprobar la igualdad con la línea de órdenes.
