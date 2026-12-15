# T-F09-06 — Checklist de preparación para producción, cumplimentada para el entorno de validación con datos ficticios

| Campo | Valor |
|---|---|
| Tarea | `T-F09-06` · tipo auditoría · control `CT-70` |
| Plantilla | `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md` v1.0 (§2–§15) |
| Commit auditado | `337288c` (rama `kodex/arranque-y-cierre`, solo local); código congelado desde `44207d0` en ese commit |
| Quién audita | Claude Code (agente de IA), modelo Claude Opus 5.5; subagente lanzado por el agente que coordina. No es la revisión de una segunda persona |
| Fecha | 2026-12-15 |
| Método | Lectura con `git show 337288c:<ruta>`. No se ha ejecutado código, pruebas, `scripts/qualitat.py` ni servidores. Las citas se han comprobado con un guion de solo lectura (§E) |
| Dictamen propuesto | **`REJECTED`** (§15). Pendiente de la decisión del responsable técnico |
| Estado propuesto de `CT-70` | `PENDING` (§18) |

> **Todo lo que sigue es propuesto, pendiente de aprobación del responsable.** Ningún estado es un `PASS` confirmado. Un control que a juicio de este auditor se cumple figura como `PENDING` con «Propuesto `PASS`»; un control no aplicable figura como «`N/A` propuesto» con su motivo. Las claves entre corchetes (`[C18]`, `[E09]`…) remiten a la tabla de evidencias de §E, que da cada cita `ruta:línea @ 337288c` con su fragmento literal.

## 0. Situación de partida (se dice una vez y vale para todas las filas)

1. **No hay producción ni se prevé.** El único entorno desplegado previsto es el entorno de validación con datos ficticios, un servicio de Sliplane que construye Railpack desde GitHub con `railpack.json` y sin Dockerfile [E06] [E12]. Por ADR-009, los controles de despliegue, salud, copias, restauración y operación se evalúan sobre ese entorno [E07], y los que solo tienen sentido con producción se proponen `N/A` uno a uno [E08]. Producción está fuera del alcance [E05]. **Esta checklist se rellena para el primer despliegue en el entorno de validación**, no para un despliegue a producción.
2. **El entorno de validación no existe** [E04] [E09]. Toda la evidencia de despliegue está en una plantilla sin rellenar [E10] [E11]. En esta checklist, todo lo que depende del entorno queda en `PENDING`.
3. **La rama no se ha subido, así que no hay ninguna ejecución de CI de ella** [C22]. **Ninguna tarea está aprobada**: en `337288c` hay 9 tareas en `tareas/pendientes/`, 64 en `tareas/revision/` y 0 en `tareas/terminadas/` (`git ls-tree`). **El responsable pidió no tocar la configuración del repositorio de GitHub** («No toques el repo», en la misma fila que [C18]). Estos tres hechos no se repiten en cada fila.
4. **Las precondiciones de la tarea no se cumplen**, y se ejecuta igualmente por la decisión «Todo seguido, apruebo al final» (`P-001`):
   - la puerta 1 no está superada [T02] [E21];
   - `T-F09-05` y `T-F07-07` están en `tareas/revision/`, no en `tareas/terminadas/` [T03];
   - no hay artefacto candidato, y la tarea pide ejecutarla con él [T01].
5. **El repositorio ha seguido avanzando después de `337288c`**: al terminar esta auditoría, HEAD es `e1a8e77`, 22 commits por delante (`git rev-list --count 337288c..HEAD`). Nada de ese tramo se evalúa aquí, pero tres cosas afectan a un futuro despliegue:
   - **El código ya no está congelado en `44207d0` para HEAD.** `a077c62` (`T-016`) cambia una línea de texto de `portal/expedient_demo.py` y añade pruebas en `tests/test_portal.py`. La ejecución registrada de 545 pruebas [E19] no cubre ese cambio.
   - El registro de defectos y la fila `CT-37` se han rehecho, sin auditar.
   - `T-F07-07` y `T-F10-04` se han vuelto a auditar, y `T-F05-03` tiene un dictamen nuevo. Solo se ha leído la línea del dictamen de cada uno (`git show HEAD:docs/auditorias/<ID>.md`): `REJECTED`, `CONDITIONAL` y `CONDITIONAL`. El resultado de esta checklist no cambia.
6. **Dictámenes de referencia (todos propuestos):**

| Dictamen | Resultado | Correcciones posteriores |
|---|---|---|
| Seguridad, `T-F07-07` | `REJECTED` [A01] | Documentos corregidos en `1b09870`, `f90107a`, `155072e`, `b3afad9`, `d0fa317` y `9220b12`, sin volver a auditar |
| Testing, `T-F06-07` | `REJECTED` [A07] | — |
| Operación, `T-F10-04` | `CONDITIONAL` [A12] | Corregido en `6edbc64`, `443c4de`, `747674a`, `280c7f2`, `cbc290e`, `02c752e` y `e3f9d58` |
| Incremento, `T-I01-09` | `CONDITIONAL` [A16] | — |
| Diseño base, `T-F02-02` | `REJECTED` [A19] | — |
| Mapa de incrementos, `T-F03-02` | `REJECTED` [A20] | — |

   `docs/CHECKLIST_TECNICO.md` no tiene ningún control en `PASS` [E14].

## 1. Dictamen propuesto: `REJECTED`

**El primer despliegue en el entorno de validación con datos ficticios no puede aprobarse con la evidencia de `337288c`.**

| Estado | Controles |
|---|---:|
| `PASS` | 0 |
| `FAIL` | 15 |
| `N/A` propuesto | 12 |
| `PENDING` | 140, de los que 72 son «Propuesto `PASS`» |

Recuento por guion sobre las tablas de §3–§12; el desglose está en §15.

La plantilla dice que un control obligatorio en `FAIL` o `PENDING` impide aprobar [E01], y la norma Kodex dice lo mismo [E03]. `CONDITIONAL` exige que no haya controles bloqueantes incumplidos [E02], y aquí hay quince en `FAIL`. Lo que más pesa:

- los dos dictámenes `REJECTED` de seguridad y de testing;
- cinco hallazgos altos sin excepción aprobada;
- la rama sin CI y sin Pull Request aprobado;
- ni alertas ni dashboards;
- ninguna prueba de recuperación en el entorno;
- ninguna aprobación por rol (§15).

**Lo que está bien hecho y se reconoce:**

- 545 pruebas correctas sobre `44207d0` [E19] [E20];
- cobertura del 95,0 % global y de entre el 92,4 % y el 100 % en la lógica crítica [C35];
- log estructurado, métricas y auditoría implementados y probados en local [C53] [C55a] [C58a];
- planes de despliegue, rollback, copias y runbooks escritos contra el código real.

## 2. Información del despliegue (Checklist §2)

| Campo | Valor |
|---|---|
| Aplicación | Avaluador CEDIAL |
| Proyecto | `CEDIAL-AVAL` (código propuesto, `Q-004`) [E18] |
| Versión | **No hay versión ni etiqueta.** Sin `CEDIAL_VERSIO`, la versión que se sirve es una huella del sitio construido, no un commit [D05] (`Q-047`; `Q-199`) |
| Repositorio | `ramsestein/avaluador-cedial` en GitHub (público, `main` sin proteger) [C01] |
| Commit / Tag | Sin candidato. Documentos auditados en `337288c`; código congelado en `44207d0` [E19]. HEAD ya no coincide (§0.5). Sin etiqueta |
| Entorno | **No es «Production».** Es el entorno de validación con datos ficticios (preproducción, ADR-009), un servicio en Sliplane que todavía no existe [E06] [E09] |
| Fecha prevista | Sin fecha de despliegue. La entrega objetivo propuesta de la versión de validación es el 2027-01-31 (`Q-004`) [E17] |
| Responsable técnico | `ramsestein` [E15] |
| Responsable de aprobación | `ramsestein` [R05]. No ha aprobado nada |
| Responsable de operación | Solo hay una propuesta: `ramsestein`, «mientras no se nombre a otra persona (Q-002)» [E16]. Sin suplente [M01] (`Q-129`) |
| Tipo de despliegue | Reemplazo directo de una sola instancia [D01]. Lo construye Railpack en Sliplane al integrar en `main`, con la batería completa dentro de la construcción [E12]. Arranca con `--adreca 0.0.0.0` [E13] |
| Riesgo estimado | **Alto**: una sola persona en todos los roles [E27], cinco hallazgos altos abiertos [S01], `main` sin proteger y despliegue automático [D02], y ninguna prueba en el entorno. Con datos ficticios, el impacto sobre las personas es bajo |

## 3. Requisitos y funcionalidad

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 3.1 | Los requisitos funcionales están documentados | `PENDING` | Existen en el resumen §4, pero el resumen es una propuesta sin aprobar [C03] y `CT-05` está en `FAIL` por las incoherencias entre RN y RF [C05b] |
| 3.2 | Los requisitos no funcionales están documentados | `PENDING` | Están en el resumen §5 como propuesta (p. ej., RNF-002) [E22]; resumen sin aprobar [C03] |
| 3.3 | Los criterios de aceptación están definidos | `PENDING` | Propuesto `PASS`: RF y CA sin desajustes [C05a]. Resumen sin aprobar [C03] |
| 3.4 | Las funcionalidades están implementadas | `PENDING` | Propuesto `PASS` con reservas: 545 pruebas correctas en `44207d0` [E19] [E20]. El diseño funcional no localiza RF-024 ni RF-028 [C61]. Nada se ha ejecutado en el entorno [E11] |
| 3.5 | Los flujos críticos han sido validados | `FAIL` | Ningún flujo crítico se ha probado en un navegador real [C33]; bloqueante B-3 del testing [A10]; sin UAT [U01] |
| 3.6 | Las reglas de negocio están verificadas | `PENDING` | Hay pruebas por módulo [C31a], pero las 45 incoherencias entre RN y RF [C05b] impiden afirmar que cada RN esté verificada contra su RF |
| 3.7 | No existen defectos críticos abiertos | `PENDING` | Propuesto `PASS` con reservas: ningún defecto se propone como crítico [F01], pero con una escala sin aprobar [C37b] (`Q-169`). Hay cinco hallazgos altos de seguridad abiertos [S01] |
| 3.8 | Las validaciones funcionales han sido aprobadas | `FAIL` | Nadie ha ejecutado la UAT [U01] [C40]; bloqueante B-1 [A08]. No hay conformidad del responsable funcional |

