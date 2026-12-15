---
id: T-017
fase: incremento
incremento: "01"
tipo: correccion
titulo: "El expediente de ejemplo no se llama demostración"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RF-024, CA-024]
origen: proyecto
peticion: P-001
---

# T-017 — El expediente de ejemplo no se llama demostración

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** la repetición acotada de la auditoría de tests (`docs/auditorias/T-F06-07.md`, hallazgo N-13). La prueba de `T-016` no busca «demostració», que `AGENTS.md` §17 también excluye («las páginas no se presentan como prototipo, maqueta ni demostración»). Lo que publica la página del expediente de ejemplo todavía lo dice en dos sitios:
- el caso sintético (`portal/expedient_demo.py:40`, «Memòria tècnica fictícia del cas de demostració», y `:102`, «Hipòtesi del cas sintètic de demostració.»), que llega a los `entrada.json` y `resultat.json` publicados en `demo/` y enlazados desde la página (`demo/index.html:136`);
- el aviso que la página muestra cuando la copia no está construida (`demo/index.html:72-73`).

La página ya se titula «Expedient d’exemple» (`demo/index.html:7`, `:66`).

## Objetivo
Que nada de lo que publica la página del expediente de ejemplo lo llame «demostració». No cambian lo que escribe el motor (ADR-004), el identificador del expediente (`EXP-DEMO-2026-001`) ni la ruta `/demo/`: cambiarlos toca rutas, pruebas y documentos, y es una decisión del responsable que se le pregunta aparte.

## Cuándo se ejecuta
Antes de la auditoría del incremento (`T-I01-09`) y de la revisión final (`T-F11-02`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `portal/expedient_demo.py` (solo los textos del caso y su docstring), `demo/index.html` (solo el aviso de `:72-73`), `tests/test_portal.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), lo que escribe el motor, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `portal/expedient_demo.py` (`EVIDENCIES`, `FETS`), `demo/index.html:66-75`, `:136`, `tests/test_portal.py` (`PortalTests`), `AGENTS.md` §17, `Q-101`, `docs/auditorias/T-F06-07.md` (N-13)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | Ni la página del expediente de ejemplo ni los ficheros que publica en `demo/` (`dades.js`, y `entrada.json`, `resultat.json` e `informe.md` de cada módulo) dicen «demostració» | N-13 de `T-F06-07` | `tests/test_portal.py`, prueba nueva en `PortalTests` sobre el lugar construido |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] La prueba nueva falla antes de la corrección por «demostració» en `demo/index.html` y en los ficheros del caso, y pasa después.
- [ ] El estado y la conclusión de cada módulo no cambian (`test_demo_is_the_engine_output_for_the_19_modules` en verde).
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
| 2026-12-15 | [`T-017_20261215-0238.md`](../../docs/logs/T-017_20261215-0238.md) | El expediente de ejemplo ya no se llama demostración (N-13 de T-F06-07): rojo 3a86318 (25 fallos), verde ad6c3bd; motor sin cambios; puerta completa con el intérprete exigido: 547 pruebas OK, 95,0 %, código 0. CT-30 PENDING. Pregunta sobre EXP-DEMO y /demo/. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
