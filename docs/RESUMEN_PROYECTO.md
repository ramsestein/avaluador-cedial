# RESUMEN DEL PROYECTO
## Formulario de arranque y checklist de información mínima (Puerta 1)

> **BORRADOR v0.2 — no es el resumen aprobado y la puerta 1 no está superada.**
> **Actualización del 2026-12-09 (v0.2):** cambia el alcance (bloque 2). El producto es una aplicación web completa y autocontenida, con el motor ejecutándose en el navegador y sin backend; no es una maqueta. El historial (bloque 19) enumera lo que se ha tocado. Las citas `ruta:líneas` de lo demás siguen refiriéndose al commit `4de2ff5`.
> Un agente de IA lo ha pre-rellenado el 2026-12-06 a partir de la documentación que ya existía en el repositorio (`ailabclinic/avaluador-cedial` @ `4de2ff5`), para que los responsables no partan de un formulario en blanco. Cada valor cita su fuente (`ruta:líneas`). Lo que el repositorio no dice aparece como **PENDIENTE** y remite a una pregunta del bloque 16. Los valores marcados «propuesta» son una lectura del agente, no una decisión.
> **Qué deben hacer los responsables (bloque 18):** revisar y corregir cada bloque, responder las preguntas del bloque 16, y solo entonces marcar los controles `C-nn`. Hasta entonces todos quedan en `PENDING`.

> **Quién lo rellena:** el responsable del proyecto, con el responsable técnico y el responsable funcional (identificados en el bloque 18).
> **Cuándo:** antes de ejecutar cualquier tarea de `tareas/pendientes/` (salvo `T-F00-01`, que prepara el repositorio, y `T-F01-01`, que lo audita).
> **Qué es:** la especificación funcional y el contrato del proyecto: qué se construye, para quién, con qué datos, bajo qué restricciones y quién responde. No contiene tareas ni controles técnicos; esos están en `docs/CHECKLIST_TECNICO.md`.
> **Contrato:** Todo lo técnico (specs, tareas, código, tests) se contrasta contra este documento. Las auditorías lo leen para detectar discordancias entre lo funcional y lo técnico.
> **Base normativa:** normas de Kodex (`ailabclinic/kodex` @ `6b201fb`, `docs/basic_specs/`: Estándar §1, §4.2, §7.1, §7.4, §7.9; Estándar formal §13; Playbook fase 1; Checklist §2). Cada control indica la sección que lo exige.

### Reglas de uso

1. Cada bloque tiene campos que rellenar y un control al final. El control `C-nn` corresponde al bloque `nn`. Solo se marca cuando los campos del bloque están completos.
2. Estados de cada control: `PASS` (completo), `N/A` (no aplica, **con justificación obligatoria**), `PENDING` (falta información). No existe `PASS` sin contenido.
3. Todo elemento lleva un **identificador estable** (`RF-001`, `CA-001`, `INT-001`…). Los identificadores no se reutilizan ni se renumeran: si un elemento se elimina, se marca como `RETIRADO` y se conserva.
4. Todas las tablas son abiertas: se añaden tantas filas como haga falta.
5. Las tareas, tests y commits deben citar estos identificadores. Es lo que permite a las auditorías trazar requisito → tarea → código → test.
6. Una vez superada la puerta 1 (bloque 17), el documento solo cambia mediante una nueva versión registrada en el historial. Si el trabajo técnico detecta una discordancia, **no se corrige aquí en silencio**: se abre una pregunta (`Q-xxx`) en `docs/PREGUNTAS.md` y se resuelve con los responsables del bloque 18.
7. No incluir en este documento datos personales, credenciales ni información clínica real. Usar descripciones y ejemplos ficticios.

### Prefijos de identificadores

| Prefijo | Elemento | Bloque |
|---|---|---|
| `USR-` | Perfil de usuario | 3 |
| `RF-` | Requisito funcional | 4 |
| `RNF-` | Requisito no funcional | 5 |
| `RN-` | Regla de negocio | 6 |
| `HU-` | Historia de usuario | 7 |
| `CA-` | Criterio de aceptación | 8 |
| `INT-` | Integración o dependencia | 9 |
| `OKR-` | Objetivo y sus resultados clave (`OKR-01.1`…) | 2 |
| `KPI-` | Indicador clave de seguimiento | 2 |
| `R-` | Riesgo | 15 |
| `S-` / `Q-` | Supuesto / pregunta abierta | 16 |

---

## 1. Identificación del proyecto

| Campo | Valor |
|---|---|
| Nombre del proyecto | Avaluador CEDIAL (`README.md:1`, `MANUAL-CEDIAL.md:1`) |
| Código interno | **PENDIENTE** (Q-004) |
| Servicio / grupo solicitante | **PENDIENTE** (Q-004). El manual nombra al CEDIAL como órgano que adopta la decisión institucional (`MANUAL-CEDIAL.md:9`, `MANUAL-CEDIAL.md:560`) |
| Tipo de proyecto | **PENDIENTE** (Q-004). Propuesta: Gestión (herramienta de gobernanza regulatoria; no es un producto asistencial: `MANUAL-CEDIAL.md:9`) |
| Repositorio | `https://github.com/ailabclinic/avaluador-cedial` (privado; véase `docs/generada/repositorio.md`) |
| Fecha de inicio | **PENDIENTE** (Q-004). Constan: manual redactado el 2026-09-27 (`MANUAL-CEDIAL.md:5`) y primer commit del 2026-10-06 (`docs/generada/repositorio.md`, §5) |
| Fecha objetivo de entrega | **PENDIENTE** (Q-004) |

**Responsables** (nominales; una persona puede tener varios roles):

| Rol | Nombre | Rol equivalente en la checklist de producción |
|---|---|---|
| Responsable del proyecto (propietario de este documento) | **PENDIENTE** (Q-002) | — |
| Responsable funcional / clínico | **PENDIENTE** (Q-002) | Product Owner |
| Responsable técnico (único que trabaja con el agente) | **PENDIENTE** (Q-002) | Tech Lead |
| Responsable de QA | **PENDIENTE** (Q-002) | QA |
| Responsable de seguridad / contacto DPD | **PENDIENTE** (Q-002) | Security |
| Responsable de operación | **PENDIENTE** (Q-002) | DevOps / Operations |
| Responsable de soporte | **PENDIENTE** (Q-002) | — |

El manual define roles operativos del procedimiento CEDIAL (solicitante, revisor de hechos, responsable regulador, responsable técnico, responsable de fuentes, órgano institucional, responsable de seguimiento: `MANUAL-CEDIAL.md:551-561`), sin personas asignadas. No son los roles de esta tabla.

**Trabajo con el agente de IA:** según Kodex, el **responsable técnico** es la única persona que trabaja con el agente. Hoy no consta quién lo es ni que el trabajo con agentes siga esa regla (Q-002, Q-010).

- [ ] **C-01** — Identificación completa y todos los responsables asignados con nombre. Estado: `PENDING`

---

## 2. Objetivo y alcance

| Campo | Valor |
|---|---|
| Problema que resuelve | Convertir una solicitud de evaluación de una solución digital, un producto sanitario, un componente de software o un sistema de IA en un expediente estructurado y reproducible, separando preguntas que suelen mezclarse (`MANUAL-CEDIAL.md:13-28`) |
| Objetivo de negocio / clínico | **PENDIENTE** (Q-003). Propuesta derivada del manual: que el CEDIAL disponga de propuestas de clasificación trazables y reproducibles sin que el cálculo sustituya su decisión (`MANUAL-CEDIAL.md:9`, `MANUAL-CEDIAL.md:32-40`) |
| Beneficio esperado | **PENDIENTE** (Q-003). No consta formulado |
| Indicador de éxito (en una frase) | **PENDIENTE** (Q-003). Candidato que ya figura en la hoja de ruta: comparar el resultado del motor con decisiones humanas en una prueba piloto (`MANUAL-CEDIAL.md:611-613`) |
| Dentro del alcance | Para software: calificación y clasificación MDR, vías regulatorias aplicables y análisis separado del AI Act (`README.md:3`), en diecinueve módulos M00–M18 (`MANUAL-CEDIAL.md:105-125`); una aplicación web completa y autocontenida, no una maqueta: formulario, revisor y expediente, con el motor ejecutándose en el navegador de quien la usa, sin servidor, cuentas ni base de datos, y un expediente de ejemplo (`README.md:6`, `portal/README.md`, `motor/README.md`; alcance fijado el 2026-12-09, bloque 19). La línea de órdenes se conserva para reproducir y auditar una evaluación |
| **Fuera del alcance** (explícito) | Reglas y flujos IVDR (`README.md:21`). Emitir dictámenes aprobados o sustituir la decisión institucional (`MANUAL-CEDIAL.md:9`, `README.md:38`). Consultar la web o un modelo de IA durante el cálculo (`MANUAL-CEDIAL.md:34-35`). Un servicio con backend: no hay servidor de aplicación, autenticación ni almacenamiento compartido, y los datos no salen del navegador (`portal/README.md`). Dar por aprobadas las reglas: siguen pendientes de aprobación jurídica e institucional y el motor marca cada resultado como «prototip no aprovat» (`MANUAL-CEDIAL.md:53`) |