## 4. Arquitectura y código

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 4.1 | Arquitectura documentada | `PENDING` | Propuesto `PASS` en contenido [C06]. El diseño base está `REJECTED` por decisiones pendientes [A19] |
| 4.2 | Código revisado | `PENDING` | La revisión de código la escribió un agente, y ella misma dice que no cuenta como la revisión de otra persona [K02]. No hay segunda persona (R-010) [E27] |
| 4.3 | Pull Requests aprobados | `FAIL` | Cuatro commits entraron en `main` directamente, sin Pull Request [K01]. La rama de trabajo no está en `main` ni tiene Pull Request [K05]. `CT-21` está en `FAIL` [C21] |
| 4.4 | No existen cambios no autorizados | `PENDING` | No se puede afirmar: ninguna tarea está aprobada (§0.3), no se han cotejado los ficheros uno a uno [K04] y el código cambió después de la congelación (§0.5) |
| 4.5 | No existen dependencias innecesarias | `PENDING` | Propuesto `PASS`: la aplicación no añade ninguna dependencia [K03]. `Q-079` sigue abierta |
| 4.6 | No existen errores críticos de análisis estático | `PENDING` | Propuesto `PASS` para lo ejecutado en local. CodeQL, gitleaks y ZAP no se han ejecutado [C36] [X01] |
| 4.7 | La aplicación compila correctamente | `PENDING` | Propuesto `PASS` en local: la construcción es reproducible [Q01]. La construcción de Railpack (batería con Pyodide y sitio) no se ha ejecutado nunca en Sliplane [E12] [E09] |
| 4.8 | Las convenciones de código se cumplen | `PENDING` | Propuesto `PASS`: las herramientas están configuradas [C16] y se ejecutaron en local [C36]. No hay resultado de CI [C22] |
| 4.9 | Las decisiones arquitectónicas están documentadas | `PENDING` | Hay diez ADR [C09], todos en estado «Propuesto», entre ellos ADR-009, que define el único entorno [E06] |
| 4.10 | La documentación refleja el código real | `PENDING` | Hay discordancias registradas [C59] y no se ha hecho la auditoría de coherencia [C62] (`T-F08-05` sigue en `pendientes/`) |

## 5. Testing y calidad

### 5.1. Pruebas unitarias

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 5.1.1 | Pruebas unitarias implementadas | `PENDING` | Propuesto `PASS`: hay pruebas por RF y CA [C31a]; 545 pruebas en 46 ficheros [C12] |
| 5.1.2 | Pruebas ejecutadas | `PENDING` | Propuesto `PASS`: hay una ejecución registrada sobre `44207d0` [E19]. Falta la salida con `CEDIAL_EXIGEIX_PYODIDE=1`, que es la que usa la construcción [E12] [A18], y una ejecución de CI [C22] |
| 5.1.3 | Todas las pruebas obligatorias pasan | `PENDING` | Propuesto `PASS`: `codi=0` [E20]. Para la rama, Python 3.9 y Linux no se han ejecutado [C36] |
| 5.1.4 | Casos positivos cubiertos | `PENDING` | Propuesto `PASS` [C31a] |
| 5.1.5 | Casos negativos cubiertos | `PENDING` | Propuesto `PASS` [C31a] |
| 5.1.6 | Casos límite cubiertos | `PENDING` | Propuesto `PASS` [C31a] |
| 5.1.7 | Lógica crítica validada | `PENDING` | Los módulos críticos tienen entre un 92,4 % y un 100 % de cobertura [C35], pero la alteración del paquete solo se prueba en 7 de los 19 módulos [C31b] (B-3 [A10]) |

### 5.2. Pruebas de integración

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 5.2.1 | Pruebas de integración implementadas | `PENDING` | Propuesto `PASS`: integración con HTTP real [C32a] |
| 5.2.2 | Integraciones críticas verificadas | `PENDING` | INT-001 e INT-003 solo se comprueban leyendo la configuración; para INT-002 se propone `N/A` [C32c]. Nada se ha verificado en el entorno [V03] |
| 5.2.3 | Persistencia validada | `PENDING` | Propuesto `PASS` en local: el expediente se guarda en carpetas del servidor, y la copia y la restauración se probaron contra un servidor local [B03]. La fila `CT-32` propone `N/A` para la persistencia [C32b]; no la sigo (H-04). En el volumen del entorno, nada se ha verificado [V01] |
| 5.2.4 | Transacciones verificadas | `N/A` propuesto | No hay base de datos ni transacciones (ADR-006) [C65] |
| 5.2.5 | Manejo de errores comprobado | `PENDING` | Propuesto `PASS`: catálogo de códigos de error y `/salut` [C17]; errores sin detalle [C43a] |

### 5.3. E2E y regresión

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 5.3.1 | Flujos E2E críticos ejecutados | `FAIL` | Ninguno se ha ejecutado en un navegador real [C33]; `CT-33` está en `FAIL` parcial [A10] |
| 5.3.2 | Pruebas de regresión ejecutadas | `PENDING` | Propuesto `PASS`: regresión de 545 de 545 en local [C37a] [E19]. No cubre `a077c62` (§0.5) |
| 5.3.3 | No existen regresiones críticas | `PENDING` | Propuesto `PASS`: el dictamen de testing no encontró ninguna regresión [A11] |

### 5.4. Cobertura

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 5.4.1 | Cobertura calculada | `PENDING` | Propuesto `PASS` [C35] |
| 5.4.2 | Objetivo global de cobertura cumplido | `PENDING` | Propuesto `PASS`: 95,0 % frente al 80 % exigido [C35] |
| 5.4.3 | Lógica crítica suficientemente cubierta | `PENDING` | Propuesto `PASS`: entre el 92,4 % y el 100 % frente al 90 % exigido [C35]. El JavaScript no se mide (reservas de `CT-35`) |
| 5.4.4 | No existen exclusiones injustificadas | `PENDING` | Propuesto `PASS`: las exclusiones están justificadas [C35] |

### 5.5. Rendimiento

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 5.5.1 | Pruebas de rendimiento realizadas cuando corresponda | `PENDING` | Solo hay medida local [C38]; el entorno desplegado no se ha medido [H01] |
| 5.5.2 | Tiempos de respuesta aceptables | `PENDING` | Cumple en local con la máquina sin saturar [H02]. RNF-001 en navegador y en el entorno desplegado sigue sin medir [A09] |
| 5.5.3 | Capacidad de concurrencia validada | `PENDING` | Medida local con 20 clientes [H02]; en el entorno, sin medir [H01] |
| 5.5.4 | Consultas críticas optimizadas | `N/A` propuesto | No hay base de datos ni consultas (ADR-006) [C65] |
| 5.5.5 | Timeouts definidos | `PENDING` | Propuesto `PASS`: la arquitectura define tiempos, cola y reintentos [C06]. `Q-083` (el motor no tiene tiempo máximo en la página) sigue abierta |

## 6. Seguridad y ciberseguridad

### 6.1. Gobierno y riesgos

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 6.1.1 | Activos, servicios, APIs, datos e integraciones inventariados | `PENDING` | Propuesto `PASS`: activos AC-01 a AC-11 [C10] e inventario de datos personales [C07] |
| 6.1.2 | Clasificación de la información y requisitos de privacidad revisados | `PENDING` | Solo hay datos ficticios [E25]. El contacto con el delegado de protección de datos no consta [E26] (`Q-132`). Resumen sin aprobar [C03] |
| 6.1.3 | Modelo de amenazas actualizado | `PENDING` | Propuesto `PASS` [C45b]. El hallazgo de AU-04 no estaba en el modelo [A05]; se corrigió después, sin volver a auditar |
| 6.1.4 | Registro de riesgos con responsables y tratamiento definido | `PENDING` | Falta que el responsable acepte por escrito los riesgos residuales [A15] (`Q-170`) |
| 6.1.5 | Las excepciones de seguridad tienen aprobación, controles compensatorios y fecha de caducidad | `FAIL` | Ninguna excepción está aprobada [S03]; bloqueante AU-01 [A02] |

### 6.2. Identidad y aplicación

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 6.2.1 | Autenticación validada | `PENDING` | Propuesto `PASS` en el código [C42]. En el entorno no se ha verificado [V02]: faltan las variables de Sliplane (`Q-120`) y, si faltan, el servicio arranca abierto en `0.0.0.0` [E13] (`Q-149`) |
| 6.2.2 | MFA aplicado a accesos privilegiados cuando corresponde | `PENDING` | La aplicación no tiene cuentas (excepción EX-03, sin aprobar) [S04]. Los accesos privilegiados son las cuentas de Sliplane y de GitHub: la revisión trimestral prevé comprobar sus factores, y no se ha hecho [O02] |
| 6.2.3 | Autorización comprobada en servidor y por recurso | `PENDING` | Hay una credencial compartida, sin roles ni permisos por recurso: es la excepción EX-03, sin aprobar [S04] [S03] |
| 6.2.4 | Permisos revisados y ajustados al mínimo privilegio | `PENDING` | Los flujos tienen permisos de solo lectura [C45a]. El acceso al volumen y a los logs no se ha verificado [O03] (`Q-124`) |
| 6.2.5 | Sesiones, tokens y recuperación de credenciales protegidos | `N/A` propuesto | No hay sesiones, cookies, tokens ni recuperación de credenciales (ADR-006) [S02]. El `N/A` lo aprueba el responsable |
| 6.2.6 | Validación de entradas y límites de tamaño, tiempo y consumo definidos | `PENDING` | Propuesto `PASS` [C43a] |
| 6.2.7 | Protección frente a inyecciones, XSS, CSRF, SSRF y traversal | `PENDING` | Entradas y CSRF: propuesto `PASS` [C43a]. SSRF y SQL: `N/A` propuesto [C43b]. HS-02 sigue abierto y es alto con la escala común propuesta [C43c] [S01] |
| 6.2.8 | APIs protegidas con autenticación, autorización, CORS y rate limiting | `PENDING` | CORS y el límite de escrituras están implementados [C43a]. HS-02 sigue abierto [C43c]. El límite de peticiones no tiene requisito en el resumen (`Q-026`) [A19] |
| 6.2.9 | Gestión de errores sin revelar información interna | `PENDING` | Propuesto `PASS`: errores sin detalle [C43a] |

