---
id: T-027
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "El jurista propone reglas nuevas con texto libre, variables de entrada y un marco lógico visual"
controles: [CT-30]
depende_de: [T-026]
requisitos: [HU-009, USR-010, OKR-01.3, RNF-006]
origen: proyecto
peticion: P-005
---

# T-027 — El jurista propone reglas nuevas con texto libre, variables de entrada y un marco lógico visual

**Petición que la origina:** [`P-005`](../../docs/peticiones/P-005_20261215-1835.md) — «El abogado debe poder añadir nuevas reglas poniendo el texto libre y pudiendo hacer el marco lógico de forma visual, crear variables de entrada y estas cosas».

**Origen:** las reglas solo cambian hoy editando las tablas de decisión del diseño, que son ficheros JSON del repositorio.

## Objetivo
En la página de reglas, la persona revisora crea una regla nueva:
- con su módulo, un título y el texto libre;
- con sus variables de entrada: nombre, pregunta, tipo, opciones, quién la introduce y qué tiene que comprobar la revisión. Una variable puede partir de una pregunta que ya existe;
- con su marco lógico, construido con bloques: condiciones agrupadas con «totes» o «alguna», un grupo dentro de otro, el resultado si se cumplen, el resultado si no, y qué pasa si falta un dato.

La página dibuja el marco lógico y lo lee en palabras. La regla nueva se puede editar y retirar, y se comenta y se aprueba como las demás. Cada acción es un cambio md con la regla entera. El motor no la aplica (ADR-004): queda como propuesta para la tabla de decisión.

## Cuándo se ejecuta
Cuando `T-026` está en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-026.

## Alcance
- **Puede modificar:** `regles/` (`index.html`, `pagina.js`, `correccio.js`, `revisio.js`, `noves.js` y `editor.js` nuevos, `README.md`), `tests/test_regles_correccio.py`, `tests/test_regles.py`, `README.md`, `GUIA-VALIDACIO.md`, `MANUAL-CEDIAL.md`, `portal/construeix.py` (solo `PUBLICAT`), `portal/README.md` (solo el nombre del cuarto paso, que no coincide con el de la portada), `index.html` (solo el texto del cuarto paso)
- **No debe modificar:** `motor_cedial/`, `disseny/` (ADR-004), el resto de `portal/`, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `regles/` tal como la deja `T-026`.
- `disseny/M*/formulari.json` (tipos de pregunta que puede tomar una variable).
- `GUIA-VALIDACIO.md` (lo que se pide a los juristas).

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Una regla nueva necesita módulo, título, texto y un resultado; recibe el identificador `NOVA-nnn` siguiente | HU-009 | `test_regles_correccio` |
| 2 | Las variables tienen nombre único, pregunta, tipo y, si son de opciones, sus opciones; una variable puede partir de una pregunta existente | HU-009 | `test_regles_correccio` |
| 3 | El marco lógico solo usa variables de la regla, con operadores y valores que corresponden a su tipo, y como mucho tres niveles de grupos | HU-009 | `test_regles_correccio` |
| 4 | La página dibuja el marco lógico en bloques y lo lee en palabras | USR-010 | `test_regles_correccio` (DOM simulado) |
| 5 | Crear, editar y retirar una regla nueva crean un cambio md con la regla entera; la regla se comenta y se aprueba como las demás | OKR-01.3 | `test_regles_correccio` |
| 6 | Las guías del producto explican la página de reglas | HU-009 | `test_regles` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La página dice que una regla nueva es una propuesta que el motor no aplica.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p "test_regles*.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-027_20261215-2000.md`](../../docs/logs/T-027_20261215-2000.md) | Implementada con test primero: 12 pruebas en rojo (00c50b1) y en verde (0d94dd6); puerta completa en verde sobre 0d94dd6 (608 pruebas, 95,0 %). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
