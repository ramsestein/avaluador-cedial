# Normas generales de Kodex (basic_specs)

Especificaciones generales que aplican a **todos** los proyectos. Son de consulta: un proyecto no las modifica. Las decisiones propias de cada proyecto van en `docs/RESUMEN_PROYECTO.md` y `docs/specs/`.

## Orden de precedencia

Si dos documentos se contradicen, manda el de nivel superior. **Un ejemplo nunca prevalece sobre una norma**: si un ejemplo contradice una norma, se sigue la norma.

| Nivel | Documento | Carácter |
|---|---|---|
| 1 | `ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` | **Normativo principal** |
| 2 | `ESTANDAR_DESARROLLO_FORMAL.md` | Normativo (versión formal) |
| 3 | `CHECKLIST_PREPARACION_PRODUCCION.md` | Normativo para la puerta de producción |
| 4 | `PLAYBOOK_DESARROLLO_CON_IA.md` | Procedimiento |
| 5 | `BIBLIOTECA_PROMPTS.md` | Apoyo operativo (las instrucciones para agentes están en `AGENTS.md`, en la raíz del repositorio) |
| 6 | `documentos_*/`, `EJEMPLO_EVIDENCIAS_ENTREGA.md` | **Ejemplos ilustrativos, no normativos** |

## Qué consultar para cada cosa

| Necesito saber… | Norma | Ejemplo |
|---|---|---|
| Entregables de requisitos | Estándar §1 | `documentos_requisitos_ejemplos/` |
| Entregables de diseño y arquitectura | Estándar §2; Formal §3 | `documentos_arquitectura_ejemplos/` |
| Preparación del repositorio | Estándar §3 | `documentos_preparacion_repositorio/` |
| Cómo trabajar con IA y sus límites | Estándar §4; Playbook §2 | — |
| Fases y puertas de control | Estándar §4.3; Playbook §4 | — |
| Testing y cobertura | Estándar §5; Formal §5 | `documentos_validacion_pruebas/` |
| Logs, métricas, trazas, alertas, auditoría | Estándar §6; Formal §7–8 | `documentos_observabilidad_seguridad/` |
| Controles de seguridad | Estándar §7 (incl. §7.9 IA y §7.10 evidencias) | — |
| CI/CD, Docker, rollback | Estándar §9; Formal §11 | `documentos_docker_produccion/` |
| Documentación obligatoria por proyecto | Estándar §12; Formal §14 | — |
| Definition of Done | Estándar §13; Playbook §8 | — |
| Criterios para aprobar producción | Checklist §14 | `EJEMPLO_EVIDENCIAS_ENTREGA.md` |

## Vocabulario común de estados

Todas las auditorías, checklists y prompts usan el vocabulario de `CHECKLIST_PREPARACION_PRODUCCION.md` §1 y §15:

- **Por control:** `PASS` (superado con evidencia), `FAIL` (incumplido), `N/A` (no aplica, con justificación), `PENDING` (sin evidencia suficiente). Un control obligatorio en `FAIL` o `PENDING` bloquea.
- **Por dictamen:** `APPROVED`, `REJECTED`, `CONDITIONAL` (solo con acciones expresamente autorizadas y sin controles bloqueantes incumplidos).

## Registro de correcciones

Correcciones aplicadas a los documentos originales para que normas y ejemplos sean coherentes entre sí. Sirve de referencia para auditar qué cambió y por qué.

### Normas