### 6.3. Datos, secretos e infraestructura

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 6.3.1 | TLS habilitado y cifrado en reposo aplicado cuando corresponde | `PENDING` | El TLS lo termina la plataforma: no se ha verificado y no hay HSTS [S05] (`Q-157`). Sin cifrado en reposo [C44c] |
| 6.3.2 | Claves gestionadas, rotadas y separadas por entorno | `PENDING` | Los secretos van por entorno [C44a], y hay un solo entorno desplegado [E06]. Falta decidir quién crea y custodia los secretos (`Q-103`). La rotación tiene runbook, sin ejecutar |
| 6.3.3 | Secretos correctamente protegidos | `FAIL` | Hay dos hallazgos altos sobre secretos, abiertos y sin excepción aprobada [S01] [S03]: HS-01, la credencial viaja por `http://` [C44b], y HS-15, los secretos del CI (`Q-148`) |
| 6.3.4 | No existen credenciales en el repositorio, imágenes, artefactos ni logs | `PENDING` | Propuesto `PASS`: la búsqueda por patrones no encontró nada en el repositorio y el log no lleva datos sensibles [C44a]. `gitleaks` no se ha ejecutado [X02] |
| 6.3.5 | Dependencias, licencias y procedencia revisadas | `PENDING` | Propuesto `PASS` para SBOM y licencias [C47]. Lo que construye Sliplane no queda ligado a un commit [D05] (`Q-047`) |
| 6.3.6 | Imágenes Docker, infraestructura y configuración endurecidas y escaneadas | `PENDING` | Para imágenes e infraestructura como código se propone `N/A`: no hay Dockerfile, construye Railpack [X04] [C19]. La imagen de Railpack y la configuración de Sliplane no se pueden verificar desde el repositorio. El servicio arranca escuchando en `0.0.0.0` [E13] (`Q-149`) |
| 6.3.7 | SBOM y procedencia del artefacto disponibles cuando corresponde | `PENDING` | El SBOM está al día, con 43 componentes [C47]. La procedencia de lo desplegado no queda ligada a un commit [D05] |
| 6.3.8 | Copias de seguridad cifradas, aisladas y restauradas en una prueba | `FAIL` | La copia no va cifrada [B01]; el aislamiento y la protección contra borrado no están cubiertos [C67]; la restauración solo se ha probado contra un servidor local [B03]. Si con datos ficticios se acepta la copia sin cifrar, hace falta una excepción aprobada (`Q-108`) |

### 6.4. Pruebas y vulnerabilidades

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 6.4.1 | SAST, DAST, SCA, Secret Scanning y otros análisis aplicables ejecutados | `PENDING` | Se han hecho el SCA, el SAST de Python y la búsqueda de secretos por patrones. CodeQL, gitleaks y ZAP no tienen resultado [X01] [X02] [X03] (bloqueante AU-03 [A04]) |
| 6.4.2 | Pruebas de autorización, sesiones, entradas y APIs realizadas | `PENDING` | Hay pruebas automáticas de entradas y límites [C43a]. No hay prueba de penetración [P01] |
| 6.4.3 | Pruebas de penetración o revisión especializada realizadas cuando el riesgo lo exige | `PENDING` | Nadie ha hecho la prueba [P01]; bloqueante AU-02 [A03]. `T-F07-05` sigue en `pendientes/`; quién la hace lo deciden `Q-091` a `Q-093` |
| 6.4.4 | No existen vulnerabilidades críticas o altas sin resolver o sin excepción formal vigente | `FAIL` | Hay cinco hallazgos altos abiertos [S01] y ninguna excepción aprobada [S03]; bloqueante AU-01 [A02] |
| 6.4.5 | Hallazgos corregidos, reprobados y documentados con evidencia | `PENDING` | El registro de defectos tiene 71 abiertos [C37c]. Lo que pidió `T-F07-07` se corrigió en los documentos, sin volver a auditar (§0.6) |

### 6.5. Respuesta y uso de IA

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 6.5.1 | Procedimiento de respuesta a incidentes, contactos y escalado definidos | `PENDING` | Está documentado, con una sola persona (R-010) [C72] y sin suplente [M01] (`Q-129`). El contacto del proveedor no consta [I01] |
| 6.5.2 | RTO, RPO, rollback y recuperación probados cuando corresponda | `FAIL` | Sin simulacro [I02], sin prueba de rollback [R02] y con la restauración probada solo en local [B03]. El criterio 3 de `T-F10-04` está en `FAIL` y sus condiciones C-1 y C-2 siguen abiertas [A13] [A14] |
| 6.5.3 | Si se usa IA, la herramienta, el proveedor y el tratamiento de datos están autorizados | `PENDING` | Dos de los modelos usados no figuran en el resumen §11.1 [G03] (`Q-175`), que además está sin confirmar |
| 6.5.4 | Si se usa IA, no se han enviado secretos, datos personales ni información confidencial sin autorización | `PENDING` | Propuesto `PASS`: no consta que se hayan enviado [G02]. Depende de que se apruebe el §11.1 |
| 6.5.5 | Si la aplicación incorpora IA, se han revisado fuga de datos, inyección de prompts, permisos, salidas y abuso | `N/A` propuesto | La aplicación no incorpora ningún modelo [G01] [E23] |

## 7. Logs y observabilidad

### 7.0. Requisitos de producción (evaluados sobre el entorno de validación, ADR-009)

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 7.0.1 | La monitorización está prevista desde el diseño | `PENDING` | Propuesto `PASS` para el diseño [C11] |
| 7.0.2 | Logs estructurados con contexto operativo suficiente | `PENDING` | Propuesto `PASS` [C53] |
| 7.0.3 | Métricas mínimas de tráfico, errores, latencia y recursos | `PENDING` | Hay 12 métricas [C55a], pero faltan las de recursos [C55b] |
| 7.0.4 | Existen dashboards y alertas con responsables definidos | `FAIL` | No hay ningún dashboard [C56] [N02] ni ninguna alerta configurada o evaluada [N01] [C57a] |
| 7.0.5 | La operación incluye procedimientos de diagnóstico y respuesta a incidentes | `PENDING` | El manual y los runbooks están escritos, pero `CT-71` todavía no se propone `PASS` [C71]. Sin simulacro [I02] |
| 7.0.6 | El despliegue se realiza mediante Docker o un equivalente documentado y validado | `PENDING` | El equivalente está documentado: Railpack, sin Dockerfile (ADR-003) [C19] [E12]. No está validado, porque nunca se ha construido en Sliplane [E09] |
| 7.0.7 | Health checks, variables de entorno y validación de salud antes de aprobar | `PENDING` | `/salut` y las variables están definidos [C17] [C60]. La validación de salud del entorno está en una plantilla sin rellenar [V02] [E10] |
| 7.0.8 | Existe procedimiento de rollback y recuperación probado | `FAIL` | El procedimiento existe, pero no se ha probado [R02] y no hay simulacro [I02] (C-1 de `T-F10-04` [A13]) |

### 7.1. Logging

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 7.1.1 | Logging implementado | `PENDING` | Propuesto `PASS` [C53] |
| 7.1.2 | Logs estructurados | `PENDING` | Propuesto `PASS` [C53] |
| 7.1.3 | Niveles de log definidos | `PENDING` | Propuesto `PASS` [C53] |
| 7.1.4 | Errores relevantes registrados | `PENDING` | Propuesto `PASS` [C53] |
| 7.1.5 | Logs de operaciones críticas | `PENDING` | Propuesto `PASS` [C53] |
| 7.1.6 | No se registran secretos | `PENDING` | Propuesto `PASS` [C53] [C44a] |
| 7.1.7 | No se registran datos sensibles innecesarios | `PENDING` | Propuesto `PASS` [C53] |
| 7.1.8 | Política de retención definida | `PENDING` | Falta la política de retención del log [N04] (`Q-121`) |
| 7.1.9 | Acceso a logs controlado | `PENDING` | El acceso al log de la plataforma no se ha verificado [O03] [N04] (`Q-121`) |

### 7.2. Trazabilidad

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 7.2.1 | Correlation ID implementado | `PENDING` | Propuesto `PASS` [C54b] |
| 7.2.2 | Trace ID implementado cuando corresponda | `PENDING` | Propuesto `PASS` [C54b] |
| 7.2.3 | Propagación entre servicios | `N/A` propuesto | Es un solo proceso, sin llamadas a otros servicios (ADR-008) [C54a] |
| 7.2.4 | Operaciones críticas trazables | `PENDING` | Propuesto `PASS`: log por petición y auditoría [C53] [C58a] |
| 7.2.5 | Errores correlacionables | `PENDING` | Propuesto `PASS`: cada línea de log lleva identificador de correlación y código de error [C17] |
| 7.2.6 | Trazas verificadas | `PENDING` | Solo se han verificado con pruebas locales; la parte del entorno está en una plantilla sin rellenar [V04] [E10] |

### 7.3. Métricas

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 7.3.1 | Métricas de disponibilidad | `PENDING` | La disponibilidad acumulada del mes está sin construir [N03] (`Q-024`). RNF-002 sin medir [A09] |
| 7.3.2 | Métricas de errores | `PENDING` | Propuesto `PASS` [C55a] |
| 7.3.3 | Métricas de latencia | `PENDING` | Propuesto `PASS` [C55a] |
| 7.3.4 | Métricas de recursos | `PENDING` | No las hay. Las daría Sliplane, y no se ha verificado [C55b] |
| 7.3.5 | Métricas de negocio cuando corresponda | `PENDING` | Propuesto `PASS` en el código [C55a]. Ningún KPI se ha medido en el entorno [C75] |

### 7.4. Dashboards y alertas

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 7.4.1 | Dashboard preparado | `FAIL` | No hay ningún dashboard implementado [N02] [C56] |
| 7.4.2 | Alertas configuradas | `FAIL` | No hay ninguna alerta configurada [N01] [C57a] ni un sistema de alertas continuo [M03] |
| 7.4.3 | Umbrales definidos | `PENDING` | Propuesto `PASS` para el diseño: 14 alertas con umbral [C57b]. Los umbrales de rollback no están definidos [R03] (`Q-105`) |
| 7.4.4 | Responsables de alertas definidos | `PENDING` | `ramsestein`, como propuesta sin confirmar [C57b] [E16]. Sin suplente [M01] (`Q-129`). Quién vigila lo decide `Q-024` |
| 7.4.5 | Alertas probadas | `PENDING` | No hay alertas que probar [N01]. El procedimiento de prueba está escrito y su evidencia, pendiente [N05] |
| 7.4.6 | Procedimientos de actuación disponibles | `PENDING` | Propuesto `PASS`: diez runbooks [C71b] |