### 2.1. OKR del proyecto

**PENDIENTE** (Q-003). El repositorio no define objetivos con resultados clave medibles. La hoja de ruta (`MANUAL-CEDIAL.md:601-614`) enumera pasos de gobernanza, sin valor de partida, meta ni plazo.

| ID | Objetivo (cualitativo) | ID resultado clave | Resultado clave (medible) | Valor de partida | Meta | Plazo | Rol responsable |
|---|---|---|---|---|---|---|---|
| OKR-01 | | OKR-01.1 | | | | | |

### 2.2. KPI del proyecto

**PENDIENTE** (Q-003). No consta ningún indicador con definición, fuente de datos, línea base, meta y frecuencia.

| ID | Indicador | Definición y fórmula | Fuente de datos | Línea base | Meta o umbral | Frecuencia de medida | Relación (OKR, RF, RNF) |
|---|---|---|---|---|---|---|---|
| KPI-01 | | | | | | | |

- [ ] **C-02** — Objetivo, límites del alcance, OKR con resultados clave medibles y plazo, y KPI con definición, fuente de datos, línea base, meta y frecuencia. Base: Estándar §1.1, §6.4, §6.7. Estado: `PENDING`

---

## 3. Usuarios y volumen

**3.1. Perfiles** (derivados de los roles operativos del manual, `MANUAL-CEDIAL.md:551-561`; a validar)

| ID | Perfil | Descripción | Permisos esperados | Nº estimado de usuarios |
|---|---|---|---|---|
| USR-001 | Solicitante | Describe la solución y aporta documentos (`MANUAL-CEDIAL.md:555`) | Usa el formulario; no ejecuta el motor | **PENDIENTE** (Q-005) |
| USR-002 | Revisor de hechos | Contrasta evidencias y registra el estado de cada hecho (`MANUAL-CEDIAL.md:556`) | Usa el revisor y exporta entradas del motor | **PENDIENTE** (Q-005) |
| USR-003 | Responsable regulador | Revisa MDR, AI Act y criterios interpretativos (`MANUAL-CEDIAL.md:557`) | Lee resultados e informes | **PENDIENTE** (Q-005) |
| USR-004 | Responsable técnico | Mantiene código, paquetes, locks y pruebas (`MANUAL-CEDIAL.md:558`) | Escritura en el repositorio; ejecuta el motor | **PENDIENTE** (Q-005) |
| USR-005 | Responsable de fuentes | Mantiene catálogo, versiones y notas de verificación (`MANUAL-CEDIAL.md:559`) | Escritura en `referencies/` | **PENDIENTE** (Q-005) |
| USR-006 | Órgano institucional | Delibera y adopta la decisión CEDIAL (`MANUAL-CEDIAL.md:560`) | Fuera del sistema; su decisión se registra en M17 | **PENDIENTE** (Q-005) |
| USR-007 | Responsable de seguimiento | Controla condiciones, cambios y reevaluaciones (`MANUAL-CEDIAL.md:561`) | Lee resultados; abre tareas M18 | **PENDIENTE** (Q-005) |
| USR-008 | Administrador | `N/A` propuesto: la aplicación no tiene cuentas ni permisos; el manual los prevé solo para un despliegue real (`MANUAL-CEDIAL.md:291`, `MANUAL-CEDIAL.md:536-539`). Sí existe una cuenta administradora del repositorio en GitHub (`docs/generada/repositorio.md`, §7) | — | — |
| USR-009 | Cuenta técnica / sistema | GitHub Actions: ejecuta el CI y construye y publica el portal con permisos declarados por workflow (`.github/workflows/tests.yml:8-9`, `.github/workflows/portal.yml:9-10`, `.github/workflows/portal.yml:59-61`) | Lectura del repositorio; escritura en Pages solo en el job de publicación | 1 |

**3.2. Volumen esperado**

| Campo | Valor |
|---|---|
| Usuarios totales previstos | **PENDIENTE** (Q-005) |
| Usuarios concurrentes en el pico | **PENDIENTE** (Q-005). Hoy no hay concurrencia: cada persona ejecuta el motor en su máquina (`MANUAL-CEDIAL.md:343-354`) |
| Operaciones clave por día (nombrar cuáles) | **PENDIENTE** (Q-005). Operación clave: tramitar un expediente (`MANUAL-CEDIAL.md:129-133`) |
| Horario y estacionalidad de los picos | **PENDIENTE** (Q-005) |
| Crecimiento previsto a 12 meses | **PENDIENTE** (Q-005) |

- [ ] **C-03** — Todos los perfiles identificados, incluidos administradores y cuentas técnicas; volumen estimado. Base: Estándar §1.1; Formal §13. Estado: `PENDING`

---

## 4. Requisitos funcionales

Lista **derivada de lo que ya está construido** (tabla de módulos `MANUAL-CEDIAL.md:105-125` y secciones de uso). No es una decisión funcional: el responsable funcional debe confirmar que es lo que se quiere, y fijar prioridad y criticidad (Q-006).

Errores comunes a RF-001 … RF-019, salvo que la fila diga otra cosa: una entrada que no cumple el contrato se rechaza; la información desconocida o contradictoria no se convierte en negativo y el resultado queda `pendent_informacio` o `revisio_experta` (`MANUAL-CEDIAL.md:85`, `MANUAL-CEDIAL.md:327`).

