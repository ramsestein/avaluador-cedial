---
id: T-031
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "El revisor revisa el software comercial y exporta la entrada M19 como en la rama del equipo, con la integración web de `main`"
controles: [CT-30]
depende_de: [T-028, T-030]
requisitos: [RF-022, RF-026, RF-027]
origen: proyecto
peticion: P-006
---

# T-031 — El revisor revisa el software comercial y exporta la entrada M19 como en la rama del equipo, con la integración web de `main`

**Petición que la origina:** [`P-006`](../../docs/peticiones/P-006_20261217-1246.md) — «quiero modificar el main para darle coherencia e igualdad con el zip, añadir lo que falte y cambiar lo que esté mal en cada uno de los apartados que decidimos en el main actual».

**Origen:** La rama del equipo amplió el revisor (de 376 a 1972 líneas): ruta de software comercial, revisión comercial (`revisio_comercial`) con sus validaciones, actores de la Ley de IA, evidencias creadas a partir de los documentos con su fichero, borrador en `sessionStorage` (`esborrany-sessio.js`) y exportación de la entrada M19. `main` le había añadido la identidad, el montaje de las entradas M06 (`antecedents.js`, `objectes-m06.js`), «Desa supervisió» en las carpetas, el escape de valores y la accesibilidad.

## Objetivo
- El revisor hace la revisión comercial y exporta la entrada M19 como la rama del equipo; su prueba (`tests/test_revisor_comercial.cjs`) pasa sin cambios.
- Conserva lo que `main` le añadió y lleva la entrada M19 al expediente por las carpetas, como las demás.
- Las páginas locales de revisión de reglas del equipo (`revisor/regles.html`, `revisor/regles-m00-m18.html`) se guardan en el repositorio sin la tipografía y no se publican: la revisión de las reglas publicada es `regles/` (`T-033`).

## Cuándo se ejecuta
Cuando `T-028`, `T-030` están en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-028, T-030.

## Alcance
- **Puede modificar:** `revisor/index.html`, `revisor/actors-rols.js`, `revisor/esborrany-sessio.js`, `revisor/identitat-m06.js`, `revisor/README.md`, `revisor/regles.html`, `revisor/regles-m00-m18.html`, motor/pont.js (solo lo que lleva la entrada M19 a las carpetas), `tests/test_revisor_comercial.cjs`, tests/test_revisor_comercial.py (nuevo: la ejecuta con node), las pruebas del revisor de `main`
- **Ampliado durante la ejecución:** `motor/expedient.js` (solo `entradaM05`: el sitio evalúa la entrada M05 que exporta el revisor, con los pendientes, como en la rama del equipo), `motor/pont.js` (también para reconocer una revisión comercial cargada y comparar la unidad de M05 por sus seis campos de motor), y en las pruebas del revisor de `main` (`tests/test_revisor_antecedents.py`, `tests/test_revisor_objectes_m06.py`) solo su DOM de prueba: las filas de evidencia del equipo, `document.body` y la fila vacía inicial
- **No debe modificar:** `motor_cedial/`, `disseny/`, `formulari/`, `portal/` salvo `PUBLICAT` si hace falta, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `revisor/` de `main` y de la rama del equipo, y su diferencia con `94bed4d`.
- `motor_cedial/contracte-m19.md` (`T-028`).

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | La prueba de la rama del equipo pasa con node desde la batería | RF-022 | `test_revisor_comercial` |
| 2 | El revisor exporta una entrada M19 que el motor acepta | RF-026 | `test_revisor_comercial` y `test_m19` |
| 3 | «Desa supervisió» guarda también la revisión comercial en las carpetas (la llegada de la entrada M19 a `M19/entrada.json` pasa a `T-032`, que crea la carpeta `M19/`) | RF-027 | `test_expedient_navegador` |
| 4 | El montaje de M06, el escape de valores y la identidad siguen como en `main` | RF-022 | pruebas del revisor de `main` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] `tests/test_revisor_comercial.cjs` es idéntico al de la rama del equipo y pasa.
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
node tests/test_revisor_comercial.cjs
python -m unittest discover -s tests -p "test_revisor*.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-17 | [`T-031_20261217-1339.md`](../../docs/logs/T-031_20261217-1339.md) | Implementada con test primero: rojo 74f0754 → verde f545510; el comportamiento 3 pasa a T-032; batería completa en verde al final de P-006 (682 pruebas sobre e9dd31e). Puerta de calidad pendiente del CI. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