### 7.5. Auditoría

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 7.5.1 | Auditoría implementada para acciones sensibles | `PENDING` | Propuesto `PASS` [C58a] |
| 7.5.2 | Identificación del actor | `PENDING` | El actor que queda registrado es la credencial compartida, no la persona [C58b]; excepción EX-03 sin aprobar [S04] |
| 7.5.3 | Registro de acciones | `PENDING` | Propuesto `PASS` [C58a] |
| 7.5.4 | Integridad de registros | `PENDING` | Propuesto `PASS`: cadena SHA-256 verificable [C58c]. Qué pasa con la cadena en un rollback lo pregunta `Q-106` |
| 7.5.5 | Política de retención y acceso | `PENDING` | La retención está sin decidir (`Q-122`, `Q-150`) y el acceso al volumen sin verificar [O03] (`Q-124`) |

## 8. Base de datos y persistencia

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 8.1 | Modelo de datos validado | `PENDING` | Propuesto `PASS` en contenido [C07], sin aprobar |
| 8.2 | Migraciones versionadas | `N/A` propuesto | No hay base de datos ni migraciones (ADR-006) [C65] |
| 8.3 | Migraciones revisadas | `N/A` propuesto | Mismo motivo [C65] |
| 8.4 | Compatibilidad con versiones anteriores comprobada cuando corresponda | `N/A` propuesto | Es el primer despliegue: no hay versión ni datos anteriores [R01] [D06]. Desde el segundo despliegue aplica al formato del expediente, que no ha cambiado [C65] |
| 8.5 | Integridad referencial | `N/A` propuesto | No hay base de datos relacional [C65] |
| 8.6 | Índices revisados | `N/A` propuesto | Mismo motivo [C65] |
| 8.7 | Consultas críticas optimizadas | `N/A` propuesto | Mismo motivo [C65] |
| 8.8 | Backups configurados | `PENDING` | `portal/copia.py` existe [C67]. Falta decidir dónde se guardan las copias [B04] (`Q-107`); el RPO no tiene máximo [E25] (`Q-032`); en el entorno no hay nada configurado [E09] |
| 8.9 | Restauración probada | `PENDING` | Probada en local [B03] [B02]; en el entorno, no [I03] (C-2 de `T-F10-04` [A14]) |
| 8.10 | Política de retención definida | `PENDING` | La retención de las copias es una propuesta sin base en el resumen [B05]. La del log y la de la auditoría están en `Q-121` y `Q-122` |
| 8.11 | Permisos de acceso revisados | `PENDING` | El acceso al volumen no se ha verificado [O03] (`Q-124`) |

## 9. Infraestructura y configuración

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 9.1 | Los entornos decididos en el resumen §12 existen y están separados | `PENDING` | El entorno local y el de pruebas existen. El de validación está sin desplegar ni verificar [E04] [E09]. Producción está fuera del alcance [E05] [E06]. El servicio se crea en el primer despliegue (`Q-103`) |
| 9.2 | Configuración de producción revisada | `PENDING` | Se evalúa sobre el entorno de validación [E07]. Su configuración no existe todavía [E09]; las variables previstas están documentadas [C60]. Las variables de Sliplane y los pasos «...» de Railpack son `Q-120` |
| 9.3 | Variables de entorno definidas | `PENDING` | Propuesto `PASS` en el papel: 10 variables con valor por defecto [C60]. Aún no están cargadas en Sliplane [V01] |
| 9.4 | Secretos externalizados | `PENDING` | Propuesto `PASS` en el código [C44a]. Quién los crea y custodia es `Q-103` |
| 9.5 | Recursos suficientes | `PENDING` | Los recursos y los límites no constan [D07]. El plan y el importe de Sliplane están sin confirmar [C74] (`Q-011`) |
| 9.6 | Límites de recursos definidos | `PENDING` | No constan [D07]; la comprobación está en una plantilla sin rellenar [V01] |
| 9.7 | Health Checks configurados | `PENDING` | `/salut` está implementado [C17]. Su configuración en la plataforma no se ha verificado [V01] [V02] |
| 9.8 | Dependencias externas disponibles | `PENDING` | La construcción descarga Pyodide y necesita internet [D09]. Las integraciones no se han verificado en el entorno [V03] |
| 9.9 | DNS, certificados y conectividad revisados | `PENDING` | TLS sin verificar y sin HSTS [S05] (`Q-157`) |
| 9.10 | Accesos de infraestructura controlados | `PENDING` | El acceso al volumen y a los logs no se ha verificado [O03]. Nadie tiene acceso de emergencia como suplente [M01] (`Q-129`). El repositorio es público y `main` no está protegida [C01] |

## 10. CI/CD y despliegue

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 10.1 | Pipeline CI operativo | `FAIL` | `CT-18`: un CI en rojo no bloquea [C18], y la rama no tiene ninguna ejecución [C22] |
| 10.2 | Pipeline CD operativo | `PENDING` | No hay pipeline de CD propio [C63]: despliega Sliplane desde `main` con Railpack, y nunca se ha ejecutado [E09]. Sliplane no espera al CI [D08] (`Q-104`) |
| 10.3 | Build reproducible | `PENDING` | Propuesto `PASS` en local [Q01]. No se ha comprobado entre máquinas distintas ni en Railpack |
| 10.4 | Artefacto versionado | `PENDING` | No hay artefacto propio ni etiqueta, y lo desplegado no queda ligado a un commit [D05] (`Q-047`; `Q-199`) |
| 10.5 | Artefacto validado | `PENDING` | La construcción ejecuta la batería con Pyodide [E12], pero nunca se ha ejecutado, y falta esa salida [A18] (`Q-185`) |
| 10.6 | Despliegue en staging realizado | `PENDING` | El entorno de validación hace de staging [E06], y no existe [E09] [E11] |
| 10.7 | Smoke Tests superados | `PENDING` | `portal/fum.py` y el flujo «Verifica el desplegament» existen, pero no se han ejecutado contra el entorno [V02] [E10] |
| 10.8 | Integraciones verificadas | `PENDING` | Plantilla sin rellenar [V03] [E10] |
| 10.9 | Migraciones preparadas | `N/A` propuesto | El paso 5 del plan es `N/A` propuesto [D03]: no hay base de datos [C65] |
| 10.10 | Estrategia de despliegue definida | `PENDING` | Propuesto `PASS`: reemplazo directo de una sola instancia, justificado [D01] |
| 10.11 | Aprobación de producción obtenida | `PENDING` | No hay producción [E06]. La aprobación del despliegue en el entorno de validación no existe, y ninguna herramienta la garantiza [D02] (`Q-104`, `Q-109`). La tabla de aprobaciones está vacía (§15) |
| 10.12 | Rollback documentado | `PENDING` | Propuesto `PASS`: `docs/generada/rollback.md` §1–§8; la prueba sigue en `PENDING` [C66] |
| 10.13 | Rollback probado cuando el riesgo lo requiere | `PENDING` | No hay prueba de rollback [R02]. El primer despliegue no tiene a qué volver [R01], así que la prueba solo es posible después del primero y tiene que hacerse antes del segundo. La opción A está sin verificar [R04]. A diferencia de 6.5.2 y 7.0.8, este control no incluye la recuperación ni el simulacro |

## 11. Operación y soporte

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 11.1 | Responsable de operación definido | `PENDING` | Solo hay una propuesta: `ramsestein`, «mientras no se nombre a otra persona (Q-002)» [E16]. Sin suplente [M01] |
| 11.2 | Responsable de soporte definido | `PENDING` | La misma propuesta [E16] |
| 11.3 | Procedimiento de incidencias | `PENDING` | Propuesto `PASS` en lo documental [C72]. Sin simulacro [I02] |
| 11.4 | Procedimiento de escalado | `PENDING` | Se escala a la misma persona [C72] [E27]; sin suplente [M01] (`Q-129`) |
| 11.5 | Runbooks disponibles | `PENDING` | Propuesto `PASS`: diez runbooks [C71b] |
| 11.6 | Contactos de proveedores disponibles | `FAIL` | El contacto, el plan de soporte y los plazos de Sliplane no constan [I01] (`Q-200`) |
| 11.7 | Procedimiento de recuperación | `PENDING` | Propuesto `PASS` en lo documental: restauración con `portal/copia.py` [R06]. No se ha probado en el entorno [I03] |
| 11.8 | Objetivos RTO y RPO definidos cuando corresponda | `PENDING` | RTO propuesto de 1 día laborable [E24]; RPO sin máximo [E25] (`Q-032`). Ninguno está aprobado |
| 11.9 | Costes y consumo monitorizados | `PENDING` | `CT-74` sigue en `PENDING` [O01] [C74] (`Q-011`) |

## 12. Documentación

| N.º | Control | Estado | Evidencia y motivo |
|---|---|---|---|
| 12.1 | README actualizado | `PENDING` | Propuesto `PASS` [C20]. Falta comprobarlo en una máquina limpia |
| 12.2 | Arquitectura actualizada | `PENDING` | Propuesto `PASS` [C06], con las discordancias registradas [C59] |
| 12.3 | APIs documentadas | `PENDING` | Propuesto `PASS` [C08] |
| 12.4 | Modelo de datos actualizado | `PENDING` | Propuesto `PASS` [C07] |
| 12.5 | Configuración documentada | `PENDING` | Propuesto `PASS` [C60] |
| 12.6 | Testing documentado | `PENDING` | Propuesto `PASS` [C12] |
| 12.7 | Seguridad documentada | `PENDING` | Los documentos se corrigieron después del dictamen `REJECTED` [A01], sin volver a auditar (§0.6) |
| 12.8 | Observabilidad documentada | `PENDING` | Propuesto `PASS` [C11] |
| 12.9 | Despliegue documentado | `PENDING` | Propuesto `PASS` en el papel: once pasos [D03] [D04]. Sin probar [E09]; el canal de comunicación está sin definir (`Q-125`) |
| 12.10 | Rollback documentado | `PENDING` | Propuesto `PASS` [C66] |
| 12.11 | Runbooks disponibles | `PENDING` | Propuesto `PASS` [C71b] |

## 13. Plan de despliegue y plan de rollback (Checklist §13)

**Secuencia de ejecución.** Está en `docs/generada/despliegue.md` §7, que recorre los once pasos de la plantilla.

