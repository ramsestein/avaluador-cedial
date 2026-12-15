# Informe de limpieza — incremento I01

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Tarea `T-I01-05`; control CT-28 (parte del incremento).
> **Describe:** el código del incremento I01 en `75224f2` (rama `kodex/arranque-y-cierre`) y los cambios de esta tarea sobre él.
> **Documento de la matriz documental:** n.º 44 (`docs/MATRIZ_DOCUMENTAL.md`).
> **Citas:** `ruta:líneas` @ `75224f2` es el fichero tal como estaba antes de la limpieza; `ruta:líneas` sin commit es el fichero después de ella.

## 1. Alcance

Lo que construyó el incremento (tareas `T-001` … `T-013`): `portal/serveix.py` (métricas, auditoría, límites, endurecimiento, tiempo máximo y cola de escucha), `portal/auditoria.py`, `portal/copia.py`, `portal/fum.py`, `scripts/qualitat.py`, `scripts/sbom.py`, `tests/performance/carrega.py` y sus pruebas: `tests/test_metriques.py`, `test_auditoria.py`, `test_limits.py`, `test_observabilitat.py`, `test_copia.py`, `test_fum.py`, `test_qualitat.py`, `test_sbom.py`, `test_workflows.py`, `tests/servidor_de_prova.py` y lo añadido a `tests/test_m11.py` y `tests/test_m12.py`. También `requirements-dev.in` y `requirements-dev.txt`.

No se toca `motor_cedial/` (ADR-004): su línea base no cambia (§5).

## 2. Línea base, antes de tocar nada

Medida en una copia limpia del commit (`git archive 75224f2`, más el intérprete Pyodide ya verificado), para que no entren los cambios que otros agentes tenían a medias en el árbol de trabajo. Windows 11, Python 3.12.10, node 24.15.0; herramientas de `requirements-dev.txt`.

| Comprobación | Resultado |
|---|---|
| `python -m unittest discover -s tests -v` | 534 pruebas, 534 `ok`, 0 saltadas (145,4 s) |
| `python scripts/qualitat.py lint` | bien (303 ficheros con formato) |
| `… tipus` | bien (31 ficheros) |
| `… motor` | 57 / 13 / 163 / 12 / 4, igual que la línea base |
| `… duplicacio` | 0 bloques repetidos de 8 líneas o más fuera del motor |
| `… cobertura` | global 95,0 % (3944 sentencias, 169 sin ejecutar; 1232 ramas, 88 sin tomar) |
| `… dependencies` | sin vulnerabilidades conocidas |
| `… llicencies` · `… sbom` | 43 componentes, 43 con licencia admitida · inventario vigente |

Cobertura de los ficheros críticos: `m05` 95,2 % · `m06` 92,4 % · `m07` 97,2 % · `m08` 94,6 % · `m09` 93,9 % · `m10` 97,5 % · `m11` 100 % · `m12` 100 % · `motor_cedial/__main__.py` 97,5 % · `portal/serveix.py` 98,1 %.

En el árbol de trabajo, con los cambios a medias de otros agentes, la batería daba 538 pruebas, todas bien (cuatro más, de `tests/test_accessibilitat.py`, que no es de esta tarea). El encargo hablaba de 537: la copia limpia de `75224f2` ejecuta 534.

## 3. Qué se ha buscado y cómo

| Qué | Cómo | Resultado |
|---|---|---|
| Nombres de módulo y de clase que nadie lee | Recorrido del árbol sintáctico de todo el Python fuera del motor, más búsqueda de cada nombre en HTML, JavaScript y YAML | 1 candidato: `ACCIONS` (§6) |
| Importaciones y variables sin uso, supresiones que ya no hacen falta | `ruff` (`F401`, `F841`, `RUF100`, ya en `pyproject.toml:27`) | 0 fuera del motor |
| Código comentado y marcas `TODO`, `FIXME`, `XXX`, `HACK` | `ruff --select ERA001` y búsqueda de texto | 0 |
| Parámetros sin uso | `ruff --select ARG` | Solo los de métodos que redefinen los de la biblioteca (`send_error`, `handle_error`, `error` de `argparse`) y de dobles de prueba: se conservan, la firma la fija quien los llama |
| Funciones con el mismo cuerpo en dos ficheros | Comparación del árbol sintáctico de cada función | 6 en las pruebas del incremento: 4 se han unido (§4) y 2, de 2 y 5 líneas, se proponen (§6) |
| Bloques repetidos | `pylint --enable=duplicate-code`, con 8 líneas y con 5, sobre el código y las pruebas del incremento | 0 en `portal/` y `scripts/`; 1 de 8 líneas entre `tests/test_m11.py` y `tests/test_m12.py` (§4) |
| Dependencias sin uso | Cada herramienta de `requirements-dev.in` frente a `scripts/qualitat.py`; cada paquete de `requirements-dev.txt` frente a su «via» | Ninguna sin uso (§5) |

## 4. Cambios hechos

