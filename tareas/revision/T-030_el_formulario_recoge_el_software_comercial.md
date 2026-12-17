---
id: T-030
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "El formulario recoge el software comercial como en la rama del equipo, con la integración web de `main`"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RF-021, RF-027, RNF-006]
origen: proyecto
peticion: P-006
---

# T-030 — El formulario recoge el software comercial como en la rama del equipo, con la integración web de `main`

**Petición que la origina:** [`P-006`](../../docs/peticiones/P-006_20261217-1246.md) — «quiero modificar el main para darle coherencia e igualdad con el zip, añadir lo que falte y cambiar lo que esté mal en cada uno de los apartados que decidimos en el main actual».

**Origen:** La rama del equipo amplió el formulario (de 452 a 1364 líneas): tipo de software y de petición comercial, Anexo I y Anexo III, EUDAMED, agentes económicos, más información del software y documentos. `main` le había añadido la identidad del Clínic, el envío al revisor por las carpetas, la accesibilidad y varias correcciones.

## Objetivo
- El formulario hace las preguntas y exporta los campos de la rama del equipo.
- Conserva lo que `main` le añadió: barra de identidad y `marca/clinic.css`, enlace a la portada, envío al revisor por las carpetas, accesibilidad (RNF-006), fecha local y respuestas sin valor por defecto.
- No carga la tipografía Cadiz CB ni ningún fichero de `assets/fonts/`.

## Cuándo se ejecuta
Cuando `T-I01-04` está en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-I01-04.

## Alcance
- **Puede modificar:** `formulari/index.html`, `formulari/README.md`, las pruebas del formulario (`tests/test_formulari*.py`, `tests/test_portal.py`)
- **Ampliado durante la ejecución:** `tests/dom_minim.js` (solo `getClientRects`, que el formulario del equipo usa), `tests/formulari_al_dom.py` (el formulario entero en el DOM mínimo, para sus pruebas) y `exemples/formulari-peticionari-complet-sintetic.json` (solo `tipus_software`: sin él, el formulario del equipo no entrega las respuestas de la vía reguladora)
- **No debe modificar:** `motor_cedial/`, `disseny/`, `revisor/`, `portal/` salvo `PUBLICAT` si hace falta, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `formulari/index.html` de `main` y de la rama del equipo, y su diferencia con `94bed4d`.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | El formulario pregunta el tipo de software y, si es comercial, el tipo de petición, la vía (Anexo I, Anexo III o bajo riesgo), EUDAMED y los agentes económicos | RF-021 | `test_formulari_comercial` (DOM simulado) |
| 2 | Lo exportado y lo enviado al revisor lleva esos campos con los nombres de la rama del equipo | RF-027 | `test_formulari_comercial` |
| 3 | La página no pide ninguna tipografía ni fichero fuera del sitio y conserva la barra de identidad | RNF-006 | `test_portal` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las preguntas y los campos exportados coinciden con los de la rama del equipo.
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p "test_formulari*.py"
python -m unittest discover -s tests -p "test_portal.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-17 | [`T-030_20261217-1316.md`](../../docs/logs/T-030_20261217-1316.md) | Implementada con test primero: rojo 0ba11b5 → verde d583e29; batería completa en verde al final de P-006 (682 pruebas sobre e9dd31e). Puerta de calidad pendiente del CI. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