| # | Paso | Dónde está | Estado propuesto |
|---|---|---|---|
| 1 | Confirmar aprobación | `despliegue.md` §3 | `PENDING`: ninguna herramienta la garantiza [D02] y nadie ha aprobado |
| 2 | Verificar versión y artefacto | `despliegue.md` §8, riesgo 3 | `PENDING`: la versión no queda ligada a un commit [D05] |
| 3 | Comprobar estado de infraestructura | `evidencia_staging.md` §3 | `PENDING` [V01] [D07] |
| 4 | Verificar backups | `despliegue.md` §5.2, paso 2 | `PENDING`: la copia previa es obligatoria [M02], pero no hay entorno |
| 5 | Ejecutar migraciones aprobadas | `rollback.md` §4 | `N/A` propuesto [D03] |
| 6 | Desplegar aplicación | `despliegue.md` §5.2, paso 4 | `PENDING`: no se ha hecho nunca [E09] |
| 7 | Ejecutar health checks | `despliegue.md` §6 | `PENDING` [V02] |
| 8 | Ejecutar smoke tests | `despliegue.md` §6 | `PENDING` [V02] |
| 9 | Verificar logs y métricas | `evidencia_staging.md` §7 | `PENDING` [V04] |
| 10 | Confirmar disponibilidad | `despliegue.md` §6 | `PENDING` |
| 11 | Comunicar resultado | — | `PENDING`: no hay canal definido [D04] (`Q-125`) |

**Plan de rollback.** Está en `docs/generada/rollback.md`.

| Elemento | Dónde | Estado propuesto |
|---|---|---|
| Condiciones que activan el rollback | §1 | `PENDING`: no hay umbrales numéricos [R03] (`Q-105`) |
| Responsable de la decisión | §1 | `ramsestein`, sin sustituto [R05] |
| Versión estable anterior | §3 | No existe en el primer despliegue [R01] |
| Procedimiento técnico | §5, opciones A y B | `PENDING`: la opción A está sin verificar [R04]; ninguna se ha probado [R02] |
| Impacto de las migraciones | §4 | `N/A` propuesto (no hay base de datos). Aun así, revertir el código no revierte el expediente del volumen [E28]: por eso la copia previa es obligatoria [M02] |
| Recuperación de datos | §5 | Con `portal/copia.py restaura` [R06]; probado solo en local [B03] |
| Verificaciones posteriores | §5 | Escritas, como la anotación del commit que queda desplegado [R07]; sin ejecutar |

## 14. Criterios de aprobación (Checklist §14)

| # | Criterio | Estado | Evidencia |
|---|---|---|---|
| 1 | Todos los controles obligatorios están en `PASS` | `FAIL` | 0 controles en `PASS` y 15 en `FAIL` (§15) |
| 2 | Los controles `N/A` están justificados | `PENDING` | Los doce `N/A` propuestos se justifican fila a fila (ADR-006, ADR-008, ADR-009, primer despliegue). Falta que el responsable los apruebe |
| 3 | No existen defectos críticos abiertos | `PENDING` | Ninguno [F01], según una escala sin aprobar [C37b] |
| 4 | No existen vulnerabilidades bloqueantes sin tratamiento formal | `FAIL` | Cinco altos abiertos [S01] y ninguna excepción aprobada [S03] |
| 5 | Los tests obligatorios están superados | `FAIL` | El testing está `REJECTED` [A07]: sin UAT [U01] y sin E2E crítico en navegador [C33] |
| 6 | La observabilidad está operativa | `FAIL` | Ni alertas [N01] ni dashboards [N02], y no hay entorno [E09] |
| 7 | Existe un procedimiento de recuperación | `PENDING` | Propuesto `PASS` en el papel [R06]; sin probar [R02] [I03] |
| 8 | La documentación está actualizada | `PENDING` | Falta la auditoría de coherencia [C62] |
| 9 | Existe aprobación del responsable correspondiente | `PENDING` | No hay ninguna aprobación; la tabla de §15 está vacía |

**Excepciones.** Ninguna está aprobada [S03]. Esta checklist no propone ninguna excepción nueva. Las que figuran en `docs/generada/seguridad/excepciones.md` necesitan riesgo, justificación, persona que acepta, medidas compensatorias y fecha de revisión, y todo eso lo decide el responsable (`Q-143`).

## 15. Resultado final (Checklist §15)

**Estado del despliegue (propuesto):**

- [ ] APPROVED — Aprobado.
- [x] **REJECTED — Rechazado** (propuesto, pendiente de la decisión del responsable técnico).
- [ ] CONDITIONAL — No procede: hay controles bloqueantes en `FAIL` [E02].

**Resumen de controles** (167 controles de §3–§12, contados por guion sobre las tablas de este documento):

| Estado | Número |
|---|---:|
| PASS | 0 |
| FAIL | 15 |
| N/A (propuesto) | 12 |
| PENDING | 140 (de ellos, 72 con «Propuesto `PASS`») |

Desglose por sección:

| Sección | FAIL | N/A | PENDING |
|---|---:|---:|---:|
| §3 | 2 | 0 | 6 |
| §4 | 1 | 0 | 9 |
| §5 | 1 | 2 | 21 |
| §6 | 5 | 2 | 25 |
| §7 | 4 | 1 | 34 |
| §8 | 0 | 6 | 5 |
| §9 | 0 | 0 | 10 |
| §10 | 1 | 1 | 11 |
| §11 | 1 | 0 | 8 |
| §12 | 0 | 0 | 11 |

**Incidencias o excepciones:**

| ID | Descripción | Riesgo | Responsable | Resolución |
|---|---|---|---|---|
| I-01 | El entorno de validación no existe: la evidencia de despliegue, salud, humo, integraciones, logs y alertas está en `PENDING` [E09] [E10] | Alto | Responsable técnico (`Q-103`, `Q-109`) | Crear el servicio y rellenar `evidencia_staging.md` (`T-F09-05`) |
| I-02 | La rama no se ha subido y el CI no se ha ejecutado nunca ni bloquea [C18] [C22] | Alto | Responsable técnico (`Q-044`) | Subir la rama y obtener una ejecución de CI en verde |
| I-03 | Pull Requests sin aprobar, `main` sin proteger y despliegue automático desde `main` [K01] [C21] [D02] | Alto | Responsable del proyecto y responsable técnico (`Q-019`, `Q-104`) | Proteger `main` o desactivar el despliegue automático, o registrar la excepción |
| I-04 | Cinco hallazgos altos de seguridad abiertos y ninguna excepción aprobada; seguridad `REJECTED` [S01] [S03] [A02] | Alto | Responsable de seguridad, sin persona asignada (`Q-002`, `Q-143`) | Corregir o aprobar las excepciones con fecha, y volver a auditar `T-F07-07` |
| I-05 | Sin prueba de penetración; CodeQL, gitleaks y ZAP sin resultado [A03] [A04] | Alto | Responsable del proyecto (`Q-091`…`Q-093`, `Q-044`) | `T-F07-05`; ejecutar el CI |
| I-06 | Testing `REJECTED`: UAT sin ejecutar, RNF sin medir y E2E crítico sin navegador real [A08] [A09] [A10] | Alto | Responsable funcional, `ramsestein` (`Q-162`, `Q-187`) | `T-F06-06` y medidas en el entorno |
| I-07 | Sin dashboards ni alertas configuradas [N01] [N02] | Medio | Responsable técnico (`Q-024`); aceptación del riesgo R-015 (`Q-170`) | Construir la vigilancia o aceptar el riesgo por escrito |
| I-08 | Sin simulacro ni prueba de rollback; restauración solo en local [I02] [R02] [B03] | Medio | Responsable de operación (`Q-140`) | C-1 y C-2 de `T-F10-04`, tras el primer despliegue |
| I-09 | Copias sin cifrar ni aislar [B01] [C67] | Medio (datos ficticios) | Responsable de operación y de seguridad (`Q-107`, `Q-108`) | Elegir el almacenamiento y cifrar, o aprobar la excepción |
| I-10 | Una sola persona en todos los roles: nadie hace la segunda revisión de los cambios sensibles y no hay suplente [E27] [A17] | Alto | Responsable del proyecto (`Q-018`, `Q-129`) | Nombrar a la persona o aceptar el riesgo R-010 por escrito |
| I-11 | Ni versión ni commit candidato, y el código ha cambiado después de la congelación [D05] (§0.5) | Medio | Responsable técnico (`Q-047`, `Q-199`) | Fijar el commit y `CEDIAL_VERSIO`, repetir la batería y repetir esta checklist |
| I-12 | Sin contacto del proveedor de alojamiento [I01] | Bajo | Responsable de operación (`Q-200`) | Anotar el canal de soporte, sin datos personales |
| I-13 | Puerta 1 sin superar; diseño base y mapa `REJECTED` por decisiones; ADR y `N/A` sin aprobar [E21] [A19] [A20] [C09] | Alto | Responsable del proyecto | Responder a las preguntas bloqueantes del resumen §16 |
| I-14 | Riesgos residuales de la operación sin aceptar [A15] | Medio | Responsable del proyecto (`Q-170`) | Aceptarlos por escrito, con fecha |

**Aprobaciones** (casillas vacías: nadie ha aprobado):

| Rol | Responsable | Fecha | Aprobación |
|---|---|---|---|
| Tech Lead | `ramsestein`, responsable técnico [E15] | | |
| QA | Sin confirmar: el resumen propone a `ramsestein` mientras no se nombre a otra persona [E16] (`Q-002`) | | |
| Security | **Sin persona asignada.** Solo existe la propuesta «`ramsestein`, mientras no se nombre a otra persona» [E16] (`Q-002`). Si fuera él, aprobaría sus propias excepciones (`Q-143`), y no hay segunda persona (`Q-018`) | | |
| DevOps / Operations | **Sin persona asignada.** Misma propuesta sin confirmar [E16] (`Q-002`); sin suplente [M01] (`Q-129`) | | |
| Product Owner | `ramsestein`, responsable funcional [E15] | | |

## 16. Regla final (Checklist §16)

Hoy toda la evidencia funcional es de la máquina de desarrollo. Las pruebas, la cobertura, el rendimiento, la restauración y la construcción reproducible se ejecutaron en local, sobre `44207d0` o `5c089f8`. No hay ninguna evidencia del entorno de validación [E10], y la plantilla dice expresamente que eso no basta. La autorización depende de la evidencia que faltan en I-01 a I-14, no de que el desarrollo esté terminado.

## 17. Criterios de aceptación de `T-F09-06`

