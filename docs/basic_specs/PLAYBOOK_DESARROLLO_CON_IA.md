# AI DEVELOPMENT PLAYBOOK
## Guía operativa para desarrollar aplicaciones utilizando inteligencia artificial

**Versión:** 1.0  
## Objetivo

Definir un proceso repetible para utilizar IA durante todo el ciclo de desarrollo de software.

La monitorización y la operación no son tareas posteriores: deben incorporarse desde el diseño. Cada aplicación debe contar con logs estructurados, métricas clave, trazabilidad y alertas; y cualquier despliegue a producción se realizará en contenedores Docker con validación de salud, control de entorno, rollback documentado y evidencia de funcionamiento antes de aprobar la entrega.

---

# 1. Objetivo

Establecer cómo debe utilizarse la IA para desarrollar aplicaciones de forma controlada, segura, eficiente y mantenible.

La IA puede analizar requisitos, proponer arquitecturas, generar código, crear tests, documentar y ayudar a resolver errores.

Sin embargo, el desarrollador mantiene la responsabilidad de validar las decisiones y aprobar los cambios.

# 2. Reglas de trabajo con IA

La IA debe seguir estas reglas en todos los proyectos:

1. No asumir requisitos que no estén especificados.
2. Preguntar cuando falte información crítica.
3. Leer la documentación antes de modificar código.
4. Respetar la arquitectura definida.
5. No modificar funcionalidades no relacionadas con la tarea.
6. No introducir dependencias sin justificación.
7. No eliminar tests para conseguir que el pipeline pase.
8. Generar tests para las funcionalidades nuevas.
9. No inventar resultados de ejecución.
10. Ejecutar las comprobaciones disponibles antes de finalizar.
11. Documentar los cambios relevantes.
12. Informar de limitaciones y riesgos.
13. No acceder ni modificar producción sin autorización expresa.
14. No exponer secretos ni información confidencial.
15. No considerar terminado un trabajo únicamente porque el código se haya generado.

# 3. Estructura recomendada del proyecto

Cada proyecto sigue la estructura canónica definida en `ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §3.2, que es la de la plantilla de proyecto Kodex:

```text
proyecto/
├── AGENTS.md             ← único fichero de instrucciones para cualquier agente de IA
├── CLAUDE.md             ← una línea (`@AGENTS.md`) para las herramientas que buscan ese nombre
├── README.md
├── .env.example          ← variables documentadas, sin valores de secretos
├── .gitignore
├── docs/
│   ├── RESUMEN_PROYECTO.md   ← especificación funcional y contrato del proyecto
│   ├── CHECKLIST_TECNICO.md  ← controles técnicos, tarea que los cierra, estado y evidencia
│   ├── MATRIZ_DOCUMENTAL.md  ← documentos exigibles, ruta donde quedan y tarea que los produce
│   ├── basic_specs/          ← normas generales (solo consulta)
│   ├── specs/                ← diseño aprobado: arquitectura, adr/, api/, modelo de datos, seguridad, observabilidad, testing
│   ├── generada/             ← documentación generada desde el código
│   ├── auditorias/           ← dictámenes con evidencias
│   ├── logs/                 ← un log por ejecución de tarea (Estándar §4.9)
│   └── prompts/              ← plantillas de tarea y de log
├── tareas/               ← tablero: pendientes/ revision/ terminadas/
├── src/                  ← organización interna según la arquitectura aprobada
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── performance/
├── infra/                ← Dockerfile(s), docker-compose.yml, infraestructura como código
├── scripts/
├── config/               ← configuración no sensible por entorno
└── .github/workflows/    ← pipelines de CI/CD
```

Correspondencia con la estructura de documentación por temas:

| Tema | Ubicación |
|---|---|
| Requisitos | `docs/RESUMEN_PROYECTO.md` (y ampliaciones aprobadas en `docs/specs/`) |
| Arquitectura, ADR, API, modelo de datos, seguridad (diseño aprobado) | `docs/specs/` |
| API, modelo de datos, testing, observabilidad, despliegue (estado real) | `docs/generada/` |
| Dictámenes de cada fase | `docs/auditorias/` |
| Controles técnicos y su estado | `docs/CHECKLIST_TECNICO.md` |
| Registro de cada ejecución de tarea | `docs/logs/` |

La estructura de `src/` debe adaptarse al lenguaje y framework seleccionados. No se deben crear carpetas vacías o capas artificiales si no aportan valor.

# 4. Flujo de desarrollo

El desarrollo se dividirá en diez fases.

Las fases 2 a 7 no se recorren una sola vez para toda la aplicación: tras un diseño base común, cada módulo se desarrolla en un incremento que recorre a su escala el diseño, la planificación, la implementación, el testing y la revisión, y termina con una decisión sobre lo aprendido. Las verificaciones completas, la documentación final, el despliegue y la operación se hacen sobre el producto completo (Estándar §4.3).

---

# FASE 1. Recepción y análisis de instrucciones

**Objetivo:** Entender qué hay que construir antes de escribir código.

### Actividades

1. Proporcionar a la IA las instrucciones originales.
2. Analizar el problema de negocio.
3. Identificar usuarios.
4. Identificar funcionalidades.
5. Identificar reglas de negocio.
6. Detectar requisitos ambiguos.
7. Identificar integraciones.
8. Identificar restricciones.
9. Identificar riesgos.
10. Proponer preguntas pendientes.

### Prompt

```text
Actúa como Business Analyst y Software Architect.

