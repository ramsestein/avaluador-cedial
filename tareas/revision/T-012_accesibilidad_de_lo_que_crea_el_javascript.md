---
id: T-012
fase: incremento
incremento: "01"
tipo: correccion
titulo: "Accesibilidad de los controles que crea el JavaScript de las páginas"
controles: [CT-39]
depende_de: [T-I01-04, T-006]
requisitos: [RNF-006]
origen: auditoria
peticion: P-001
---

# T-012 — Accesibilidad de los controles que crea el JavaScript de las páginas

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** incumplimiento conocido que dejó escrito el log de `T-006` ([`docs/logs/T-006_20261214-2315.md`](../../docs/logs/T-006_20261214-2315.md) §7) y preguntas `Q-059` y `Q-060`. Es una tarea de corrección: el primer test reproduce el defecto.

## Objetivo
Las pruebas de accesibilidad de `T-006` solo leen el HTML que se publica. La mayoría de los controles del formulario y del revisor los escribe el JavaScript de la página, y ahí hay al menos un incumplimiento de RNF-006: cada pregunta de texto libre del formulario crea un `textarea` sin nombre accesible, y los grupos de opciones no tienen nombre de grupo. Esta tarea extiende las mismas comprobaciones a lo que crea el JavaScript (ejecutándolo con Node y un DOM mínimo, sin bibliotecas nuevas, como ya hacen otras pruebas del proyecto) y corrige lo que encuentren.

## Cuándo se ejecuta
Después de `T-006`: amplía su fichero de pruebas.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-006.

## Alcance
- **Puede modificar:** `tests/test_accessibilitat.py`, `formulari/index.html`, `revisor/index.html`, `motor/index.html`, `motor/pont.js`, `pipeline/index.html`, `demo/index.html`, y un fichero de apoyo nuevo en `tests/` si el DOM mínimo lo necesita
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/logs/T-006_20261214-2315.md` (§«Qué tienes que revisar» y §7) y `docs/PREGUNTAS.md` (`Q-059`, `Q-060`, `Q-061`)
- `docs/RESUMEN_PROYECTO.md` (RNF-006) y `docs/specs/incrementos/I01/diseno_tecnico.md` §5.6
- Código: `tests/test_accessibilitat.py`, `formulari/index.html`, `revisor/index.html`, `motor/pont.js`; como ejemplo de DOM mínimo con Node, `tests/test_revisor_antecedents.py` y `tests/test_expedient_navegador.py`

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | Cada campo de formulario que crea el JavaScript del formulario tiene nombre accesible (el `textarea` de las preguntas de texto libre) | `Q-059` | `tests/test_accessibilitat.py`: `test_every_control_the_form_script_writes_has_an_accessible_name` |
| 2 | Cada grupo de opciones que crea el formulario tiene nombre de grupo (`fieldset` con `legend`, o `role="group"` o `radiogroup` con `aria-labelledby`) | `Q-059` | `test_every_group_of_options_the_form_script_writes_has_a_name` |
| 3 | Los controles, botones, enlaces e imágenes que crea el JavaScript del revisor cumplen las mismas reglas que el HTML publicado | `Q-060` | `test_every_control_the_reviewer_script_writes_has_an_accessible_name` |
| 4 | La detección funciona sobre HTML creado por un script: una página mínima cuyo script escribe un campo sin nombre da un incumplimiento | `Q-060` | `test_a_control_written_by_a_script_without_a_name_is_detected` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] El incumplimiento descrito en `Q-059` queda corregido con su test en rojo antes.
- [ ] Las pruebas de `T-006` siguen pasando sin cambiar sus expectativas.
- [ ] No se añade ninguna biblioteca: las pruebas usan la biblioteca estándar y Node, como el resto de la batería.
- [ ] El contorno del foco (`Q-061`) no se toca: es una decisión de identidad pendiente de respuesta.
- [ ] Lo que el DOM mínimo no llega a ejecutar se declara en el log como no cubierto, sin darlo por bueno.
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

**Cambio sensible** (registros y datos del expediente): necesita además la revisión de otra persona (Estándar §7.6; `AGENTS.md` §4). Hoy no hay una segunda persona (riesgo R-010, Q-018).

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-012_20261214-2359.md`](../../docs/logs/T-012_20261214-2359.md) | Pruebas de accesibilidad sobre lo que escribe el JavaScript (DOM mínimo con Node). Rojo 916ce60 (51 campos y 64 grupos sin nombre), verde 7f20de0 (23 de 23). Revisor sin incumplimientos. No cubre lo que se escribe cuando el motor responde. Preguntas Q-080…Q-083. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
