---
id: T-016
fase: incremento
incremento: "01"
tipo: correccion
titulo: "La página del expediente sintético no llama prototipo a la aplicación"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RF-024, CA-024]
origen: proyecto
peticion: P-001
---

# T-016 — La página del expediente sintético no llama prototipo a la aplicación

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** la limpieza `T-F05-01` lo dejó como decisión (`docs/generada/informe_limpieza.md:92`, pregunta `Q-101`) y el registro de defectos lo recoge como `DEF-131` (`docs/generada/registro_defectos.md`). La nota que el constructor pone a M14, M15 y M16 en la página del expediente sintético dice «aquesta versió del prototip no té cap paquet d’obligacions aprovat» (`portal/expedient_demo.py:46-49`, usada en `:76-78`, mostrada por `demo/index.html:142`). `AGENTS.md` §17 dice que las páginas no se presentan como prototipo, maqueta ni demostración; las reglas sí se marcan como pendientes de aprobación y el motor marca cada resultado como no aprobado. La prueba que lo vigila (`tests/test_portal.py:205-212`) solo mira los ficheros fuente de las páginas, no lo que genera el constructor, y por eso no lo detectó.

## Objetivo
Que la página del expediente sintético publicada no llame prototipo a la aplicación, sin tocar lo que escribe el motor («Prototip no aprovat», `prototip_no_aprovat`, versiones de paquete con «prototip»: ADR-004).

## Cuándo se ejecuta
Antes de la auditoría del incremento (`T-I01-09`) y de la revisión final (`T-F11-02`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `portal/expedient_demo.py` (solo el texto de la nota), `tests/test_portal.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), lo que escribe el motor, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `portal/expedient_demo.py` (`PENDENT_PAQUET`, `MODULS`, `executa`), `demo/index.html:142`, `tests/test_portal.py` (`PortalTests`), `AGENTS.md` §17, `Q-101`

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | Los textos que el constructor escribe para la página del expediente sintético (título, grupo, descripción y nota de cada módulo) no llaman prototipo, maqueta ni demostración a la aplicación | `Q-101`, `DEF-131` | `tests/test_portal.py`, prueba nueva en `PortalTests` sobre `demo/dades.js` construido |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] La prueba nueva falla antes de la corrección por el texto «prototip» de la nota, y pasa después.
- [ ] Lo que escribe el motor no cambia: los resultados del expediente sintético son los mismos (`test_demo_is_the_engine_output_for_the_19_modules` en verde).
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest tests.test_portal
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-016_20261215-0158.md`](../../docs/logs/T-016_20261215-0158.md) | La página del expediente sintético ya no llama prototipo a la aplicación (Q-101, DEF-131): rojo 908cf97 (3 fallos), verde a077c62; motor sin cambios; puerta completa con el intérprete exigido: 546 pruebas OK, 95,0 %, código 0. CT-30 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
