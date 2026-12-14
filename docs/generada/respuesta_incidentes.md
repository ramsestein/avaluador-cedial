# Respuesta a incidentes y continuidad — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F10-02`, control `CT-72`). Describe el código del commit `5c089f8`; las citas de código son `ruta:líneas @ 5c089f8`. Todo lo que lleva «propuesta» (clasificación, plazos, plantillas) lo ha escrito el agente para que el responsable lo apruebe o lo cambie: ninguna cifra de plazos viene del resumen.
> **Alcance:** el entorno de validación con datos ficticios (ADR-009). No hay producción.
> Documentos hermanos: [manual de operación](manual_operacion.md), [runbooks](runbooks/), [copias y restauración](backups_y_restauracion.md), [rollback](rollback.md), [operación continua](operacion_continua.md).

## 1. Quién responde: un riesgo declarado

`ramsestein` ocupa todos los roles: responsable del proyecto, funcional, técnico, de QA, de seguridad y contacto DPD (propuesto), de operación y de soporte (resumen §1; R-010). Es también quien responde a alertas y quien escala, y el único canal de escalado es él mismo (resumen §13).

**Riesgo (R-010, `Q-018`):** no hay suplente. Si no está disponible, nadie recibe ni atiende un incidente, y no hay una segunda persona que revise un cambio de emergencia en la autenticación, los datos, los secretos o la infraestructura (Estándar §7.6, CT-51). Además, quien responde es quien tiene la cuenta de Sliplane, el repositorio y los secretos: un incidente que afecte a su acceso no tiene respaldo. Este documento **no inventa** un suplente ni un contacto; deja la decisión como `Q-129`.

## 2. Qué es un incidente

Un hecho que degrada, interrumpe o compromete el servicio de validación, el expediente, la credencial o la auditoría, o que muestra que un control no funciona. Una alerta del catálogo (`AL-01`…`AL-14`, `docs/specs/observabilidad.md:193-208 @ 5c089f8`), una queja de un validador o un hallazgo en una revisión pueden abrir un incidente. Una petición rechazada por el servidor que hace su trabajo (`LLOC-404`, `DAD-413`, un `429` aislado) **no** es un incidente.

## 3. Clasificación de severidad (propuesta)

| Severidad | Criterio | Alertas y casos | Ejemplo |
|---|---|---|---|
| **S1 · Crítica** | El servicio no está disponible o no puede guardar, o hay indicio de manipulación de la auditoría o de uso de la credencial por un tercero | `AL-01`, `AL-02`, `AL-12`; credencial filtrada | Servicio caído; cadena de auditoría rota |
| **S2 · Alta** | Funciona con una función esencial rota, o un control de seguridad ha caído | `AL-03`, `AL-07`, `AL-08`, `AL-09`, `AL-14`; datos reales detectados en el expediente | Motor sin cargar; servicio abierto sin contraseña |
| **S3 · Media** | Degradación sin pérdida de función | `AL-04`, `AL-05`, `AL-06`, `AL-10`, `AL-13` | Latencia alta; volumen al 80 % |
| **S4 · Informativa** | Se anota y se revisa | `AL-11` | Un vaciado voluntario |

La gravedad de cada alerta es la del catálogo de diseño; las severidades S1–S4 son una agrupación propuesta. Un incidente sube de nivel si se descubre que afecta a datos reales (resumen R-005) o a la credencial.

## 4. Canales y contactos

