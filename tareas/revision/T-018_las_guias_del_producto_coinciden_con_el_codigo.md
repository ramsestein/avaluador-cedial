---
id: T-018
fase: 11
tipo: documentacion
titulo: "Las guías del producto coinciden con el código"
controles: [CT-78]
depende_de: [T-F11-01]
requisitos: []
origen: proyecto
peticion: P-001
---

# T-018 — Las guías del producto coinciden con el código

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** la revisión final (`docs/generada/revision_final.md`, `T-F11-02`), incoherencias RF-13 a RF-17. Son solo de documentación y quedan fuera de lo que puede modificar `T-015` (`portal/README.md` y `GUIA-VALIDACIO.md`):
- RF-13: `MANUAL-CEDIAL.md` §9 «Com es podria desplegar» recomienda un uso local futuro y no dice dónde está el despliegue real (Sliplane, `portal/README.md` «Desplegar-la a Sliplane»).
- RF-14: la tabla de carpetas de `MANUAL-CEDIAL.md` §4 no tiene `portal/`, `revisor/`, `motor/`, `pipeline/`, `demo/`, `marca/`, `scripts/` ni la capa de Kodex, y `MANUAL-CEDIAL.md:334` habla de «les tres eines HTML».
- RF-15: `motor/README.md:98` dice «13,2 MB de Pyodide»; los cinco ficheros suman 13 530 536 bytes.
- RF-16: `disseny/README.md:7` dice «prototips executables M05–M18»; el motor tiene M00–M18.
- RF-17: `CEDIAL_USUARI` no puede contener «:» (`portal/serveix.py:698-699`) y ninguna guía lo dice.

## Objetivo
Que las guías del producto no contradigan el código ni omitan una condición que impide arrancar el servidor. Solo cambian frases y tablas de documentación; no cambia código, páginas ni pruebas.

## Cuándo se ejecuta
Antes de la auditoría de cierre (`T-F11-03`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F11-01.

## Alcance
- **Puede modificar:** `MANUAL-CEDIAL.md` (§4, la frase de `:334` y una frase al inicio del §9), `motor/README.md` (la cifra de `:98`), `disseny/README.md` (la frase de `:7`), `.env.example` (un comentario), `portal/README.md` (una frase en «Qui hi pot entrar»)
- **No debe modificar:** código (`portal/*.py`, páginas, `motor/*.js`, `motor/*.mjs`, `tests/`), `motor_cedial/` (ADR-004), los ficheros de `disseny/` que verifican los paquetes, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/generada/revision_final.md` (RF-13 a RF-17), `portal/serveix.py:690-700`, `portal/pyodide.lock.json`, `README.md` («Què hi ha a cada carpeta»), `portal/README.md:70-127`, `AGENTS.md` §2 y §17

## Comportamientos a implementar
No aplica: documentación. No se añaden pruebas: ninguna prueba lee estas guías (`git grep` sobre `tests/`), y `disseny/README.md` no está en ningún lock ni lo copia `portal/construeix.py` (`docs/generada/revision_final.md`, RF-16).

## Criterios de aceptación
- [ ] RF-13 a RF-17 de `docs/generada/revision_final.md` quedan resueltas, cada una con su cita en el log.
- [ ] Ninguna huella cambia: `python scripts/qualitat.py motor` en verde y la batería completa en verde.
- [ ] Los enlaces relativos de los ficheros modificados apuntan a ficheros que existen.

## Validaciones obligatorias
```text
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-018_20261215-0316.md`](../../docs/logs/T-018_20261215-0316.md) | RF-13 a RF-17 de la revisión final resueltas (manual §4, §7 y §9, peso de Pyodide, M00–M18, usuario sin «:»); solo guías; batería 547 OK y puerta en verde en clon limpio. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
