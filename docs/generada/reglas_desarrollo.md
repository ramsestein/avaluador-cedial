# Reglas de desarrollo

> **Tarea:** `T-F04-06`; corregido por `T-010` (hallazgos H-18, H-19 y H-23 de `docs/auditorias/T-F04-07.md`) · **Control:** CT-20 · **Base:** Estándar §3.1, §3.4 y §8; `AGENTS.md` §4, §7 y §10.
> **Estado:** propuesta del agente, pendiente de la aprobación del responsable técnico.
> **Qué es:** las reglas que sigue cualquier cambio de este repositorio, con la herramienta que comprueba cada una. Lo que una herramienta no comprueba lo comprueba quien revisa el Pull Request.

Una sola orden pasa todas las comprobaciones automáticas, en local y en el CI:

```sh
python -m pip install --require-hashes -r requirements-dev.txt   # una vez: las herramientas
python scripts/qualitat.py                                        # todas las comprobaciones
python -m unittest discover -s tests                              # solo la batería; no necesita instalar nada
```

`scripts/qualitat.py` termina con 0 si todas las comprobaciones pasan, con 1 si alguna falla y con 2 si se le pide una comprobación que no existe. **Una comprobación que no se ha podido hacer no pasa:** si la herramienta no se ejecuta (no está instalada, termina con un código de error propio) o no responde lo esperado (no es JSON, faltan campos, no ha medido nada), la comprobación termina en «MALAMENT» y las demás se ejecutan igualmente.

## 1. Ramas

- Nadie trabaja en `main`. Cada grupo de tareas tiene su rama: `fase/Fnn` para cada fase del arranque y del cierre, `incremento/Inn` para cada incremento (`AGENTS.md` §4).
- **Excepción registrada:** la regularización de la base heredada (petición `P-001`) se hace entera en una sola rama, `kodex/arranque-y-cierre`, por decisión del responsable («Todo seguido, apruebo al final», `P-001` §6). Lo que venga después sigue la regla general.
- Una rama sale de `main` actualizada y vuelve a `main` solo por Pull Request.

## 2. Commits

- Formato: `tipo(ID): qué cambia`, con `tipo` entre `feat`, `fix`, `test`, `docs`, `refactor`, `chore`, y el identificador de la tarea (`T-F04-03`, `T-001`) o de la petición (`P-001`).
- Los movimientos del tablero: `tarea(ID): origen → destino`.
- El texto va en el idioma de lo que toca: catalán para el producto, español para la capa de Kodex (`docs/`, `tareas/`).
- El cuerpo cita los requisitos que cubre (`RF-029`, `CA-029`).
- Un commit no mezcla un cambio de formato con un cambio de comportamiento.
- Los commits que hace un agente de IA lo dicen en una línea `Co-Authored-By`.

## 3. Test primero

Cada comportamiento nuevo, y cada defecto que se corrige, sigue este ciclo (`AGENTS.md` §10):

1. **Rojo.** Se escribe la prueba y se ejecuta: debe fallar por el motivo esperado. Commit `test(ID): … (en vermell)`, **antes** de escribir el código.
2. **Verde.** El código mínimo para que pase. Commit `feat(ID): …` o `fix(ID): …`, posterior.
3. **Refactorizar** con la prueba en verde.
4. **Regresión.** La batería completa antes de pasar al siguiente comportamiento.

El log de la tarea indica, por comportamiento, el commit del rojo y el del código, para que cualquiera reproduzca el rojo con `git checkout <commit>`. Código sin su prueba previa en rojo no se acepta.

Una prueba que puede quedarse esperando (porque arranca el servidor de verdad) se protege para que falle en vez de colgarse.

## 4. Pull Requests y revisión

