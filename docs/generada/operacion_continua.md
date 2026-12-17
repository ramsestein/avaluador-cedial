# Operación continua — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-03`, controles `CT-73`, `CT-74`, `CT-75`). Describe el código del commit `5c089f8`; las citas de código son `ruta:líneas @ 5c089f8`. Periodicidades, umbrales de coste y responsables son **propuestas** del agente salvo donde se cita el resumen.
> **Alcance:** entorno de validación con datos ficticios (ADR-009); no hay producción. **Nada se ha medido en un entorno desplegado**: no existe. Lo que aquí se dice de Sliplane y de GitHub Actions no está verificado.
> Documentos hermanos: [manual de operación](manual_operacion.md), [runbooks](runbooks/), [respuesta a incidentes](respuesta_incidentes.md), [copias](backups_y_restauracion.md), [despliegue](despliegue.md).

## 1. Calendario de revisiones

Responsable de todas: `ramsestein` (resumen §13: responsable de operación, de seguridad y de soporte). **No hay suplente** (R-010, `Q-018`): si no está disponible, la revisión se salta; por eso la columna «si se salta» es una decisión pendiente (`Q-137`).

| Revisión | Frecuencia | Cómo | Se mira | Si se desvía |
|---|---|---|---|---|
| Salud, métricas y auditoría | Semanal (la «revisión manual semanal» de `docs/specs/observabilidad.md:185 @ 5c089f8`) | `python portal/fum.py <dirección>`; `/metriques`; `python portal/auditoria.py verifica <carpeta>` | Salud y carpetas; errores (`cedial_errors_total`), `429`, autenticaciones fallidas, errores del registro; cadena íntegra | Runbook de la alerta (§2) |
| Tras cada despliegue | Cada despliegue | Flujo «Verifica el desplegament» o `fum.py --escriu --exigeix-moduls N` | Las nueve comprobaciones; 19 de 19 (KPI-01) | `AL-08`; [rollback](rollback.md) |
| Disponibilidad (KPI-03) | Mensual | Comprobaciones de `/salut` de la plataforma o de la vigilancia (`Q-024`) | ≥ 99 % en horario laboral | §4 |
| Volumen y crecimiento de la auditoría | Mensual | Panel de la plataforma; `cedial_auditoria_registres` | Volumen < 80 %; registros < 100 000 | `AL-06`: [runbook](runbooks/auditoria_revisar_y_rotar.md) |
| Copias | Mensual | §7 | Una copia reciente que pasa `comprova` y se restaura en una carpeta vacía | [Copias](backups_y_restauracion.md) |
| Dependencias, vulnerabilidades, licencias y SBOM | Mensual, y ante cualquier aviso de seguridad | §5 | `python scripts/qualitat.py dependencies llicencies sbom` | §5 |
| Acciones de CI y huellas fijadas | Mensual | §5.3 | Versiones nuevas y avisos de seguridad | §5.3 |
| Accesos y permisos | Trimestral, y al cambiar el grupo de validadores | §6 | Quién tiene qué | §6 |
| Costes y consumo | Mensual | §8 | Gasto frente al límite de 20 €/mes (propuesto) | §8 |
| Deuda técnica | Mensual | §9 | Defectos abiertos, preguntas abiertas, línea base del motor | §9 |
| KPI | Cada uno, §10 | §10 | Cada KPI frente a su meta | §10 |
| Fuentes normativas | Cada seis meses; la próxima, el 08/04/2027 | `referencies/README.md:3` (según `docs/CHECKLIST_TECNICO.md`, fila CT-73) | Vigencia de las fuentes en las que se apoya el motor (R-006) | Procedimiento de cambio normativo del manual (`MANUAL-CEDIAL.md:427-429`, según el resumen R-006) |
| Post-mortems pendientes | Mensual | [Respuesta a incidentes](respuesta_incidentes.md) §11 | Incidentes sin cierre ni medidas | — |

Registro de cada revisión: ver §11.

## 2. Monitorización: logs, métricas, alertas e incidentes

**Qué hay.** Un log JSON por petición, métricas en `/metriques` y la auditoría ([manual](manual_operacion.md) §7). **Qué no hay:** un sistema de alertas continuo ni paneles (ADR-008; `docs/specs/observabilidad.md:181-187`, `:249-257 @ 5c089f8`). La detección automática es solo la comprobación de salud de la plataforma (no verificada); la vigilancia programada de GitHub Actions es una propuesta sin construir (`Q-024`). Hasta entonces, **la monitorización es esta revisión semanal manual**: R-015 (propuesto) lo reconoce como la parte más débil del diseño.