| # | Qué se ha quitado | Dónde estaba | Por qué es seguro |
|---|---|---|---|
| L1 | Tres ayudantes de prueba repetidos: `fired_rules`, `pending_kinds` y `package_copy` | `tests/test_m12.py:61-78` @ `75224f2`, iguales a `tests/test_m11.py:115-131` @ `75224f2` salvo el fichero de bloqueo | Solo los usan esos dos ficheros (`git grep -w`: 3, 5 y 6 apariciones en `test_m11.py`; 3, 8 y 5 en `test_m12.py`; ninguna más). `test_m12.py` los importa ahora de `tests.test_m11` (`tests/test_m12.py:13`), como ya hacía con `tests.test_m09` y `tests.test_m10` (`tests/test_m12.py:10-11` @ `75224f2`). `package_copy` recibe el fichero de bloqueo (`tests/test_m11.py:124-135`), y M12 le pasa el suyo (`tests/test_m12.py:261`, `tests/test_m12.py:280`). Las 21 pruebas de los dos ficheros dan lo mismo |
| L2 | Copia local de `lloc_de_prova` | `tests/test_observabilitat.py:48-52` @ `75224f2`, igual a `tests/servidor_de_prova.py:19-24` @ `75224f2` | El fichero ya importaba `servidor_de_prova` (`tests/test_observabilitat.py:23` @ `75224f2`) y usaba `prova.lloc_de_prova` en otra clase. Ahora lo usa en las tres (`tests/test_observabilitat.py:53`, `tests/test_observabilitat.py:341`) |
| L3 | Usuario, contraseña y cabecera de prueba escritos otra vez, y el arranque del servidor repetido | `tests/test_observabilitat.py:56-57` @ `75224f2`, `tests/test_observabilitat.py:66` @ `75224f2` y `tests/test_observabilitat.py:70-76` @ `75224f2` | Son los mismos valores que `tests/servidor_de_prova.py:14-16` @ `75224f2` (la cabecera, comprobada: idéntica) y el mismo arranque que `tests/servidor_de_prova.py:31-37` @ `75224f2`, con las mismas limpiezas en el mismo orden. Quedan en `tests/test_observabilitat.py:48` y `tests/test_observabilitat.py:60-65`. Con ello sobran dos importaciones (`b64encode`, `construeix`), que se quitan. Las 27 pruebas del fichero dan lo mismo |

Ficheros modificados: `tests/test_m11.py`, `tests/test_m12.py`, `tests/test_observabilitat.py`. Ninguna prueba se ha borrado ni cambiado: los tres ficheros tienen las mismas pruebas que antes (10, 11 y 27).

No se ha quitado nada del código del producto.

## 5. Lo que se ha revisado y se conserva

- **`portal/copia.py` y `portal/fum.py`.** Las dos hablan HTTP con el servicio y toman la credencial del entorno, pero lo que comparten es corto: la apertura de la conexión (`portal/copia.py:224-229` @ `75224f2`, `portal/fum.py:226-231` @ `75224f2`), por debajo del umbral de 8 líneas, y `ESPERA_MAXIMA`, que en las dos se deriva del mismo valor del servidor. Lo demás difiere a propósito: la copia lanza `ErrorCopia` y espera 30 s por operación; la prueba de humo no lanza nunca, tiene un plazo total por petición y devuelve una respuesta con estado 0. Unirlas es crear un componente nuevo: se propone, no se hace (`Q-102
`).
- **Pruebas paralelas de M11 y M12** (`tests/test_m11.py:281-349` @ `75224f2`, `tests/test_m12.py:234-308` @ `75224f2`). Es el único bloque repetido de 8 líneas o más que queda entre los dos ficheros. Se parecen porque los dos módulos cumplen el mismo contrato, pero cada una fija los mensajes literales de su módulo. Fundirlas en una prueba con parámetros las haría depender de cómo se construyen esos mensajes.
- **Dependencias.** Las cinco herramientas de `requirements-dev.in` las ejecuta `scripts/qualitat.py`: `ruff` (`scripts/qualitat.py:115` @ `75224f2`), `mypy` (`scripts/qualitat.py:119` @ `75224f2`), `pylint` (`scripts/qualitat.py:150` @ `75224f2`), `coverage` (`scripts/qualitat.py:277` @ `75224f2`) y `pip-audit` (`scripts/qualitat.py:290` @ `75224f2`). Los 42 paquetes de `requirements-dev.txt` son esas cinco o dependencias suyas (cada uno lleva su «via»). La aplicación no tiene dependencias.
- **Umbrales** (`docs/generada/reglas_desarrollo.md` §7). Todo el código del incremento queda por debajo, y no cambia con esta tarea:

| Fichero | Líneas | Funciones | Complejidad máxima (≤ 15) | Sentencias máximas (≤ 50) | Anidamiento máximo | Función más larga (líneas) |
|---|---|---|---|---|---|---|
| `portal/serveix.py` | 1254 | 73 | 12 | 37 | 4 | 99 |
| `portal/auditoria.py` | 236 | 13 | 5 | 14 | 3 | 26 |
| `portal/copia.py` | 616 | 34 | 8 | 19 | 3 | 33 |
| `portal/fum.py` | 606 | 33 | 6 | 26 | 4 | 36 |
| `scripts/qualitat.py` | 396 | 24 | 6 | 17 | 4 | 25 |
| `scripts/sbom.py` | 124 | 4 | 3 | 10 | 2 | 23 |
| `tests/performance/carrega.py` | 1130 | 55 | 6 | 23 | 4 | 66 |
| `tests/servidor_de_prova.py` | 71 | 6 | 4 | 9 | 3 | 11 |

