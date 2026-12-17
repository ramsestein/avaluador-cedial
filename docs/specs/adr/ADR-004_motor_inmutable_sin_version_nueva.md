# ADR-004 — El texto del motor no se reformatea ni se refactoriza sin una versión nueva del motor

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian) |
| Requisitos y restricciones | RN-001 y RNF-012 (determinismo); RN-013 (antecedentes por huella); RNF-008 (mantenibilidad); OKR-02.1; controles CT-16, CT-32, CT-35 |

## Contexto

Cada resultado del motor lleva `motor_sha256`, la huella SHA-256 del fichero fuente del módulo que lo calculó (`motor_cedial/m00.py:49-50` (`motor_sha256`); el mismo campo está en los diecinueve módulos). Esa huella forma parte del resultado, y la huella del resultado es lo que un módulo posterior declara como antecedente (RN-013). Cambiar un espacio en un módulo cambia su `motor_sha256`, la huella de sus resultados y la de todos los que dependen de ellos.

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

1. El formatter excluye `motor_cedial/*.py` (`pyproject.toml:11-17` (`exclude = ["motor_cedial/*.py"]`)).
2. En el motor, el linter no aplica las reglas de complejidad, tamaño y estilo de línea; sí las de errores y seguridad. Tres hallazgos quedan anotados para la versión siguiente (`pyproject.toml:36-43` (`"motor_cedial/*.py" = ["C901"`)).
3. Los tipos del motor se comprueban solo en lo que no exige anotaciones (`pyproject.toml:60-65` (`module = "motor_cedial.*"`)).
4. Complejidad, tamaño y duplicación del motor se comparan con la línea base medida el 2026-12-14 (`scripts/qualitat.py:65-71` (`LINIA_BASE = {`)): complejidad ciclomática máxima 57; 13 funciones por encima de 15; 163 sentencias la función mayor; 12 funciones por encima de 50; 4 bloques repetidos de 8 líneas o más. Ninguna cifra puede aumentar. **Desde `P-006` (2026-12-17)** la base cuenta también M19, un módulo nuevo que entra tal como lo trae la rama del equipo (commit `d424dba`): 14 funciones por encima de 15 y 13 por encima de 50; el resto no cambia (`docs/logs/T-034_20261217-1418.md` §5.3). En `44207d0` la medida coincide con la línea base (`docs/logs/T-F06-02_20261215-0149.md:171-177 @ 337288c` (`complexitat_maxima: 57 (línia base 57)`), medido con el intérprete exigido sobre código idéntico a `44207d0`; `docs/logs/T-F05-01_20261215-0030.md:51 @ 337288c` (`iguales que en la línea base`)).
5. Fuera del motor rigen los umbrales: complejidad ≤ 15, ≤ 50 sentencias por función y 0 bloques repetidos de 8 líneas o más (`pyproject.toml:29-34` (`max-complexity = 15`), `scripts/qualitat.py:70` (`LLINDAR_COMPLEXITAT, LLINDAR_SENTENCIES, LINIES_REPETIDES = 15, 50, 8`)).
6. Un cambio en el texto de un módulo solo se hace como **versión nueva del motor**: con su petición, sus tareas, la regeneración de ejemplos y del expediente sintético, y una nota para quien tenga resultados anteriores. Corregir un defecto de una regla es un cambio de ese tipo.

## Justificación

La reproducibilidad es el resultado clave OKR-02.1 y la base de la validación: cada observación jurídica se refiere a una entrada y una huella concretas (resumen §2). Una huella que cambia por un reformateo rompe esa referencia. La línea base da la garantía que buscan los controles —que el código no empeore— sin tocar el texto.

## Consecuencias

- RNF-008 se cumple en el motor por «no empeorar», no por umbral absoluto.
- La cobertura del motor sí se puede mejorar sin tocarlo: `T-008` añadió tests de M11 y M12, sin cambiar módulos.
- Las tareas de limpieza (`T-I01-05`, `T-F05-01`, `T-F05-02`) no pueden reescribir `motor_cedial/`; lo que encuentren se anota para la versión siguiente.
- La huella es del fichero, no del comportamiento: dos textos equivalentes dan huellas distintas. Cambiarlo sería, también, una versión nueva del motor.