**Revisión semanal (≈15 minutos), en este orden:**

1. `python portal/fum.py https://<dirección>` (con las variables de credencial). Cualquier `FALLA` o `AVÍS` se trata con su runbook.
2. `/metriques` con credencial: comparar con los umbrales de `AL-03`…`AL-10` (`docs/specs/observabilidad.md:197-204 @ 5c089f8`). Los contadores parten de cero en cada reinicio (`portal/serveix.py:402-403 @ 5c089f8`): un `cedial_engegat_segons` bajo sin despliegue es `AL-13`.
3. `python portal/auditoria.py verifica <carpeta>`, **anotar la última huella fuera del servidor** y cruzar con las líneas `"audit": true` del log ([runbook](runbooks/auditoria_revisar_y_rotar.md)).
4. Líneas `ERROR` y `WARN` del log de la semana en la plataforma (retención sin verificar).
5. Anotar en el registro (§11).

**Alertas e incidentes.** Cada `AL-nn` tiene gravedad y runbook en el [manual §10](manual_operacion.md). Los incidentes se registran y se cierran como dice [`respuesta_incidentes.md`](respuesta_incidentes.md); su revisión mensual está en el calendario.

## 3. Gestión de cambios y de parches

- **Cambio de código o de configuración del repositorio:** solo dentro de una tarea de Kodex, con Pull Request aprobado por el responsable técnico (`AGENTS.md` §4); `main` no está protegida y hoy no hay segunda persona que revise (R-003, R-010, `Q-018`, `Q-019`). El código está congelado desde `T-F05-03`: un parche de código es una tarea de corrección con test primero (`AGENTS.md` §4, §10).
- **El motor no se parchea sin una versión nueva** (cada resultado lleva la huella del código del módulo; ADR-004).
- **Cambio de variable en la plataforma** (límite de escrituras, nivel de log, credencial): lo decide el responsable, se anota en el registro de §11 con la fecha y el valor (el límite en vigor no se puede leer del servicio: `Q-086`), y se reinicia.
- **Despliegue:** cada `push` a `main` redespliega (`portal/README.md:97 @ 5c089f8`). Orden de un despliegue ordinario: [manual §5](manual_operacion.md) y [despliegue](despliegue.md).
- **Parche urgente de seguridad:** misma ruta, con plazo de la severidad del incidente ([respuesta](respuesta_incidentes.md) §5).

## 4. Plan de mantenimiento y comunicación del impacto

El servicio es exigible de lunes a viernes de 8:00 a 18:00 (hora de Barcelona); las ventanas de mantenimiento propuestas son **fuera de ese horario** (resumen §13).

| Tarea | Impacto en el servicio | Cuándo |
|---|---|---|
| Revisión semanal, `fum.py` sin `--escriu`, `verifica`, `comprova`, `scripts/qualitat.py` | Ninguno (solo lectura; `fum.py --escriu` escribe y borra un fichero de prueba si no existe) | Cualquier momento |
| Actualización de dependencias de desarrollo o de acciones de CI | Ninguno en ejecución; si llega a `main`, redespliega | Cuando haya Pull Request |
| Despliegue (cualquier cambio en `main`) | **Reinicio.** Con volumen, el servicio deja de responder unos momentos; sin volumen, además se vacía el expediente (`portal/README.md:120 @ 5c089f8`) | Fuera de horario |
| Cambio de variable (contraseña, límite) | Reinicio | Fuera de horario, salvo urgencia |
| Rotación de la auditoría | Parada del servicio ([runbook](runbooks/auditoria_revisar_y_rotar.md)) | Fuera de horario |
| Restauración de una copia | El expediente cambia por completo; no escribir durante la operación (`docs/logs/T-004_20261214-2333.md` §8) | Avisar |

**Comunicación (propuesta).** Aviso a los validadores con al menos un día laborable de antelación para todo lo que reinicie o cambie el expediente, y aviso inmediato en una urgencia, con: qué, cuándo (desde–hasta), qué se pierde o qué hay que volver a hacer (por ejemplo, volver a pulsar «Avalua tots els mòduls…» y que KPI-01 se vuelva a medir) y a quién escribir. **Canal: no definido** (`Q-125`; `Q-135` es la misma pregunta). Las incidencias del repositorio son públicas y no deben llevar la dirección ni la credencial.

