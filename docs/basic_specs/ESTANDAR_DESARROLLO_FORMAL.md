# DEVELOPMENT STANDARD
## Estándar de desarrollo de aplicaciones de software con IA

**Versión:** 1.1  
**Estado:** Estándar propuesto  
**Aplicación:** Todos los proyectos de desarrollo de software  
**Responsable:** Equipo de desarrollo / Tech Lead

---

## Objetivo del documento

Este documento define el marco mínimo de calidad, seguridad, arquitectura, operación y entrega que deben cumplir todas las aplicaciones desarrolladas con apoyo de IA o con equipos de desarrollo modernos. Su propósito es garantizar que el software sea mantenible, seguro, observable, desplegable y listo para producción, evitando errores recurrentes en requisitos, diseño, pruebas, despliegue y operación.

La monitorización debe implementarse como parte del diseño funcional y operacional: la aplicación debe generar logs estructurados, métricas de rendimiento y disponibilidad, trazas de correlación y alertas con responsables definidos. La producción se realizará mediante contenedores Docker, configuraciones reproducibles, health checks, variables de entorno externas y un procedimiento de rollback documentado antes de la publicación.

El documento establece los estándares obligatorios del proyecto, mientras que el AI Development Playbook describe el proceso y la forma de ejecutarlo. En otras palabras, este estándar responde a la pregunta “qué debe cumplir la aplicación”, y el playbook responde a la pregunta “cómo se consigue”.

Este documento debe aplicarse a todos los proyectos, independientemente del lenguaje, framework, infraestructura o herramienta de IA utilizada. No sustituye la revisión humana ni la decisión técnica del responsable del proyecto.

---

# 1. Objetivo del estándar

Establecer un conjunto de estándares técnicos y de calidad que deben cumplir todas las aplicaciones desarrolladas, independientemente del lenguaje, framework, infraestructura o herramienta de inteligencia artificial utilizada.

Los objetivos son:

- Garantizar calidad y mantenibilidad del código.
- Establecer una arquitectura coherente.
- Reducir errores y vulnerabilidades.
- Garantizar la cobertura de pruebas.
- Asegurar la trazabilidad de las operaciones.
- Disponer de mecanismos de monitorización.
- Facilitar el diagnóstico de incidencias.
- Garantizar despliegues controlados.
- Facilitar la evolución futura de las aplicaciones.

Este documento define qué debe cumplir una aplicación. El procedimiento para conseguirlo se describe en el AI Development Playbook.

# 2. Principios generales

Todo desarrollo debe cumplir los siguientes principios:

1. Requirements First: no desarrollar sin requisitos definidos.
2. Architecture First: no implementar sin una arquitectura aprobada.
3. Separation of Concerns: separar responsabilidades.
4. Security by Design: incorporar seguridad desde el diseño.
5. Test-Driven Quality: validar los comportamientos mediante tests.
6. Observability by Design: diseñar logs, métricas y trazabilidad desde el principio.
7. Automation First: automatizar las comprobaciones repetitivas.
8. Documentation as Code: mantener documentación junto al código.
9. Human Accountability: el desarrollador es responsable del código generado por IA.
10. Production Readiness: ningún desarrollo está terminado hasta que puede operarse de forma segura.

# 3. Arquitectura y diseño

## 3.1. Requisitos arquitectónicos

Toda aplicación debe disponer de:

- Arquitectura documentada.
- Separación de capas y responsabilidades.
- Componentes con responsabilidades claras.
- Bajo acoplamiento.
- Alta cohesión.
- Gestión centralizada de configuración.
- Gestión de errores consistente.
- Interfaces y contratos definidos.
- Estrategia de integración.
- Estrategia de escalabilidad acorde con las necesidades.

No se debe introducir complejidad arquitectónica innecesaria.

La arquitectura debe responder a las necesidades reales del proyecto. No todas las aplicaciones necesitan microservicios.

## 3.2. Documentación de arquitectura

Como mínimo, se documentarán:

- Diagrama de contexto.
- Diagrama de componentes.
- Diagrama de despliegue.
- Modelo de datos.
- Integraciones externas.
- Flujos críticos.
- Decisiones arquitectónicas (ADR).

## 3.3. Gestión de APIs

Las APIs deben:

- Seguir convenciones consistentes.
- Disponer de contratos documentados.
- Validar entradas.
- Devolver códigos HTTP adecuados.
- Gestionar errores mediante respuestas normalizadas.
- Aplicar autenticación y autorización.
- Implementar paginación cuando sea necesaria.
- Evitar exponer información interna.
- Tener una estrategia de versionado cuando corresponda.