Analiza las instrucciones que te proporciono.

No escribas código todavía.

Necesito que:

1. Identifiques el objetivo de negocio.
2. Identifiques los usuarios y perfiles.
3. Extraigas los requisitos funcionales.
4. Extraigas los requisitos no funcionales.
5. Identifiques las reglas de negocio.
6. Identifiques las integraciones.
7. Detectes ambigüedades y contradicciones.
8. Identifiques riesgos técnicos y funcionales.
9. Propongas criterios de aceptación.
10. Generes una lista de preguntas pendientes.

Clasifica los requisitos con identificadores únicos.

No inventes requisitos. Identifica claramente
las hipótesis que necesiten confirmación.

Entrega el resultado estructurado y espera
mi validación antes de continuar.
```

### Entregables

- Requirements Specification.
- Functional Requirements.
- Non-Functional Requirements.
- User Stories.
- Acceptance Criteria.
- Open Questions.
- Risk Register.

**Gate 1:** No avanzar hasta validar los requisitos.

---

# FASE 2. Diseño funcional y técnico

**Objetivo:** Definir cómo se construirá la aplicación.

### Actividades

- Diseñar los flujos funcionales.
- Definir componentes.
- Diseñar arquitectura.
- Definir tecnologías.
- Diseñar modelo de datos.
- Definir APIs.
- Identificar integraciones.
- Diseñar seguridad.
- Diseñar observabilidad.
- Identificar decisiones arquitectónicas.

### Prompt

```text
Actúa como Software Architect.

Utilizando los requisitos aprobados, diseña
la arquitectura de la aplicación.

Debes definir:

1. Arquitectura general.
2. Componentes y responsabilidades.
3. Frontend y backend.
4. Modelo de datos.
5. APIs y contratos.
6. Integraciones externas.
7. Autenticación y autorización.
8. Gestión de errores.
9. Logs y observabilidad.
10. Estrategia de testing.
11. Estrategia de despliegue.
12. Seguridad.
13. Escalabilidad.

Genera diagramas utilizando Mermaid cuando
sea útil.

Documenta las decisiones importantes mediante ADR.

No implementes código todavía.

Identifica riesgos, alternativas y compromisos.
```

### Entregables

- Architecture Document.
- Component Diagram.
- Deployment Diagram.
- Data Model.
- API Specification.
- ADRs.
- Technology Stack.

**Gate 2:** Validar arquitectura y tecnologías.

---

# FASE 3. Planificación y descomposición

**Objetivo:** Convertir la solución en tareas pequeñas y controlables.

### Actividades

La IA debe dividir el desarrollo en:

- Épicas.
- Funcionalidades.
- Historias de usuario.
- Tareas técnicas.
- Dependencias.
- Criterios de aceptación.

Cada tarea debe ser suficientemente pequeña para poder implementarse, revisarse y probarse de forma independiente.

### Prompt

```text
Actúa como Technical Lead.

Utiliza los requisitos y arquitectura aprobados
para generar un plan de implementación.

Divide el trabajo en:

1. Épicas.
2. Historias de usuario.
3. Tareas técnicas.
4. Dependencias.
5. Orden de implementación.
6. Criterios de aceptación.
7. Tests necesarios.
8. Riesgos.

Para cada tarea especifica:

- Identificador.
- Descripción.
- Archivos o componentes afectados.
- Dependencias.
- Resultado esperado.
- Tests requeridos.
- Criterios de finalización.

Prioriza las tareas para minimizar riesgos
y dependencias.

No generes código todavía.
```

### Entregables

- Product Backlog.
- Technical Backlog.
- Implementation Plan.
- Task Dependencies.

**Gate 3:** Aprobar el plan antes de implementar.

---

# FASE 4. Preparación del proyecto

**Objetivo:** Crear una base técnica estable.

### Actividades

- Inicializar repositorio.
- Crear estructura.
- Configurar dependencias.
- Configurar entornos.
- Crear configuración.
- Preparar base de datos.
- Configurar linter.
- Configurar formatter.
- Preparar tests.
- Configurar pipeline CI.
- Crear documentación inicial.
- Crear instrucciones permanentes de IA.

### Prompt

```text
Actúa como Senior Software Engineer.

Prepara la estructura inicial del proyecto
siguiendo la arquitectura aprobada.

Implementa únicamente la infraestructura
inicial necesaria.

Debes configurar:

- Estructura del proyecto.
- Dependencias.
- Variables de entorno.
- Configuración.
- Linter y formatter.
- Testing framework.
- Logging inicial.
- Gestión de errores.
- Health checks.
- CI inicial.
- README.
- AGENTS.md.

No introduzcas funcionalidades de negocio todavía.

Ejecuta las comprobaciones disponibles
y documenta cualquier problema.
```

### Entregables

- Proyecto inicial.
- Configuración.
- README.
- AGENTS.md.
- Pipeline CI inicial.

**Gate 4:** Verificar que el proyecto compila y los tests iniciales funcionan.

---

# FASE 5. Implementación de funcionalidades

**Objetivo:** Desarrollar incrementalmente.

### Método de trabajo

Cada funcionalidad debe seguir este ciclo:

1. Analizar la tarea.
2. Leer los componentes afectados.
3. Revisar la arquitectura.
4. Identificar casos de uso.
5. Diseñar la implementación.
6. Escribir los unit tests del comportamiento y comprobar que fallan.
7. Implementar el código mínimo para que pasen.
8. Implementar integration tests cuando corresponda.
9. Añadir logs.
10. Añadir trazabilidad.
11. Ejecutar tests.
12. Revisar cambios.
13. Actualizar documentación.

### Prompt

```text
Actúa como Senior Software Engineer.

Implementa exclusivamente la tarea:

[ID Y DESCRIPCIÓN DE LA TAREA]

Antes de modificar código:

1. Revisa la arquitectura.
2. Revisa los requisitos.
3. Identifica los archivos afectados.
4. Explica brevemente el enfoque.

Durante la implementación:

- Respeta la arquitectura.
- Sigue los estándares del proyecto.
- Aplica separación de responsabilidades.
- Gestiona correctamente los errores.
- Valida las entradas.
- Añade logs estructurados.
- Mantén la trazabilidad.
- Evita información sensible en logs.
- Escribe primero los tests de cada comportamiento y comprueba que fallan antes de implementar el código.
- No modifiques código no relacionado.

Al finalizar:

1. Ejecuta los tests.
2. Ejecuta linter.
3. Ejecuta comprobaciones de tipos.
4. Revisa los cambios.
5. Indica los archivos modificados.
6. Explica las decisiones tomadas.
7. Indica los resultados reales de las pruebas.
8. Identifica riesgos o tareas pendientes.

No declares terminada la tarea si existen
comprobaciones obligatorias pendientes.
```

**Gate 5:** Aceptar cada funcionalidad después de su validación.

---

# FASE 6. Testing y validación

**Objetivo:** Garantizar que la implementación cumple los requisitos.

### Actividades

- Revisar unit tests.
- Revisar integration tests.
- Revisar E2E.
- Ejecutar regresión.
- Revisar cobertura.
- Revisar casos límite.
- Revisar errores.
- Revisar rendimiento.
- Revisar seguridad.

### Prompt

```text
Actúa como QA Engineer independiente.

Revisa la implementación y su estrategia de testing.

