---
id: T-034
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Las guías del producto recogen M19, el dictamen preparado y la firma interna"
controles: [CT-30]
depende_de: [T-033]
requisitos: [RF-024, USR-010]
origen: proyecto
peticion: P-006
---

# T-034 — Las guías del producto recogen M19, el dictamen preparado y la firma interna

**Petición que la origina:** [`P-006`](../../docs/peticiones/P-006_20261217-1246.md) — «quiero modificar el main para darle coherencia e igualdad con el zip, añadir lo que falte y cambiar lo que esté mal en cada uno de los apartados que decidimos en el main actual».

**Origen:** `README.md`, `MANUAL-CEDIAL.md`, `GUIA-VALIDACIO.md` y las guías de cada carpeta describen M00–M18 y dicen que la aplicación no prepara dictámenes.

## Objetivo
- Las guías explican M19: a qué peticiones se aplica, sus estados, el dictamen preparado y la orientación, la firma interna y lo que no es (una firma electrónica cualificada o una decisión aprobada).
- Lo que dicen las guías coincide con el código, como exige `T-018`.

## Cuándo se ejecuta
Cuando `T-033` está en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-033.

## Alcance
- **Puede modificar:** `README.md`, `MANUAL-CEDIAL.md`, `GUIA-VALIDACIO.md`, `motor/README.md`, `portal/README.md`, `formulari/README.md`, pipeline/ (solo su guía), la prueba que vigila las guías (`T-018`)
- **No debe modificar:** el código, `docs/RESUMEN_PROYECTO.md` (lo cubre `Q-223`), `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- El código tal como lo dejan `T-028` … `T-033`.
- `motor_cedial/README.md` y `disseny/M19-revisio-comercial-ia/README.md`.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Las guías nombran M19, su firma interna y sus estados, y no dicen que la aplicación no prepare dictámenes | RF-024 | la prueba de las guías |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
