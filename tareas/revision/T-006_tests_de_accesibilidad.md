---
id: T-006
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Tests de accesibilidad y corrección de lo que encuentren"
controles: [CT-39]
depende_de: [T-I01-04]
requisitos: [RNF-006, RF-021, RF-022, RF-023, RF-024, RF-026]
origen: proyecto
peticion: P-001
---

# T-006 — Tests de accesibilidad y corrección de lo que encuentren

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
Un test automático comprueba, en todas las páginas que publica el sitio, el subconjunto de WCAG 2.1 AA que fija RNF-006 (idioma, título, texto alternativo, nombre accesible de los controles y contraste del texto de la paleta), y las páginas se corrigen hasta que no encuentra incumplimientos.

## Cuándo se ejecuta
Tras `T-I01-04`. No depende de las demás tareas del incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `tests/test_accessibilitat.py` (nuevo); las páginas que incumplan: `index.html`, `demo/`, `formulari/`, `revisor/`, `pipeline/`, `motor/index.html`, `portal/circuit-sense-motor.html`; `marca/clinic.css` solo para cambiar qué variable usa un texto, no el valor de un color de la identidad
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (RNF-006, RNF-007, R-009)
- `docs/specs/incrementos/I01/diseno_tecnico.md` §5.6
- `docs/specs/estrategia_testing.md` §3 y §10
- Código: `portal/construeix.py` (`PUBLICAT`, `MOTOR_PAGINA`), `marca/clinic.css`, las páginas

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | Cada página publicada declara su idioma en `<html lang>` | — (RNF-006; WCAG 3.1.1) | `tests/test_accessibilitat.py`: `test_every_page_says_its_language` |
| 2 | Cada página tiene un `<title>` no vacío | — (RNF-006; WCAG 2.4.2) | `test_every_page_has_a_title` |
| 3 | Cada imagen tiene texto alternativo | — (RNF-006; WCAG 1.1.1) | `test_every_image_has_a_text_alternative` |
| 4 | Cada campo de formulario tiene nombre accesible | — (RNF-006; WCAG 1.3.1, 4.1.2) | `test_every_form_control_has_an_accessible_name` |
| 5 | Cada botón y cada enlace tienen texto o nombre accesible | — (RNF-006; WCAG 4.1.2, 2.4.4) | `test_every_button_and_link_has_a_name` |
| 6 | Cada color de texto de la paleta da ≥ 4,5:1 sobre los fondos claros con los que se usa | — (RNF-006; WCAG 1.4.3) | `test_the_text_colours_of_the_palette_have_enough_contrast` |
| 7 | Ningún color que no llega a 4,5:1 se usa como color de texto | — (RNF-006; WCAG 1.4.3) | `test_no_low_contrast_colour_is_used_for_text` |
| 8 | El test recorre la lista de páginas del constructor: una página nueva queda cubierta sin tocarlo | — (RNF-006) | `test_the_pages_checked_are_the_ones_the_site_publishes` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

En esta tarea el rojo de cada comprobación es la lista de incumplimientos que encuentra en las páginas actuales. Si una comprobación no encuentra ninguno, se demuestra que detecta el fallo con una página de prueba mínima que lo contiene.

## Criterios de aceptación
- [ ] 0 incumplimientos del subconjunto en las páginas del sitio; contraste ≥ 4,5:1 en el texto de la paleta (RNF-006).
- [ ] Las correcciones no cambian la disposición de las páginas, los colores de la identidad ni la etiqueta «Regles pendents d’aprovació» junto al logotipo (R-001, R-009).
- [ ] El log dice cuántos incumplimientos encontró cada comprobación antes de corregir.
- [ ] El test usa solo la biblioteca estándar (el despliegue ejecuta la batería sin instalar nada).
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-006_20261214-2315.md`](../../docs/logs/T-006_20261214-2315.md) | 19 pruebas de accesibilidad sobre las páginas publicadas (RNF-006). Rojo a1461b6 (2 incumplimientos), verde c67b045. Siete de ocho comprobaciones pasaron a la primera. No cubre lo que crea el JavaScript: incumplimiento conocido en el formulario (Q-059, Q-060); contorno del foco (Q-061). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
