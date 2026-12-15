---
id: T-024
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "El servidor guarda cada cambio de la corrección de las reglas en un md que no se sobrescribe"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [HU-009, USR-010, OKR-01.3, RN-014, RF-027]
origen: proyecto
peticion: P-005
---

# T-024 — El servidor guarda cada cambio de la corrección de las reglas en un md que no se sobrescribe

**Petición que la origina:** [`P-005`](../../docs/peticiones/P-005_20261215-1835.md) — «cada cambio de esto debe guardarse como un md que incluya lo que ha hecho el abogado revisor para poder rescatarlo desde la plataforma».

**Origen:** el servidor solo guarda los ficheros de una lista cerrada de nombres (`portal/serveix.py:111-115` @ `6210268`, RN-014, ADR-006). Un fichero con el mismo nombre se sobrescribe y gana la última escritura. La corrección de las reglas necesita un fichero por cambio que no se pierda al guardar el siguiente.

## Objetivo
La carpeta `regles/` del servidor guarda una serie numerada de cambios, `canvi-0001.md`, `canvi-0002.md`… Cada cambio se añade al final y no se puede sobrescribir ni quitar. La página de reglas recibe toda la serie al abrirse. Vaciar el expediente no la toca. La propuesta de diseño es [`ADR-011`](../../docs/specs/adr/ADR-011_serie_de_cambios_de_la_correccion_de_las_reglas.md).

## Cuándo se ejecuta
En cuanto se registra `P-005`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `portal/serveix.py`, `portal/construeix.py` (solo el fichero vacío `dades/regles.js` del sitio), `portal/README.md`, `tests/test_regles_servidor.py` (nuevo), `tests/test_desplegament.py` (solo las dos aserciones que enumeran las carpetas de datos, que ahora tienen también `regles/`), `tests/test_motor_navegador.py` (solo la lista de ficheros que añade la construcción con motor, que ahora incluye `dades/regles.js`), `docs/specs/adr/ADR-011_serie_de_cambios_de_la_correccion_de_las_reglas.md` (nuevo, propuesto)
- **No debe modificar:** `motor_cedial/` (ADR-004), `portal/copia.py`, la lista `CARPETES`, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `portal/serveix.py:98-116` (carpetas y lista cerrada), `:548-688` (`Magatzem`), `:1026-1159` (`respon`, `carpetes`, `rebuig`, `canvia`).
- `portal/auditoria.py` (cómo se anota cada escritura).
- `docs/specs/adr/ADR-006_expediente_en_carpetas_compartidas.md`.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | `PUT /dades/regles/canvi-NNNN.md` guarda el cambio si `NNNN` es el siguiente de la serie, y `GET` lo devuelve tal cual | RN-014, HU-009 | `test_regles_servidor` |
| 2 | Un número que ya existe o que deja un hueco responde `409` (`DAD-409`) y no escribe nada | RN-014 | `test_regles_servidor` |
| 3 | `DELETE` de un cambio responde `405` (`DAD-405`); vaciar el expediente (`DELETE /dades/`) no toca la serie | OKR-01.3 | `test_regles_servidor` |
| 4 | `GET /dades/regles.js` deja en `window.CEDIAL_CANVIS_REGLES` todos los cambios, en orden | RF-027 | `test_regles_servidor` |
| 5 | Un nombre fuera del patrón (`canvi-0000.md`, `canvi-1.md`, otra extensión, otra carpeta) responde `404`, y los límites de tamaño y UTF-8 son los de los demás ficheros | RN-014 | `test_regles_servidor` |
| 6 | Cada cambio guardado o rechazado queda en la auditoría, como los demás ficheros | RF-029 | `test_regles_servidor` |
| 7 | El sitio con motor lleva un `dades/regles.js` que no define nada, para cuando lo sirve otro servidor | RF-024 | `test_regles_servidor` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] Ningún fichero de la lista cerrada cambia de comportamiento: las pruebas del servidor, de la auditoría, de los límites y de la copia siguen en verde.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p test_regles_servidor.py
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-024_20261215-1925.md`](../../docs/logs/T-024_20261215-1925.md) | PENDING propuesto para CT-30: rojo → verde en el log §5.1; puerta completa en verde sobre c1a0274 |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
