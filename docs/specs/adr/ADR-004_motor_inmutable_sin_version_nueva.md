# ADR-004 — El texto del motor no se reformatea ni se refactoriza sin una versión nueva del motor

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | RN-001 y RNF-012 (determinismo); RN-013 (antecedentes por huella); RNF-008 (mantenibilidad); OKR-02.1; controles CT-16, CT-32, CT-35 |

## Contexto

Cada resultado del motor lleva `motor_sha256`, la huella SHA-256 del fichero fuente del módulo que lo calculó (`motor_cedial/m00.py:50`; el mismo campo aparece en los diecinueve módulos, comprobado con `grep -n motor_sha256 motor_cedial/*.py`). Esa huella forma parte del resultado, y la huella del resultado es lo que un módulo posterior declara como antecedente (RN-013). Cambiar un espacio en un módulo cambia su `motor_sha256`, la huella de sus resultados y la de todos los que dependen de ellos.

## Problema

Kodex pide formatter, linter, tipos y límites de complejidad, tamaño y duplicación en todo el código (CT-16, CT-32, CT-35). Aplicarlos al motor obligaría a reescribir su texto: los resultados publicados y los que ya tengan los validadores dejarían de coincidir sin que haya cambiado ninguna regla.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Reformatear y refactorizar el motor ahora | Umbrales uniformes | Invalida todas las huellas en plena validación jurídica; mezcla un cambio de forma con la revisión de las reglas |
| B. Excluir el motor de toda comprobación | Sin riesgo para las huellas | El código más crítico quedaría sin vigilancia y podría empeorar |
| **C. Congelar el texto y vigilarlo con una línea base que no puede empeorar** | Las huellas no cambian; el motor no puede degradarse; el resto del código cumple los umbrales | La complejidad heredada del motor se queda como está hasta la versión siguiente |

## Decisión

Se propone la opción C:

1. El formatter excluye `motor_cedial/*.py` (`pyproject.toml:9-15`).
2. En el motor, el linter no aplica las reglas de complejidad, tamaño y estilo de línea (`pyproject.toml:34-41`); sí aplica las de errores y seguridad. Tres hallazgos quedan anotados para la versión siguiente (`pyproject.toml:39-41`).
3. Los tipos del motor se comprueban solo en lo que no exige anotaciones (`pyproject.toml:55-66`).
4. Complejidad, tamaño y duplicación del motor se comparan con la línea base medida el 2026-12-14 con `ruff` y `pylint` (`scripts/qualitat.py:51-57`): complejidad ciclomática máxima 57; 13 funciones por encima de 15; 163 sentencias la función mayor; 12 funciones por encima de 50; 4 bloques repetidos de 8 líneas o más. Ninguna cifra puede aumentar.
5. Fuera del motor rigen los umbrales: complejidad ≤ 15, ≤ 50 sentencias por función y 0 bloques repetidos de 8 líneas o más (`pyproject.toml:27-32`, `scripts/qualitat.py:58`).
6. Un cambio en el texto de un módulo solo se hace como **versión nueva del motor**: con su petición, sus tareas, la regeneración de ejemplos y del expediente sintético, y una nota para quien tenga resultados anteriores. Corregir un defecto de una regla es un cambio de ese tipo.

## Justificación

La reproducibilidad es el resultado clave OKR-02.1 y la base de la validación: cada observación jurídica se refiere a una entrada y una huella concretas (resumen §2). Una huella que cambia por un reformateo rompe esa referencia. La línea base da la garantía que buscan los controles —que el código no empeore— sin tocar el texto.

## Consecuencias

- RNF-008 se cumple en el motor por «no empeorar», no por umbral absoluto. La línea base es la que mide `ruff` (complejidad máxima 57), la misma que recoge el resumen en RNF-008.
- La cobertura de pruebas del motor sí se puede mejorar sin tocarlo: `T-008` añade tests, no cambia módulos.
- Las tareas de limpieza (`T-I01-05`, `T-F05-01`, `T-F05-02`) no pueden reescribir `motor_cedial/`; lo que encuentren se anota para la versión siguiente.
- La huella es del fichero, no del comportamiento: dos textos equivalentes dan huellas distintas. Es una limitación conocida del diseño heredado; cambiarla sería, también, una versión nueva del motor.