| ID | Descripción | Actor (USR) | Entrada / precondición | Resultado esperado | Reglas (RN) | Casos alternativos y errores | Criterios (CA) | Prioridad | Crítico |
|---|---|---|---|---|---|---|---|---|---|
| RF-001 | M00: fijar fecha, versiones, expediente y huellas (`MANUAL-CEDIAL.md:107`) | USR-004 | Entrada JSON del módulo (`motor_cedial/contracte-m00.md`) | Contexto reproducible de la evaluación | RN-001 | Comunes | CA-001 | PENDIENTE | PENDIENTE |
| RF-002 | M01: admitir y delimitar el expediente (`MANUAL-CEDIAL.md:108`) | USR-002 | `motor_cedial/contracte-m01.md` | Expediente delimitado, separado de la admisión institucional | RN-002 | Comunes | CA-002 | PENDIENTE | PENDIENTE |
| RF-003 | M02: estructurar hechos y evidencias (`MANUAL-CEDIAL.md:109`) | USR-002 | `motor_cedial/contracte-m02.md` | Hechos separados en verificado, declarado, desconocido y contradictorio | RN-002, RN-003 | Comunes | CA-003 | PENDIENTE | PENDIENTE |
| RF-004 | M03: revisar clasificaciones previas (`MANUAL-CEDIAL.md:110`) | USR-003 | `motor_cedial/contracte-m03.md` | Solo se reutilizan dimensiones comparables y acreditadas | RN-002 | Comunes | CA-004 | PENDIENTE | PENDIENTE |
| RF-005 | M04: inventariar actores y roles por régimen (`MANUAL-CEDIAL.md:111`) | USR-002 | `motor_cedial/contracte-m04.md` | Inventario de actores y roles declarados, sin inferir el rol jurídico | RN-003 | Comunes | CA-005 | PENDIENTE | PENDIENTE |
| RF-006 | M05: calificar el software dentro del MDR (`MANUAL-CEDIAL.md:112`) | USR-003 | `motor_cedial/contracte-entrada.md` | Propuesta de calificación por función y finalidad prevista | RN-002, RN-003, RN-004, RN-005 | Comunes | CA-006 | PENDIENTE | PENDIENTE |
| RF-007 | M06: clasificar el software MDR (`MANUAL-CEDIAL.md:113`) | USR-003 | `motor_cedial/contracte-m06.md`; resultado M05 como antecedente | Clase propuesta con la regla aplicada y la información pendiente | RN-002, RN-004, RN-005, RN-013 | Comunes; un antecedente falsificado u obsoleto se rechaza | CA-007 | PENDIENTE | PENDIENTE |
| RF-008 | M07: determinar la vía reguladora (`MANUAL-CEDIAL.md:114`) | USR-003 | `motor_cedial/contracte-m07.md`; antecedente M06 | Vía propuesta (uso interno, investigación, comercialización, terceros) | RN-004, RN-013 | Comunes | CA-008 | PENDIENTE | PENDIENTE |
| RF-009 | M08: identificar sistema de IA y modelos (`MANUAL-CEDIAL.md:115`) | USR-003 | `motor_cedial/contracte-m08.md` | Conclusión sobre si es sistema de IA, con los modelos integrados registrados | RN-002, RN-004 | Comunes | CA-009 | PENDIENTE | PENDIENTE |
| RF-010 | M09: determinar el ámbito del AI Act (`MANUAL-CEDIAL.md:116`) | USR-003 | `motor_cedial/contracte-m09.md`; antecedente M08 | Ámbito, conexión territorial y exclusiones limitadas | RN-004, RN-013 | Comunes | CA-010 | PENDIENTE | PENDIENTE |
| RF-011 | M10: cribar prácticas prohibidas (`MANUAL-CEDIAL.md:117`) | USR-003 | `motor_cedial/contracte-m10.md`; antecedente M09 | Indicios; un indicio no resuelto deriva a revisión experta | RN-004, RN-013 | Comunes | CA-011 | PENDIENTE | PENDIENTE |
| RF-012 | M11: examinar alto riesgo por producto (`MANUAL-CEDIAL.md:118`) | USR-003 | `motor_cedial/contracte-m11.md`; antecedentes M07, M09 y M10 | Conclusión sobre la vía vinculada a un producto regulado | RN-004, RN-013 | Comunes | CA-012 | PENDIENTE | PENDIENTE |
| RF-013 | M12: examinar alto riesgo por caso de uso (`MANUAL-CEDIAL.md:119`) | USR-003 | `motor_cedial/contracte-m12.md`; antecedentes M09 y M10 | Conclusión sobre la vía del anexo III y su filtro | RN-004, RN-013 | Comunes | CA-013 | PENDIENTE | PENDIENTE |
| RF-014 | M13: identificar transparencia y GPAI (`MANUAL-CEDIAL.md:120`) | USR-003 | `motor_cedial/contracte-m13.md`; antecedentes M08, M09 y M10 | Disparadores de revisión, no obligaciones finales | RN-004, RN-013 | Comunes | CA-014 | PENDIENTE | PENDIENTE |
| RF-015 | M14: componer obligaciones (`MANUAL-CEDIAL.md:121`) | USR-003 | `motor_cedial/contracte-m14.md`; paquete normativo aprobado | Matriz de obligaciones solo con un paquete aprobado | RN-006 | Sin paquete aprobado, queda bloqueado | CA-015 | PENDIENTE | PENDIENTE |
| RF-016 | M15: verificar evidencias (`MANUAL-CEDIAL.md:122`) | USR-002 | `motor_cedial/contracte-m15.md`; antecedente M14 | Cobertura documental y derivaciones | RN-006, RN-013 | Sin matriz M14 o con huella alterada, no resuelve | CA-016 | PENDIENTE | PENDIENTE |
| RF-017 | M16: preparar la propuesta (`MANUAL-CEDIAL.md:123`) | USR-003 | `motor_cedial/contracte-m16.md`; antecedente M15 | Propuesta, sin adoptar una conclusión institucional | RN-007, RN-013 | Sin política y plantilla aprobadas, queda pendiente | CA-017 | PENDIENTE | PENDIENTE |
| RF-018 | M17: registrar la validación institucional (`MANUAL-CEDIAL.md:124`) | USR-006 | `motor_cedial/contracte-m17.md` | Registro de una decisión ya adoptada por el CEDIAL | RN-007 | Pendiente hasta que exista decisión | CA-018 | PENDIENTE | PENDIENTE |
| RF-019 | M18: hacer seguimiento (`MANUAL-CEDIAL.md:125`) | USR-007 | `motor_cedial/contracte-m18.md` | Tarea de reevaluación ante cambios, incidentes o fuentes nuevas | RN-008 | Sin cambios, seguimiento activo sin reevaluación | CA-019 | PENDIENTE | PENDIENTE |
| RF-020 | Ejecutar un módulo por línea de órdenes y conservar entrada, resultado e informe (`MANUAL-CEDIAL.md:237-253`), mostrando la huella del resultado (`MANUAL-CEDIAL.md:278`) | USR-004 | Fichero de entrada, módulo y carpeta de salida nueva | `entrada.json`, `resultat.json`, `informe.md` y dos líneas en pantalla | RN-009, RN-011, RN-013 | Carpeta existente o entrada inválida: no escribe nada y termina con código 2 | CA-020 | PENDIENTE | PENDIENTE |
| RF-021 | Recoger las declaraciones del solicitante en un formulario local (`MANUAL-CEDIAL.md:280-293`) | USR-001 | Navegador; sin cuenta ni red | JSON de preparación con las respuestas dadas; borrador local | RN-012 | Un fichero ajeno se rechaza; al importar se avisa de lo que no encaja | CA-021 | PENDIENTE | PENDIENTE |
| RF-022 | Revisar los hechos declarados y exportar entradas ejecutables del motor (`MANUAL-CEDIAL.md:146-159`) | USR-002 | Formulario exportado o entrada del motor | Registro de supervisión y entradas M04, M05 y M06 que el motor acepta | RN-003 | Un fichero defectuoso no altera la sesión abierta | CA-022 | PENDIENTE | PENDIENTE |
| RF-023 | Orientar el siguiente paso de un expediente a partir de un fichero del motor (`MANUAL-CEDIAL.md:278`, `MANUAL-CEDIAL.md:295`) | USR-002 | Entrada o resultado del motor | Módulos siguientes, antecedentes y campo de huella que necesitan, y la orden a ejecutar | RN-013 | Resultado no resuelto: se avisa antes de proponer pasos | CA-023 | PENDIENTE | PENDIENTE |
| RF-024 | Construir y publicar la aplicación web como sitio estático: herramientas, motor para el navegador y expediente de ejemplo (`portal/README.md`) | USR-009 | Construcción desde el repositorio, con el intérprete Pyodide verificado contra `portal/pyodide.lock.json` | Sitio con una lista cerrada de ficheros, la demostración calculada por el motor y el paquete del motor con sus huellas | RN-010 | El constructor no escribe sobre el repositorio ni sobre carpetas ajenas; sin el intérprete verificado no construye; con `--sense-motor` construye un sitio sin el motor | CA-024 | PENDIENTE | PENDIENTE |
| RF-025 | Detener el cálculo si el paquete de reglas ha cambiado sin revisión (`MANUAL-CEDIAL.md:49`, `MANUAL-CEDIAL.md:317-319`) | USR-004 | Paquete y su `lock` | Error de integridad; no se calcula | RN-005 | — | CA-025 | PENDIENTE | PENDIENTE |
| RF-026 | Tramitar un expediente completo en el navegador, sin servidor ni línea de órdenes: el formulario pasa las respuestas al revisor, el revisor evalúa M04, M05 y M06, y la página del expediente evalúa el resto de módulos incorporando los antecedentes (`motor/README.md`). Añadido el 2026-12-09 | USR-001, USR-002 | Aplicación servida como sitio estático; un navegador | Los mismos `entrada.json`, `resultat.json` e `informe.md` que la línea de órdenes, byte a byte; la sesión de la pestaña se puede guardar en un fichero | RN-005, RN-010, RN-011, RN-013 | Un fichero del motor alterado se rechaza antes de evaluar; un resultado que no corresponde a la entrada evaluada no se guarda; al reevaluar un módulo, los que dependían de su resultado quedan marcados como desfasados | CA-026 | PENDIENTE | PENDIENTE |

- [ ] **C-04** — Todos los RF tienen actor, resultado esperado, gestión de errores, al menos un CA y la marca de criticidad. Base: Estándar §1.2. Estado: `PENDING` (faltan prioridad y criticidad; la lista no está validada)

---

## 5. Requisitos no funcionales

Solo constan como requisitos los que el repositorio enuncia y prueba. El resto necesita un umbral que debe fijar una persona (Q-007). Las propuestas de `N/A` dependen de cómo se aloje y se opere la aplicación (Q-008).