| ID | Documento | Corrección |
|---|---|---|
| NOR-01 | Estándar principal | El texto residual de una conversación del final se ha sustituido por el **Anexo A. Notas de aplicación**, que conserva su contenido (política de testing, ejemplo de log, contenido de AGENTS.md, quality gates) con redacción normativa. |
| NOR-02 | `AGENTS.md` | El original estaba truncado. Se completó a partir del Playbook, el Estándar y el Estándar formal y se fusionó con las instrucciones operativas de la plantilla en un único `AGENTS.md` en la raíz del repositorio; ya no hay copia en esta carpeta. |
| NOR-03 | `00_INDICE_DE_LECTURA_Y_MAPA.md` | Reescrito el mapa: incluye todos los entregables (también los que no tienen ejemplo), su sección de origen y dónde se recogen en el proyecto. Eliminada la afirmación de que no había discordancias. |
| NOR-04 | Estándar §3.3 y §9.6, Formal §12, Checklist §9 | Unificado el criterio de entornos: solo los necesarios, decididos y justificados en `RESUMEN_PROYECTO.md` §12, y siempre separados entre sí. |
| NOR-05 | Estándar §3.2, Playbook §3, `AGENTS.md` §8, ejemplo `02_estructura_inicial.md` | Definida una **estructura canónica** única en el Estándar §3.2 (la de la plantilla). Los demás documentos remiten a ella. |
| NOR-06 | `BIBLIOTECA_PROMPTS.md` (prompt 12) | Estados alineados con la checklist (`PASS/FAIL/N/A/PENDING` y `APPROVED/REJECTED/CONDITIONAL`). |
| NOR-07 | Estándar §4.3, Playbook §4 | Las fases 2 a 7 se aplican de forma **incremental** (un incremento por módulo, que se planifica, se construye, se comprueba y se cierra con una decisión) tras un diseño base común; las verificaciones completas, la documentación final, el despliegue y la operación se hacen sobre el producto completo. |
| NOR-08 | Estándar §4.4, Playbook fase 5, `BIBLIOTECA_PROMPTS.md` (prompts 05 y 13.1) | El ciclo de cada tarea (y la corrección de errores) escribe **primero las pruebas** y comprueba que fallan antes de implementar el código, en línea con `AGENTS.md` §10. |
| NOR-09 | Playbook §7 | Añadido el tipo de commit `tarea` para los movimientos de tareas en el tablero; el resto de commits siguen la convención (`feat:`, `fix:`…). |
| NOR-10 | Estándar §3.2, Playbook §4 | La plantilla se llama Kodex: las referencias a la plantilla y a las normas ya no nombran a una organización concreta. |
| NOR-11 | `documentacion_estandar_ia/`, `documentacion_desarrollo/`, `00_INDICE_DE_LECTURA_Y_MAPA.md` | Retirados por redundantes: eran resúmenes no normativos de estas normas que no leía ninguna tarea. Su contenido sigue en las normas, y para las personas están el playbook y el protocolo en PDF. Los enlaces a ejemplos del mapa del índice se conservan en la columna "Ejemplo" de `docs/MATRIZ_DOCUMENTAL.md`. |

### Ejemplos

| ID | Ejemplo | Corrección | Norma |
|---|---|---|---|
| EJ-01 | `documentos_preparacion_repositorio/03_configuracion_entornos.md` | `.env.example` sin valores de secretos y reglas de uso. | Estándar §9.6 |
| EJ-02 | `documentos_docker_produccion/02_*`, `03_*` | Credenciales desde variables obligatorias, `healthcheck`, `depends_on: service_healthy`, puertos de datos solo en local, sin `version:`. | Estándar §7.4, §9.5 |
| EJ-03 | `documentos_docker_produccion/01_*`, `05_*` | `npm ci`, usuario sin privilegios, `HEALTHCHECK`, `.dockerignore`; health check con una herramienta presente en la imagen. | Estándar §7.5, §9.5 |
| EJ-04 | `documentos_requisitos_ejemplos/01_*`, `03_*`, `04_*`, `05_*` | RF con actor, entrada, resultado, reglas, errores y CA enlazados; IDs de tres dígitos; HU y CA enlazados a RF; riesgos con responsable y revisión. | Estándar §1.2, §7.1 |
| EJ-05 | `documentos_requisitos_ejemplos/02_*` | RNF con umbral y método de verificación; contraseñas con derivación adaptativa, no cifrado. | Estándar §1.3, §7.2 |
| EJ-06 | `documentos_validacion_pruebas/06_*` | Con tests obligatorios fallidos el resultado es `REJECTED`; la evidencia indica commit y enlaces. | Checklist §5.1, §14 |
| EJ-07 | `EJEMPLO_EVIDENCIAS_ENTREGA.md` | Cada afirmación lleva su evidencia; se añaden limitaciones conocidas y decisión con el vocabulario común. | Estándar §4.9; Checklist §16 |
| EJ-08 | `documentos_observabilidad_seguridad/01_*`, `02_*`, `06_*` | Campos en snake_case (`correlation_id`, `trace_id`, `user_id`…). | Estándar §6.1 |
| EJ-09 | `documentos_arquitectura_ejemplos/01_*`, `02_*`, `03_*`, `04_*`, `05_*` | El ADR elige monolito modular, proporcionado al caso; diagramas alineados; modelo de datos con hash de contraseña, dato de salud protegido y restricción de doble reserva; API con errores normalizados y autorización por recurso. | Estándar §2.2, §7.2–7.4; Formal §3.1 |
| EJ-10 | `documentos_arquitectura_ejemplos/01_*` | Corregido el error de codificación. | — |