## 5. Dependencias, vulnerabilidades, licencias y SBOM

La aplicación solo usa la biblioteca estándar de Python; el único componente de terceros que se distribuye es Pyodide, fijado por versión, tamaño y huella en `portal/pyodide.lock.json`; las herramientas de desarrollo están en `requirements-dev.txt` con huellas (`scripts/sbom.py:6-9`, `requirements-dev.in:1-8 @ 5c089f8`).

### 5.1. Orden de la revisión mensual

```sh
python -m pip install --disable-pip-version-check --require-hashes -r requirements-dev.txt   # una vez
python scripts/qualitat.py dependencies llicencies sbom
```

Cada comprobación termina en «bé» o «MALAMENT»; una que no pudo ejecutarse no se da por buena (`scripts/qualitat.py:1-28`, `:356-392 @ 5c089f8`). Para todo: `python scripts/qualitat.py` (el CI hace lo mismo con `CEDIAL_EXIGEIX_PYODIDE=1`: `.github/workflows/qualitat.yml:20-52 @ 5c089f8`). Resultado de referencia del 2026-12-14 en el commit congelado: `dependencies` sin vulnerabilidades conocidas, `llicencies` 43 de 43 admitidas, `sbom` vigente.

| Comprobación | Qué hace | Si falla |
|---|---|---|
| `dependencies` | `pip-audit --require-hashes` sobre `requirements-dev.txt`; **necesita red** (`scripts/qualitat.py:289-290 @ 5c089f8`) | Subir la versión de la herramienta afectada; regenerar `requirements-dev.txt` con el comando de `requirements-dev.in:2-3` (`pip-compile --generate-hashes`; `pip-tools` no está fijado: `Q-079`); volver a pasar `qualitat.py`; Pull Request |
| `llicencies` | Cada componente declara una licencia admitida: las del software distribuido (Apache-2.0, BSD, ISC, MIT, MPL-2.0, PSF-2.0) y, solo para herramientas, GPL-2.0-or-later y LGPL-2.1-or-later (`scripts/qualitat.py:297-348 @ 5c089f8`) | Una licencia nueva o no declarada falla hasta que alguien la mira: decidir si se admite (añadirla exige tarea) o sustituir la herramienta |
| `sbom` | `python scripts/sbom.py --comprova`: el inventario CycloneDX 1.5 de `docs/generada/sbom.json` es el que se generaría ahora (`scripts/sbom.py:1-13`; `scripts/qualitat.py:293-294 @ 5c089f8`) | Tras cambiar una dependencia: `python scripts/sbom.py` reescribe `docs/generada/sbom.json`; revisar el cambio |

**Qué no cubre el SBOM** (lo dice él mismo): el intérprete de Python y Node de la plataforma, las acciones del CI, la imagen del análisis dinámico y el sistema operativo (`scripts/sbom.py:34-38 @ 5c089f8`). Cada una tiene su revisión en este documento (§5.3, §5.4).

Criterio de RNF-004: ningún hallazgo crítico o alto sin excepción vigente. El registro de excepciones es `docs/generada/seguridad/excepciones.md` (`T-F07-03`, en revisión; ninguna excepción está aprobada).

### 5.2. Pyodide

Una versión nueva de Pyodide cambia el entorno donde se ejecuta el motor y puede romper la reproducibilidad (OKR-02). Procedimiento: **No encontrado en el código ni en specs** una orden que actualice `portal/pyodide.lock.json` (el programa `portal/obte_pyodide.py` descarga y verifica contra el lock, no lo regenera: `portal/obte_pyodide.py:9-14 @ 5c089f8`). Mensualmente: mirar si hay una versión nueva o un aviso de seguridad (resumen INT-004: «Pyodide es software libre, sin contrato de soporte»); si se actualiza, es una tarea que reescribe el lock a mano, y no se despliega sin la batería completa, incluidas las pruebas del motor en el navegador comparadas byte a byte con la línea de órdenes (`.github/workflows/tests.yml:37-41 @ 5c089f8`). Procedimiento de actualización: `Q-138`.

### 5.3. Acciones de CI fijadas por huella (Q-078)