| ID | Categoría | Requisito | Umbral / métrica | Cómo se verifica |
|---|---|---|---|---|
| RNF-001 | Rendimiento | **PENDIENTE**. No consta | — | — |
| RNF-002 | Disponibilidad | `N/A` propuesto mientras sea una herramienta local y un sitio estático (`MANUAL-CEDIAL.md:343-356`) | — | — |
| RNF-003 | Escalabilidad | `N/A` propuesto por el mismo motivo | — | — |
| RNF-004 | Seguridad | Ningún valor de un fichero cargado llega a la página sin escapar; las páginas no cargan nada de la red | 0 inserciones sin escapar; 0 recursos externos | `tests/test_escapament_html.py:52-57`, `tests/test_formulari.py:66`, `tests/test_portal.py:77` |
| RNF-005 | Privacidad | Las herramientas no envían datos a un servicio externo (`MANUAL-CEDIAL.md:289`); no deben introducirse datos identificativos de pacientes (`MANUAL-CEDIAL.md:291`) | **PENDIENTE** | La primera parte, con los tests de RNF-004; la segunda es una instrucción de uso, sin control técnico |
| RNF-006 | Accesibilidad | **PENDIENTE**. No consta | — | — |
| RNF-007 | Compatibilidad | Python 3.9 o posterior (`MANUAL-CEDIAL.md:229`); Linux y Windows | Suite en verde en las cuatro combinaciones del CI (`.github/workflows/tests.yml:22-26`); navegadores: **PENDIENTE** (el circuito en el navegador solo se ha probado a mano en Chromium) | CI |
| RNF-008 | Mantenibilidad | **PENDIENTE**. No hay umbrales de complejidad, tamaño o duplicación | — | — |
| RNF-009 | Observabilidad | `N/A` propuesto mientras no haya servicio. Sí hay trazabilidad del cálculo: el resultado conserva la traza de entrada, paquete y código (`MANUAL-CEDIAL.md:40`) | — | — |
| RNF-010 | Recuperación ante errores | Ante una entrada inválida o un paquete alterado, el motor se detiene sin escribir una salida parcial (`MANUAL-CEDIAL.md:247`, `MANUAL-CEDIAL.md:319`) | **PENDIENTE** | `tests/test_cli.py:39-50` |
| RNF-011 | Copias de seguridad | `N/A` propuesto: no hay datos en servidor; los expedientes son ficheros de quien los genera | — | — |
| RNF-012 | Otros: determinismo | La misma entrada, con el mismo código y el mismo paquete, da el mismo resultado (`MANUAL-CEDIAL.md:32`) | Resultado idéntico byte a byte | `tests/test_m00.py:13`, `tests/test_m05.py:64`, `tests/test_exemples.py:25`, `tests/test_portal.py:100` |

- [ ] **C-05** — Todas las categorías tienen umbral y método de verificación, o N/A justificado. Base: Estándar §1.3; Formal §13. Estado: `PENDING`

---

## 6. Reglas de negocio

Derivadas del manual. La columna «Fuente» indica dónde está escrita la regla; **quién la define** con autoridad (responsable regulador, CEDIAL) está **PENDIENTE** (Q-002): el propio manual advierte de que las reglas no están aprobadas jurídica ni institucionalmente (`MANUAL-CEDIAL.md:53`).

| ID | Regla | RF relacionados | Fuente (quién la define) |
|---|---|---|---|
| RN-001 | El cálculo es determinista con la misma entrada, el mismo código y el mismo paquete de reglas | RF-001 … RF-019 | `MANUAL-CEDIAL.md:32` |
| RN-002 | Un dato desconocido no es un «no»; una contradicción tampoco. Ambos impiden cerrar las ramas que dependen de ese dato | RF-002 … RF-014 | `MANUAL-CEDIAL.md:37`, `MANUAL-CEDIAL.md:161` |
| RN-003 | Una declaración del solicitante no es una prueba. Cada hecho material lleva valor, estado, evidencia y localizador, revisor, fecha de revisión y justificación | RF-003, RF-005, RF-006, RF-022 | `MANUAL-CEDIAL.md:38`, `MANUAL-CEDIAL.md:152-159` |
| RN-004 | Los casos de frontera, especiales, contradictorios o fuera de cobertura salen como `revisio_experta` o `pendent_informacio`; no se fuerzan a «no» ni a «bajo riesgo» | RF-006 … RF-014 | `MANUAL-CEDIAL.md:327` |
| RN-005 | Si el paquete de reglas no coincide con su `lock`, el cálculo se detiene | RF-006, RF-007, RF-025 | `MANUAL-CEDIAL.md:49`, `MANUAL-CEDIAL.md:319` |
| RN-006 | Que una obligación sea aplicable y que se cumpla son estados distintos | RF-015, RF-016 | `MANUAL-CEDIAL.md:331` |
| RN-007 | M16 solo prepara una propuesta. Solo M17 registra la decisión, que adopta el CEDIAL | RF-017, RF-018 | `MANUAL-CEDIAL.md:335` |
| RN-008 | Un cambio de versión, de uso, de actor o normativo, o un incidente, abre una tarea M18; un resultado anterior no se modifica en silencio | RF-019 | `MANUAL-CEDIAL.md:339` |
| RN-009 | La carpeta de salida debe ser nueva: el programa no sobrescribe una salida existente | RF-020 | `MANUAL-CEDIAL.md:247` |
| RN-010 | El motor no consulta la web ni pide a un modelo de IA que decida una categoría jurídica. En el navegador se ejecuta el mismo código, sin modificar, y sin pedir nada fuera del propio sitio | RF-001 … RF-019, RF-024, RF-026 | `MANUAL-CEDIAL.md:34-35`, `motor/README.md` |
| RN-011 | Todos los resultados se marcan como prototipo no aprobado | RF-020 | `MANUAL-CEDIAL.md:53`, `motor_cedial/__main__.py:87` |
| RN-012 | Una pregunta sin respuesta no se exporta: el formulario no asigna ningún valor por defecto | RF-021 | `MANUAL-CEDIAL.md:293` |
| RN-013 | Un módulo con antecedentes declara la entrada del módulo anterior y la huella de su resultado; el motor recalcula el antecedente y rechaza una huella que no coincide | RF-007 … RF-014, RF-016, RF-017, RF-020, RF-023 | `MANUAL-CEDIAL.md:278` |

- [ ] **C-06** — Reglas de negocio identificadas, enlazadas a RF y con fuente. Base: Estándar §1.1, §1.2. Estado: `PENDING` (falta quién las define)

---

## 7. Historias de usuario

Derivadas de los roles del manual; a validar.

| ID | Como… | Quiero… | Para… | RF relacionados |
|---|---|---|---|---|
| HU-001 | solicitante (USR-001) | describir mi solución y sus documentos en un formulario | preparar el expediente sin calcular nada yo mismo (`MANUAL-CEDIAL.md:131`) | RF-021 |
| HU-002 | revisor de hechos (USR-002) | contrastar cada declaración con su evidencia y registrar su estado | que el motor solo calcule sobre hechos revisados (`MANUAL-CEDIAL.md:152-161`) | RF-003, RF-005, RF-022, RF-023 |
| HU-003 | responsable regulador (USR-003) | una propuesta de calificación, clasificación y vía con la regla aplicada y lo que falta | revisarla sin rehacer el razonamiento (`MANUAL-CEDIAL.md:557`) | RF-004, RF-006 … RF-017 |
| HU-004 | órgano institucional (USR-006) | que la propuesta esté separada de mi decisión y que esta quede registrada | que el cálculo no sustituya la deliberación (`MANUAL-CEDIAL.md:335`) | RF-017, RF-018 |
| HU-005 | responsable de seguimiento (USR-007) | que un cambio o un incidente abra una tarea de reevaluación | que ningún resultado cambie en silencio (`MANUAL-CEDIAL.md:339`) | RF-019 |
| HU-006 | responsable técnico (USR-004) | ejecutar un módulo y conservar su entrada, su resultado y su informe, y que el motor se detenga si el paquete cambió | poder reproducir y auditar cada evaluación (`MANUAL-CEDIAL.md:40`, `MANUAL-CEDIAL.md:49`) | RF-001, RF-002, RF-020, RF-025 |
| HU-007 | miembro del equipo | compartir las herramientas y un expediente de ejemplo en una página | enseñar el circuito sin instalar nada (`portal/README.md:3`) | RF-024 |
| HU-008 | solicitante (USR-001) o revisor de hechos (USR-002) | tramitar el expediente entero en el navegador, del formulario a la evaluación | no depender de instalar Python ni de un servidor (`motor/README.md`). Añadida el 2026-12-09 | RF-026 |

