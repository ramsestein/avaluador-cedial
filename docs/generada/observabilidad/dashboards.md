# Dashboards — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-03`, petición `P-001`). Controla `CT-56`.
> **Código descrito:** commit `5c089f8`. Toda cita es `ruta:líneas @ 5c089f8`.
> Diseño de referencia: `docs/specs/observabilidad.md` §8 y ADR-008 (opción C: sin pila de monitorización).

## 1. Qué existe hoy

**Ningún dashboard está implementado.** No hay en el repositorio ficheros de configuración de Grafana, Prometheus ni equivalentes: búsqueda por contenido (`grafana`, `dashboard`, `prometheus`) en los ficheros versionados fuera de `docs/`, `tareas/` y `referencies/` a `5c089f8`: solo salen menciones en comentarios de `portal/serveix.py` y `tests/test_metriques.py` (el formato de texto de Prometheus) y en `AGENTS.md` §9. El proyecto no tiene herramienta de paneles en su alcance ni en su presupuesto (resumen §14; `docs/specs/observabilidad.md` §6.1). **No encontrado en el código ni en specs.**

Lo que hay son las fuentes de datos con las que se construirían, y dos formas de mirarlas a mano:

| Qué se puede ver hoy | Cómo | Cita |
|---|---|---|
| Tráfico, errores, latencia, escrituras, módulos evaluados, auditoría, reinicios | `GET /metriques` (texto Prometheus; con la credencial si el sitio la pide) | `portal/serveix.py:1013-1017`; `catalogo_metricas.md` |
| Salud del servicio | `GET /salut` (`ok` o `SAL-503`) | `portal/serveix.py:1019-1024` |
| Resultado de nueve comprobaciones del servicio desplegado, incluida la lectura de `/metriques` y el número de módulos evaluados | `python portal/fum.py https://servicio`, o el flujo manual «Verifica el desplegament» | `portal/fum.py:1-40`, `:415`, `:508`; `.github/workflows/desplegament.yml:1-52` |
| El log en vivo | El que ofrezca el panel de Sliplane; **no verificado** | `docs/specs/observabilidad.md` §8 |

## 2. Diseño: tres vistas

El diseño define tres vistas, no tres herramientas (`docs/specs/observabilidad.md` §8). Para cada una, esta tabla dice qué debe mostrar, de qué métrica sale y en qué estado está.

### Panel 1 — Plataforma (infraestructura)

| Contenido | Fuente | Estado |
|---|---|---|
| Estado del servicio | `/salut`; la comprobación de salud de Sliplane (ruta `/salut`, `portal/README.md:91`) | Ruta implementada; panel de Sliplane **no verificado**: el servicio no existe |
| CPU y memoria | Panel de Sliplane | **No verificado** (el proceso no las mide) |
| Uso del volumen | Panel de Sliplane | **No verificado** |
| Log en vivo | Panel de Sliplane (salida estándar) | **No verificado** |
| Reinicios | `cedial_engegat_segons` | Métrica implementada |

Soporte: el panel de Sliplane. Estado: `PENDING`; depende del primer despliegue.

### Panel 2 — Vigilancia (rendimiento y negocio)

| Contenido | Fuente (métrica o salida) | Estado |
|---|---|---|
| Disponibilidad acumulada del mes | Resultado de cada ejecución programada de `portal/fum.py` | **Sin construir**: la ejecución programada es la vigilancia de `Q-024` |
| Tráfico por mes y estado | `cedial_peticions_total` | Métrica implementada |
| Errores por código | `cedial_errors_total{codi}` | Métrica implementada |
| Latencia (fracción ≤ 0,5 s; media = suma ÷ recuento) | `cedial_durada_segons_bucket`, `_sum`, `_count` | Métrica implementada |
| Escrituras (`desa`, `treu`, `buida`) | `cedial_escriptures_total{operacio}` | Métrica implementada |
| Seguridad: autenticaciones fallidas, respuestas 429 | `cedial_autenticacions_fallides_total`, `cedial_peticions_limitades_total` | Métrica implementada |
| **Negocio:** módulos con resultado (KPI-01, meta 19 de 19) | `cedial_moduls_avaluats` y `fum.py --exigeix-moduls` | Métrica implementada |
| Auditoría: registros y fallos de escritura | `cedial_auditoria_registres`, `cedial_errors_registre_total` | Métrica implementada |

Soporte propuesto: el resumen de la ejecución programada en GitHub Actions. **No existe** ni el flujo ni los secretos que necesita (dirección y credencial del entorno, que solo puede crear el responsable). Las métricas se pierden al reiniciar el proceso (`catalogo_metricas.md` §1): el histórico lo tendría que guardar la propia vigilancia.

### Panel 3 — Validación (negocio, manual)

| Contenido | Fuente | Estado |
|---|---|---|
| KPI-02: concordancia con la decisión humana en el piloto (≥ 90 %) | Acta de la prueba piloto | Manual, sin datos |
| KPI-05: observaciones jurídicas críticas abiertas (0 al cierre) | Incidencias del repositorio en GitHub | Manual |

## 3. Semáforos propuestos para el Panel 2

Basados en los umbrales del diseño (`alertas.md`); ninguno está implementado.

| Indicador | Verde | Ámbar | Rojo |
|---|---|---|---|
| `/salut` | 200 | — | 503 o sin respuesta (AL-01, AL-02) |
| Respuestas `5xx` en 15 min | 0 | — | Alguna (AL-03) |
| Peticiones ≤ 0,5 s | ≥ 95 % | — | < 95 % durante 15 min (AL-04) |
| Fallos de escritura del log o de la auditoría | 0 | — | > 0 (AL-07) |
| Módulos con resultado tras desplegar | 19 | — | < 19 (AL-08) |
| Autenticaciones fallidas en 5 min | < 10 | — | ≥ 10 (AL-09) |

## 4. Evidencia exigida por el Checklist §7.4 («capturas de dashboards»)

**No hay captura**, porque no hay dashboard. Cómo se obtendría, y de quién depende:

| Evidencia | Quién | Cómo |
|---|---|---|
| Captura del Panel 1 de Sliplane con CPU, memoria, volumen y log | Responsable de operación | Tras el primer despliegue (`T-F09-05`): captura sin credenciales ni datos personales, guardada en `docs/generada/evidencia_staging.md` |
| Salida real de `/metriques` del servicio | Responsable de operación | `python portal/fum.py https://servicio --exigeix-moduls 19` y copia de la comprobación «Mètriques» (la novena de `NOMS`, `portal/fum.py:62-72`) |
| Panel 2 | Responsable técnico | Decidir `Q-024`; si se construye, la captura es el resumen de una ejecución del flujo programado |

Lo que sí puede mostrarse hoy es la salida de `/metriques` de un servidor local, en `catalogo_metricas.md` §3.

## 5. Estado de `CT-56`

**`PENDING`.** Dashboards: ninguno implementado; el diseño tiene tres vistas y las fuentes de datos están implementadas. Ni un panel de Sliplane ni una vigilancia programada se han verificado o construido. La fila actual del checklist («N/A propuesto, no hay dashboards») sigue siendo cierta en cuanto a la ausencia, pero no justifica `N/A`: el diseño los exige y el responsable no ha decidido `Q-024`. Si el responsable decide que, para un entorno de validación de datos ficticios, basta con `/metriques`, `/salut` y la prueba de humo manual, la propuesta es `N/A` con esa justificación.

Cómo se cierra: el responsable técnico responde `Q-024`; después, `T-F09-05` aporta la captura del Panel 1 y la salida real del servicio.