- **Excepción declarada: el motor.** `motor_cedial/` queda fuera de esos umbrales, con una línea base que no puede empeorar (complejidad máxima 57, 13 funciones por encima de 15, 163 sentencias, 12 funciones por encima de 50, 4 bloques repetidos). No se ha tocado y mide lo mismo antes y después.

## 6. Propuestas que no se han hecho

| Propuesta | Evidencia | Por qué no se ha hecho |
|---|---|---|
| Quitar la constante `ACCIONS`, o darle uso | `portal/auditoria.py:43` @ `75224f2` «ACCIONS = ('desa', 'treu', 'buida', 'autenticacio_fallida')». Ningún código la lee: el servidor escribe los literales (`portal/serveix.py:991` @ `75224f2`, `portal/serveix.py:1125` @ `75224f2`). `git grep -w ACCIONS` solo da su definición y `docs/auditorias/T-F02-02.md:77` @ `75224f2` | La cita un dictamen como evidencia: es un nombre que usa la documentación. `Q-099
` |
| Llevar a `tests/servidor_de_prova.py` lo que aún repiten las pruebas del servidor: `obre_per_a_la_classe` (`tests/test_observabilitat.py:41-45` @ `75224f2`, `tests/test_desplegament.py:35-39` @ `75224f2`), `sha` (`tests/test_auditoria.py:29` @ `75224f2`, `tests/test_copia.py:57` @ `75224f2`) y las rutas `ENTRADA`, `RESULTAT` y la cabecera `DOLENTA` (`tests/test_metriques.py:22-23` @ `75224f2`, `tests/test_auditoria.py:23-26` @ `75224f2`, `tests/test_limits.py:24-26` @ `75224f2`) | Funciones de 2 a 5 líneas y constantes, por debajo del umbral | Habría que editar `tests/servidor_de_prova.py`, que en esta ejecución se puede importar pero no editar (lo comparten varios agentes; relacionada con `Q-053`) |

## 7. Después de los cambios

Medido en otra copia limpia: el commit `75224f2` más los ficheros modificados por las tres tareas de limpieza (`T-I01-05`, `T-F05-01` y `T-F05-02`), que se hicieron juntas.

| Comprobación | Antes | Después |
|---|---|---|
| Batería | 534 pruebas, 534 `ok` (145,4 s) | 534 pruebas, 534 `ok` (146,2 s); las mismas 534, una a una, con el mismo resultado |
| `lint` · `tipus` | bien · bien | bien · bien |
| `motor` | 57 / 13 / 163 / 12 / 4 | 57 / 13 / 163 / 12 / 4 |
| `duplicacio` | 0 | 0 |
| Cobertura global | 95,0 % (169 sentencias y 88 ramas sin ejecutar) | 95,0 % en la copia limpia (3944 sentencias, 169 sin ejecutar); 95,0 % en el árbol de la rama en `44207d0`, con las catorce tareas (3944 sentencias, 170 sin ejecutar) |
| Cobertura de los diez ficheros críticos | la de §2 | la misma en los diez, con todos los decimales |
| `dependencies` · `llicencies` · `sbom` | bien · 43 de 43 · vigente | bien · 43 de 43 · vigente |
| Bloques repetidos de 8 líneas o más en `tests/` (`pylint`, no es un umbral) | 4 | 2 (los datos de prueba de `test_m08.py` y `test_m09.py`, y los casos de validación de `test_m11.py` y `test_m12.py`) |

**Cobertura de `portal/serveix.py`:** da 98,1 % o 98,2 % según la ejecución (98,1 % en la primera medida de la línea base y en `44207d0`; 98,2 % en la segunda medida de la línea base y en la medida después). Una sentencia se ejecuta o no según la ejecución; no se ha investigado cuál. La cobertura global y la de los demás ficheros críticos no cambian.

## 8. Resultado frente a los criterios de aceptación (propuesto)

| Criterio | Estado | Evidencia |
|---|---|---|
| Línea base de la suite completa antes de tocar nada, en verde | `PENDING` | Propuesto `PASS`. §2 |
| Cada eliminación o simplificación tiene evidencia y justificación | `PENDING` | Propuesto `PASS`. §4 |
| Después, la suite completa da el mismo resultado y la cobertura no baja | `PENDING` | Propuesto `PASS`. §7 |
| El código del incremento queda bajo los umbrales, o cada excepción está justificada | `PENDING` | Propuesto `PASS` para los umbrales (§5). Queda una constante sin uso pendiente de decisión (§6) |

CT-28 queda en `PENDING` para el incremento mientras no se decida `Q-099
`.