- [ ] **C-07** — Cada RF de prioridad Must está cubierto por al menos una HU. Base: Estándar §1 (entregables); Playbook fase 1. Estado: `PENDING` (no hay prioridades)

---

## 8. Criterios de aceptación

Derivados de los tests que ya existen (se cita la línea donde empieza cada test; la descripción resume su nombre). Demuestran que hay una comprobación automática, **no** que el responsable funcional la haya aceptado como criterio.

| ID | RF | Dado… | Cuando… | Entonces… | Tipo de verificación |
|---|---|---|---|---|---|
| CA-001 | RF-001 | una entrada M00 | se evalúa dos veces | el contexto es determinista y completo, y una entrada inválida se rechaza (`tests/test_m00.py:13`, `tests/test_m00.py:22`) | Unit |
| CA-002 | RF-002 | un expediente | se delimita | queda delimitado si está completo y pendiente si falta la declaración de conflictos (`tests/test_m01.py:12`, `tests/test_m01.py:16`) | Unit |
| CA-003 | RF-003 | hechos con distintos estados | se estructuran | los estados quedan separados, y evidencias o fechas inválidas se rechazan (`tests/test_m02.py:24`, `tests/test_m02.py:32`) | Unit |
| CA-004 | RF-004 | una clasificación previa | se revisa | solo se reutiliza la dimensión que coincide; si falta o la unidad no coincide, el resultado es seguro (`tests/test_m03.py:21`, `tests/test_m03.py:26`) | Unit |
| CA-005 | RF-005 | un inventario de actores | se valida | vacío o con un actor sin rol queda pendiente; los conflictos prevalecen; un actor desconocido o un rol inválido se rechaza (`tests/test_m04.py:14`, `tests/test_m04.py:20`, `tests/test_m04.py:49`) | Unit |
| CA-006 | RF-006 | una entrada M05 | se califica | un hecho material ausente nunca se toma como negativo, una declaración no cuenta como verificada y todas las reglas quedan ejercitadas (`tests/test_m05.py:30`, `tests/test_m05.py:39`, `tests/test_m05.py:25`) | Unit |
| CA-007 | RF-007 | una entrada M06 | se clasifica | la falta de datos clínicos nunca da riesgo bajo, un antecedente M05 falsificado u obsoleto se rechaza y una carga IVDR se rechaza (`tests/test_m06.py:51`, `tests/test_m06.py:68`, `tests/test_m06.py:155`) | Unit |
| CA-008 | RF-008 | la cadena M05 → M06 → M07 | se determina la vía | las clases ordinarias siguen la cadena real, una vía especial nunca implica exención y los antecedentes falsificados se rechazan (`tests/test_m07.py:34`, `tests/test_m07.py:78`, `tests/test_m07.py:106`) | Integración |
| CA-009 | RF-009 | una entrada M08 | se evalúa | hechos desconocidos o solo declarados nunca concluyen «no es IA» y las técnicas de frontera van a revisión experta (`tests/test_m08.py:75`, `tests/test_m08.py:68`) | Unit |
| CA-010 | RF-010 | una entrada M09 | se evalúa | se resuelven el ámbito y la falta de conexión territorial, y las exclusiones son limitadas (`tests/test_m09.py:45`, `tests/test_m09.py:51`) | Unit |
| CA-011 | RF-011 | una entrada M10 | se criba | todo negativo significa solo «sin indicio» y un indicio nunca confirma una infracción (`tests/test_m10.py:12`, `tests/test_m10.py:16`) | Unit |
| CA-012 | RF-012 | una entrada M11 | se evalúa | se acumulan las condiciones del artículo 6.1 y lo desconocido o contradictorio no cierra el caso (`tests/test_m11.py:60`, `tests/test_m11.py:71`) | Unit |
| CA-013 | RF-013 | una entrada M12 | se evalúa | el anexo III y el perfilado se resuelven de forma conservadora, y el filtro o la falta de datos no cierran el caso (`tests/test_m12.py:25`, `tests/test_m12.py:33`) | Unit |
| CA-014 | RF-014 | una entrada M13 | se evalúa | transparencia y GPAI salen como disparadores de revisión (`tests/test_m13.py:31`) | Unit |
| CA-015 | RF-015 | una entrada M14 | se evalúa | sin paquete aprobado se bloquea y un paquete autodeclarado como aprobado no se acepta (`tests/test_m14.py:19`, `tests/test_m14.py:25`) | Unit |
| CA-016 | RF-016 | una entrada M15 | se evalúa | sin matriz M14 se bloquea y una huella M14 alterada se rechaza (`tests/test_m15.py:27`, `tests/test_m15.py:38`) | Unit |
| CA-017 | RF-017 | una entrada M16 | se evalúa | prepara la propuesta sin decidir y no acepta política ni plantilla autodeclaradas (`tests/test_m16.py:52`, `tests/test_m16.py:40`) | Unit |
| CA-018 | RF-018 | una entrada M17 | se evalúa | queda pendiente hasta que hay decisión y registra la decisión adoptada (`tests/test_m17.py:8`, `tests/test_m17.py:11`) | Unit |
| CA-019 | RF-019 | una entrada M18 | se evalúa | sin cambios no hay reevaluación y una fuente nueva abre una tarea (`tests/test_m18.py:8`, `tests/test_m18.py:14`) | Unit |
| CA-020 | RF-020 | una entrada válida y una carpeta nueva; después, una carpeta existente o una entrada con claves duplicadas | se ejecuta la línea de órdenes | escribe los tres ficheros y muestra la huella del resultado; en los otros casos no escribe nada y termina con código 2 (`tests/test_cli.py:21-37`, `tests/test_cli.py:39-50`) | Integración |
| CA-021 | RF-021 | un formulario con preguntas sin responder | se exporta, y después se importa otro fichero | las preguntas sin respuesta no se exportan, importar sustituye el contenido e informa de lo que no pudo aplicar, y la página no declara dependencias de red (`tests/test_formulari_respostes.py:95`, `tests/test_formulari_respostes.py:114`, `tests/test_formulari.py:66`) | Integración (DOM simulado) |
| CA-022 | RF-022 | un formulario cargado en el revisor | se revisan los hechos y se exporta | el motor resuelve la exportación M05, acepta la M06 con hechos pendientes y la M04 es ejecutable; los valores cargados se escapan (`tests/test_revisor_exportacions.py:138`, `tests/test_revisor_exportacions.py:159`, `tests/test_revisor_actors.py:45`, `tests/test_escapament_html.py:52`) | Integración (DOM simulado) |
| CA-023 | RF-023 | cada entrada y resultado del expediente de demostración | se carga en el pipeline | los reconoce, señala los resultados no resueltos antes de proponer pasos y propone los pasos que declara el motor (`tests/test_pipeline.py:68`, `tests/test_pipeline.py:77`, `tests/test_pipeline.py:84`) | Integración (DOM simulado) |
| CA-024 | RF-024 | el repositorio | se construye el portal | el sitio contiene solo la lista cerrada, la demostración y el paquete del motor, nada se carga de la red y la construcción es reproducible (`tests/test_portal.py`, `tests/test_motor_navegador.py`) | E2E |
| CA-025 | RF-025 | un paquete con un fichero modificado | se carga | el `lock` detecta el cambio y el cálculo no continúa (`tests/test_m05.py:142`, `tests/test_m06.py:180`) | Unit |
| CA-026 | RF-026 | las 19 entradas del expediente sintético, sin sus antecedentes | se evalúan en orden con el intérprete del navegador y los antecedentes que incorpora la página | dan los mismos resultados e informes que la línea de órdenes; guardado en un fichero y vuelto a cargar, el expediente da lo mismo (`tests/test_motor_navegador.py`, `tests/test_expedient_navegador.py`). No hay prueba automática con un navegador real | Integración (intérprete real, fuera del navegador) |

Lo que estos criterios **no** cubren: ninguna de las tres herramientas HTML se prueba de forma automática en un navegador real (los tests usan un DOM simulado en `node`), y no hay criterios de tipo UAT.

- [ ] **C-08** — Cada CA es verificable, cita su RF y tiene tipo de verificación. Base: Estándar §1.2. Estado: `PENDING` (sin validar por el responsable funcional)

---

## 9. Integraciones y dependencias externas

El motor no se integra con ningún sistema en ejecución: no necesita red ni cuenta externa (`MANUAL-CEDIAL.md:229`) y no consulta la web durante el cálculo (`MANUAL-CEDIAL.md:34`). Las dependencias externas son de plataforma y de contenido:

