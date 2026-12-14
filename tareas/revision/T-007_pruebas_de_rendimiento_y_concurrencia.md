---
id: T-007
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Pruebas de rendimiento, carga, estrés y concurrencia"
controles: [CT-38]
depende_de: [T-I01-04, T-003]
requisitos: [RNF-001, RNF-003, RNF-010, KPI-04]
origen: proyecto
peticion: P-001
---

# T-007 — Pruebas de rendimiento, carga, estrés y concurrencia

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
Un guion, `tests/performance/carrega.py`, mide el servidor con 20 y con 100 clientes a la vez, comprueba que las escrituras concurrentes no dejan ficheros a medias y mide el tiempo de cada módulo por línea de órdenes y del expediente completo con el intérprete del navegador, contra los umbrales de RNF-001, RNF-003 y KPI-04.

## Cuándo se ejecuta
Después de `T-003` (necesita arrancar el servidor con el límite de escrituras desactivado) y de `T-I01-04`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-003.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `tests/performance/carrega.py` (nuevo; la carpeta no es un paquete y el fichero no se llama `test_*.py`: queda fuera de la batería y del despliegue), `tests/servidor_de_prova.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (§3.2 volumen; RNF-001, RNF-003, RNF-010; KPI-04)
- `docs/specs/incrementos/I01/diseno_tecnico.md` §5.7
- `docs/specs/estrategia_testing.md` §3 y §10; ADR-002
- Código: `portal/serveix.py`, `tests/test_motor_navegador.py` (cómo se ejecuta el intérprete bajo `node`), `portal/expedient_demo.py`

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | Carga: 20 clientes a la vez sobre la página principal, el estado del expediente y escrituras; informa de p50, p95, máximo y errores; umbral p95 ≤ 500 ms y 0 errores | — (RNF-001, RNF-003) | Escenario `carrega` de `tests/performance/carrega.py` |
| 2 | Estrés: 100 clientes a la vez; informa de p95 y errores, y comprueba que `/salut` responde al acabar | — (RNF-003; sin umbral en el resumen) | Escenario `estres` |
| 3 | Concurrencia: 20 clientes escriben el mismo fichero con contenidos distintos mientras otros lo leen; cada lectura devuelve un contenido entero y el fichero final es exactamente uno de ellos | — (RNF-010) | Escenario `concurrencia` |
| 4 | Motor por línea de órdenes: cada módulo del expediente sintético en ≤ 5 s | — (RNF-001) | Escenario `motor` |
| 5 | Expediente completo con el intérprete real bajo `node`, con el motor ya cargado, en ≤ 120 s | — (KPI-04; aproximación, no es un navegador) | Escenario `expedient` |
| 6 | Escribe una tabla y un informe JSON con la máquina, la versión de Python y la fecha; termina con 1 si se incumple un umbral | — (RNF-001) | Ejecución completa del guion |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

En esta tarea el rojo de cada escenario se obtiene ejecutándolo antes de escribir su medición (falla porque el escenario no existe) y, para la concurrencia, contra una escritura deliberadamente no atómica en un servidor de prueba, para demostrar que el escenario detecta un fichero a medias.

## Criterios de aceptación
- [ ] El guion se ejecuta con `python tests/performance/carrega.py` sin instalar nada y deja el informe en `_qualitat/`.
- [ ] `python -m unittest discover -s tests` no lo ejecuta (el despliegue no puede depender de tiempos).
- [ ] El log recoge la primera medida real de cada umbral y en qué máquina se hizo; un umbral incumplido no se oculta: se registra como defecto.
- [ ] El informe de rendimiento del producto es de `T-F06-04`, que reutiliza este guion.
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
python tests/performance/carrega.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-007_20261214-2332.md`](../../docs/logs/T-007_20261214-2332.md) | Herramienta de medida tests/performance/carrega.py. Rojo 22e91a9 (no mide nada, salida 2), verde b70896c (13 veredictos COMPLEIX en local: p95 227,5 ms con 20 clientes, 0 errores; peor módulo 0,245 s). Medido en local, no en el entorno desplegado. Hallazgos: cola de escucha de 5 y 76 escrituras por evaluación. Preguntas Q-068…Q-071. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