| Qué | Canal | Fuente |
|---|---|---|
| Aviso interno y escalado | Incidencias del repositorio de GitHub; responsable `ramsestein` | Resumen §13 |
| Avisos automáticos | Solo la comprobación de salud de la plataforma (no verificada) y, si se construye, la vigilancia programada que avisa por GitHub (`Q-024`). Hasta entonces, solo la caída completa se detecta sola (R-015 propuesto) | `docs/specs/observabilidad.md:181-187 @ 5c089f8` |
| Validadores (usuarios del entorno) | No definido | `Q-125` (`Q-131` es la misma pregunta) |
| Proveedor de alojamiento (Sliplane) | «Soporte de Sliplane» (resumen INT-003); contacto, plan de soporte y plazos de respuesta: **No encontrado en el código ni en specs** | Resumen §9 |
| GitHub (repositorio, CI) | Soporte de GitHub (resumen INT-001) | Resumen §9 |
| Delegado de protección de datos de la institución | «El contacto con el delegado de protección de datos de la institución no consta» | Resumen §1 |
| Responsable del CEDIAL (órgano que decide las reglas) | No encontrado; no interviene en operación | Resumen §1 |

El repositorio es **público** (`docs/generada/repositorio.md` §2 @ `45703f0`): una incidencia pública nunca debe llevar credenciales, contenido del expediente, la dirección del servicio ni detalles explotables de una vulnerabilidad abierta. Dónde llevar el registro de un incidente de seguridad sin publicarlo: `Q-130`.

## 5. Plazos (propuesta)

El servicio solo es exigible de lunes a viernes de 8:00 a 18:00, hora de Barcelona, con 99 % mensual (resumen §13). Con una sola persona y sin guardias, los plazos se miden **en horario de servicio**; fuera de él, el siguiente hueco.

| Severidad | Primera respuesta (acuse y clasificación) | Contención o solución provisional | Cierre y análisis |
|---|---|---|---|
| S1 | 1 hora laborable | 4 horas laborables | Informe en 5 días laborables |
| S2 | 4 horas laborables | 1 día laborable | Informe en 10 días laborables |
| S3 | 1 día laborable | 5 días laborables | En la revisión periódica |
| S4 | En la revisión periódica | — | — |

El RTO del resumen es de 1 día laborable (§13): el plazo de contención de S1 es mucho menor que él a propósito, porque con RTO de un día un incidente S1 no resuelto en una mañana ya consume gran parte del margen. Es una propuesta (`Q-128`).

## 6. Procedimiento