| ID | Sistema | Dirección (lectura / escritura) | Protocolo / formato | Datos intercambiados | Responsable del sistema | Contacto de soporte | ¿Entorno de pruebas disponible? |
|---|---|---|---|---|---|---|---|
| INT-001 | GitHub: repositorio, Actions y Pages | Escritura | git, workflows YAML, sitio estático | Código, documentación, ejemplos sintéticos y el sitio construido (`.github/workflows/tests.yml:1-37`, `.github/workflows/portal.yml:1-68`) | **PENDIENTE** (Q-002) | **PENDIENTE** | Sí: el workflow construye el sitio en cada Pull Request sin publicarlo (`portal/README.md:40`) |
| INT-002 | Fuentes normativas y guías (consulta manual, fuera de la ejecución) | Lectura | Documentos registrados en `referencies/` | Texto legal y guías, con ficha y estado de verificación (`MANUAL-CEDIAL.md:64`, `referencies/README.md:3`) | **PENDIENTE** (Q-002). El manual prevé un «responsable de fonts» (`MANUAL-CEDIAL.md:559`) | **PENDIENTE** | No aplica |

- [ ] **C-09** — Integraciones identificadas, con responsable, contacto y disponibilidad de entorno de pruebas. Base: Estándar §1.1, §7.1; Checklist §11. Estado: `PENDING`

---

## 10. Datos, privacidad y marco legal

| Campo | Valor |
|---|---|
| ¿Trata datos personales? | **PENDIENTE** (Q-009). Propuesta: sí, de forma limitada: un expediente registra quién revisa cada hecho y qué actores intervienen (`MANUAL-CEDIAL.md:152-159`, `MANUAL-CEDIAL.md:111`). Detalle en `docs/generada/modelo_datos.md` |
| ¿Trata datos de salud (categoría especial, art. 9 RGPD)? | **PENDIENTE** (Q-009). Propuesta: no. El manual prohíbe introducir datos identificativos de pacientes (`MANUAL-CEDIAL.md:291`), pero es una instrucción de uso, no un control técnico |
| Origen de los datos | Declaraciones del solicitante y documentos de evidencia que aporta (`MANUAL-CEDIAL.md:131-133`) |
| Propietario de los datos | **PENDIENTE** (Q-009) |
| Clasificación de la información | **PENDIENTE** (Q-009). Hoy conviven un repositorio privado y un portal que, publicado, sería público (`portal/README.md:21`) |
| Base jurídica del tratamiento | **PENDIENTE** (Q-009) |
| ¿Requiere evaluación de impacto (EIPD/DPIA)? | **PENDIENTE** (Q-009) — Responsable: **PENDIENTE** |
| ¿Requiere aprobación del CEIm? | **PENDIENTE** (Q-009) |
| ¿Anonimización o seudonimización? | No encontrada en el repositorio. La hoja de ruta prevé una prueba piloto «amb expedients anonimitzats» (`MANUAL-CEDIAL.md:611`) |
| Datos para desarrollo y pruebas | Sintéticos (`README.md:38`, `MANUAL-CEDIAL.md:352`). El formulario de ejemplo sitúa su caso ficticio en un hospital real (`portal/README.md:22`; Q-012) |
| Ubicación del almacenamiento | Local: ficheros en la máquina de quien ejecuta el motor y borradores en el `localStorage` del navegador (`MANUAL-CEDIAL.md:247-253`, `portal/README.md:23`). No hay almacenamiento en servidor |
| ¿Transferencia a terceros o a la nube? | Sí, del código, la documentación y los ejemplos: GitHub. El portal publicaría además la lista cerrada de ficheros en GitHub Pages (`portal/README.md:17`). Los expedientes no salen de la máquina del usuario (`MANUAL-CEDIAL.md:289`) |
| ¿Contrato de encargado del tratamiento con los proveedores? | **PENDIENTE** (Q-009) |
| ¿Hay que atender derechos de los interesados? | **PENDIENTE** (Q-009) |
| Política de retención | No encontrada. El manual la lista entre lo que falta antes de un despliegue institucional (`MANUAL-CEDIAL.md:542`) |
| Clasificación de riesgo según el EU AI Act | **PENDIENTE** (Q-009). Dato relevante: la aplicación no incorpora modelos de IA (`MANUAL-CEDIAL.md:35`) |
| ¿Puede considerarse producto sanitario (MDR)? | **PENDIENTE** (Q-009). Dato relevante: no sustituye al CEDIAL ni a los responsables clínicos y sus resultados son propuestas (`MANUAL-CEDIAL.md:9`) |

- [ ] **C-10** — Clasificación de datos y obligaciones legales identificadas; datos de prueba definidos; las evaluaciones pendientes tienen responsable. Base: Estándar §7.1, §7.4; Checklist §6.1. Estado: `PENDING`

---

## 11. Uso de IA

**11.1. IA durante el desarrollo**

| Campo | Valor |
|---|---|
| Herramientas / modelos autorizados | **PENDIENTE** (Q-010). Consta que se han usado agentes de IA para desarrollar: el repositorio ignora carpetas de herramientas de agente (`.gitignore:18-19`) y tiene un `AGENTS.md` de instrucciones (`AGENTS.md:1-9`). Detalle en `docs/generada/revision_uso_ia.md` |
| Proveedor, ubicación del procesamiento y política de retención y entrenamiento | **PENDIENTE** (Q-010) |
| Quién autoriza su uso | **PENDIENTE** (Q-010). No consta |
| Datos que pueden recibir | **PENDIENTE** (Q-010) |
| Datos que NO pueden recibir | **PENDIENTE** (Q-010) |

**11.2. IA dentro de la aplicación**

`N/A` propuesto: la aplicación no incorpora modelos. El cálculo «no demana a un model d’IA que decideixi una categoria jurídica» (`MANUAL-CEDIAL.md:35`) y la lista de comprobación del manual exige que el código no consulte «xarxa ni model extern durant el càlcul» (`MANUAL-CEDIAL.md:580`).

- [ ] **C-11** — Uso de IA en desarrollo autorizado y, si aplica, IA de la aplicación caracterizada con evaluación y fallback. Base: Estándar §4.1, §4.8, §7.9; Checklist §6.5. Estado: `PENDING`

---

## 12. Restricciones técnicas y entornos

| Campo | Valor |
|---|---|
| Stack obligatorio o preferido | Python 3.9 o posterior con solo la biblioteca estándar (`MANUAL-CEDIAL.md:229`); HTML y JavaScript sin dependencias para las herramientas; `node` solo para ejecutar sus tests (`.github/workflows/tests.yml:32-35`). Excepción sin resolver: dos scripts de la raíz importan una biblioteca de terceros no declarada (`build_patient_discovery_dictamen.py:4`; Q-013) |
| Infraestructura | Ninguna propia. GitHub para el repositorio, el CI y, si se activa, el portal en Pages (`portal/README.md:38-42`) |
| Sistemas del hospital con los que se integra y restricciones de red | Ninguno (`MANUAL-CEDIAL.md:229`). **PENDIENTE** de confirmar (Q-008) |
| Despliegue en Docker | No. Alternativa actual: ejecución local más sitio estático (`MANUAL-CEDIAL.md:343-356`). El manual contempla un contenedor como opción futura (`MANUAL-CEDIAL.md:371-383`). Que la alternativa sea «equivalente» debe decidirse (Q-008) |

**Entornos necesarios:**

| Entorno | ¿Necesario? | Justificación |
|---|---|---|
| Local / Development | Sí | Es donde se construye y se sirve la aplicación hoy, y donde se ejecuta la línea de órdenes (`portal/README.md`, `MANUAL-CEDIAL.md:343-354`) |
| Testing | Sí | CI en GitHub Actions, cuatro combinaciones de sistema y Python (`.github/workflows/tests.yml:22-26`) |
| Staging / Preproducción | **PENDIENTE** (Q-008) | No existe |
| Production | **PENDIENTE** (Q-008) | No hay servicio ni backend: producción sería el sitio estático de la aplicación. Dónde se aloja está por decidir; GitHub Pages no está activado y haría públicos el código del motor y las fuentes |

- [ ] **C-12** — Restricciones técnicas conocidas y entornos decididos con justificación. Base: Estándar §3.3, §9.5, §9.6; Checklist §9. Estado: `PENDING`

---

## 13. Operación y continuidad