Todas las acciones están fijadas por SHA con la versión en un comentario (`.github/workflows/tests.yml:29-34`, `.github/workflows/qualitat.yml:26-30`, `:98-101` y los demás flujos @ 5c089f8), incluida la imagen de ZAP por su resumen (`.github/workflows/qualitat.yml:96-101 @ 5c089f8`). Eso evita que una etiqueta cambie por debajo, pero **nadie avisa de versiones nuevas ni de correcciones de seguridad**: no hay `.github/dependabot.yml` (`Q-078`).

Propuesta, hasta que `Q-078` se decida: revisión mensual a mano.

1. Listar las acciones: `git grep -h "uses:" .github/workflows/`.
2. Para cada una, comparar con la última versión publicada y mirar si hay avisos de seguridad.
3. Si hay cambio, un Pull Request que sustituya el SHA y el comentario de versión y deje pasar los flujos (`Proves`, `Qualitat`, `CodeQL`, `Portal`). Sin ejecución previa en GitHub no se sabe si un cambio rompe un flujo: los cinco flujos no se han ejecutado nunca.
4. Repetir con el resumen de la imagen de ZAP.

CodeQL se ejecuta además cada lunes a las 04:17 UTC (`.github/workflows/codeql.yml:10-12 @ 5c089f8`), lo que da una detección semanal automática de problemas de código **una vez que el repositorio tenga los flujos activos**.

### 5.4. Python, Node y la plataforma

`railpack.json` pide Python `3.12` y Node `24`, no una versión exacta (`railpack.json:3-7 @ 5c089f8`; `Q-079`). La batería se pasa también en Python 3.9, que es el mínimo admitido (`.github/workflows/tests.yml:22-26 @ 5c089f8`). Mensual: ver si Python 3.12 o Node 24 tienen avisos de seguridad y qué versión usa la plataforma (**no verificado**: no hay despliegue).

## 6. Revisión de accesos y permisos

La aplicación no tiene cuentas ni permisos por usuario: una credencial compartida o nada (resumen §3; `portal/README.md:105-107 @ 5c089f8`). Lo que se revisa trimestralmente, y siempre que cambie el grupo de validadores:

| Acceso | Qué se revisa | Dónde se anota |
|---|---|---|
| Credencial compartida | A quién se ha dado y cuándo; si alguien ya no valida, **se cambia** (`RS-03`: `docs/specs/seguridad/modelo_amenazas.md:122 @ 5c089f8`; [runbook](runbooks/cambiar_contrasena.md)) | Registro §11, con códigos de persona y no con nombres (el repositorio es público; `Q-089`) |
| Cuenta de Sliplane | Quién entra, con qué factores (`ramsestein`, USR-008) | Registro §11 |
| Repositorio de GitHub | Administradores y colaboradores, ramas protegidas (hoy `main` no lo está: `Q-019`), secretos `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` | Registro §11 |
| Acceso de Sliplane a GitHub (Repository Access) | Que solo vea este repositorio (`portal/README.md:84 @ 5c089f8`) | Registro §11 |
| Acceso al volumen y a los logs de la plataforma | Quién puede leerlos (`docs/specs/observabilidad.md:98`, `:243 @ 5c089f8`): **no verificado** | — |

Si un acceso no cuadra, es un [incidente](respuesta_incidentes.md).

## 7. Revisión periódica de copias

Política, ubicación y frecuencia de las copias: [`backups_y_restauracion.md`](backups_y_restauracion.md) (documento de `T-F09-04`; este no la fija). Revisión mensual, **sin tocar el servicio**:

1. Tomar la copia más reciente y comprobarla: `python portal/copia.py comprova copia.zip`; debe decir `Còpia correcta` y terminar con 0 (`portal/copia.py:540-544 @ 5c089f8`).
2. Restaurarla en una carpeta local vacía, no en el servicio: `python portal/copia.py restaura --copia copia.zip --desti <carpeta vacía>` (con el servicio de por medio no; la carpeta debe existir) (`portal/copia.py:547-572`, `:307-316 @ 5c089f8`). Comprueba por sí sola que lo escrito coincide con la copia.
3. Medir el tiempo y la edad de la copia: la edad es el RPO efectivo (resumen §13) y el tiempo, un indicio del RTO de 1 día laborable.
4. Anotar el resultado en §11. Una copia que no pasa `comprova` es un incidente S3 y se rehace.

## 8. Costes y consumo (`CT-74`)