| # | Criterio | Estado | Evidencia y motivo |
|---|---|---|---|
| 1 | La información del despliegue (Checklist §2) está completa | `PENDING` | Los doce campos tienen valor en §2, pero tres de ellos (versión, commit o etiqueta, y fecha prevista) son «no hay»: falta el artefacto candidato que pide la tarea [T01] [D05] (`Q-199`) |
| 2 | Cada control de la checklist tiene estado y evidencia; los N/A están justificados | `PENDING` | Propuesto `PASS`: 167 de 167 controles tienen estado y claves de evidencia, comprobadas por guion (§E). Los doce `N/A` propuestos tienen su motivo. Falta que el responsable apruebe los `N/A` |
| 3 | Plan de despliegue y de rollback referenciados (Checklist §13) | `PENDING` | Propuesto `PASS`: §13 recorre los once pasos de `despliegue.md` §7 [D03] [D04] y los siete elementos de `rollback.md` [R01] [R03] [R05] [R06] [R07] |
| 4 | Dictamen según Checklist §14–§15, con la tabla de aprobaciones por rol | `PENDING` | Propuesto `PASS`: dictamen `REJECTED` según §14 [E01] [E02], resumen de controles e incidencias, y la tabla por rol con las casillas vacías (§15) |

## 18. Estado propuesto de `CT-70`

**`PENDING`, sin «Propuesto `PASS`».** El control pide la checklist «cumplimentada con dictamen y aprobaciones» [C70b]:

- la checklist está cumplimentada (este documento, sobre `337288c`), que es el fichero que la matriz documental asigna a la fila 84 [Z01];
- el dictamen propuesto es `REJECTED`;
- no hay ninguna aprobación.

Hoy la fila dice que la checklist está ausente [C70]; con este documento esa frase deja de ser cierta.

## 19. Hallazgos que no bloquean (para quien actualice los documentos)

| ID | Hallazgo | Evidencia |
|---|---|---|
| H-01 | El resumen de `docs/CHECKLIST_TECNICO.md` dice 8 en `FAIL` y 74 en `PENDING` [CR1] [CR2], pero en las filas hay 4 en `FAIL` (CT-01, CT-05, CT-18 y CT-21) y 78 en `PENDING` (recuento por guion de la columna «Estado» en `337288c`) | Guion de solo lectura (§E) |
| H-02 | La fila `CT-70` dice que la checklist está ausente y remite a la lista del manual [C70]. Debe remitir a este documento | [C70] |
| H-03 | Hay filas caducadas en el checklist: `CT-79` dice que no existe `docs/logs/` [C79] y `CT-82`, que no hay tareas [C82]. Las dos cosas existen en `337288c` | [C79] [C82] |
| H-04 | `CT-32` propone `N/A` para la persistencia porque no hay base de datos [C32b]. Pero el expediente sí se guarda en el volumen y la copia y la restauración lo prueban; este documento lo trata como `PENDING` con «Propuesto `PASS`» en local (5.2.3) | [C32b] [B03] |

## 20. Preguntas

**Nuevas** (también en `preguntas.json`, con las claves de la norma F):

- **`Q-199`** (responsable técnico): ¿Qué commit exacto es el candidato del primer despliegue en el entorno de validación con datos ficticios? ¿Se fija con una etiqueta y con `CEDIAL_VERSIO`?
  - Por qué hace falta: §2 de esta checklist no puede rellenarse sin un candidato [T01], y desde `a077c62` el código ya no está congelado en `44207d0` (§0.5).
  - En qué se distingue: `Q-047` trata de cómo ligar lo desplegado a un commit, y `Q-185`, de la salida de la batería.
- **`Q-200`** (responsable de operación): ¿Cuál es el canal de soporte de Sliplane, con qué plan y con qué plazos de respuesta? ¿Dónde se anota sin datos personales, dado que el repositorio es público?
  - El plan de respuesta a incidentes dice que no consta [I01]; es el control 11.6.
  - Ninguna pregunta abierta lo cubre: `Q-011` trata del coste y `Q-092`, de si el proveedor admite pruebas de seguridad.

**Preguntas que ya existen y de las que depende el dictamen:** `Q-002`, `Q-018`, `Q-019`, `Q-024`, `Q-032`, `Q-044`, `Q-047`, `Q-091`…`Q-093`, `Q-103`, `Q-104`, `Q-105`, `Q-107`, `Q-108`, `Q-109`, `Q-120`, `Q-121`, `Q-124`, `Q-125`, `Q-129`, `Q-140`, `Q-143`, `Q-149`, `Q-157`, `Q-169`, `Q-170`, `Q-175` y `Q-185`.

## E. Evidencias citadas y comprobación

Cada fila se ha comprobado con un guion de solo lectura. El guion lee el fichero con `git show 337288c:<ruta>` y verifica que la línea citada contiene el fragmento literal; también comprueba que cada clave usada en el texto está en esta tabla, y al revés, y cuenta los estados de §3–§12.

**Resultado:**

- **184 citas comprobadas: 184 correctas, 0 fallidas y 0 sin fragmento.**
- 184 claves en la tabla y 184 usadas; ninguna usada sin definir y ninguna definida sin usar.
- Recuento de estados: 0 `PASS`, 15 `FAIL`, 12 `N/A` propuesto y 140 `PENDING` (72 con «Propuesto `PASS`»), en total 167.

La orden y la salida literal están en el log de esta tarea, §5.