Todo **PENDIENTE** (Q-008). La aplicación no tiene servidor que operar, pero sí un sitio que alguien debe publicar, actualizar y retirar; quién lo hace y dónde está por decidir. El estado declarado hoy es «aplicació completa i funcional; regles pendents d’aprovació institucional» (`MANUAL-CEDIAL.md:4`).

| Campo | Valor |
|---|---|
| Horario de servicio | PENDIENTE |
| Disponibilidad requerida (SLO) | PENDIENTE |
| Ventanas de mantenimiento | PENDIENTE |
| RTO (tiempo máximo de recuperación) | PENDIENTE |
| RPO (pérdida máxima de datos admisible) | PENDIENTE |
| Responsable de responder a alertas | PENDIENTE |
| Canal de escalado | PENDIENTE |
| Soporte tras la entrega (quién y durante cuánto tiempo) | PENDIENTE |

- [ ] **C-13** — Requisitos de operación definidos, o N/A justificado si el proyecto no va a producción. Base: Estándar §7.8, §11; Formal §13, §15; Checklist §11. Estado: `PENDING`

---

## 14. Recursos, costes y propiedad intelectual

| Campo | Valor |
|---|---|
| Fuente de financiación | **PENDIENTE** (Q-011) |
| Coste estimado de infraestructura (mensual / anual) | **PENDIENTE** (Q-011). Sin infraestructura propia; publicar el portal desde un repositorio privado requiere un plan de pago de GitHub (`portal/README.md:21`) |
| Licencias o servicios de pago (incluidas APIs de IA) | **PENDIENTE** (Q-011) |
| Límite de consumo / presupuesto máximo | **PENDIENTE** (Q-011) |
| Responsable de aprobar gastos | **PENDIENTE** (Q-011) |
| Recursos humanos asignados (personas y dedicación) | **PENDIENTE** (Q-011) |
| Convenios o acuerdos con terceros | **PENDIENTE** (Q-011) |
| Propiedad intelectual y licencia del software resultante | **PENDIENTE** (Q-011). El repositorio no tiene fichero de licencia |

- [ ] **C-14** — Financiación, costes previstos, límites de consumo y titularidad del resultado identificados. Base: Estándar §7.5 (licencias), §11 (costes); Checklist §11. Estado: `PENDING`

---

## 15. Riesgos

Riesgos que ya se desprenden del repositorio. Impacto y probabilidad son una propuesta; responsable y fecha de revisión están **PENDIENTES** en todos (Q-002).

| ID | Riesgo | Tipo | Impacto (A/M/B) | Probabilidad (A/M/B) | Responsable | Tratamiento | Revisión |
|---|---|---|---|---|---|---|---|
| R-001 | Que una propuesta de la aplicación se tome por un dictamen aprobado. El riesgo crece al presentarse como aplicación completa y con la marca del hospital (valoración por revisar) | Legal / funcional | A | M | PENDIENTE | Existente: todos los resultados se marcan «Prototip no aprovat» (`motor_cedial/__main__.py:87`, `MANUAL-CEDIAL.md:53`); todas las páginas muestran «Regles pendents d’aprovació» junto al logotipo, y un test impide que el logotipo aparezca sin esa etiqueta (`tests/test_portal.py`) | PENDIENTE |
| R-002 | Que las reglas del motor no estén aprobadas jurídica ni institucionalmente cuando se usen | Legal | A | A | PENDIENTE | Existente: estado declarado en el manual (`MANUAL-CEDIAL.md:53-62`) y hoja de ruta de aprobación (`MANUAL-CEDIAL.md:603-614`) | PENDIENTE |
| R-003 | Que un cambio llegue a la rama principal sin revisión de otra persona | Técnico / seguridad | A | A | PENDIENTE | Sin tratamiento: la rama no está protegida (`docs/generada/repositorio.md`, §4). El propio manual exige una segunda revisión para cambios con impacto regulador (`MANUAL-CEDIAL.md:563`) | PENDIENTE |
| R-004 | Que la publicación de la aplicación haga público contenido de un repositorio privado. Desde el 2026-12-09 el sitio completo incluye, por diseño, el código del motor, las tablas de decisión y las fuentes que verifican los paquetes (valoración por revisar) | Seguridad / legal | M | B | PENDIENTE | Existente: lista cerrada de ficheros y tests que fallan si aparece otro (`tests/test_portal.py`, `tests/test_motor_navegador.py`); GitHub Pages no está activado y solo puede activarlo una persona administradora; `--sense-motor` construye un sitio sin el motor (`portal/README.md`). Falta que el responsable del proyecto decida si ese contenido puede ser público | PENDIENTE |
| R-005 | Que alguien introduzca datos identificativos en un formulario, que quedan en el navegador | Legal / seguridad | A | M | PENDIENTE | Parcial: aviso de uso (`MANUAL-CEDIAL.md:291`, `portal/README.md:23`); sin control técnico | PENDIENTE |
| R-006 | Que una fuente normativa quede obsoleta sin que el motor lo refleje | Legal | A | M | PENDIENTE | Existente: revisión de vigencia cada seis meses, próxima el 08/04/2027 (`referencies/README.md:3`); procedimiento de cambio normativo (`MANUAL-CEDIAL.md:400-402`) | PENDIENTE |
| R-007 | Que circulen ficheros exportados por el formulario antes de su corrección, con respuestas que nadie marcó | Funcional | M | M | PENDIENTE | Parcial: el comportamiento está corregido (`MANUAL-CEDIAL.md:293`, `tests/test_formulari_respostes.py:95`); los ficheros antiguos deben rehacerse. Véase `docs/generada/registro_defectos.md` | PENDIENTE |
| R-008 | Que el sitio público incluya un ejemplo que nombra un hospital real sin que conste quién lo aprobó | Legal / operativo | M | M | PENDIENTE | Sin tratamiento formal (`portal/README.md:22`; Q-012) | PENDIENTE |
| R-009 | Que el logotipo del hospital, en una aplicación que se presenta como completa, se entienda como respaldo institucional, sin que conste la autorización de quien gestiona la marca. Añadido el 2026-12-09 | Legal / operativo | M | M | PENDIENTE | Existente: la etiqueta «Regles pendents d’aprovació» acompaña siempre al logotipo; `portal/README.md` advierte de que hace falta la autorización antes de publicar. Sin tratamiento formal | PENDIENTE |

- [ ] **C-15** — Riesgos identificados con responsable, tratamiento y fecha de revisión. Base: Estándar §1 (entregables), §7.1; Checklist §6.1. Estado: `PENDING`

---

## 16. Supuestos y preguntas abiertas

Las preguntas que surjan antes de la puerta 1 van aquí. Al superarla, `T-F01-01` traslada a `docs/PREGUNTAS.md` las que sigan abiertas.