No te limites a validar que los tests existentes pasan.

Debes:

1. Relacionar requisitos con tests.
2. Detectar requisitos sin cobertura.
3. Identificar escenarios positivos.
4. Identificar escenarios negativos.
5. Identificar casos límite.
6. Detectar tests débiles o redundantes.
7. Revisar mocks y dependencias.
8. Revisar cobertura.
9. Identificar riesgos de regresión.
10. Proponer tests adicionales.

Ejecuta las pruebas disponibles.

No modifiques la lógica de negocio para hacer
que los tests pasen sin justificarlo.

Entrega un informe con resultados reales,
defectos encontrados y recomendaciones.
```

### Entregables

- Test Plan.
- Test Results.
- Coverage Report.
- Defect Report.
- Regression Report.

**Gate 6:** No avanzar con defectos críticos o controles obligatorios fallidos.

---

# FASE 7. Revisión técnica y seguridad

**Objetivo:** Comprobar que el código es correcto, seguro y mantenible.

### Actividades

- Code Review.
- Análisis estático.
- Revisión de dependencias.
- Revisión de secretos.
- Revisión de permisos.
- Revisión de APIs.
- Revisión de logs.
- Revisión de trazabilidad.
- Revisión de auditoría.
- Análisis de vulnerabilidades.

### Prompt

```text
Actúa como Security Engineer y Senior Code Reviewer.

Realiza una revisión independiente de la aplicación.

Revisa:

1. Vulnerabilidades.
2. Validación de entradas.
3. Autenticación.
4. Autorización.
5. Gestión de sesiones.
6. Exposición de información.
7. Gestión de secretos.
8. Dependencias vulnerables.
9. SQL Injection.
10. XSS y CSRF cuando corresponda.
11. Gestión de errores.
12. Logs y datos sensibles.
13. Permisos.
14. APIs.
15. Configuración.

Clasifica los hallazgos por criticidad.

Para cada hallazgo indica:

- Identificador.
- Descripción.
- Impacto.
- Evidencia.
- Archivo afectado.
- Recomendación.
- Prioridad.

No marques un control como superado
sin disponer de evidencia.
```

**Gate 7:** Resolver los hallazgos bloqueantes antes de continuar.

---

# FASE 8. Documentación

**Objetivo:** Asegurar que el conocimiento del proyecto queda documentado.

### Prompt

```text
Actúa como Technical Writer.

Revisa los cambios realizados y actualiza
la documentación del proyecto.

Comprueba:

- README.
- Arquitectura.
- APIs.
- Modelo de datos.
- ADRs.
- Configuración.
- Instalación.
- Ejecución.
- Testing.
- Logs y observabilidad.
- Seguridad.
- Despliegue.
- Rollback.

No inventes comportamientos.

La documentación debe reflejar
la implementación real.
```

**Gate 8:** Validar documentación y coherencia con el código.

---

# FASE 9. Preparación y despliegue

**Objetivo:** Preparar la aplicación para producción.

### Actividades

- Generar artefacto.
- Validar configuración.
- Validar secretos.
- Revisar migraciones.
- Desplegar en staging.
- Ejecutar smoke tests.
- Validar integraciones.
- Validar observabilidad.
- Aprobar despliegue.
- Desplegar.
- Ejecutar verificaciones.
- Validar rollback.

### Prompt

```text
Actúa como DevOps Engineer.

Prepara el despliegue de la aplicación
siguiendo la estrategia aprobada.

Revisa:

1. Pipeline CI/CD.
2. Artefactos.
3. Configuración.
4. Secretos.
5. Migraciones.
6. Health checks.
7. Observabilidad.
8. Dependencias.
9. Estrategia de despliegue.
10. Rollback.

Genera los pasos de despliegue y validación.

No ejecutes acciones en producción sin
autorización expresa.

No declares el despliegue satisfactorio
sin comprobar el resultado real.
```

**Gate 9:** Requiere aprobación para producción.

---

# FASE 10. Monitorización y mantenimiento

**Objetivo:** Garantizar la estabilidad después del despliegue.

### Actividades

- Monitorizar errores.
- Revisar latencia.
- Revisar disponibilidad.
- Analizar logs.
- Revisar trazas.
- Revisar alertas.
- Gestionar incidencias.
- Analizar causas raíz.
- Identificar mejoras.
- Actualizar documentación.

### Prompt

```text
Actúa como Site Reliability Engineer.

