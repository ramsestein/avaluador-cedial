# Plan de implementación

> **Estado:** propuesto, pendiente de la auditoría `T-I01-04` y de la aprobación del responsable técnico.
> **Lo escribe:** `T-I01-03` (petición `P-001`). Es acumulado: cada incremento añade aquí sus tareas.
> **Fuentes:** `docs/specs/mapa_incrementos.md`, `docs/specs/incrementos/I01/` (alcance, diseño funcional y técnico), las tareas de `tareas/pendientes/` y `docs/RESUMEN_PROYECTO.md` v0.3 (borrador; la puerta 1 no está superada).
> **Fecha de los datos:** 2026-12-14, 22:29, con el repositorio en el commit `552385d`. Las tareas `T-001` … `T-008` y este plan no están en ningún commit todavía.

## 1. Incrementos

| Incremento | Nombre | Requisitos | Tareas de implementación | Estado |
|---|---|---|---|---|
| I01 | Regularización de la base heredada y carencias frente a Kodex | RF-001 … RF-031 (`docs/specs/mapa_incrementos.md` §2) | `T-001` … `T-008` | Abierto. Alcance, diseño y plan escritos, sin auditar |

No hay más incrementos en el mapa (`docs/specs/mapa_incrementos.md` §2).

## 2. Tareas de I01

Las ocho están en `tareas/pendientes/`, con la plantilla `docs/prompts/TAREA.md`, `peticion: P-001` e `incremento: "01"`. El diseño de cada una está en `docs/specs/incrementos/I01/diseno_tecnico.md` §5.

| Tarea | Qué construye | Requisitos | Controles | Depende de | Comportamientos |
|---|---|---|---|---|---|
| `T-001` | Métricas del servicio en `/metriques` | RF-029, RNF-002, RNF-009, CA-029, KPI-01, KPI-03 | CT-55 | `T-I01-04` | 10 |
| `T-002` | Auditoría de las acciones sensibles y verificación de la cadena (`portal/auditoria.py`) | RF-029, RNF-005, RNF-009, CA-029, RN-015 | CT-58 | `T-I01-04`, `T-001` | 15 |
| `T-003` | Límite de peticiones, tiempo máximo por conexión y ningún otro origen | RNF-004, RNF-002 | CT-43, CT-38 | `T-I01-04`, `T-002` | 13 |
| `T-004` | Copia y restauración del expediente (`portal/copia.py`) | RF-030, RNF-011, RN-014, CA-030 | CT-67 | `T-I01-04`, `T-003` | 9 |
| `T-005` | Prueba de humo de un despliegue (`portal/fum.py`) | RF-031, RN-014, RN-015, CA-031, KPI-01 | CT-69 | `T-I01-04`, `T-001` | 12 |
| `T-006` | Tests de accesibilidad y corrección de lo que encuentren | RNF-006, RF-021, RF-022, RF-023, RF-024, RF-026 | CT-39 | `T-I01-04` | 8 |
| `T-007` | Pruebas de rendimiento, carga, estrés y concurrencia (`tests/performance/carrega.py`) | RNF-001, RNF-003, RNF-010, KPI-04 | CT-38 | `T-I01-04`, `T-003` | 6 |
| `T-008` | Tests del motor hasta el 90 % de cobertura en M11 y M12 | RNF-008, RF-012, RF-013, CA-012, CA-013 | CT-35 | `T-I01-04` | 3 |

Los controles son aquellos a los que la tarea contribuye. Los cierran las tareas del cierre de producto que indica `docs/CHECKLIST_TECNICO.md`, no estas.

**No son tareas de I01:** el log estructurado, la correlación, los códigos de error y la salud ampliada. Los construye la tarea base `T-F04-03` (`docs/specs/incrementos/I01/alcance.md` §1 y §3).

### 2.1. Estado real de cada tarea

Tres de las ocho se empezaron antes de que existiera su fichero de tarea y antes de la auditoría `T-I01-04`. El plan lo recoge tal como está en el repositorio.