| ID | Tipo | Descripción | ¿Bloqueante? | Responsable | Resolución |
|---|---|---|---|---|---|
| S-001 | Supuesto | El sistema seguirá siendo, de momento, una herramienta local más un sitio estático; no un servicio (`MANUAL-CEDIAL.md:343-356`) | Sí: de él dependen las propuestas de `N/A` | Responsable del proyecto | Sin confirmar |
| S-002 | Supuesto | Todos los ejemplos y datos de prueba son sintéticos (`README.md:38`) | No | Responsable técnico | Sin confirmar |
| Q-001 | Pregunta | El repositorio no nació de la plantilla Kodex, es un *fork* y su código se construyó sin tareas, logs ni evidencia de test primero. ¿Cómo se regulariza: se trata lo existente como una base heredada que se audita una vez, se piden excepciones para los controles que no se pueden cumplir hacia atrás (CT-01, CT-30), o Kodex se aplica solo a lo nuevo? | Sí | Responsable del proyecto y responsable técnico | Abierta |
| Q-002 | Pregunta | ¿Quiénes son los responsables nominales del bloque 1 (proyecto, funcional, técnico, QA, seguridad y DPD, operación, soporte), quién define con autoridad las reglas de negocio y quién responde de cada riesgo? | Sí | Responsable del proyecto | Abierta |
| Q-003 | Pregunta | ¿Cuáles son el objetivo, el beneficio esperado, los OKR con valor de partida, meta y plazo, y los KPI con definición, fuente, línea base, meta y frecuencia? | Sí | Responsable del proyecto y responsable funcional | Abierta |
| Q-004 | Pregunta | Código interno, servicio solicitante, tipo de proyecto, fecha de inicio y fecha objetivo de entrega | Sí | Responsable del proyecto | Abierta |
| Q-005 | Pregunta | Número de usuarios por perfil y volumen esperado (expedientes al mes, picos, crecimiento) | Sí | Responsable funcional | Abierta |
| Q-006 | Pregunta | ¿La lista de RF-001 … RF-026, derivada de lo ya construido, es la que se quiere? Prioridad de cada uno y cuáles son críticos | Sí | Responsable funcional | Abierta |
| Q-007 | Pregunta | Umbrales de los requisitos no funcionales sin valor: rendimiento, accesibilidad, navegadores compatibles, mantenibilidad, recuperación | Sí | Responsable técnico y responsable funcional | Abierta |
| Q-008 | Pregunta | ¿El prototipo va a ir a producción como servicio (`MANUAL-CEDIAL.md:358-369`) o se queda como herramienta local más portal estático? **Respuesta parcial del 2026-12-09, de un miembro del equipo y sin confirmar por el responsable del proyecto:** es una aplicación web completa y autocontenida, sin backend; no una maqueta. Queda por decidir dónde se aloja, si su contenido puede ser público y quién la opera. De la respuesta depende que apliquen, o se propongan como `N/A`, los controles de Docker, observabilidad, despliegue continuo, copias de seguridad y operación (CT-11, CT-17, CT-19, CT-53 … CT-58, CT-63 … CT-76) | Sí | Responsable del proyecto | Abierta (respuesta parcial) |
| Q-009 | Pregunta | Datos y marco legal: ¿se tratan datos personales (revisores, actores)?, clasificación de la información, base jurídica, EIPD, retención, y si el propio Avaluador debe evaluarse frente al AI Act y al MDR | Sí | Responsable de seguridad / DPD | Abierta |
| Q-010 | Pregunta | Uso de IA en el desarrollo: herramientas autorizadas, quién lo autoriza, qué datos pueden recibir, y si se acepta que solo el responsable técnico trabaje con el agente | Sí | Responsable del proyecto | Abierta |
| Q-011 | Pregunta | Financiación, costes, límites, recursos y licencia del software (no hay fichero de licencia) | Sí | Responsable del proyecto | Abierta |
| Q-012 | Pregunta | Publicación del portal: será un sitio público, con la identidad del hospital y un ejemplo ficticio situado en él. ¿Quién lo aprueba y deja constancia? El 2026-12-06 un miembro del equipo indicó que le parece bien que figure como del hospital; falta que conste quién tiene autoridad para decidirlo | No | Responsable del proyecto | Abierta |
| Q-013 | Pregunta | `build_patient_discovery_dictamen.py`, `build_veuclin_cat_dictamen.py` y `assets/` no los usa ni los prueba nada; los scripts dependen de una biblioteca no declarada y de rutas locales de una persona (`build_patient_discovery_dictamen.py:4`, `build_patient_discovery_dictamen.py:14-18`). Uno contiene además los nombres de dos personas y los dos llevan el texto de un borrador de dictamen sin marca de sintético (`build_veuclin_cat_dictamen.py:211-215`). ¿Son datos reales? ¿Forman parte del producto, se trasladan o se eliminan? | No | Responsable técnico | Abierta |
| Q-014 | Pregunta | La estructura del repositorio no es la canónica de Kodex (no hay `src/`, `tests/` es plano, faltan `infra/`, `config/`, `scripts/`). ¿Se reestructura o se registra una excepción? Reestructurar cambia las huellas de los paquetes y exige regenerar los `lock` | No | Responsable técnico | Abierta |
| Q-015 | Pregunta | Idioma: el repositorio está en catalán y las normas de Kodex en español. Esta capa documental se ha escrito en español para poder contrastarla con la norma. ¿Se mantiene así? | No | Responsable del proyecto | Abierta |
| Q-016 | Pregunta | En el revisor, hechos con el mismo nombre en módulos distintos comparten una sola fila (defecto abierto; véase `docs/generada/registro_defectos.md`). ¿Deben ser hechos separados por módulo? | No | Responsable funcional | Abierta |
| Q-017 | Pregunta | ¿Se adopta el flujo de trabajo de Kodex (su `AGENTS.md`, `tareas/`, `docs/peticiones/`, `docs/logs/`, `docs/prompts/` y las normas en `docs/basic_specs/`)? El repositorio ya tiene un `AGENTS.md` propio con otro contenido (`AGENTS.md:1-9`), y este borrador no lo ha tocado | Sí | Responsable del proyecto y responsable técnico | Abierta |

- [ ] **C-16** — No quedan preguntas bloqueantes abiertas; los supuestos están confirmados o aceptados. Base: Estándar §4.2; Playbook fase 1. Estado: `PENDING` (12 preguntas bloqueantes abiertas)

---

## 17. Resumen de la puerta 1

| Control | Base normativa | Estado | Qué falta |
|---|---|---|---|
| C-01 Identificación y responsables | Checklist §2, §15 | PENDING | Nombres de los responsables, código, servicio, fechas (Q-002, Q-004) |
| C-02 Objetivo, alcance, OKR y KPI | Estándar §1.1, §6.4, §6.7 | PENDING | Objetivo, OKR y KPI (Q-003). El alcance sí está descrito |
| C-03 Usuarios y volumen | Estándar §1.1; Formal §13 | PENDING | Validar perfiles; volumen (Q-005) |
| C-04 Requisitos funcionales | Estándar §1.2 | PENDING | Validar la lista; prioridad y criticidad (Q-006) |
| C-05 Requisitos no funcionales | Estándar §1.3 | PENDING | Umbrales y decisiones de `N/A` (Q-007, Q-008) |
| C-06 Reglas de negocio | Estándar §1.1, §1.2 | PENDING | Quién las define (Q-002) |
| C-07 Historias de usuario | Estándar §1; Playbook F1 | PENDING | Prioridades de los RF (Q-006) |
| C-08 Criterios de aceptación | Estándar §1.2 | PENDING | Validación del responsable funcional (Q-006) |
| C-09 Integraciones | Estándar §1.1, §7.1 | PENDING | Responsable y contacto (Q-002) |
| C-10 Datos y marco legal | Estándar §7.1, §7.4 | PENDING | Casi todo el bloque (Q-009) |
| C-11 Uso de IA | Estándar §4.8, §7.9 | PENDING | Autorización del uso de IA en el desarrollo (Q-010) |
| C-12 Restricciones y entornos | Estándar §3.3, §9.6 | PENDING | Decisión sobre producción y Docker (Q-008) |
| C-13 Operación | Estándar §7.8; Formal §15 | PENDING | Decisión sobre producción (Q-008) |
| C-14 Recursos, costes y PI | Estándar §7.5, §11 | PENDING | Todo el bloque (Q-011) |
| C-15 Riesgos | Estándar §7.1 | PENDING | Responsable y fecha de revisión de cada riesgo (Q-002) |
| C-16 Supuestos y preguntas | Estándar §4.2 | PENDING | 12 preguntas bloqueantes abiertas |

**Regla:** la puerta 1 se supera cuando todos los controles están en `PASS` o `N/A` justificado. Un solo `PENDING` impide iniciar tareas de implementación (Playbook, Gate 1).

**Situación:** 0 `PASS`, 0 `N/A`, 16 `PENDING`. La puerta 1 **no está superada**.

---

## 18. Responsables del resumen

Identifica a las personas que han elaborado este resumen. **No es una firma ni una aprobación.**

| Rol | Nombre | Servicio / unidad | Contacto |
|---|---|---|---|
| Responsable del proyecto | **PENDIENTE** (Q-002) | | |
| Responsable técnico | **PENDIENTE** (Q-002) | | |
| Responsable funcional | **PENDIENTE** (Q-002) | | |

## 19. Historial de versiones

| Versión | Fecha | Autor | Cambios | Preguntas (Q) que lo motivan |
|---|---|---|---|---|
| 0.1 (borrador) | 2026-12-06 | Agente de IA, a petición de un miembro del equipo | Pre-rellenado desde la documentación existente del repositorio @ `4de2ff5`. Sin revisar por los responsables | — |
| 0.2 (borrador) | 2026-12-09 | Agente de IA, a petición de un miembro del equipo | Alcance (bloque 2): aplicación web completa y autocontenida, con el motor en el navegador y sin backend; ejecutar el motor en el navegador deja de estar fuera del alcance. RF-024 y CA-024 actualizados; RF-026, CA-026, HU-008 y R-009 nuevos; RN-010, RNF-007, R-001, R-004, los entornos del bloque 12, el bloque 13 y Q-008 ajustados. Ningún control cambia de estado. Sin revisar por los responsables | Q-008 |