- Un Pull Request por grupo de tareas, hacia `main`, con la plantilla `.github/pull_request_template.md`: reúne el apartado «Qué tienes que revisar» de cada tarea, enlaza sus logs, señala los cambios sensibles y lleva la lista de revisión del Estándar §8.
- **Revisión obligatoria.** Lo aprueba e integra el responsable técnico; un agente de IA nunca integra en `main` ni aprueba su propio trabajo.
- **Cambios sensibles** (autenticación, autorización, datos personales o clínicos, secretos, infraestructura y CI): necesitan además la revisión de otra persona (Estándar §7.6). Hoy el proyecto tiene una sola persona (riesgo R-010, pregunta Q-018).
- No se integra con el CI en rojo.
- **Sin cumplir hoy:** `main` no está protegida en GitHub y nada obliga técnicamente a lo anterior (`docs/generada/repositorio.md`; pregunta Q-019).

## 5. Idioma y nombres

| Qué | Regla |
|---|---|
| Producto: páginas, mensajes, manuales, comentarios y nombres del código | Catalán |
| Capa de Kodex: `docs/`, `tareas/`, `AGENTS.md` | Español |
| Nombres de las pruebas | `test_` y una frase en inglés que dice qué se garantiza (`test_a_file_is_text_of_limited_size`) |
| Módulos del motor | `motor_cedial/mNN.py`, uno por módulo M00–M18 |
| Identificadores de requisito | Los del resumen (`RF-`, `RNF-`, `RN-`, `CA-`…), citados en código, pruebas y commits |
| Variables de entorno | `CEDIAL_…`, documentadas en `.env.example` |
| Códigos de error | `ÁMBITO-nnn`, del catálogo `ERRORS` de `portal/serveix.py` |

Las páginas no se presentan como prototipo, maqueta ni demostración; las reglas sí se marcan como pendientes de aprobación. Lo comprueba la batería.

Los comentarios explican por qué el código es así, no qué hace; el porqué de un módulo va en su docstring.

## 6. Formato, linter y tipos

| Regla | Herramienta | Configuración |
|---|---|---|
| Formato: el formateador ajusta el código a 120 columnas; comillas tal como están. El motor no se formatea (ADR-004) | `ruff format` | `pyproject.toml`, `[tool.ruff]` (`line-length`) y `[tool.ruff.format]` |
| Errores, imports, nombres sin uso, fallos probables | `ruff check` (`E4`, `E7`, `E9`, `F`, `B`, `PLE`, `RUF100`) | `pyproject.toml`, `[tool.ruff.lint]` |
| Seguridad del código | `ruff check` (`S`) y CodeQL | `pyproject.toml`; `.github/workflows/codeql.yml` |
| Tipos | `mypy` sobre `motor_cedial`, `portal` y `scripts`. En `portal` y `scripts` comprueba también el cuerpo de las funciones sin anotar (`check_untyped_defs = true`); en el motor no (`check_untyped_defs = false`, ADR-004) | `pyproject.toml`, `[tool.mypy]` y `[[tool.mypy.overrides]]` |
| JavaScript: sintaxis válida, también el que va dentro de las páginas | `node --check` | `scripts/qualitat.py`, `js` |

- **Anotaciones de tipos.** En `scripts/` toda función las lleva, y lo exige `mypy` (`disallow_untyped_defs`, `pyproject.toml`). En `portal/` las llevan las funciones públicas del código nuevo, pero ninguna herramienta lo exige: hay funciones anteriores sin anotar, y lo comprueba quien revisa el Pull Request. En el motor no se añaden (ADR-004).
- **Longitud de línea.** No es un umbral: `ruff format` ajusta el código a 120 columnas, pero una cadena o un comentario que el formateador no puede partir pueden pasar de 120 sin que nada falle, porque la regla del linter que lo comprobaría (`E501`) no está en `select` (`pyproject.toml`). Hoy hay líneas más largas en `revisor/genera-guia.py`, en `tests/` y en `portal/`; activarla exige corregirlas antes.
- JavaScript no tiene linter ni tipos (ADR-010): su comportamiento lo cubren las pruebas que lo ejecutan con Node.
- Una regla del linter solo se silencia en la línea afectada y con el motivo al lado.

## 7. Complejidad, tamaño y duplicación

