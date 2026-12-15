---
id: T-022
fase: incremento
incremento: "01"
tipo: correccion
titulo: "Las pruebas del registro esperan la línea de cada petición antes de hacer la siguiente"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RNF-009]
origen: proyecto
peticion: P-003
---

# T-022 — Las pruebas del registro esperan la línea de cada petición antes de hacer la siguiente

**Petición que la origina:** [`P-003`](../../docs/peticiones/P-003_20261215-1142.md) — el registro de Sliplane del despliegue de `main` @ `79baaa4`, que falló en la batería.

**Origen:** en la construcción de Sliplane falló `test_observabilitat.RegistreTests.test_the_trace_id_is_the_one_of_the_proxy_or_a_new_one`. Las dos líneas del registro estaban en el orden contrario al de las peticiones (`P-003` §2).
- **El servidor** escribe la línea de cada petición en el hilo que la atiende, después de responder (`portal/serveix.py:880-905`, `Servidor` es un `ThreadingHTTPServer`, `:1161`).
- **El ayudante `demana`** (`tests/test_observabilitat.py:72-86`) vuelve en cuanto tiene la respuesta. La petición siguiente puede escribir su línea antes que la anterior.
- **Las pruebas que dependen del orden de las líneas**, o de que la primera sea la de la primera petición, fallan entonces de vez en cuando. En el equipo del agente no había fallado nunca; en Sliplane, sí.

## Objetivo
Que las pruebas de `tests/test_observabilitat.py` no dependan de qué hilo del servidor escribe primero. Cada petición de prueba vuelve cuando su línea ya está en el registro, así que el orden del registro es el de las peticiones.

## Cuándo se ejecuta
En cuanto se registra `P-003`: sin ella, ningún despliegue de `main` pasa con seguridad la batería de Sliplane.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `tests/test_observabilitat.py`
- **No debe modificar:** `portal/serveix.py` (el servidor no promete un orden entre peticiones atendidas en hilos distintos, y no hace falta), `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `tests/test_observabilitat.py` (`RegistreTests`: `setUpClass`, `demana`, `linies` y las pruebas que comparan el orden).
- `portal/serveix.py:320-340` (`Registre.escriu`), `:855-905` (dónde se escribe la línea de cada petición), `:1161-1162`.
- `tests/test_auditoria.py:55-66` (otra prueba que lee el registro, sin depender del orden).

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Una petición de prueba vuelve cuando su línea ya está en el registro, aunque el servidor tarde en escribirla | RNF-009 | `RegistreTests`, prueba nueva |
| 2 | Las pruebas que comparan el orden de las líneas siguen en verde | RNF-009 | las de `RegistreTests` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] La prueba nueva falla antes de la corrección porque `demana` vuelve sin la línea en el registro, y pasa después.
- [ ] Las pruebas de `tests/test_observabilitat.py` pasan también cuando el servidor tarda en escribir el registro.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p test_observabilitat.py
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-022_20261215-1150.md`](../../docs/logs/T-022_20261215-1150.md) | Propuesta: cumple. demana espera la línea de su petición; el fallo de Sliplane se reproduce con líneas retrasadas y desaparece (rojo ad2810a → verde 082b4ed). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
