---
id: T-014
fase: incremento
incremento: "01"
tipo: correccion
titulo: "El motor se carga en el navegador cuando el servicio pide contraseña"
controles: [CT-69]
depende_de: [T-I01-04]
requisitos: [RF-026, RF-028, CA-026, CA-028]
origen: proyecto
peticion: P-001
---

# T-014 — El motor se carga en el navegador cuando el servicio pide contraseña

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** aviso del log de `T-F06-06` ([`docs/logs/T-F06-06_20261214-2347.md`](../../docs/logs/T-F06-06_20261214-2347.md)), confirmado en un navegador real contra un servicio local con contraseña: la página del expediente muestra «El motor s’ha aturat: No s’ha pogut llegir paquet.json (401).». Es una tarea de corrección: el primer test reproduce el defecto.

## Objetivo
Con usuario y contraseña activados (`CEDIAL_USUARI`, `CEDIAL_CONTRASENYA`), el servidor responde `401` a toda petición que no lleve la credencial. El hilo del motor pide sus ficheros con `credentials: 'omit'` (`motor/treballador.mjs`) y la página del expediente pide así las entradas del expediente sintético (`motor/index.html`): el navegador no envía la credencial y el motor no se carga. En el entorno de validación con contraseña, nadie podría evaluar ningún módulo (KPI-01). Las peticiones al propio sitio pasan a `credentials: 'same-origin'`, como ya hacen `motor/expedient.js` y `motor/pont.js`.

## Cuándo se ejecuta
En cuanto se pueda: bloquea el despliegue con contraseña y la UAT.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `motor/treballador.mjs`, `motor/index.html`, `tests/test_motor_navegador.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/logs/T-F06-06_20261214-2347.md` (aviso) y `docs/generada/informe_uat.md` (precondiciones)
- `portal/serveix.py` (autenticación: todo pide la credencial salvo `/salut`)
- Código: `motor/treballador.mjs`, `motor/index.html`, `motor/expedient.js`, `motor/pont.js`

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | Ninguna petición de las páginas y del hilo del motor al propio sitio se hace sin credencial (`credentials: 'omit'`): todas usan `same-origin` o el valor por defecto | Aviso de `T-F06-06` | `tests/test_motor_navegador.py`: `test_no_request_to_the_site_leaves_the_password_behind` |
| 2 | El hilo del motor pide sus ficheros con `credentials: 'same-origin'` y solo al propio sitio | Aviso de `T-F06-06` | `test_the_engine_thread_asks_for_its_files_with_the_password_of_the_page` |
| 3 | Con un servicio local con contraseña, la página del expediente carga el motor en un navegador real («Motor a punt.») | Aviso de `T-F06-06` | Comprobación manual en el navegador del entorno de desarrollo, antes y después, con su resultado en el log (no hay navegador en la batería) |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] El defecto queda corregido con su test en rojo antes.
- [ ] La comprobación en un navegador real, con contraseña, se ha hecho antes (falla) y después (carga), y el log lo recoge.
- [ ] Sin contraseña el motor se sigue cargando: las pruebas del motor en el navegador siguen pasando.
- [ ] Las peticiones siguen limitadas al propio sitio.
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

**Cambio sensible** (autenticación: cómo pide sus ficheros el motor cuando el servicio pide contraseña): necesita además la revisión de otra persona (Estándar §7.6; `AGENTS.md` §4). Hoy no hay una segunda persona (riesgo R-010, Q-018).

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-014_20261215-0023.md`](../../docs/logs/T-014_20261215-0023.md) | Corregido el defecto bloqueante: con contraseña el motor no se cargaba (401). Rojo 8ee2b73, verde 5d5d973. Comprobado en navegador real antes (Motor aturat) y después (Motor a punt, 19 módulos evaluados). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
