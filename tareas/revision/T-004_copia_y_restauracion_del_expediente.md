---
id: T-004
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Copia y restauración del expediente (portal/copia.py)"
controles: [CT-67]
depende_de: [T-I01-04, T-003]
requisitos: [RF-030, RNF-011, RN-014, CA-030]
origen: proyecto
peticion: P-001
---

# T-004 — Copia y restauración del expediente (portal/copia.py)

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
Una orden, `python portal/copia.py`, guarda todas las carpetas del expediente en un zip con un manifiesto de huellas (`desa`), lo comprueba (`comprova`) y lo restaura dejando las carpetas exactamente como dice el manifiesto (`restaura`), contra una dirección o contra una carpeta (RF-030).

## Cuándo se ejecuta
Después de `T-003` (la restauración por HTTP pasa por la auditoría y por el límite) y de `T-I01-04`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04, T-003.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `portal/copia.py` (nuevo), `tests/test_copia.py` (nuevo), `tests/servidor_de_prova.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (RF-030, RNF-011, RN-014, CA-030, R-011, R-012)
- `docs/specs/incrementos/I01/diseno_funcional.md` §5.4 y §6
- `docs/specs/incrementos/I01/diseno_tecnico.md` §3, §5.4 y §6 (A-19, A-25, A-26, A-28)
- `docs/specs/modelo_datos.md` §2.1 y §3.3
- Código: `portal/serveix.py` (`CARPETES`, `LIMIT`, `FORMAT_CARPETES`, `Magatzem`)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | `desa` escribe un zip con `manifest.json` (`format: cedial-copia-1.0`, ruta, tamaño y SHA-256 de cada fichero) y los ficheros bajo `dades/`; no sobrescribe un fichero existente | CA-030 | `tests/test_copia.py`: `test_the_copy_holds_every_file_and_a_manifest_with_its_fingerprint` |
| 2 | `desa` da el mismo contenido contra una carpeta que contra la dirección de un servidor | CA-030 | `test_the_copy_is_the_same_from_a_folder_and_from_a_server` |
| 3 | `restaura` sobre unas carpetas vacías las deja idénticas, byte a byte, a las de origen | CA-030 | `test_a_restored_copy_is_byte_for_byte_what_was_stored` |
| 4 | Una copia con un fichero alterado se rechaza sin escribir nada (código 1) | CA-030 | `test_an_altered_copy_is_refused_and_nothing_is_written` |
| 5 | Una copia con una ruta de fuera de la lista cerrada, una entrada de más, repetida o con un tamaño falso se rechaza sin escribir nada | CA-030 (RN-014) | `test_a_copy_with_a_file_out_of_the_list_is_refused` |
| 6 | Si el destino no está vacío, `restaura` no escribe nada salvo con `--substitueix` | — (amenaza A-28) | `test_a_destination_with_files_is_not_replaced_unless_asked` |
| 7 | Si una escritura falla a mitad, vuelve a dejar lo que había y termina con código 1 | — (RF-030: «no deja las carpetas a medias») | `test_a_restore_that_fails_halfway_puts_back_what_was_there` |
| 8 | `comprova` dice si una copia es correcta sin tocar ningún destino | CA-030 | `test_checking_a_copy_writes_nothing` |
| 9 | La credencial se toma de `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, no aparece en la salida, y una dirección con usuario y contraseña se rechaza (código 2) | — (amenaza A-26) | `test_the_password_comes_from_the_environment_and_is_never_shown` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

## Criterios de aceptación
- [ ] La copia lleva un manifiesto con la huella de cada fichero; la restauración deja las carpetas idénticas, byte a byte; la copia alterada se rechaza sin escribir nada (CA-030).
- [ ] El zip no se extrae nunca a disco y solo se escribe en rutas de la lista cerrada (RN-014).
- [ ] Solo biblioteca estándar (ADR-007); la lista cerrada y los límites se toman de `portal/serveix.py`, no se repiten.
- [ ] `portal/copia.py` tiene cobertura ≥ 80 %.
- [ ] Cada comportamiento de la tabla tiene su evidencia rojo → verde en el log.

## Validaciones obligatorias
```text
python -m unittest discover -s tests
python scripts/qualitat.py
```

**Cambio sensible** (autenticación, registros o datos del expediente): necesita además la revisión de otra persona (Estándar §7.6; `AGENTS.md` §4). Hoy no hay una segunda persona (riesgo R-010, Q-018).

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-004_20261214-2333.md`](../../docs/logs/T-004_20261214-2333.md) | Copia y restauración portal/copia.py con 25 pruebas. Rojo b49fd32 (el módulo no existía), verde 7b63a07 (25 de 25). Cobertura del fichero 97,0 % (medida por el agente). Sin verificar: Python 3.9, Linux, HTTPS real, CI, despliegue. Preguntas Q-072…Q-075. Cambio sensible (credencial y datos). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