| Tarea | Estado en el commit `552385d` | Evidencia |
|---|---|---|
| `T-001` | Implementada | `c5676e1` (pruebas en rojo: `tests/test_metriques.py`, `tests/servidor_de_prova.py`) y `77d3cf3` (código: `portal/serveix.py`). Sin log |
| `T-002` | Implementada | `b1fc5e9` (pruebas en rojo: `tests/test_auditoria.py`) y `9bdff5a` (código: `portal/auditoria.py`, `portal/serveix.py`). Sin log |
| `T-003` | Implementado el límite; sin hacer el tiempo máximo (`PET-408`) y la comprobación del origen | `32c80e5` (pruebas en rojo: `tests/test_limits.py`, once pruebas) y `552385d` (código: `portal/serveix.py`; ajustes en `tests/test_desplegament.py` y `tests/test_metriques.py`). Sin log |
| `T-004` … `T-008` | Sin empezar | No hay `portal/copia.py`, `portal/fum.py`, `tests/test_accessibilitat.py` ni `tests/performance/` |

Qué falta para que `T-001`, `T-002` y `T-003` sigan el flujo de `AGENTS.md` §4: su log (con los commits del rojo y del verde, que existen), la auditoría `T-I01-04` y la aprobación; y en `T-003`, además, sus dos últimos comportamientos.

## 3. Orden y dependencias

```mermaid
flowchart TD
    A[T-I01-04 · auditoría de diseño y plan] --> T1[T-001 · métricas]
    A --> T6[T-006 · accesibilidad]
    A --> T8[T-008 · cobertura M11 y M12]
    T1 --> T2[T-002 · auditoría de acciones]
    T1 --> T5[T-005 · prueba de humo]
    T2 --> T3[T-003 · límite de peticiones]
    T3 --> T4[T-004 · copia y restauración]
    T3 --> T7[T-007 · rendimiento y concurrencia]
    T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 --> L[T-I01-05 · limpieza]
    L --> V[T-I01-06, T-I01-07, T-I01-08 · tests, seguridad y documentación]
    V --> U[T-I01-09 · auditoría del incremento]
    U --> R[T-I01-10 · revisión y decisión]
```

**Orden propuesto:** `T-001` → `T-002` → `T-003` → `T-004` → `T-007`, y en cualquier momento después de `T-I01-04`: `T-005` (tras `T-001`), `T-006` y `T-008`.

| Dependencia | Por qué |
|---|---|
| `T-001` → `T-002` → `T-003` | Las tres cambian `portal/serveix.py`: van una detrás de otra para no pisarse. `T-002` añade dos métricas a las de `T-001`; `T-003` comprueba el límite antes de auditar (`diseno_tecnico.md` §5.2 y §5.3) |
| `T-003` → `T-004` | La restauración por HTTP pasa por la auditoría y por el límite: se prueba contra el servidor completo (`diseno_tecnico.md` §5.4) |
| `T-003` → `T-007` | La prueba de carga arranca el servidor con el límite de escrituras desactivado: necesita que el límite sea un parámetro (`diseno_tecnico.md` §5.7) |
| `T-001` → `T-005` | La prueba de humo comprueba `/metriques` (`diseno_tecnico.md` §5.5) |
| `T-006`, `T-008` | No dependen de las demás: una solo toca páginas y su test; la otra, solo dos ficheros de pruebas |

**Sin ciclos.** Comprobado con un guion sobre el campo `depende_de` de las 66 tareas del tablero: existe un orden que las respeta todas y ninguna dependencia apunta a una tarea que no exista. `T-I01-05` depende de `T-I01-04` y de las ocho.

**Por qué este orden reduce el riesgo:** primero lo que cambia el servidor (lo más delicado, y lo que las demás necesitan), con la batería entera entre una tarea y la siguiente; después las órdenes, que no cambian el servidor; las dos tareas de pruebas, que no cambian el producto, pueden ir en paralelo.

## 4. Ficheros que puede tocar cada tarea

Según el apartado «Alcance» de cada tarea.

