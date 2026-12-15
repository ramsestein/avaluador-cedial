---
id: T-025
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "La página de reglas explica cada regla y el recorrido de sus datos; la portada la enlaza como cuarto paso"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [HU-009, USR-010, OKR-01, RF-024, RNF-006]
origen: proyecto
peticion: P-005
---

# T-025 — La página de reglas explica cada regla y el recorrido de sus datos; la portada la enlaza como cuarto paso

**Petición que la origina:** [`P-005`](../../docs/peticiones/P-005_20261215-1835.md) — «un desplegable por cada regla que explique cada regla para un abogado, sin parte técnica, pero explicando el flujo de info que afecta a esta regla desde la introducción de este dato y la revisión que debe ocurrir».

**Origen:** la portada explica los módulos en una tabla (`index.html:115-146` @ `6210268`). Las reglas no se explican en ninguna página: están en las tablas de decisión del diseño (`disseny/M*/taules-decisio.json`), con una redacción pensada para quien programa el motor.

## Objetivo
Una página nueva, `regles/index.html`, tiene un desplegable por cada una de las 93 reglas, agrupadas por módulo. Cada desplegable explica la regla en palabras llanas y sigue el recorrido de sus datos: dónde se introducen, qué tiene que comprobar la revisión, qué hace el motor y qué resulta. Muestra también su fuente y su redacción literal. La portada tiene un cuarto paso que lleva a la página y ya no tiene la tabla «Què fa cada mòdul».

## Cuándo se ejecuta
En cuanto se registra `P-005`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `regles/` (nueva: `index.html`, `pagina.js`, `explicacions.json`, `genera-cataleg.py`, `cataleg-regles.js`, `README.md`), `index.html`, `portal/construeix.py` (`PUBLICAT` y `AFEGITS`), `tests/test_regles.py` (nuevo), `tests/test_portal.py`, `tests/test_expedient_navegador.py` (solo la lista de páginas del sitio completo, que ahora incluye `regles/index.html`)
- **No debe modificar:** `motor_cedial/` y `disseny/` (ADR-004: las tablas son fuente de huellas publicadas), `portal/circuit-sense-motor.html`, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `disseny/M*/taules-decisio.json` y `disseny/M*/formulari.json` (reglas y preguntas).
- `disseny/connexions-formulari-revisor-motor.md`, `disseny/mapa-general-motor-cedial.md`, `motor/README.md` («El circuit»).
- `referencies/cataleg-fonts.json` y `referencies/04_notes/verificacio-m05-2026-09-17/fonts-verificades.json` (títulos de las fuentes).
- `revisor/genera-guia.py` y `tests/test_guia_revisor.py` (cómo se genera y se comprueba un fichero de datos de una página).

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Cada regla de las tablas de decisión tiene un título y una explicación escritos, y cada módulo, el recorrido de sus datos; no hay explicaciones de reglas que no existen | HU-009 | `test_regles` |
| 2 | `regles/cataleg-regles.js` se genera de las tablas, las preguntas, las fuentes y las explicaciones, y está al día | RF-024 | `test_regles` |
| 3 | La página tiene un desplegable por regla con su explicación, el recorrido de los datos (preguntas, revisión, motor y resultado), la fuente y la redacción literal | HU-009, USR-010 | `test_regles` (DOM simulado) |
| 4 | La portada tiene un cuarto paso que enlaza `regles/index.html` y ya no tiene la tabla «Què fa cada mòdul» | P-005 | `test_portal` |
| 5 | La página se publica en el sitio y pasa las comprobaciones de accesibilidad | RF-024, RNF-006 | `test_portal`, `test_accessibilitat` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las 93 reglas tienen desplegable, y ninguna explicación dice algo que no esté en su regla, en sus preguntas o en el recorrido documentado del circuito.
- [ ] La portada tiene cuatro pasos; la portada sin motor sigue cambiando solo el circuito.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p "test_regles.py"
python -m unittest discover -s tests -p test_portal.py
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-025_20261215-1935.md`](../../docs/logs/T-025_20261215-1935.md) | PENDING propuesto para CT-30: rojo → verde en el log §5.1; puerta completa en verde sobre c1a0274 |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