Se recomienda OpenAPI.

# 4. Estándares de código

## 4.1. Calidad del código

El código debe:

- Ser legible y mantenible.
- Tener responsabilidades bien definidas.
- Evitar duplicidad.
- Evitar complejidad innecesaria.
- Utilizar nombres descriptivos.
- Evitar variables y funciones sin uso.
- Evitar dependencias innecesarias.
- Aplicar patrones de diseño cuando aporten valor.
- Manejar correctamente errores y excepciones.
- Utilizar tipado cuando el lenguaje lo permita.

## 4.2. Reglas de implementación

- No incluir credenciales en el código.
- No utilizar valores de configuración hardcodeados.
- No ocultar excepciones.
- No ignorar errores.
- No introducir dependencias sin justificación.
- No realizar operaciones de base de datos innecesarias.
- No exponer información sensible en respuestas.
- No utilizar permisos superiores a los necesarios.

## 4.3. Gestión de dependencias

- Mantener inventario de dependencias.
- Fijar versiones de forma reproducible.
- Revisar vulnerabilidades.
- Eliminar dependencias no utilizadas.
- Actualizar periódicamente.
- Mantener los lockfiles en el repositorio cuando corresponda.

# 5. Estándares de testing

Todos los desarrollos deben disponer de una estrategia de testing.

## 5.1. Unit Tests

Obligatorios para:

- Reglas de negocio.
- Validaciones.
- Cálculos.
- Transformaciones.
- Condiciones.
- Funciones críticas.

Características:

- Independientes.
- Deterministas.
- Rápidos.
- Repetibles.
- Sin dependencias reales innecesarias.

Se deben cubrir casos positivos, negativos y límites.

## 5.2. Integration Tests

Deben validar:

- Acceso a base de datos.
- Persistencia.
- Consultas.
- Transacciones.
- Integraciones.
- APIs.
- Comunicación entre componentes.
- Procesos asíncronos.

Las dependencias reales deben probarse en un entorno controlado siempre que sea relevante.

## 5.3. End-to-End Tests

Deben validar los principales flujos de negocio desde el punto de vista del usuario.

Los flujos críticos deben estar automatizados.

## 5.4. Otros tests

Cuando corresponda:

- Regression Tests.
- Performance Tests.
- Load Tests.
- Stress Tests.
- Security Tests.
- Accessibility Tests.
- Contract Tests.
- User Acceptance Tests.

## 5.5. Cobertura

Objetivos iniciales:

| Área | Objetivo |
|---|---:|
| Cobertura global de líneas | ≥ 80 % |
| Lógica crítica de negocio | ≥ 90 % |
| Funcionalidades críticas | Tests de escenarios completos |
| Código nuevo | Cobertura según criticidad |

Los porcentajes son objetivos de referencia. La cobertura no sustituye a la calidad de los casos de prueba.

Se deben evitar tests creados únicamente para incrementar porcentajes.

# 6. Gestión de errores y excepciones

Toda aplicación debe disponer de un mecanismo consistente de gestión de errores.

Requisitos:

- Clasificar errores técnicos y funcionales.
- Utilizar códigos de error identificables.
- Evitar mostrar detalles internos al usuario.
- Registrar excepciones relevantes.
- Conservar el contexto necesario para diagnosticar.
- Gestionar timeouts.
- Gestionar errores de servicios externos.
- Definir políticas de reintentos.
- Evitar duplicidad de operaciones en reintentos.

Para operaciones críticas se deben considerar mecanismos de idempotencia, circuit breakers y colas de errores.

# 7. Logging

## 7.1. Formato

Los logs deben ser estructurados, preferiblemente JSON.

Campos recomendados:

| Campo | Descripción |
|---|---|
| timestamp | Fecha y hora UTC |
| level | Nivel del log |
| service | Servicio |
| environment | Entorno |
| version | Versión desplegada |
| message | Descripción |
| operation | Operación |
| correlation_id | Identificador de correlación |
| trace_id | Identificador de traza |
| user_id | Identificador interno, cuando sea necesario |
| duration_ms | Duración |
| error_code | Código de error |

## 7.2. Niveles

- DEBUG: diagnóstico detallado.
- INFO: eventos normales.
- WARN: situaciones anómalas recuperables.
- ERROR: operaciones fallidas.
- FATAL: fallos críticos.