**Lo que fija el resumen §14** (propuestas, sin confirmar): sin financiación específica; coste de infraestructura = el plan de Sliplane (**el importe falta**: `Q-011`); sin licencias de pago en el software; no se prevé coste en GitHub; **límite de consumo 20 €/mes**; aprueba el gasto `ramsestein`. El plan de la herramienta de IA del desarrollo corre a cargo del responsable (resumen §14).

**Seguimiento (propuesta):**

| Qué | Cómo | Frecuencia | Umbral | Si se supera |
|---|---|---|---|---|
| Gasto de Sliplane | Importe de la última factura o del panel de facturación (**no verificado** qué ofrece) | Mensual | 80 % de 20 € = 16 €: se avisa a sí mismo y se mira el consumo; 100 %: se decide subir el límite (lo aprueba `ramsestein`, `Q-011`) o recortar | Registro §11 y decisión |
| Consumo de recursos | CPU, memoria y volumen en el panel de la plataforma | Mensual; `AL-05` y `AL-06` entre medias (80 % durante 15 minutos / 80 % del volumen) | 80 % | Subir de plan solo si es repetido ([manual §9](manual_operacion.md)); lo aprueba el responsable |
| Consumo de la aplicación | `cedial_peticions_total`, `cedial_fitxers_expedient`, `cedial_auditoria_registres` | Semanal (§2) | `AL-06` | [Runbook de volumen](runbooks/disco_o_volumen_lleno.md) |
| Costes de CI | GitHub Actions: no se prevé coste (resumen §14); ver el uso de minutos en la cuenta | Mensual | Cualquier cargo | Revisar flujos |
| Plan de la herramienta de IA | Fuera del servicio | Mensual | Fuera del alcance de la operación | — |

**Estado de `CT-74`: `PENDING`.** No hay importe del plan de Sliplane (`Q-011`) ni se sabe qué ofrece su panel de facturación y de consumo; sin ellos no se puede comparar el gasto con el límite. El procedimiento está; los números, no.

## 9. Deuda técnica

Mensual: abrir `docs/generada/registro_defectos.md` y `docs/PREGUNTAS.md` y contar lo abierto; mirar la línea base de complejidad y duplicación del motor (`python scripts/qualitat.py motor`; `LINIA_BASE` = 57 / 14 / 163 / 13 / 4 desde `P-006`, que no puede empeorar: `scripts/qualitat.py:59-71`); mirar la lista de código que parece sobrar (`Q-082`, `Q-099`, `Q-100`). Cada punto se convierte en una tarea o se acepta con fecha. Dónde se lleva la lista de deuda, aparte de esos documentos: `Q-139`. El código está congelado; la deuda de código solo se paga con tareas de corrección aprobadas.

## 10. Seguimiento de los KPI (`CT-75`)

Los KPI son propuesta del resumen §2.2 (sin confirmar, `Q-003`); **ninguno se ha medido**. Responsable de todos: `ramsestein`. «Producción» en `CT-75` se lee como **entorno de validación**, porque no hay producción (ADR-009, `Q-133`).

| KPI | Meta | Fuente y cómo se mide | Frecuencia | Responsable | Si se desvía |
|---|---|---|---|---|---|
| KPI-01 Módulos evaluables | 19 de 19 | `cedial_moduls_avaluats` en `/metriques` o `fum.py --exigeix-moduls 19`, después de que alguien pulse «Avalua tots els mòduls que tenen entrada» (`portal/fum.py:31-32`, `:415-431 @ 5c089f8`). Cuenta ficheros `resultat.json`; no comprueba que cada uno sea de su entrada (`docs/specs/observabilidad.md:171 @ 5c089f8`) | Cada despliegue | `ramsestein` | `AL-08`: no avisar a los validadores; [motor no carga](runbooks/motor_no_carga.md); [rollback](rollback.md) |
| KPI-02 Concordancia con la decisión humana | ≥ 90 %, 0 discrepancias sin explicar | Acta de la prueba piloto (`MANUAL-CEDIAL.md:638-640` según el resumen); no hay medida automática y el piloto no tiene fecha (`Q-037`) | Cada piloto | `ramsestein` (funcional) | Abrir una incidencia por discrepancia sin explicar; revisar las reglas con el CEDIAL (fuera del proyecto) |
| KPI-03 Disponibilidad | ≥ 99 % mensual en horario laboral (≈ 2,2 h de margen) | `/salut` respondidas con 200 sobre las hechas en horario laboral; hoy solo la plataforma lo ve y **no se sabe qué guarda**; la vigilancia programada (`Q-024`) sería el registro | Mensual | `ramsestein` | Revisar los incidentes del mes; si se incumple, decidir con el responsable: ventana de despliegues, volumen, plan (`Q-031`) |
| KPI-04 Tiempo de evaluación del expediente completo | ≤ 120 s con el motor cargado | Prueba de rendimiento (`T-007`, `T-F06-04`; `tests/performance/carrega.py`). Medido en local con node: 0,538 s, **no en un navegador ni en el entorno desplegado** (`docs/logs/T-007_20261214-2332.md`, `Q-069`) | Cada versión | `ramsestein` | Perfilar y abrir una tarea de rendimiento |
| KPI-05 Observaciones jurídicas críticas abiertas | 0 al cierre de la validación | Recuento de incidencias (propuesta: las del repositorio, públicas: `Q-038`) | Quincenal | `ramsestein` | Decisión por observación; no cerrar la validación con una abierta |
| OKR-02.1 Reproducibilidad | 100 % byte a byte | Pruebas de `tests/test_motor_navegador.py` en el CI (resumen §2.1) | Cada versión | `ramsestein` | Una prueba roja bloquea el despliegue (`railpack.json:13 @ 5c089f8`) |