1. **Detectar y acusar.** Anotar la hora, quién avisa y cómo. Abrir el registro del incidente (plantilla, §10) con un identificador `INC-AAAAMMDD-n`.
2. **Clasificar** (§3) y decidir si es un incidente de seguridad o de datos (§7).
3. **Diagnosticar** con el [runbook](manual_operacion.md#10-alertas-y-runbooks) que corresponda a la alerta y con el log por `correlation_id`.
4. **Contener.** Lo mínimo que impide que siga el daño: cambiar la contraseña ([runbook](runbooks/cambiar_contrasena.md)), parar el servicio (SIGTERM; se pierden las métricas y las tablas del límite, que están en memoria: `portal/serveix.py:1229-1230 @ 5c089f8`), volver a un commit bueno ([rollback](rollback.md)). Antes de tocar nada, **preservar evidencias** (§8).
5. **Recuperar.** Restaurar el expediente de una copia si hace falta ([runbook](runbooks/restaurar_expediente.md)); volver a comprobar con `python portal/fum.py <dirección> --escriu` y, tras un despliegue, `--exigeix-moduls 19` una vez evaluados los módulos.
6. **Comunicar** a los validadores el fin de la interrupción y, si el expediente cambió, qué se perdió (RPO).
7. **Cerrar con análisis de causa raíz** (§11) y medidas preventivas, que, si implican cambiar código, se convierten en una tarea (el código está congelado: `AGENTS.md` §4).

## 7. Incidente de seguridad y de datos

### 7.1. Lo que es ficticio y lo que es real

El expediente son **datos ficticios** y no hay datos de pacientes (resumen S-002, R-005): perder o filtrar el contenido del expediente no tiene, en principio, consecuencia legal ni clínica. **Lo que es real** es: la credencial compartida; la cuenta de Sliplane y del repositorio; el código y las reglas (públicos); y la **dirección de red de quien se conecta**, que queda en la auditoría como `origen` y puede ser un dato personal (`docs/specs/modelo_datos.md` §5 @ 5c089f8; `Q-022`). No hay control técnico que garantice que nadie introduzca datos reales (R-005).

### 7.2. Credencial comprometida (sospecha o confirmación)

1. Cambiar la contraseña: [`cambiar_contrasena.md`](runbooks/cambiar_contrasena.md). Los secretos del repositorio también (`.github/workflows/desplegament.yml:40-48 @ 5c089f8`).
2. Revisar la auditoría desde que pudo empezar: `desa`, `treu`, `buida` con la credencial buena, `autenticacio_fallida` antes ([`auditoria_revisar_y_rotar.md`](runbooks/auditoria_revisar_y_rotar.md)). Con una credencial correcta el actor sale como el usuario compartido, no como una persona (`portal/serveix.py:1000-1008 @ 5c089f8`).
3. Si el expediente fue alterado: restaurar de la última copia buena.
4. Si la credencial llegó a un fichero del repositorio, **cambiarla ya**: reescribir el historial no la recupera, porque el repositorio es público. El escaneo de secretos del CI mira todo el historial (`.github/workflows/qualitat.yml:54-65 @ 5c089f8`).
5. Cuánto tiempo estuvo expuesta, a quién se avisó y qué se cambió: al registro del incidente.

### 7.3. Se detecta información real en el expediente

Un validador introduce datos de pacientes o un expediente real (R-005):

1. Pedir que pare; **no** copiar ni mover el contenido.
2. Vaciar el expediente (`DELETE /dades/`, o la opción de la página) tras decidir con el responsable; antes, evaluar si hay copias (`portal/copia.py desa`) que contengan esos datos: **también hay que destruirlas** y registrar dónde estaban (el zip no va cifrado: `portal/copia.py:20-21 @ 5c089f8`).
3. El log del servicio no contiene el cuerpo de las peticiones ni el contenido (`AGENTS.md` §17), pero la plataforma puede guardar lo que dice su propia política: **no verificado**.
4. Avisar al DPD de la institución, **cuyo contacto no consta** (resumen §1). Si hay datos personales reales, los plazos y obligaciones legales no los fija este documento: los decide el DPD (`Q-132`).
5. Revisar cómo llegaron los datos y reforzar el aviso de uso (`portal/README.md:123 @ 5c089f8`).

### 7.4. Auditoría alterada (`AL-12`)

Copiar el fichero sin tocarlo, verificar, y buscar discrepancias entre la última huella anotada fuera del servidor, el log de la plataforma (`"audit": true`) y el fichero. La verificación detecta la alteración, no al autor ni la causa (`portal/auditoria.py:16-19 @ 5c089f8`). Si el servicio no arranca por esto, no borrar el fichero (`portal/auditoria.py:149-154 @ 5c089f8`).

### 7.5. Aviso de vulnerabilidades

Qué hacer si alguien informa de una vulnerabilidad en el código público: **No encontrado en el código ni en specs** (no hay `SECURITY.md` ni canal). Se propone responder por la misma vía de GitHub que usa el resto; decisión en `Q-130`.

## 8. Preservación de evidencias

Orden de volatilidad: lo que se pierde al reiniciar primero.

| Evidencia | Se pierde | Cómo preservarla |
|---|---|---|
| Métricas (`/metriques`) y tablas del límite | Al parar o reiniciar el proceso (`portal/serveix.py:361-362`, `:403 @ 5c089f8`) | Guardar la salida de `/metriques` antes de reiniciar |
| Log del servicio | Según la retención de la plataforma (**no verificada**) | Exportar el tramo del incidente desde el panel y guardarlo fuera del repositorio |
| Auditoría | No se pierde por reiniciar; sí si se borra el volumen | Copiar `.auditoria/registre.jsonl`, verificarlo y anotar su última huella (`portal/auditoria.py:218-232 @ 5c089f8`) |
| Expediente | Se sobrescribe al restaurar | `python portal/copia.py desa --origen <dirección> --sortida estado_incidente.zip` antes de restaurar (`portal/copia.py:527-537 @ 5c089f8`) |
| Versión desplegada | Cambia con cada despliegue | Anotar `cedial_info{versio=…}` y el commit (ver `Q-126`) |

Las evidencias que contengan `origen` (direcciones) o el contenido del expediente no van a un repositorio público.

## 9. RTO, RPO y dependencias críticas

### 9.1. Objetivos (resumen §13, propuestos)

| Objetivo | Valor propuesto | ¿Verificado con la prueba de restauración? |
|---|---|---|
| RTO | 1 día laborable | **`PENDING`**. La prueba de restauración la hace `T-F09-04` (`docs/generada/backups_y_restauracion.md`) y no se ha hecho en el entorno desplegado. En local, `portal/copia.py` restaura y comprueba 79 ficheros en una prueba automática dentro del límite de escrituras (`docs/logs/T-004_20261214-2333.md` §5.1); eso no mide un RTO real |
| RPO | Sin máximo fijado: los datos son ficticios y se regeneran con el expediente sintético; la copia cubre lo que los validadores quieran conservar | **`PENDING`**. `Q-032`: HU-010 pide no perder el trabajo de los validadores y las entradas propias no se regeneran. Mientras no haya una política de copias aprobada, el RPO efectivo es «desde la última copia hecha a mano» |

Para que el criterio «RTO y RPO verificados con la prueba de restauración» pase, `T-F09-04` debe medir el tiempo de una restauración completa en el entorno desplegado y compararlo con 1 día laborable.

### 9.2. Dependencias críticas

| Dependencia | Para qué | Si falla | Fuente |
|---|---|---|---|
| Sliplane | Aloja el servicio y el volumen | El servicio no existe. Sin respaldo: no hay otro entorno (ADR-009) | Resumen INT-003 |
| GitHub | Origen de la construcción (`main`), Actions, repositorio | No se puede desplegar ni verificar con el flujo; el servicio en marcha no se ve afectado | Resumen INT-001 |
| Pyodide (descarga desde las publicaciones de su repositorio, solo al construir) | Intérprete del motor | Falla la construcción: Sliplane deja la versión anterior (`railpack.json:11-12 @ 5c089f8`; `portal/README.md:80 @ 5c089f8`). Verificado por tamaño y huella contra `portal/pyodide.lock.json` | Resumen INT-004 |
| Volumen persistente | El expediente y la auditoría | Sin volumen, cada despliegue vacía el expediente (`portal/README.md:120 @ 5c089f8`; R-012) | Resumen §12 |
| Python 3.12 y Node 24 de la plataforma | Construir y arrancar | La construcción falla; versión anterior en marcha | `railpack.json:3-7 @ 5c089f8` |

El servidor no llama a ningún otro servicio en ejecución (resumen §9).

## 10. Plantilla del registro de incidencias

Una por incidente, con identificador `INC-AAAAMMDD-n`. Si el incidente es de seguridad, guardar el registro fuera del repositorio público (`Q-130`).

| Campo | Contenido |
|---|---|
| Identificador | `INC-AAAAMMDD-n` |
| Fecha y hora de detección / de inicio estimado / de fin | UTC y hora de Barcelona |
| Detectado por y cómo | Alerta (`AL-nn`), validador, revisión |
| Severidad | S1–S4 y por qué |
| Servicio e impacto | Qué parte del servicio y a quién afectó; tiempo sin servicio; datos perdidos (RPO) |
| Descripción | Hechos, con `correlation_id` y líneas del log |
| Cronología | Hora → acción |
| Contención y solución | Qué se hizo, con las órdenes y su resultado |
| Evidencias preservadas | Qué y dónde (§8) |
| Causa raíz | Resultado del análisis (§11) |
| Medidas preventivas | Acción, responsable, fecha; tarea o incidencia que la recoge |
| ¿Datos reales o credencial implicados? | Sí / no; a quién se avisó |
| Comunicación | A quién, cuándo, con qué texto |
| Cierre | Fecha y quién lo aprueba |

## 11. Análisis de causa raíz y lecciones aprendidas

En 5 días laborables tras un S1 y 10 tras un S2 (§5), por el responsable de operación (que es la misma persona que atendió el incidente: sin revisión independiente, R-010):

1. Qué pasó y qué se vio primero (la línea de log o la alerta).
2. Los porqués encadenados hasta una causa que se pueda cambiar (proceso, configuración, código, falta de control), no hasta una persona.
3. Qué funcionó y qué no en la detección, el runbook y la comunicación.
4. Medidas: cada una con responsable y fecha. Un cambio de código es una tarea nueva; un cambio de proceso, una actualización de este documento o del runbook.
5. El resultado se anota en el registro y, si cambia la operación, se actualizan los runbooks.

## 12. Simulacro

**Estado: `PENDING`. No hay simulacro registrado.** Un simulacro exige un servicio desplegado y a una persona; ninguno de los dos existe todavía (no se ha desplegado y el responsable pidió no tocar el repositorio).

Plan propuesto, para ejecutar una vez desplegado el entorno y antes de dar la validación por abierta:

| Elemento | Propuesta |
|---|---|
| Escenario 1 | «El volumen se vacía»: tras un `DELETE /dades/` voluntario (como lo haría un validador), se detecta con la auditoría (`buida`) y se restaura desde una copia con `portal/copia.py`; se mide el tiempo total |
| Escenario 2 | «Contraseña filtrada»: se cambia la contraseña, se reinicia, se comprueba con `fum.py` y se revisa la auditoría |
| Quién y cuándo | `ramsestein`, en horario de servicio y avisando antes a los validadores |
| Resultado a registrar | Fecha, escenario, tiempos de detección, de contención y de recuperación frente a §5 y al RTO de 1 día laborable, fallos de los runbooks y correcciones |
| Cierra | El criterio «simulacro registrado» de `T-F10-02` y la verificación del RTO (`T-F09-04`) |

Plantilla de registro del simulacro:

| Fecha | Escenario | Participantes | Detección | Contención | Recuperación | Resultado (PASS / FAIL / PENDING) | Hallazgos y acciones |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Sin celdas rellenadas: **no se ha hecho ningún simulacro**.

## 13. Qué falta para cerrar `CT-72`

| Criterio de la tarea | Estado | Falta |
|---|---|---|
| Contactos y escalado coinciden con el resumen | Documentado (§1, §4): `ramsestein`, incidencias de GitHub | Contactos de Sliplane y del DPD: no existen en el resumen |
| RTO y RPO verificados con la prueba de restauración | `PENDING` | `T-F09-04` en el entorno desplegado |
| Simulacro registrado con fecha, escenario y resultado | `PENDING` | Ejecutar el plan del §12 |
| Plantilla de incidencia con identificador, fecha, impacto, servicio, descripción, causa raíz, solución y medidas preventivas | Hecha (§10) | Aprobación |

## 14. Preguntas propuestas

Claves provisionales; las registra quien lanzó la tarea (`preguntas.json`).

- `Q-128` — ¿Se aprueban la clasificación S1–S4 y los plazos del §5, o se prefieren otros?
- `Q-129` — ¿Quién sustituye a `ramsestein` si no está disponible, y quién tiene acceso de emergencia a Sliplane, GitHub y los secretos? (relacionada con `Q-018`, R-010)
- `Q-130` — ¿Dónde se guarda el registro de un incidente de seguridad, dado que las incidencias del repositorio son públicas, y cómo se recibe un aviso de vulnerabilidad?
- `Q-131` — ¿Cómo se avisa a los validadores de una interrupción o de un cambio de credencial? (misma pregunta que `Q-125`)
- `Q-132` — ¿Quién es el DPD de la institución, y qué plazo y vía de aviso se siguen si se detectan datos personales reales en el entorno?
- `Q-140` — ¿Quién y cuándo ejecuta el simulacro del §12 (escenarios propuestos: expediente vaciado y contraseña filtrada)?