| Fichero | `T-001` | `T-002` | `T-003` | `T-004` | `T-005` | `T-006` | `T-007` | `T-008` |
|---|---|---|---|---|---|---|---|---|
| `portal/serveix.py` | x | x | x | | | | | |
| `portal/auditoria.py` (nuevo) | | x | | | | | | |
| `portal/copia.py` (nuevo) | | | | x | | | | |
| `portal/fum.py` (nuevo) | | | | | x | | | |
| `tests/servidor_de_prova.py` | x | | x | x | x | | x | |
| `tests/test_metriques.py` | x | x | x | | | | | |
| `tests/test_auditoria.py` (nuevo) | | x | | | | | | |
| `tests/test_limits.py` (nuevo), `tests/test_desplegament.py` | | | x | | | | | |
| `tests/test_copia.py` (nuevo) | | | | x | | | | |
| `tests/test_fum.py` (nuevo) | | | | | x | | | |
| `tests/test_accessibilitat.py` (nuevo) y las páginas que incumplan | | | | | | x | | |
| `tests/performance/carrega.py` (nuevo) | | | | | | | x | |
| `tests/test_m11.py`, `tests/test_m12.py` | | | | | | | | x |

Ninguna tarea toca `motor_cedial/` (ADR-004), `railpack.json` ni `.github/workflows/`. `tests/servidor_de_prova.py` es el ayudante común de las pruebas que arrancan un servidor: lo comparten cinco tareas, que solo le añaden opciones.

## 5. Matriz requisito → tarea

### 5.1. Requisitos funcionales y criterios de aceptación

| RF | CA | Forma en I01 | Tarea |
|---|---|---|---|
| RF-001 … RF-011, RF-014 … RF-019 | CA-001 … CA-011, CA-014 … CA-019 | Verificar lo heredado | `T-I01-06` |
| RF-012, RF-013 | CA-012, CA-013 | Verificar, y completar las pruebas | `T-008`, `T-I01-06` |
| RF-020 | CA-020 | Verificar | `T-I01-06` |
| RF-021, RF-022, RF-023 | CA-021, CA-022, CA-023 | Verificar; accesibilidad | `T-I01-06`, `T-006` |
| RF-024, RF-025 | CA-024, CA-025 | Verificar | `T-I01-06` (`T-006` usa la lista de páginas de RF-024) |
| RF-026 | CA-026 | Verificar; tiempo del expediente completo | `T-I01-06`, `T-007`, `T-006` |
| RF-027 | CA-027 | Verificar; concurrencia | `T-I01-06`, `T-007` |
| RF-028 | CA-028 | Verificar | `T-I01-06` |
| RF-029 | CA-029 | Construir las métricas y la auditoría | `T-001`, `T-002` (el log, la correlación y los códigos: base, `T-F04-03`) |
| RF-030 | CA-030 | Construir | `T-004` |
| RF-031 | CA-031 | Construir | `T-005` |

Los 31 RF y los 31 CA tienen tarea. Para RF-001 … RF-028 no se crea tarea de implementación porque no se construye nada: el código y sus pruebas ya existen, y los verifica la tarea de tests del incremento, `T-I01-06` (`alcance.md` §2.1).

### 5.2. Requisitos no funcionales

| RNF | Tarea |
|---|---|
| RNF-001, RNF-003 | `T-007` |
| RNF-002 | `T-001` (las métricas con las que se mide) |
| RNF-004 | `T-003` (límite, tiempo máximo y origen); lo demás, existente: `T-I01-06` y `T-I01-07` |
| RNF-005 | `T-002` |
| RNF-006 | `T-006` |
| RNF-007 | Fuera del incremento: la matriz de versiones de Python es base (`T-F04-04`) y los navegadores se revisan a mano en `T-F06-05` y en la UAT (`docs/specs/mapa_incrementos.md` §4) |
| RNF-008 | `T-008`, `T-I01-05` |
| RNF-009 | `T-001`, `T-002` |
| RNF-010, RNF-012 | `T-I01-06`; `T-007` comprueba además la escritura atómica bajo concurrencia |
| RNF-011 | `T-004` |