Umbrales fijados por `T-F04-02` (`docs/logs/T-F04-02_20261214-2136.md`):

| Medida | Umbral fuera del motor | Dónde está configurado |
|---|---|---|
| Complejidad ciclomática por función | ≤ 15 | `pyproject.toml`, `max-complexity` |
| Sentencias por función | ≤ 50 | `pyproject.toml`, `max-statements` |
| Bloques repetidos de 8 líneas o más | 0 | `scripts/qualitat.py`, `LINIES_REPETIDES` |

La longitud de línea no está en esta tabla porque ninguna herramienta la hace cumplir (§6).

**El motor (`motor_cedial/`) tiene una línea base que no puede empeorar**, en lugar de esos umbrales: complejidad máxima 57, 14 funciones por encima de 15, 163 sentencias como máximo, 13 funciones por encima de 50 y 4 bloques repetidos (`scripts/qualitat.py`, `LINIA_BASE`). Desde `P-006` (2026-12-17) la base cuenta M19, que entra tal como lo trae la rama del equipo con una función de cada clase por encima de los umbrales (13 y 12 pasaron a 14 y 13).

**Por qué:** cada resultado lleva la huella del fichero fuente del módulo que lo calculó (`motor_sha256`). Reformatear o reordenar el motor cambia la huella de todos los resultados publicados sin que cambie ninguna regla. Por eso **el texto del motor no se toca sin sacar una versión nueva del motor** (ADR-004): ni formato, ni tipos, ni refactorización. Las pruebas de `tests/` no tienen umbral de complejidad.

## 8. Excepciones y errores

- Ninguna excepción se ignora en silencio. Un `except` que no relanza dice en un comentario por qué.
- El servidor responde a cada error con un código del catálogo (`X-Error-Code`) y un texto corto que no dice nada interno: ni rutas, ni trazas, ni el mensaje del sistema. El detalle va al registro.
- Un código nuevo se añade al catálogo `ERRORS`, a `docs/specs/api/` y a una prueba.
- Los programas de línea de órdenes acaban con 0 si todo fue bien, y con otro código y una línea que explica el motivo si no.

## 9. Registro

- Todo lo que escribe el servidor pasa por `Registre.escriu` (`portal/serveix.py`): una línea JSON con los campos del Estándar §6.1.
- **Nunca** se pasa al registro el contenido del expediente, la consulta de una dirección, una cabecera `Authorization` ni la dirección de quien se conecta.
- Niveles: `ERROR` si el servicio no puede hacer su trabajo, `WARN` si la petición es incorrecta, `INFO` para lo normal y `DEBUG` para lo repetitivo (las comprobaciones de salud).
- Cada operación nueva tiene un nombre en `operation` y una prueba que comprueba su línea.

## 10. Pruebas

- Viven en `tests/`, un fichero por pieza (`test_mNN.py`, `test_desplegament.py`, `test_observabilitat.py`…), y se ejecutan todas con `python -m unittest discover -s tests`.
- **Solo usan la biblioteca estándar.** El despliegue ejecuta la batería sin instalar nada (`railpack.json`): una prueba que necesitara una herramienta rompería el despliegue.
- El servidor se prueba con peticiones HTTP reales a un sitio de prueba; el motor, también dentro del intérprete del navegador, comparando byte a byte con la línea de órdenes.
- Son independientes y deterministas, y solo usan datos ficticios.
- Los simulacros (`mock`) se usan para provocar un fallo que no se puede provocar de verdad (un disco lleno), no para sustituir lo que se quiere comprobar.
- Cobertura mínima: 80 % global y 90 % en la lógica crítica (`motor_cedial/m05.py`…`m12.py`, `motor_cedial/__main__.py`, `portal/serveix.py`). La mide `python scripts/qualitat.py cobertura`, sobre `motor_cedial/` y `portal/`.
- Las herramientas de `scripts/` tienen pruebas (`tests/test_qualitat.py`, `tests/test_sbom.py`) con las herramientas simuladas, porque la batería no puede depender de que estén instaladas. `scripts/` no entra en la medida de cobertura (`pyproject.toml`, `[tool.coverage.run]`).
- No se borra ni se debilita una prueba para que pase el CI.

