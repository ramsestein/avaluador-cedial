---
id: T-029
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "M16 0.4.0: las cláusulas internas de la rama del equipo sobre la versión de `main`"
controles: [CT-30]
depende_de: [T-028]
requisitos: [RF-017, RN-007, RF-025]
origen: proyecto
peticion: P-006
---

# T-029 — M16 0.4.0: las cláusulas internas de la rama del equipo sobre la versión de `main`

**Petición que la origina:** [`P-006`](../../docs/peticiones/P-006_20261217-1246.md) — «quiero modificar el main para darle coherencia e igualdad con el zip, añadir lo que falte y cambiar lo que esté mal en cada uno de los apartados que decidimos en el main actual».

**Origen:** Las dos líneas cambiaron M16 de forma incompatible. La rama del equipo (0.3.0) añade las cláusulas `M16-CI-001` (uso hospitalario) y `M16-CI-002` (registro del Anexo III), que lee de `resultats.revisio_comercial`, y sigue aceptando un `resultats.m15` escrito a mano. `main` (0.2.0) recalcula M15 desde `entrada_m15` con su huella y solo da por aprobadas la política y la plantilla registradas en la tabla bloqueada.

## Objetivo
- M16 0.4.0 hace las dos cosas: conserva la entrada `M16-2.0` y las comprobaciones de `main`, y añade las dos cláusulas y sus pendientes tal como los define la rama del equipo (`contracte-m16.md`, `P-M16-002`, `P-M16-003`).
- La tabla de decisión lleva las reglas `M16-R01` y `M16-R02` del equipo y los registros `politiques_aprovades` y `plantilles_aprovades` de `main`. El formulario M16 conserva los identificadores de pregunta del equipo (`M16-Q05`, `M16-Q06`); la pregunta de `main` sobre la entrada M15 pasa a `M16-Q07`.
- El informe muestra las condiciones internas como en la rama del equipo.
- El lock 0.2.0 se conserva en `motor_cedial/versions/0.2.0/`.

## Cuándo se ejecuta
Cuando `T-028` está en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-028.

## Alcance
- **Puede modificar:** `motor_cedial/m16.py`, `motor_cedial/contracte-m16.md`, `motor_cedial/paquet-m16.lock.json`, `motor_cedial/versions/0.2.0/paquet-m16.lock.json`, `disseny/M16-proposta-dictamen/`, `disseny/decisions/P-M16-001-proposta.md`, `disseny/decisions/P-M16-002-clausula-us-hospitalari.md`, `disseny/decisions/P-M16-003-registre-annex-iii.md`, `exemples/M16/proposta-pendent.json`, `tests/test_m16.py`, el expediente sintético y las pruebas que fijan huellas de M16
- **Ampliado durante la ejecución:** `revisor/guia-extraccio.js`, regenerado con `revisor/genera-guia.py --javascript` (la guía tiene una entrada por pregunta de los formularios de diseño)
- **No debe modificar:** el resto de `motor_cedial/`, las páginas, `portal/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- El paquete M16 de `main` y de la rama del equipo.
- `disseny/decisions/P-M16-002-clausula-us-hospitalari.md` y `P-M16-003-registre-annex-iii.md` de la rama del equipo.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Con `context_i_finalitat_alineats: si`, la propuesta lleva la cláusula `M16-CI-001`; con otro valor o sin dato, el pendiente `adequacio_us_hospitalari_confirmada` | RF-017 | `test_m16` |
| 2 | En la vía Anexo III, la propuesta lleva `M16-CI-002` y el pendiente según `registre_correspon_producte` (`si`, `no` u otro) | RF-017 | `test_m16` |
| 3 | Las comprobaciones de `main` siguen: M15 recalculado con huella, sin `resultats.m15`, aprobación solo si está registrada | RN-007 | `test_m16` |
| 4 | El paquete 0.4.0 incluye las dos decisiones nuevas y el lock de M15 | RF-025 | `test_m16` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las pruebas de las cláusulas de la rama del equipo pasan, adaptadas a la entrada `M16-2.0`.
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p "test_m16.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-17 | [`T-029_20261217-1307.md`](../../docs/logs/T-029_20261217-1307.md) | Implementada con test primero: rojo c5667cb → verde 4602b82, y a0f8f91 para la guía del revisor; batería completa en verde al final de P-006 (682 pruebas sobre e9dd31e). Puerta de calidad pendiente del CI. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
