---
id: T-019
fase: incremento
incremento: "01"
tipo: correccion
titulo: "«Desa supervisió» guarda la revisión en las carpetas del expediente"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RF-022, RF-027, CA-027, USR-010]
origen: proyecto
peticion: P-002
---

# T-019 — «Desa supervisió» guarda la revisión en las carpetas del expediente

**Petición que la origina:** [`P-002`](../../docs/peticiones/P-002_20261215-0501.md) — «Corrige el botón Desa supervisió y el pipeline. No pondremos contraseña ni disco persistente.»

**Origen:** la comprobación del entorno desplegado (`P-002` §3). En la aplicación servida con las carpetas del expediente, «Desa supervisió» del revisor no guarda nada en el servidor: descarga `registre-supervisio.json` (`revisor/index.html:409`).
- **Contradice RF-027:** «sin descargar ni cargar ficheros entre páginas».
- **Confunde a quien valida:** el botón dice «Desa» y abre un diálogo de descarga, aunque la revisión en curso ya se guarda sola en la carpeta `revisio` (`motor/pont.js:403-413`).
- **Los avisos del puente mandan al mismo botón:** los de `motor/pont.js:230` y `:353` dicen que se use «Desa supervisió» para conservar la revisión.

## Objetivo
En el sitio con el motor y las carpetas del servidor:
- **«Desa supervisió»** guarda en ese momento la revisión en curso en la carpeta `revisio` y dice cuándo ya está en el servidor, o por qué no se ha podido guardar.
- **Descargar el registro** sigue siendo posible con un botón aparte, «Exporta el registre de supervisió», como los demás botones de exportación.
- **Los avisos del puente** nombran el botón que de verdad conserva una copia.

Sin las carpetas (el expediente en la pestaña) y en la página del repositorio, el botón sigue descargando el registro: allí es la única forma de conservarlo.

## Cuándo se ejecuta
Antes de la auditoría del incremento (`T-I01-09`) y de la revisión final (`T-F11-02`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `motor/pont.js`, `tests/test_expedient_navegador.py`
- **No debe modificar:** `revisor/index.html` (la página del repositorio se abre sola y conserva su descarga), `motor_cedial/` (ADR-004), `portal/serveix.py`, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `revisor/index.html:27-36`, `:409` (el botón y el mensaje `out`).
- `motor/pont.js` (`revisor`, `desaRevisio`).
- `motor/expedient.js` (`sessio`, `desat`).
- `tests/test_expedient_navegador.py` (`PONT`, `PontTests`, `LlocEnllacatTests.test_the_bridge_uses_only_what_the_pages_expose`).
- RF-027 y CA-027.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | Con las carpetas, «Desa supervisió» guarda la revisión en curso en `revisio/revisio.json` y no descarga nada. Dice «Desant…» y después que ya está en el servidor, o el motivo si no se ha guardado | RF-027 | `PontTests`, prueba nueva |
| 2 | Con las carpetas, «Exporta el registre de supervisió» descarga el registro, como hacía antes «Desa supervisió» | RF-022 | la misma prueba |
| 3 | Sin revisión cargada, «Desa supervisió» lo dice y no envía nada | RF-027 | la misma prueba |
| 4 | En la pestaña, «Desa supervisió» sigue descargando el registro y no aparece el botón de exportar. El aviso que pregunta antes de sustituir la revisión nombra el botón que conserva una copia en cada caso | RF-022 | `PontTests`, prueba nueva |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] Las pruebas nuevas fallan antes de la corrección porque el botón descarga el registro y no envía nada al servidor, y pasan después.
- [ ] Las pruebas del puente que ya había siguen en verde.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest tests.test_expedient_navegador
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-019_20261215-0510.md`](../../docs/logs/T-019_20261215-0510.md) | Propuesta: cumple. Con las carpetas, «Desa supervisió» guarda la revisión en el servidor; exportar descarga el registro (rojo c6f24c4 → verde 34b7af2). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