Analiza la información disponible
de la aplicación en producción.

Revisa:

- Disponibilidad.
- Errores.
- Latencias.
- Recursos.
- Logs.
- Trazas.
- Integraciones.
- Alertas.
- Tendencias.

Identifica anomalías y riesgos.

Para cada incidencia indica:
impacto, evidencia, posible causa,
diagnóstico y recomendación.

No inventes métricas ni resultados.
Diferencia hechos de hipótesis.
```

---

# 5. Instrucciones permanentes: AGENTS.md

Cada proyecto debe tener un fichero AGENTS.md que establezca el comportamiento esperado de los agentes de IA.

Plantilla inicial:

```markdown
# Project AI Instructions

## 1. Project context
Describe the application and its purpose.

## 2. Architecture
Follow the approved architecture.
Do not introduce new architectural patterns
without approval.

## 3. Coding standards
- Follow existing conventions.
- Keep responsibilities separated.
- Avoid unnecessary dependencies.
- Avoid duplicated code.
- Handle errors explicitly.

## 4. Testing
- Add unit tests for new business logic.
- Add integration tests where applicable.
- Update E2E tests for critical user flows.
- Never remove tests to make CI pass.
- Run tests before completing tasks.

## 5. Logging
- Use structured logging.
- Include operation context.
- Propagate correlation and trace IDs.
- Never log secrets or sensitive data.

## 6. Security
- Validate all external inputs.
- Apply least privilege.
- Never hardcode secrets.
- Follow OWASP guidance.

## 7. Database
- Use versioned migrations.
- Preserve data integrity.
- Review destructive changes.

## 8. Documentation
Update relevant documentation
with every significant change.

## 9. Workflow
- Analyze before coding.
- Explain the implementation plan.
- Make focused changes.
- Run relevant checks.
- Report actual results.
- List unresolved risks.

## 10. Restrictions
- Do not access production without approval.
- Do not delete data without approval.
- Do not expose credentials.
- Do not modify unrelated components.
```

# 6. Control de calidad de los resultados de IA

La IA puede generar código incorrecto aunque parezca correcto.

Se deben revisar especialmente:

- Lógica de negocio inventada.
- Validaciones incompletas.
- Tests que replican los mismos errores del código.
- Mocks excesivos.
- Manejo incorrecto de excepciones.
- Dependencias innecesarias.
- Consultas ineficientes.
- Vulnerabilidades.
- Cambios no solicitados.
- Documentación desactualizada.

La IA puede ayudar a revisar su propio código, pero las funcionalidades críticas deben contar con validaciones independientes.

# 7. Gestión de cambios

Cada tarea debe trabajar sobre un alcance definido.

Se recomienda:

- Una rama por funcionalidad o cambio.
- Commits pequeños.
- Pull Requests descriptivos.
- Revisiones antes de integrar.
- Tests automáticos.
- Trazabilidad entre requisito, tarea, commit y despliegue.

Convención de commits sugerida:

- feat: nueva funcionalidad.
- fix: corrección.
- test: pruebas.
- docs: documentación.
- refactor: refactorización.
- chore: mantenimiento.
- security: cambios de seguridad.
- tarea: movimiento de una tarea en el tablero (`tarea(T-012): pendientes → revision`).

# 8. Definition of Done para tareas desarrolladas con IA

Una tarea no puede cerrarse si:

- No cumple el requisito.
- No tiene los tests necesarios.
- No se han ejecutado los controles obligatorios.
- Existen errores críticos.
- Se han introducido vulnerabilidades.
- Se ha incumplido la arquitectura.
- Se han generado cambios no justificados.
- La documentación necesaria no está actualizada.
- No se han comunicado las limitaciones.

# 9. Regla final

La IA es una herramienta de implementación y asistencia técnica.

No sustituye:

- La definición de requisitos.
- La aprobación de arquitectura.
- La responsabilidad sobre seguridad.
- La validación de resultados.
- La aprobación de despliegues.
- La responsabilidad sobre producción.

**El objetivo no es generar código más rápido a cualquier precio. El objetivo es desarrollar software de calidad utilizando IA para mejorar la productividad sin reducir el control técnico.**

---

**Fin del documento — AI Development Playbook v1.0**