## 7.3. Eventos que deben registrarse

- Inicio y finalización de operaciones relevantes.
- Errores.
- Fallos de integraciones.
- Cambios críticos de estado.
- Eventos de seguridad.
- Operaciones administrativas relevantes.
- Procesos asíncronos.
- Timeouts.
- Fallos de persistencia.

## 7.4. Protección de información

Nunca registrar:

- Contraseñas.
- Tokens.
- Secretos.
- Claves privadas.
- Datos completos de tarjetas.
- Información personal sensible innecesaria.
- Payloads confidenciales completos.

Aplicar enmascaramiento y minimización de datos.

# 8. Observabilidad y trazabilidad

Toda aplicación debe diseñarse para poder entender su comportamiento en producción.

## 8.1. Logs

Permiten conocer qué ha sucedido.

## 8.2. Métricas

Permiten conocer cómo funciona la aplicación.

Métricas mínimas:

- Número de peticiones.
- Tasa de errores.
- Latencia.
- Disponibilidad.
- CPU.
- Memoria.
- Conexiones a base de datos.
- Procesamiento de colas.

## 8.3. Distributed Tracing

Permite seguir una operación a través de diferentes componentes.

Se recomienda utilizar OpenTelemetry.

Conceptos:

- Trace ID: identifica una traza completa.
- Span ID: identifica una operación dentro de la traza.
- Correlation ID: agrupa eventos relacionados con un mismo flujo.

Los identificadores deben propagarse correctamente entre servicios.

## 8.4. Auditoría

Las operaciones sensibles deben disponer de registros de auditoría.

Información recomendada:

- Usuario o actor.
- Acción.
- Fecha y hora.
- Entidad afectada.
- Resultado.
- Estado anterior y posterior, cuando corresponda.
- Origen de la operación.

La auditoría debe tener controles de integridad, acceso y retención propios.

## 8.5. Alertas

Configurar alertas para:

- Aumento de errores.
- Caídas de servicios.
- Latencias anormales.
- Saturación de recursos.
- Fallos de procesos.
- Problemas de disponibilidad.
- Fallos de integraciones.

Las alertas deben tener responsables y procedimientos de actuación.

# 9. Seguridad

Aplicar los siguientes controles:

- Autenticación segura.
- Autorización por roles y permisos.
- Mínimo privilegio.
- Validación de entradas.
- Protección frente a inyecciones.
- Protección XSS y CSRF cuando corresponda.
- TLS.
- Gestión segura de sesiones.
- Gestión de secretos.
- Rate limiting.
- Protección de APIs.
- Escaneo de vulnerabilidades.
- Análisis de dependencias.
- Gestión segura de errores.
- Copias de seguridad protegidas.
- Auditoría de acciones sensibles.

Referencias recomendadas:

- OWASP Top 10.
- OWASP ASVS.
- OWASP API Security Top 10.
- NIST Secure Software Development Framework.
- RGPD cuando exista tratamiento de datos personales sujeto a esta normativa.

# 10. Bases de datos

Requisitos:

- Modelo de datos documentado.
- Integridad referencial.
- Restricciones adecuadas.
- Índices justificados.
- Consultas optimizadas.
- Transacciones donde corresponda.
- Gestión segura de conexiones.
- Migraciones versionadas.
- Backups.
- Procedimientos de restauración.
- Política de retención.
- Control de acceso.

Las migraciones deben ser revisadas y tener una estrategia de compatibilidad con la versión anterior cuando sea necesario.

# 11. CI/CD

Todo proyecto debe disponer de un pipeline automatizado.

## CI

- Compilación.
- Linter.
- Análisis estático.
- Unit Tests.
- Integration Tests.
- Dependency Scanning.
- Security Scanning.
- Build reproducible.

## CD

- Despliegue en staging.
- Smoke Tests.
- Aprobación cuando corresponda.
- Migraciones controladas.
- Despliegue a producción.
- Health Checks.
- Verificación posterior.
- Rollback.

## 11.1. Despliegue con contenedores y Docker

Todo servicio que se despliegue en producción debe estar preparado para ejecutarse en entornos contenedores reproducibles. Esto incluye:

- Dockerfile del servicio principal y de servicios auxiliares.
- docker-compose.yml o equivalente para entorno local y de pruebas.
- Configuración independiente por entorno.
- Variables de entorno gestionadas fuera del repositorio.
- Health checks y readiness probes.
- Imágenes ligeras y reproducibles.
- Documentación de arranque y despliegue.
- Validación de salud, disponibilidad y recuperación del entorno.