### 5.3. Controles de seguridad del modelo de amenazas

| Requisito de seguridad (`docs/specs/seguridad/modelo_amenazas.md` §6) | Tarea |
|---|---|
| RS-04, RS-06 (auditoría con integridad, sin contenido) | `T-002` |
| RS-07 (límite de peticiones), RS-08 (ningún otro origen), RS-12 (tiempo máximo) | `T-003` |
| RS-11 (copia verificada antes de restaurar) | `T-004` |
| RS-13 (solo HTTPS) | `T-005` solo avisa si la dirección no es `https` ni local; se comprueba en `T-F09-05` |

## 6. Lo que el plan deja pendiente

| Pendiente | Efecto | Dónde está |
|---|---|---|
| El límite de peticiones no tiene RF, RNF ni CA en el resumen | `T-003` no puede citar un criterio de aceptación del resumen | Pregunta propuesta `Q-026` (`docs/logs/T-I01-01_20261214-2213.md`) |
| De dónde se toma la dirección del cliente, y si puede guardarse | Detrás de un proxy, el límite sería común a todos; la auditoría guarda la dirección | Pregunta propuesta `Q-022` (`docs/logs/T-F02-01_20261214-2201.md`) |
| El bloqueo deja pasar la credencial correcta | No frena un ataque de fuerza bruta: solo lo hace más lento | Pregunta propuesta `Q-023` (ídem) |
| `T-001` y `T-002` hechas, y `T-003` hecha en parte, antes de su tarea y de `T-I01-04` | El orden de Kodex (diseño → auditoría → código) no se ha seguido | Pregunta propuesta `Q-027` (`docs/logs/T-I01-03_20261214-2229.md`) |
| La puerta 1 del resumen no está superada | Ninguna tarea cumple su apartado «Antes de empezar» | `docs/RESUMEN_PROYECTO.md` §17; decisión del responsable en `P-001` §6 |
| Cuántos incumplimientos de accesibilidad hay | No se sabe el tamaño de `T-006` hasta escribir su test | `diseno_tecnico.md` §5.6 |
| Qué ramas de M11 y M12 faltan por cubrir | No se sabe el tamaño de `T-008` hasta medir | `diseno_tecnico.md` §5.8 |

## Tareas añadidas después de este plan

Añadidas el 2026-12-14 a partir de los hallazgos de la auditoría `T-F04-07` (`docs/auditorias/T-F04-07.md` §4). Están en el `depende_de` de la limpieza del incremento (`T-I01-05`) y en la lista de la petición `P-001` §4.

| Tarea | Título | Hallazgos | Controles | Depende de | Ficheros que comparte con otras |
|---|---|---|---|---|---|
| `T-009` | Endurecimiento del servidor: entradas mal formadas, salud que prueba la escritura y campos del log acotados | H-04, H-14, H-15, H-16, H-21 | CT-17, CT-43 | `T-I01-04`, `T-003` | `portal/serveix.py` (con `T-001`, `T-002` y `T-003`: va después de `T-003`) |
| `T-010` | Puerta de calidad que no falla abierta y cadena de suministro del CI | H-06, H-07, H-11, H-12, H-18, H-19, H-23, H-24 | CT-16, CT-18 | `T-I01-04` | Ninguno con las demás tareas del incremento |
| `T-011` | Tiempo máximo total para recibir una petición (añadida a partir de `docs/auditorias/T-I01-04.md`, H-04; `Q-052`) | H-04 de `T-I01-04` | CT-43 | `T-I01-04`, `T-009` | `portal/serveix.py` (va después de `T-009`), `tests/test_limits.py` (con `T-003`, ya ejecutada) |
| `T-012` | Accesibilidad de los controles que crea el JavaScript de las páginas (añadida a partir del log de `T-006`; `Q-059`, `Q-060`) | Incumplimiento conocido de RNF-006 | CT-39 | `T-I01-04`, `T-006` | `tests/test_accessibilitat.py` (va después de `T-006`), `formulari/index.html`, `revisor/index.html` |
