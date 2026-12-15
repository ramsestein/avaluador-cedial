---
id: T-026
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Los comentarios y las aprobaciones se guardan cambio a cambio, se recuperan y la corrección se descarga en md o pdf"
controles: [CT-30]
depende_de: [T-024, T-025]
requisitos: [HU-009, USR-010, OKR-01.3, KPI-05, RF-027, RNF-006]
origen: proyecto
peticion: P-005
---

# T-026 — Los comentarios y las aprobaciones se guardan cambio a cambio, se recuperan y la corrección se descarga en md o pdf

**Petición que la origina:** [`P-005`](../../docs/peticiones/P-005_20261215-1835.md) — «debe poder poner comentarios a las reglas, debe poder aprobarlas con un tic y cada cambio de esto debe guardarse como un md […] quiero que exista un botón descarga de corrección en md o pdf, que pueda ser despues o cuando sea».

**Origen:** la página de `T-025` solo explica. Los juristas registran hoy sus observaciones fuera de la aplicación (KPI-05: «propuesta: incidencias del repositorio en GitHub; a confirmar»).

## Objetivo
En la página de reglas, la persona revisora escribe su nombre y puede, en cada regla, comentar y aprobar o retirar la aprobación con un tic. Cada acción se guarda como un cambio md (serie de `T-024`) con quién, cuándo y qué ha hecho. La página muestra el historial: cada cambio se abre, se descarga y se puede recuperar el estado de la corrección en ese punto. La corrección entera se descarga en md o en pdf en cualquier momento, también la de un punto anterior. Un md de corrección descargado se puede volver a cargar.

## Cuándo se ejecuta
Cuando `T-024` y `T-025` están en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-024, T-025.

## Alcance
- **Puede modificar:** `regles/` (`index.html`, `pagina.js`, `correccio.js`, `pdf.js` y `revisio.js` nuevos, `README.md`), `portal/construeix.py` (`PUBLICAT`, `AFEGITS`), `tests/test_regles.py`, `tests/test_regles_correccio.py` (nuevo), `index.html` (solo el texto del cuarto paso), `tests/test_accessibilitat.py` (solo el fichero `dades/regles.js` vacío que reciben las páginas), `tests/test_expedient_navegador.py` (solo la lista de páginas que reciben `AFEGITS`)
- **No debe modificar:** `motor_cedial/`, `disseny/` (ADR-004), `portal/serveix.py`, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `regles/` tal como la deja `T-025`; `portal/serveix.py` tal como lo deja `T-024`.
- `motor/expedient.js` (cómo las otras páginas eligen entre las carpetas del servidor y la pestaña).
- `tests/dom_minim.js` (lo que se puede ejecutar en las pruebas de páginas).

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Sin nombre de la persona revisora no se guarda ningún cambio | OKR-01.3 | `test_regles_correccio` |
| 2 | Aprobar, retirar la aprobación y comentar una regla crean un cambio md con la persona, la fecha, lo que ha hecho y la operación que lo reconstruye | HU-009, OKR-01.3 | `test_regles_correccio` |
| 3 | La corrección se reconstruye de la serie de cambios; un cambio ilegible o fuera de orden no se aplica y se avisa | RF-027 | `test_regles_correccio` |
| 4 | Si otra persona ha guardado antes el mismo número, la página recoge los cambios nuevos y guarda el suyo con el número siguiente | RF-027 | `test_regles_correccio` |
| 5 | El historial abre y descarga cada cambio, y recuperar un punto anterior es un cambio más, que no borra nada | OKR-01.3 | `test_regles_correccio` |
| 6 | La corrección se descarga en md (con los datos para volver a cargarla) y en pdf (un PDF válido con el mismo contenido), de ahora o de un punto anterior; un md descargado se vuelve a cargar como un cambio | KPI-05 | `test_regles_correccio` |
| 7 | Servida por otro servidor, la página guarda la serie en la pestaña | RF-027 | `test_regles_correccio` |
| 8 | Lo que escribe la página pasa las comprobaciones de accesibilidad y los textos se escapan | RNF-006 | `test_accessibilitat`, `test_regles_correccio` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] Ningún texto escrito por una persona revisora llega a la página como HTML.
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
| 2026-12-15 | [`T-026_20261215-1940.md`](../../docs/logs/T-026_20261215-1940.md) | Implementada con test primero: 21 pruebas en rojo (b5a49f6) y en verde (1f8b8a1); batería completa en verde (596). Puerta completa pendiente, con T-027. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