## 11. Dependencias

- **La aplicación no tiene dependencias:** el motor y el servidor usan solo la biblioteca estándar de Python, y las páginas no cargan nada de fuera (ADR-007). El único componente de terceros que se distribuye es Pyodide, descargado de una dirección fija y verificado por tamaño y huella contra `portal/pyodide.lock.json`.
- Las herramientas de desarrollo se declaran en `requirements-dev.in` y se fijan con huellas en `requirements-dev.txt`. Se instalan siempre con `--require-hashes`.
- `requirements-dev.txt` se regenera con `python -m piptools compile --generate-hashes --strip-extras --no-header --output-file requirements-dev.txt requirements-dev.in`, que es la orden con la que se generó (`docs/logs/T-F04-01_20261214-2134.md:54`; el comentario de `requirements-dev.in:3` no lleva `--no-header`). **Sin cumplir hoy:** `pip-tools` no está fijado en ningún fichero; quien regenere el lockfile anota en su log la versión que ha usado (hallazgo H-23; excepción propuesta en el log de `T-010`).
- Las acciones de GitHub Actions se fijan por la huella de su commit (40 cifras hexadecimales), con la versión en un comentario al lado, y la imagen del análisis dinámico por su resumen `sha256`. Lo comprueba `tests/test_workflows.py`. Actualizar una acción es cambiar la huella y el comentario a la vez, leyendo la huella del repositorio de la acción; es un cambio del CI y se revisa como cambio sensible.
- Añadir una dependencia, de la aplicación o de desarrollo, necesita un ADR y la aprobación del responsable técnico.
- El CI comprueba vulnerabilidades (`pip-audit`), licencias (`scripts/qualitat.py llicencies`) y que el inventario de componentes (`docs/generada/sbom.json`) está al día.
- El inventario dice en sus propiedades hasta dónde llega (`cedial:abast`, `cedial:no_inclou`): cubre Pyodide y las herramientas de `requirements-dev.txt`, con una sola huella por herramienta; no cubre el intérprete de Python ni Node del despliegue, que `railpack.json` pide por versión menor o mayor (`3.12`, `24`) y no por versión exacta, ni las acciones del CI.

## 12. Seguridad

- Ningún secreto, credencial ni dato personal o clínico real en el código, la configuración, la documentación, las tareas, los logs o las pruebas. Las credenciales se dan por variables de entorno en la plataforma; `.env` no se versiona. El CI busca secretos en todo el historial.
- Toda entrada de fuera se valida: el servidor solo guarda los ficheros de una lista cerrada, de texto UTF-8 y tamaño limitado, y solo sirve lo que se construyó.
- Las páginas no cargan ni envían nada fuera de su origen (`Content-Security-Policy`). El texto que viene del expediente se escapa antes de insertarlo en una página (funciones `html` y `escape` de cada página); una inserción nueva con `innerHTML` se revisa en el Pull Request.
- Un cambio que toque autenticación, datos o infraestructura revisa el modelo de amenazas (`docs/specs/seguridad/`) y lo dice en el Pull Request.
- No se despliega en un entorno con datos reales mientras las reglas del motor no estén aprobadas.

## 13. Estructura

La estructura del repositorio es la que describe `docs/specs/arquitectura.md` y no es la canónica de Kodex (ADR-002). No se crean carpetas ni se mueven ficheros sin justificarlo: mover un fichero de `motor_cedial/` o de `disseny/` cambia huellas publicadas.

## 14. Antes de dar una tarea por terminada

1. La batería completa pasa.
2. `python scripts/qualitat.py` pasa entero.
3. El log de la tarea existe y empieza por «Qué tienes que revisar».
4. La documentación afectada está actualizada.
5. La tarea está en `tareas/revision/`. A `tareas/terminadas/` solo la mueve la aprobación expresa del responsable técnico.