**Dashboard.** No hay herramienta de paneles (ADR-008). El diseño define tres vistas (plataforma, vigilancia, validación); las dos primeras dependen de la plataforma y de `Q-024`, la tercera es manual (`docs/specs/observabilidad.md:249-257 @ 5c089f8`). Mientras tanto, «el dashboard» es la tabla del §11 rellenada en cada revisión.

**Estado de `CT-75`: `PENDING`.** El procedimiento (frecuencia, responsable, fuente y acción si se desvía) está escrito; faltan las medidas, que exigen un entorno desplegado, y el soporte de la vigilancia.

## 11. Registro de revisiones (plantilla)

Una fila por revisión. Dónde se guarda: `Q-136` (no en una incidencia pública si contiene direcciones ni cifras sensibles de acceso). **Sin filas: no se ha hecho ninguna.**

| Fecha | Revisión | Resultado (orden y salida resumida) | Valor KPI o métrica | Acción y responsable | Siguiente |
|---|---|---|---|---|---|
| | | | | | |

## 12. Qué falta para cerrar `CT-73`, `CT-74`, `CT-75`

| Control | Documentado | Falta |
|---|---|---|
| `CT-73` Procedimiento de monitorización, mantenimiento, accesos y parches | Sí (§1 a §7, §9) | Aprobación; el sistema de alertas continuo (`Q-024`); decisión de `Q-078`; verificar en el entorno desplegado qué ve el responsable en Sliplane |
| `CT-74` Costes y consumo frente al límite | Procedimiento (§8) | Importe del plan y confirmación del límite de 20 €/mes (`Q-011`); qué ofrece el panel de Sliplane |
| `CT-75` KPI medidos, con dashboard, frecuencia y responsable | Frecuencia, responsable y acción (§10) | Entorno desplegado donde medirlos; la vigilancia programada; lectura de «producción» como validación |

## 13. Preguntas propuestas

Claves provisionales (`preguntas.json`). Ya existen y se citan por su número: `Q-003`, `Q-011`, `Q-018`, `Q-024`, `Q-025`, `Q-031`, `Q-038`, `Q-069`, `Q-078`, `Q-079`, `Q-086`, `Q-089`.

- `Q-133` — ¿«Producción» en `CT-75` se lee como entorno de validación, o el control se propone `N/A`?
- `Q-134` — ¿Se aprueban las periodicidades del §1 (semanal, mensual, trimestral) y el umbral del 80 % del límite de coste?
- `Q-135` — ¿Cómo y con qué antelación se avisa a los validadores de un mantenimiento? (misma cuestión que `Q-125`)
- `Q-136` — ¿Dónde se guarda el registro de revisiones del §11 y la lista de personas con acceso, dado que el repositorio es público?
- `Q-137` — ¿Qué pasa con las revisiones cuando `ramsestein` no está (R-010)?
- `Q-138` — ¿Cuál es el procedimiento para actualizar `portal/pyodide.lock.json` sin romper la reproducibilidad?
- `Q-139` — ¿Dónde se lleva la lista de deuda técnica (el registro de defectos, incidencias, ambos)?