| Clave | Cita | Fragmento literal |
|---|---|---|
| E01 | `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md:25 @ 337288c` | «Un control obligatorio en estado FAIL o PENDING impide la aprobación del despliegue.» |
| E02 | `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md:393 @ 337288c` | «CONDITIONAL — Aprobación condicionada a acciones expresamente autorizadas y sin incumplir controles bloqueantes.» |
| E03 | `docs/basic_specs/README.md:39 @ 337288c` | «Un control obligatorio en `FAIL` o `PENDING` bloquea.» |
| E04 | `docs/RESUMEN_PROYECTO.md:384 @ 337288c` | «Todavía no está desplegado ni verificado» |
| E05 | `docs/RESUMEN_PROYECTO.md:385 @ 337288c` | «en este alcance» |
| E06 | `docs/specs/adr/ADR-009_un_unico_entorno_desplegado_validacion.md:35 @ 337288c` | «\| Producción \| No existe \| — \| `N/A` \|» |
| E07 | `docs/specs/adr/ADR-009_un_unico_entorno_desplegado_validacion.md:37 @ 337288c` | «se evalúan sobre el entorno de validación» |
| E08 | `docs/specs/adr/ADR-009_un_unico_entorno_desplegado_validacion.md:38 @ 337288c` | «se proponen como `N/A`, uno a uno» |
| E09 | `docs/generada/despliegue.md:11 @ 337288c` | «El servicio no existe todavía en Sliplane.» |
| E10 | `docs/generada/evidencia_staging.md:4 @ 337288c` | «Todo está en `PENDING`.» |
| E11 | `docs/generada/evidencia_staging.md:9 @ 337288c` | «No hay entorno desplegado.» |
| E12 | `railpack.json:13 @ 337288c` | «env CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests» |
| E13 | `railpack.json:19 @ 337288c` | «python portal/serveix.py --adreca 0.0.0.0» |
| E14 | `docs/CHECKLIST_TECNICO.md:4 @ 337288c` | «Ningún control está en `PASS`» |
| E15 | `docs/RESUMEN_PROYECTO.md:61 @ 337288c` | «Yo soy los tres» |
| E16 | `docs/RESUMEN_PROYECTO.md:64-67 @ 337288c` | «`ramsestein`, mientras no se nombre a otra persona (Q-002)» |
| E17 | `docs/RESUMEN_PROYECTO.md:55 @ 337288c` | «2027-01-31» |
| E18 | `docs/RESUMEN_PROYECTO.md:50 @ 337288c` | «CEDIAL-AVAL» |
| E19 | `docs/logs/T-F05-01_20261215-0030.md:48 @ 337288c` | «Ran 545 tests in 166.001s» |
| E20 | `docs/logs/T-F05-01_20261215-0030.md:56 @ 337288c` | «codi=0» |
| E21 | `docs/RESUMEN_PROYECTO.md:510 @ 337288c` | «La puerta 1 queda **PROPUESTA, no superada**» |
| E22 | `docs/RESUMEN_PROYECTO.md:201 @ 337288c` | «≥ 99 % mensual en ese horario» |
| E23 | `docs/RESUMEN_PROYECTO.md:363 @ 337288c` | «`N/A` propuesto: la aplicación no incorpora modelos.» |
| E24 | `docs/RESUMEN_PROYECTO.md:400 @ 337288c` | «\| RTO (tiempo máximo de recuperación) \| **Propuesta (P-001):** 1 día laborable \|» |
| E25 | `docs/RESUMEN_PROYECTO.md:401 @ 337288c` | «no se fija un máximo: los datos son ficticios» |
| E26 | `docs/RESUMEN_PROYECTO.md:65 @ 337288c` | «El contacto con el delegado de protección de datos de la institución no consta» |
| E27 | `docs/RESUMEN_PROYECTO.md:71 @ 337288c` | «**Una sola persona en todos los roles.**» |
| E28 | `docs/basic_specs/CHECKLIST_PREPARACION_PRODUCCION.md:367 @ 337288c` | «No asumir que revertir el código revierte automáticamente una modificación de base de datos.» |
| C01 | `docs/CHECKLIST_TECNICO.md:15 @ 337288c` | «`main` no tiene protección ni Pull Request obligatorio» |
| C03 | `docs/CHECKLIST_TECNICO.md:22 @ 337288c` | «completo como propuesta, sin aprobar» |
| C05a | `docs/CHECKLIST_TECNICO.md:24 @ 337288c` | «RF ↔ CA sin desajustes» |
| C05b | `docs/CHECKLIST_TECNICO.md:24 @ 337288c` | «45 enlaces RN ↔ RF distintos en los dos sentidos» |
| C06 | `docs/CHECKLIST_TECNICO.md:30 @ 337288c` | «resiliencia (tiempos, cola, reintentos, idempotencia, degradación)» |
| C07 | `docs/CHECKLIST_TECNICO.md:31 @ 337288c` | «inventario de datos personales» |
| C08 | `docs/CHECKLIST_TECNICO.md:32 @ 337288c` | «7 rutas, 43 operaciones con identificador único» |
| C09 | `docs/CHECKLIST_TECNICO.md:33 @ 337288c` | «los diez ADR (ADR-001 … ADR-010)» |
| C10 | `docs/CHECKLIST_TECNICO.md:34 @ 337288c` | «activos AC-01 … AC-11» |
| C11 | `docs/CHECKLIST_TECNICO.md:35 @ 337288c` | «Propuesto `PASS` para el diseño» |
| C12 | `docs/CHECKLIST_TECNICO.md:36 @ 337288c` | «545 pruebas estáticas en 46 ficheros» |
| C16 | `docs/CHECKLIST_TECNICO.md:50 @ 337288c` | «Linter y formato (`ruff`), tipos (`mypy`), complejidad, duplicación y cobertura configurados» |
| C17 | `docs/CHECKLIST_TECNICO.md:51 @ 337288c` | «catálogo de códigos de error y `/salut`» |
| C18 | `docs/CHECKLIST_TECNICO.md:52 @ 337288c` | «un CI en rojo no bloquea la integración porque `main` no está protegida» |
| C19 | `docs/CHECKLIST_TECNICO.md:53 @ 337288c` | «No hay Dockerfile ni docker-compose por decisión del responsable» |
| C20 | `docs/CHECKLIST_TECNICO.md:54 @ 337288c` | «`README.md` y `AGENTS.md` §1, §2 y §17 completados» |
| C21 | `docs/CHECKLIST_TECNICO.md:55 @ 337288c` | «La rama principal no está protegida» |
| C22 | `docs/CHECKLIST_TECNICO.md:56 @ 337288c` | «no hay ninguna ejecución de CI de la rama `kodex/arranque-y-cierre`» |
| C31a | `docs/CHECKLIST_TECNICO.md:80 @ 337288c` | «pruebas unitarias (positivas, negativas, límite)» |
| C31b | `docs/CHECKLIST_TECNICO.md:80 @ 337288c` | «alteración del paquete solo probada en 7 de 19 módulos» |
| C32a | `docs/CHECKLIST_TECNICO.md:81 @ 337288c` | «integración con HTTP real (CA-027…029)» |
| C32b | `docs/CHECKLIST_TECNICO.md:81 @ 337288c` | «persistencia N/A propuesto (sin BD, ADR-006)» |
| C32c | `docs/CHECKLIST_TECNICO.md:81 @ 337288c` | «INT-001 e INT-003 solo por lectura de configuración, INT-002 N/A propuesto» |
| C33 | `docs/CHECKLIST_TECNICO.md:82 @ 337288c` | «ninguno en navegador real» |
| C35 | `docs/CHECKLIST_TECNICO.md:84 @ 337288c` | «545/545, cobertura global 95,0 % y críticos 92,4–100 % frente a 80/90, exclusiones justificadas» |
| C36 | `docs/CHECKLIST_TECNICO.md:85 @ 337288c` | «CodeQL, gitleaks, ZAP, Python 3.9 y Linux no ejecutados» |
| C37a | `docs/CHECKLIST_TECNICO.md:86 @ 337288c` | «regresión 545/545 local enlazada» |
| C37b | `docs/CHECKLIST_TECNICO.md:86 @ 337288c` | «ningún crítico abierto según escala propuesta sin aprobar (Q-169)» |
| C37c | `docs/CHECKLIST_TECNICO.md:86 @ 337288c` | «100 defectos (29 corregidos, 71 abiertos)» |
| C38 | `docs/CHECKLIST_TECNICO.md:87 @ 337288c` | «Medida local en Windows del código congelado» |
| C40 | `docs/CHECKLIST_TECNICO.md:89 @ 337288c` | «Sin ejecutar: nadie ha hecho la UAT.» |
| C42 | `docs/CHECKLIST_TECNICO.md:96 @ 337288c` | «Basic compartida opcional comparada en tiempo constante» |
| C43a | `docs/CHECKLIST_TECNICO.md:97 @ 337288c` | «Propuesto PASS en validación de entradas, lista cerrada, límites, errores sin detalle, CSRF y CORS» |
| C43b | `docs/CHECKLIST_TECNICO.md:97 @ 337288c` | «SSRF y SQL: N/A propuesto» |
| C43c | `docs/CHECKLIST_TECNICO.md:97 @ 337288c` | «HS-02 (expedient.js desde otro origen» |
| C44a | `docs/CHECKLIST_TECNICO.md:98 @ 337288c` | «secretos por entorno, nada en el repositorio por patrones, log sin datos sensibles» |
| C44b | `docs/CHECKLIST_TECNICO.md:98 @ 337288c` | «HS-01 credencial por http» |
| C44c | `docs/CHECKLIST_TECNICO.md:98 @ 337288c` | «sin cifrado en reposo ni retención (Q-009» |
| C45a | `docs/CHECKLIST_TECNICO.md:99 @ 337288c` | «permisos de solo lectura en los cinco flujos» |
| C45b | `docs/CHECKLIST_TECNICO.md:99 @ 337288c` | «Modelo de amenazas actualizado en docs/generada/seguridad/modelo_amenazas_actualizado.md» |
| C47 | `docs/CHECKLIST_TECNICO.md:101 @ 337288c` | «CycloneDX 1.5, 43 componentes» |
| C53 | `docs/CHECKLIST_TECNICO.md:112 @ 337288c` | «log JSON por petición con los campos del Estándar §6.1, niveles, errores y operaciones críticas, sin secretos ni datos del expediente» |
| C54a | `docs/CHECKLIST_TECNICO.md:113 @ 337288c` | «un solo proceso sin llamadas a otros servicios ni procesos asíncronos» |
| C54b | `docs/CHECKLIST_TECNICO.md:113 @ 337288c` | «`correlation_id`, `trace_id`, `X-Correlation-ID`, `traceparent`» |
| C55a | `docs/CHECKLIST_TECNICO.md:114 @ 337288c` | «12 métricas implementadas y probadas (tráfico, errores, latencia, negocio, seguridad, auditoría)» |
| C55b | `docs/CHECKLIST_TECNICO.md:114 @ 337288c` | «Faltan las métricas de recursos» |
| C56 | `docs/CHECKLIST_TECNICO.md:115 @ 337288c` | «Ningún dashboard implementado.» |
| C57a | `docs/CHECKLIST_TECNICO.md:116 @ 337288c` | «Sin alertas configuradas ni evaluador continuo.» |
| C57b | `docs/CHECKLIST_TECNICO.md:116 @ 337288c` | «Diseño de 14 alertas con umbral, gravedad, responsable» |
| C58a | `docs/CHECKLIST_TECNICO.md:117 @ 337288c` | «Auditoría de desa, treu, buida y autenticación fallida implementada y probada» |
| C58b | `docs/CHECKLIST_TECNICO.md:117 @ 337288c` | «actor (credencial compartida)» |
| C58c | `docs/CHECKLIST_TECNICO.md:117 @ 337288c` | «cadena SHA-256 verificable» |
| C59 | `docs/CHECKLIST_TECNICO.md:123 @ 337288c` | «8 discordancias» |
| C60 | `docs/CHECKLIST_TECNICO.md:124 @ 337288c` | «10 variables de entorno con defecto» |
| C61 | `docs/CHECKLIST_TECNICO.md:125 @ 337288c` | «RF-024 y RF-028 sin localizar» |
| C62 | `docs/CHECKLIST_TECNICO.md:126 @ 337288c` | «No hay auditoría de coherencia.» |
| C63 | `docs/CHECKLIST_TECNICO.md:132 @ 337288c` | «No hay pipeline de CD propio» |
| C65 | `docs/CHECKLIST_TECNICO.md:134 @ 337288c` | «No hay base de datos ni migraciones» |
| C66 | `docs/CHECKLIST_TECNICO.md:135 @ 337288c` | «La prueba de rollback está en `PENDING`» |
| C67 | `docs/CHECKLIST_TECNICO.md:136 @ 337288c` | «No cubierto: cifrado, aislamiento y protección contra borrado» |
| C70 | `docs/CHECKLIST_TECNICO.md:139 @ 337288c` | «No hay checklist de preparación para producción» |
| C70b | `docs/CHECKLIST_TECNICO.md:139 @ 337288c` | «Checklist de preparación para producción cumplimentada con dictamen y aprobaciones» |
| C71 | `docs/CHECKLIST_TECNICO.md:145 @ 337288c` | «No es Propuesto PASS todavía.» |
| C71b | `docs/CHECKLIST_TECNICO.md:145 @ 337288c` | «diez runbooks en docs/generada/runbooks/» |
| C72 | `docs/CHECKLIST_TECNICO.md:146 @ 337288c` | «una sola persona, ramsestein, declarado como riesgo R-010» |
| C74 | `docs/CHECKLIST_TECNICO.md:148 @ 337288c` | «NO se cumple: falta el importe del plan de Sliplane» |
| C75 | `docs/CHECKLIST_TECNICO.md:149 @ 337288c` | «ningún KPI se ha medido en el entorno» |
| C79 | `docs/CHECKLIST_TECNICO.md:158 @ 337288c` | «No hay `docs/logs/`: ninguna tarea tiene log» |
| C82 | `docs/CHECKLIST_TECNICO.md:161 @ 337288c` | «no hay tareas y este checklist tiene controles en `FAIL` y `PENDING`» |
| CR1 | `docs/CHECKLIST_TECNICO.md:168 @ 337288c` | «\| FAIL \| 8 \|» |
| CR2 | `docs/CHECKLIST_TECNICO.md:170 @ 337288c` | «\| PENDING \| 74 \|» |
| A01 | `docs/auditorias/T-F07-07.md:11 @ 337288c` | «Dictamen propuesto \| **`REJECTED`**» |
| A02 | `docs/auditorias/T-F07-07.md:115 @ 337288c` | «Dos hallazgos altos abiertos (HS-05, HS-06) y ninguna excepción aprobada» |
| A03 | `docs/auditorias/T-F07-07.md:116 @ 337288c` | «No hay prueba de penetración ni revisión especializada» |
| A04 | `docs/auditorias/T-F07-07.md:117 @ 337288c` | «CodeQL, gitleaks y ZAP no tienen resultado» |
| A05 | `docs/auditorias/T-F07-07.md:118 @ 337288c` | «Un hallazgo medio de seguridad (H-01» |
| A07 | `docs/auditorias/T-F06-07.md:12 @ 337288c` | «**`REJECTED` (propuesto).**» |
| A08 | `docs/auditorias/T-F06-07.md:162 @ 337288c` | «UAT sin ejecutar ni conformidad» |
| A09 | `docs/auditorias/T-F06-07.md:163 @ 337288c` | «RNF-001 (navegador, desplegado), RNF-002, RNF-006 (manual) y RNF-007 sin resultado medido» |
| A10 | `docs/auditorias/T-F06-07.md:164 @ 337288c` | «CT-33 en `FAIL` parcial» |
| A11 | `docs/auditorias/T-F06-07.md:17 @ 337288c` | «ninguna regresión» |
| A12 | `docs/auditorias/T-F10-04.md:12 @ 337288c` | «Dictamen propuesto \| **`CONDITIONAL`**» |
| A13 | `docs/auditorias/T-F10-04.md:121 @ 337288c` | «Ejecutar el simulacro» |
| A14 | `docs/auditorias/T-F10-04.md:122 @ 337288c` | «Hacer la prueba de restauración» |
| A15 | `docs/auditorias/T-F10-04.md:123 @ 337288c` | «aceptar por escrito, con fecha, los riesgos residuales» |
| A16 | `docs/auditorias/T-I01-09.md:13 @ 337288c` | «Dictamen propuesto \| **`CONDITIONAL`**» |
| A17 | `docs/auditorias/T-I01-09.md:132 @ 337288c` | «Revisión por otra persona de los diez cambios sensibles» |
| A18 | `docs/auditorias/T-I01-09.md:137 @ 337288c` | «Salida literal de la batería con `CEDIAL_EXIGEIX_PYODIDE=1`» |
| A19 | `docs/auditorias/T-F02-02.md:13 @ 337288c` | «Dictamen propuesto \| **`REJECTED`**» |
| A20 | `docs/auditorias/T-F03-02.md:13 @ 337288c` | «Dictamen propuesto \| **`REJECTED`**» |
| D01 | `docs/generada/despliegue.md:34 @ 337288c` | «reemplazo directo de una sola instancia» |
| D02 | `docs/generada/despliegue.md:46 @ 337288c` | «Esa aprobación no la garantiza ninguna herramienta» |
| D03 | `docs/generada/despliegue.md:130 @ 337288c` | «\| 5 \| Ejecutar migraciones \| `N/A` propuesto» |
| D04 | `docs/generada/despliegue.md:136 @ 337288c` | «\| 11 \| Comunicar resultado \|» |
| D05 | `docs/generada/despliegue.md:144 @ 337288c` | «Lo desplegado no queda ligado a un commit (`Q-047`)» |
| D06 | `docs/generada/despliegue.md:148 @ 337288c` | «Primer despliegue sin versión anterior» |
| D07 | `docs/generada/despliegue.md:128 @ 337288c` | «Servicio, volumen y variables en el panel de Sliplane; recursos y límites» |
| D08 | `docs/generada/despliegue.md:143 @ 337288c` | «Sliplane no espera al CI de GitHub.» |
| D09 | `docs/generada/despliegue.md:146 @ 337288c` | «La construcción necesita internet.» |
| R01 | `docs/generada/rollback.md:35 @ 337288c` | «el primer despliegue no tiene a qué volver» |
| R02 | `docs/generada/rollback.md:97 @ 337288c` | «No hay evidencia de una prueba de rollback» |
| R03 | `docs/generada/rollback.md:22 @ 337288c` | «**no están definidos**» |
| R04 | `docs/generada/rollback.md:65 @ 337288c` | «si Sliplane ofrece redesplegar un commit anterior desde su panel» |
| R05 | `docs/generada/rollback.md:24 @ 337288c` | «el responsable técnico, `ramsestein`» |
| R06 | `docs/generada/rollback.md:84 @ 337288c` | «python portal/copia.py restaura --copia <zip>» |
| R07 | `docs/generada/rollback.md:80 @ 337288c` | «Anotar en §3 qué commit queda desplegado» |
| B01 | `docs/generada/backups_y_restauracion.md:19 @ 337288c` | «No va cifrada» |
| B02 | `docs/generada/backups_y_restauracion.md:104 @ 337288c` | «la restauración tardó 1,4 s» |
| B03 | `docs/generada/backups_y_restauracion.md:60 @ 337288c` | «contra un servidor propio en local» |
| B04 | `docs/generada/backups_y_restauracion.md:52 @ 337288c` | «en un almacenamiento del responsable al que no accede el servicio» |
| B05 | `docs/generada/backups_y_restauracion.md:51 @ 337288c` | «**Propuesta**, sin base en el resumen» |
| M01 | `docs/generada/manual_operacion.md:19 @ 337288c` | «No hay suplente ni segunda persona» |
| M02 | `docs/generada/manual_operacion.md:51 @ 337288c` | «Copia previa del expediente: obligatoria antes de cada despliegue» |
| M03 | `docs/generada/manual_operacion.md:132 @ 337288c` | «No hay sistema de alertas continuo» |
| I01 | `docs/generada/respuesta_incidentes.md:35 @ 337288c` | «contacto, plan de soporte y plazos de respuesta» |
| I02 | `docs/generada/respuesta_incidentes.md:167 @ 337288c` | «No hay simulacro registrado.» |
| I03 | `docs/generada/respuesta_incidentes.md:117 @ 337288c` | «no se ha hecho en el entorno desplegado» |
| O01 | `docs/generada/operacion_continua.md:147 @ 337288c` | «Estado de `CT-74`: `PENDING`.» |
| O02 | `docs/generada/operacion_continua.md:117 @ 337288c` | «Quién entra, con qué factores» |
| O03 | `docs/generada/operacion_continua.md:120 @ 337288c` | «**no verificado**» |
| S01 | `docs/generada/revision_seguridad.md:19 @ 337288c` | «5 altos» |
| S02 | `docs/generada/revision_seguridad.md:48 @ 337288c` | «MFA, sesiones, cookies, tokens, recuperación de credenciales» |
| S03 | `docs/generada/seguridad/excepciones.md:4 @ 337288c` | «Ninguna excepción está aprobada.» |
| S04 | `docs/generada/seguridad/excepciones.md:23 @ 337288c` | «Credencial compartida, sin cuentas, MFA, roles ni recuperación» |
| S05 | `docs/generada/revision_seguridad.md:109 @ 337288c` | «La aplicación no añade `Strict-Transport-Security`» |
| X01 | `docs/generada/informe_escaneos.md:14 @ 337288c` | «\| SAST JavaScript / CodeQL \| **No**» |
| X02 | `docs/generada/informe_escaneos.md:20 @ 337288c` | «\| Secretos, `gitleaks` \| **No**» |
| X03 | `docs/generada/informe_escaneos.md:21 @ 337288c` | «\| DAST (OWASP ZAP) \| **No**» |
| X04 | `docs/generada/informe_escaneos.md:22 @ 337288c` | «\| Imágenes de contenedor \| N/A propuesto» |
| P01 | `docs/generada/informe_pentest.md:4 @ 337288c` | «Nadie ha hecho la prueba.» |
| U01 | `docs/generada/informe_uat.md:4 @ 337288c` | «Nadie ha ejecutado la UAT.» |
| F01 | `docs/generada/registro_defectos.md:43 @ 337288c` | «ninguno de los 100 defectos registrados se propone como crítico» |
| N01 | `docs/generada/observabilidad/alertas.md:9 @ 337288c` | «No hay ninguna alerta configurada ni evaluada.» |
| N02 | `docs/generada/observabilidad/dashboards.md:85 @ 337288c` | «Dashboards: ninguno implementado» |
| N03 | `docs/generada/observabilidad/dashboards.md:40 @ 337288c` | «Disponibilidad acumulada del mes» |
| N04 | `docs/generada/observabilidad/estandar_logging.md:115 @ 337288c` | «política de retención del log y control de acceso» |
| N05 | `docs/generada/observabilidad/alertas.md:56 @ 337288c` | «## 4. Procedimiento para probar las alertas (evidencia pendiente)» |
| K01 | `docs/generada/revision_codigo.md:155 @ 337288c` | «cuatro commits entraron directamente en `main` sin PR» |
| K02 | `docs/generada/revision_codigo.md:177 @ 337288c` | «Este informe es la lectura de un agente y no cuenta como esa revisión.» |
| K03 | `docs/generada/revision_codigo.md:195 @ 337288c` | «La aplicación no añade ninguna» |
| K04 | `docs/generada/revision_codigo.md:190 @ 337288c` | «Sin ejecutar un cotejo fichero a fichero; `Q-087`» |
| K05 | `docs/generada/revision_codigo.md:158 @ 337288c` | «no está en `main` ni tiene PR.» |
| G01 | `docs/generada/revision_uso_ia.md:179 @ 337288c` | «la aplicación no incorpora ningún modelo de IA en ejecución» |
| G02 | `docs/generada/revision_uso_ia.md:247 @ 337288c` | «No constan secretos ni datos de pacientes en lo que la herramienta ha leído» |
| G03 | `docs/generada/revision_uso_ia.md:15 @ 337288c` | «Los dos modelos que §11.1 no nombra aparecen en 40 logs» |
| H01 | `docs/generada/informe_rendimiento.md:8 @ 337288c` | «El entorno de validación desplegado (Sliplane, Linux, detrás de un proxy con TLS) no se ha medido» |
| H02 | `docs/generada/informe_rendimiento.md:112 @ 337288c` | «Cumple en local con la máquina no saturada» |
| Q01 | `docs/generada/informe_calidad.md:37 @ 337288c` | «\| Build reproducible \| Dos construcciones, misma huella (§7) \| idéntica \| `PASS` propuesto \|» |
| T01 | `tareas/pendientes/T-F09-06_checklist_de_preparacion_para_produccion.md:21 @ 337288c` | «con el artefacto candidato final» |
| T02 | `tareas/pendientes/T-F09-06_checklist_de_preparacion_para_produccion.md:24 @ 337288c` | «La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.» |
| T03 | `tareas/pendientes/T-F09-06_checklist_de_preparacion_para_produccion.md:25 @ 337288c` | «Tareas de las que depende, en `tareas/terminadas/`: T-F09-05, T-F07-07.» |
| V01 | `docs/generada/evidencia_staging.md:40 @ 337288c` | «## 3. Infraestructura verificada (CT-68, criterio 2)» |
| V02 | `docs/generada/evidencia_staging.md:56 @ 337288c` | «## 4. Salud y prueba de humo (CT-69, criterio 3)» |
| V03 | `docs/generada/evidencia_staging.md:84 @ 337288c` | «## 6. Integraciones (criterio 4)» |
| V04 | `docs/generada/evidencia_staging.md:95 @ 337288c` | «## 7. Logs y métricas (criterio 5)» |
| Z01 | `docs/MATRIZ_DOCUMENTAL.md:94 @ 337288c` | «\| 84 \| Checklist de preparación para producción cumplimentada \|» |
