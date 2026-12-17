---
id: T-028
fase: incremento
incremento: "01"
tipo: implementacion
titulo: "M19, revisión de software comercial con IA, y su firma interna, tal como los trae la rama del equipo"
controles: [CT-30]
depende_de: [T-I01-04]
requisitos: [RF-020, RF-025, OKR-02]
origen: proyecto
peticion: P-006
---

# T-028 — M19, revisión de software comercial con IA, y su firma interna, tal como los trae la rama del equipo

**Petición que la origina:** [`P-006`](../../docs/peticiones/P-006_20261217-1246.md) — «quiero modificar el main para darle coherencia e igualdad con el zip, añadir lo que falte y cambiar lo que esté mal en cada uno de los apartados que decidimos en el main actual».

**Origen:** `main` no tiene M19: la rama del equipo (commit `d424dba`) lo añadió encima de la base común `94bed4d`, con su paquete, su contrato, su decisión `P-M19-001`, sus ejemplos y 53 pruebas.

## Objetivo
- El motor de `main` evalúa M19 1.0.13 igual que la rama del equipo: mismo `m19.py`, mismo paquete bloqueado, mismo contrato, mismas tablas, mismos ejemplos y mismas pruebas, byte a byte.
- La línea de órdenes acepta `--modul M19` y la firma interna `--signar-m19` (nombre, cargo, fecha y confirmación), que genera `dictamen-signat.md` y `signatura.json` sin tocar el borrador.
- La salida de M19 se llama `dictamen.md`, `orientacio.md` o `informe.md` según el estado, como en la rama del equipo; los demás módulos siguen escribiendo `informe.md`.
- M08 adopta la versión de la rama del equipo, que tolera CRLF al comprobar las huellas (la lectura en UTF-8 ya la tenía `main`).
- Los arreglos de `main` en `__main__.py` (entradas mal formadas, `--depura`, huella del resultado) se conservan.

## Cuándo se ejecuta
Cuando `T-I01-04` está en `tareas/revision/` (ritmo de `P-001` §6).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende: T-I01-04.

## Alcance
- **Puede modificar:** `motor_cedial/m19.py`, `motor_cedial/contracte-m19.md`, `motor_cedial/paquet-m19.lock.json`, `motor_cedial/m08.py`, `motor_cedial/__main__.py`, `motor_cedial/README.md`, `disseny/M19-revisio-comercial-ia/`, `disseny/decisions/P-M19-001-revisio-comercial-ia.md`, disseny/README.md (solo la línea de M19), `exemples/M19/`, `tests/test_m19.py`, `.gitattributes`, las pruebas de `main` que enumeran los módulos de la línea de órdenes, scripts/qualitat.py (solo `LINIA_BASE`, si M19 la sube, con la medida en el log)
- **Ampliado durante la ejecución:** `motor/executor.mjs` (solo los módulos que acepta y los ficheros que lee: la prueba que compara navegador y línea de órdenes recorre `exemples/`) y `tests/test_motor_navegador.py` (veinte paquetes y el documento de M19)
- **No debe modificar:** el resto de `motor_cedial/` (M16 es de `T-029`), las páginas, `portal/`, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- La rama del equipo, reconstruida encima de `94bed4d` (P-006 §3).
- `disseny/M19-revisio-comercial-ia/README.md`, `motor_cedial/contracte-m19.md` y `disseny/decisions/P-M19-001-revisio-comercial-ia.md` de esa rama.
- `motor_cedial/__main__.py` de `main` y de la rama del equipo.

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Requisito | Test que lo verifica |
|---|---|---|---|
| 1 | M19 evalúa los ejemplos y casos de la rama del equipo con su resultado | RF-020 | `test_m19` |
| 2 | La firma interna genera el documento firmado y la firma con las huellas del borrador y del resultado, y no sobrescribe una firma anterior | RF-020 | `test_m19` |
| 3 | El paquete M19 bloqueado detiene el cálculo si cambia un fichero | RF-025 | `test_m19` |
| 4 | M08 acepta un fichero del paquete con CRLF y rechaza uno cambiado | RF-025 | `test_m08` |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

## Criterios de aceptación
- [ ] Los ficheros de M19, M08, `disseny/M19-revisio-comercial-ia/`, `exemples/M19/` y `tests/test_m19.py` son idénticos a los de la rama del equipo.
- [ ] Las pruebas nuevas fallan antes del cambio y pasan después.
- [ ] La batería completa y `python scripts/qualitat.py` en verde.

## Validaciones obligatorias
```text
python -m unittest discover -s tests -p "test_m19.py"
python -m unittest discover -s tests -p "test_m08.py"
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-17 | [`T-028_20261217-1301.md`](../../docs/logs/T-028_20261217-1301.md) | Implementada con test primero: rojo dcc3a2b → verde bbfb8d8, y 8257a4f para el motor del navegador; batería completa en verde al final de P-006 (682 pruebas sobre e9dd31e). Puerta de calidad pendiente del CI. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
