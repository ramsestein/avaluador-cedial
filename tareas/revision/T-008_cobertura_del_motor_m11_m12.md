---
id: T-008
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "Tests del motor hasta el 90 % de cobertura en M11 y M12"
controles: [CT-35]
depende_de: [T-I01-04]
requisitos: [RNF-008, RF-012, RF-013, CA-012, CA-013]
origen: proyecto
peticion: P-001
---

# T-008 — Tests del motor hasta el 90 % de cobertura en M11 y M12

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

## Objetivo
Las pruebas de `motor_cedial/m11.py` y `motor_cedial/m12.py` cubren al menos el 90 % de cada fichero (líneas y ramas), de modo que `python scripts/qualitat.py cobertura` pasa, sin tocar el texto del motor.

## Cuándo se ejecuta
Tras `T-I01-04`. No depende de las demás tareas del incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.
- La base de log, errores y salud (`T-F04-03`) está hecha: el log, la correlación, los códigos de error y la salud no son de esta tarea.

## Alcance
- **Puede modificar:** `tests/test_m11.py`, `tests/test_m12.py`
- **No debe modificar:** `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, `.github/workflows/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (RF-012, RF-013, CA-012, CA-013, RNF-008)
- `docs/specs/incrementos/I01/diseno_tecnico.md` §5.8; `docs/specs/estrategia_testing.md` §5; ADR-004
- `docs/logs/T-F04-02_20261214-2136.md` (medida de partida: M11 88,0 %, M12 88,1 %)
- Código: `motor_cedial/m11.py`, `motor_cedial/m12.py`, `motor_cedial/contracte-m11.md`, `motor_cedial/contracte-m12.md`, `scripts/qualitat.py`

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | CA del resumen | Test que lo verifica |
|---|---|---|---|
| 1 | Cada rama de M11 sin cubrir tiene una prueba que comprueba el comportamiento (regla aplicada, estado, motivo), no solo que la línea se ejecuta | CA-012 | Pruebas nuevas en `tests/test_m11.py`, con nombres que digan el comportamiento |
| 2 | Ídem para M12 | CA-013 | Pruebas nuevas en `tests/test_m12.py` |
| 3 | `motor_cedial/m11.py` y `motor_cedial/m12.py` llegan al 90 % de cobertura de líneas y ramas | — (RNF-008) | `python scripts/qualitat.py cobertura` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo.

En esta tarea no hay comportamiento nuevo: las pruebas nuevas pasan al escribirse. La evidencia en rojo es la comprobación de cobertura antes de añadirlas (hoy no pasa: M11 88,0 % y M12 88,1 %) y la evidencia en verde, la misma comprobación después. El log lo dice así, sin presentarlo como un ciclo rojo → verde de código.

## Criterios de aceptación
- [ ] `python scripts/qualitat.py cobertura` termina en verde: ≥ 80 % global y ≥ 90 % en cada fichero de lógica crítica (RNF-008).
- [ ] `git status --short motor_cedial` no muestra ningún cambio (ADR-004).
- [ ] Si una rama no se puede alcanzar o una prueba descubre un defecto del motor, no se corrige en esta tarea: se registra en el log y se propone una pregunta `Q-xxx`.
- [ ] El log lista las líneas y ramas sin cubrir antes (`coverage report -m`) y después.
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
| 2026-12-14 | [`T-008_20261214-2258.md`](../../docs/logs/T-008_20261214-2258.md) | Quince pruebas nuevas de M11 y M12 (2b15109), sin tocar el motor: cobertura del 88 % al 100 % en los dos; la comprobación de cobertura pasa (global 94,9 %). Preguntas Q-050 y Q-051. Propuesto, pendiente de aprobación. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
