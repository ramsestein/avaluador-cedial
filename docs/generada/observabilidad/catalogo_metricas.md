# Catálogo de métricas y SLI — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F08-03`, petición `P-001`). Controla `CT-55`.
> **Código descrito:** commit `5c089f8`. Toda cita es `ruta:líneas @ 5c089f8`.
> Diseño de referencia: `docs/specs/observabilidad.md` §4 y §5; incremento I01, `T-001`.

## 1. Cómo se publican

`GET /metriques` (`METRIQUES`, `portal/serveix.py:90`), en el formato de texto de Prometheus (`text/plain; version=0.0.4; charset=utf-8`, `:233`). Solo lectura: otro método da `MTR-405` (`:188`, `:204`, `:1111-1113`). **Con la credencial configurada, también la pide** (`:1013-1017`); `/salut` es la única ruta que responde siempre. Pedirla es una operación `metriques` de nivel `DEBUG` en el registro (`:884`).

Los contadores viven en la memoria del proceso (`class Metriques`, `:402-431`) y **vuelven a cero en cada arranque**; `cedial_engegat_segons` permite saber si hubo un reinicio. No hay histórico: lo que se quiera conservar lo tiene que leer y guardar quien consulta. Con un solo proceso y una instancia no hay agregación entre procesos.

Cardinalidad acotada: ninguna etiqueta lleva rutas, usuarios, direcciones ni nada escrito por quien hace la petición. El método, si no es uno de siete conocidos, se cuenta como `altres` (`:235`, `:420`). Prueba: `tests/test_metriques.py:142`.

## 2. Catálogo (12 métricas, todas implementadas)

Los nombres, el texto de ayuda y las etiquetas salen de `Metriques.text` (`portal/serveix.py:433-531`).

| Métrica | Tipo | Etiquetas | Qué mide | Cita | Prueba |
|---|---|---|---|---|---|
| `cedial_info` | `gauge` | `versio`, `entorn` | Vale siempre 1; dice qué versión y qué entorno responden. Los valores se sanean a `[A-Za-z0-9.+_-]` | `:446-452` | `tests/test_metriques.py:156` |
| `cedial_engegat_segons` | `gauge` | — | Segundos desde que arrancó el proceso (reloj monótono) | `:453-458` | `:156` |
| `cedial_peticions_total` | `counter` | `metode` (`GET`, `HEAD`, `PUT`, `DELETE`, `POST`, `OPTIONS`, `PATCH`, `altres`), `estat` (código HTTP exacto) | Respuestas enviadas | `:459-467`, `:420` | `:69` |
| `cedial_durada_segons` | `histogram` | `le` en `_bucket`: 0.05, 0.1, 0.25, 0.5, 1, 2.5, +Inf | Duración de cada respuesta, con `_sum` y `_count`; cubos acumulados | `:237`, `:468-473` | `:91` |
| `cedial_errors_total` | `counter` | `codi` (un código del catálogo `ERRORS`) | Respuestas de error, por código | `:474-479`, `:426-427` | `:105` |
| `cedial_escriptures_total` | `counter` | `operacio` (`desa`, `treu`, `buida`) | Cambios hechos en las carpetas del expediente, solo los efectivos | `:480-488`, `:1157` | `:121` |
| `cedial_autenticacions_fallides_total` | `counter` | — | Peticiones con una credencial que no es la esperada (cuenta también las que luego rechaza el límite con 429) | `:489-494`, `:1010` | `:194` |
| `cedial_peticions_limitades_total` | `counter` | — | Respuestas `429` (`LIM-429`) | `:495-500`, `:431` | `tests/test_limits.py:119` |
| `cedial_errors_registre_total` | `counter` | `desti` (`auditoria`, `log`) | Líneas del log y registros de auditoría que no se pudieron escribir | `:501-509` | `tests/test_auditoria.py:322` |
| `cedial_auditoria_registres` | `gauge` | — | Número del último registro de auditoría; solo si hay auditoría | `:510-516` | `tests/test_auditoria.py:313` |
| `cedial_fitxers_expedient` | `gauge` | — | Ficheros que hay ahora en las carpetas del expediente; se calcula al pedirla, mirando qué existe y no su contenido | `:517-524`, `:673-681` | `tests/test_metriques.py:121` |
| `cedial_moduls_avaluats` | `gauge` | — | Módulos (0 a 19) que tienen `resultat.json`; solo si hay carpetas | `:525-530` | `:121` |

Las dos últimas no aparecen si el servidor se arranca sin carpetas de expediente; prueba: `tests/test_metriques.py:222`.

**Detalle importante para quien escriba una consulta:** la etiqueta `estat` lleva el código exacto (`"500"`, `"429"`), no una clase (`5xx`). El diseño de `docs/specs/observabilidad.md` §5.2 escribe `estat="5xx"` de forma abreviada; en una regla de alerta hay que usar una expresión regular (`estat=~"5.."`). Verificado con la salida real de §4.

Todos los nombres están en catalán (`cedial_…`), como el resto del producto.

## 3. Ejemplo de salida real

Servidor local de esta tarea, tras `GET /salut`, `PUT /dades/M05/entrada.json` (200) y un `GET` a una ruta inexistente (404). Fragmento literal:

```text
# TYPE cedial_info gauge
cedial_info{versio="exemple-1",entorn="validacio"} 1
# TYPE cedial_peticions_total counter
cedial_peticions_total{metode="GET",estat="200"} 1
cedial_peticions_total{metode="GET",estat="404"} 1
cedial_peticions_total{metode="PUT",estat="200"} 1
# TYPE cedial_durada_segons histogram
cedial_durada_segons_bucket{le="0.05"} 3
cedial_durada_segons_bucket{le="+Inf"} 3
cedial_durada_segons_sum 0.012409
cedial_durada_segons_count 3
# TYPE cedial_errors_total counter
cedial_errors_total{codi="DAD-404"} 1
# TYPE cedial_escriptures_total counter
cedial_escriptures_total{operacio="desa"} 1
cedial_auditoria_registres 1
cedial_fitxers_expedient 1
cedial_moduls_avaluats 0
```

(Líneas `# HELP` y cubos intermedios omitidos.) La salida completa tiene 12 familias.

## 4. Comparación con el diseño

| Pieza del diseño (`docs/specs/observabilidad.md`) | Implementada | Dónde |
|---|---|---|
| Las 12 métricas del §4 | Sí, las 12, con los mismos nombres, tipos y etiquetas | §2 |
| Métricas de **tráfico, errores y latencia** | Sí | `cedial_peticions_total`, `cedial_errors_total`, `cedial_durada_segons` |
| Métricas de **disponibilidad** | Parcial: `cedial_engegat_segons` (reinicios) y `/salut` (200 o `SAL-503`); el porcentaje de disponibilidad no lo calcula nadie | §5 |
| Métricas de **recursos** (CPU, memoria, disco) | **No encontrado en el código ni en specs.** El proceso no las mide; el diseño las remite al panel de Sliplane, **sin verificar** | `docs/specs/observabilidad.md` §4 |
| Métricas de **negocio** | Sí: `cedial_moduls_avaluats` (KPI-01), `cedial_escriptures_total` | §2 |
| Métricas de seguridad | Sí: `cedial_autenticacions_fallides_total`, `cedial_peticions_limitades_total` | §2 |

## 5. SLI, SLO y KPI

El SLO del resumen (§13, propuesta): disponibilidad ≥ 99 % mensual de lunes a viernes de 8:00 a 18:00, hora de Barcelona (RNF-002, KPI-03); con unas 217 horas laborables al mes, algo más de 2 horas de caída admitidas (`docs/specs/observabilidad.md` §5.1).

| SLI / SLO / KPI | Definición del diseño | Implementación | Estado |
|---|---|---|---|
| Disponibilidad (RNF-002, KPI-03) | Comprobaciones de `/salut` con 200 ÷ comprobaciones en el horario | La ruta existe (`portal/serveix.py:1019-1024`) y `portal/fum.py` la comprueba (`:287`) cuando alguien lo ejecuta; **nadie la consulta de forma continua ni calcula el cociente**. Es la vigilancia programada de `Q-024`, sin construir | **No encontrado** (cálculo) |
| Latencia (RNF-001) | Fracción de `cedial_durada_segons` en el cubo ≤ 0,5 s, debe ser ≥ 95 % | La métrica existe; la fracción no se calcula en ningún sitio | Métrica sí, cálculo no |
| Latencia, medida real | p95 ≤ 500 ms con 20 clientes | `tests/performance/carrega.py`, medido en local en `T-007` (`docs/logs/T-007_20261214-2332.md`) | **En local**, no en el entorno desplegado |
| Errores del servidor (RNF-003, RNF-010) | Respuestas `5xx` | `cedial_peticions_total{estat=~"5.."}` y `cedial_errors_total` | Métrica sí, alerta no |
| KPI-01 módulos evaluables (meta 19 de 19) | `cedial_moduls_avaluats` | Métrica sí; también `portal/fum.py --exigeix-moduls 19` (`portal/fum.py:415`). **Límite:** cuenta ficheros `resultat.json`, no comprueba que cada uno sea el de su entrada (el servidor no ejecuta el motor, RN-015) | Parcial |
| KPI-02 concordancia con la decisión humana (≥ 90 %) | Ninguna automática | Acta del piloto | Manual |
| KPI-04 tiempo de evaluación en el navegador (≤ 120 s) | Ninguna en ejecución | `tests/performance/carrega.py`, escenario `expediente` | En local |
| KPI-05 observaciones jurídicas críticas abiertas (0) | Recuento de incidencias | Incidencias de GitHub (propuesta del resumen, por confirmar) | Manual |

## 6. Estado de `CT-55`

**`PENDING`.** Implementado y probado: tráfico, errores, latencia, negocio y seguridad (12 métricas, 10 pruebas en `tests/test_metriques.py` y las de auditoría y límites). Falta: métricas de recursos (las daría Sliplane, no verificado), el cálculo continuo de los SLI (vigilancia programada, `Q-024`) y la medida en el entorno desplegado. La fila actual del checklist («N/A propuesto, no hay servicio que medir») está obsoleta.

Cómo se cierra: (1) el responsable decide `Q-024` y se construye la vigilancia; (2) el responsable de operación anota qué métricas de recursos ofrece el plan de Sliplane; (3) tras el primer despliegue se guarda una salida real de `/metriques` del servicio (con `portal/fum.py` o con `curl` y la credencial).