No se considera una aplicación preparada para producción si no puede desplegarse de forma consistente con contenedores o una alternativa equivalente documentada.

# 12. Configuración y entornos

Separar los entornos que necesite el proyecto (decididos y justificados en `docs/RESUMEN_PROYECTO.md` §12) entre los siguientes:

- Local.
- Development.
- Testing.
- Staging.
- Production.

Las configuraciones deben estar externalizadas.

Los secretos deben almacenarse en gestores seguros y nunca en el repositorio.

# 13. Rendimiento y disponibilidad

Definir según el proyecto:

- Objetivos de latencia.
- Capacidad esperada.
- Usuarios concurrentes.
- Volumen de operaciones.
- Disponibilidad requerida.
- Límites de consumo.
- Timeouts.
- Estrategia de escalabilidad.
- Política de recuperación.

Definir SLI, SLO y, cuando proceda, SLA.

# 14. Documentación

Cada aplicación debe incluir:

- README.
- Requisitos.
- Arquitectura.
- Modelo de datos.
- APIs.
- ADRs.
- Configuración.
- Instalación.
- Ejecución local.
- Testing.
- Despliegue.
- Rollback.
- Operación.
- Resolución de incidencias.

# 15. Monitorización, operación y continuidad del servicio

Toda aplicación debe estar preparada para operar en producción con control y capacidad de respuesta.

## 15.1. Monitorización mínima obligatoria

- Métricas de latencia, tráfico, rendimiento, errores y disponibilidad.
- Logs estructurados con correlación y trazabilidad.
- Dashboards de operación para servicios críticos.
- Alertas por degradación, caídas y consumo anormal de recursos.
- Revisiones periódicas de métricas y incidentes.

## 15.2. Mecanismos de operación

- Procedimiento de arranque, parada y recuperación.
- Política de escalado y capacidad.
- Procedimiento de rollback y recovery.
- Gestión de incidentes y análisis de causa raíz.
- Plan de mantenimiento y de impacto en producción.

## 15.3. Continuidad y resiliencia

- Estrategia de backup y restauración.
- Evaluación de recuperación ante fallos.
- Gestión de errores transitorios y reintentos controlados.
- Circuit breakers, timeouts y políticas de degradación cuando proceda.
- Revisión de dependencia crítica y riesgo de aislamiento funcional.

# 16. Definition of Done

Una funcionalidad se considera terminada cuando:

- Cumple los requisitos.
- Cumple los criterios de aceptación.
- El código está revisado.
- Los tests aplicables están implementados.
- Todos los controles obligatorios pasan.
- Los errores están correctamente gestionados.
- Se han incorporado logs.
- Se ha implementado trazabilidad cuando corresponda.
- Se han revisado los requisitos de seguridad.
- La documentación está actualizada.
- Los cambios están integrados en el repositorio.
- El despliegue, la monitorización y la operación en producción se han considerado.

# 17. Gobierno del desarrollo con IA

Cuando se utilice IA en el ciclo de desarrollo, debe conservarse la trazabilidad y la responsabilidad humana.

- La IA debe ayudar a generar, analizar y documentar, pero no asumir la responsabilidad final del sistema.
- Se deben documentar supuestos, límites y riesgos de la solución propuesta.
- Los cambios generados por IA deben revisarse con criterio técnico.
- Se deben comprobar resultados reales, no solo resultados esperados.
- La revisión final de código, seguridad y despliegue recae en el equipo responsable.

# 18. Referencias tecnológicas

Las herramientas se seleccionarán según el contexto del proyecto.

| Necesidad | Herramientas de referencia |
|---|---|
| Control de versiones | Git, GitHub, GitLab |
| APIs | OpenAPI / Swagger |
| Testing | Pytest, JUnit, Jest, Vitest |
| E2E | Playwright, Cypress |
| Calidad | SonarQube, ESLint |
| Seguridad | Snyk, Trivy, Dependabot |
| Trazabilidad | OpenTelemetry, Jaeger |
| Métricas | Prometheus |
| Logs | Loki, ELK |
| Dashboards | Grafana |
| CI/CD | GitHub Actions, GitLab CI |
| Contenedores | Docker |

Estas herramientas son referencias, no requisitos tecnológicos universales.

---

**Fin del documento — Development Standard v1.1**