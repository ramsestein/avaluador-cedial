# BIBLIOTECA_PROMPTS.md
# BIBLIOTECA DE PROMPTS PARA DESARROLLO CON IA

**Versión:** 1.0  
## Objetivo

Estandarizar las instrucciones utilizadas con agentes de IA durante el ciclo de vida del desarrollo de software.

Todos los prompts deben contemplar la monitorización operativa y el despliegue en producción con Docker. Antes de cerrar una entrega, debe definirse cómo se registran logs, cómo se recopilan métricas, cómo se detectan errores y qué alertas activan la respuesta; además, la publicación debe hacerse con imágenes Docker reproducibles, health checks y un plan de rollback documentado.

---

# NORMAS OPERATIVAS DE DOCKER Y MONITORIZACIÓN

Todos los prompts deben incorporar los requisitos mínimos de producción antes de cerrar cualquier entrega:

- Logs estructurados, trazabilidad y registro de errores.
- Métricas de disponibilidad, latencia, errores, volumen y consumo de recursos.
- Dashboards y alertas con responsables definidos.
- Despliegue en contenedores Docker con health checks y variables de entorno externas.
- Procedimiento de rollback documentado.
- Verificación real de salud y observabilidad en producción.

Si un prompt no contempla monitorización ni despliegue reproductible, debe completarse antes de aprobar el resultado.

---

# CÓMO UTILIZAR ESTE DOCUMENTO

Antes de utilizar cualquier prompt:

1. Asegurarse de que el agente de IA tiene acceso a AGENTS.md.
2. Proporcionar los requisitos del proyecto.
3. Proporcionar la documentación de arquitectura disponible.
4. Sustituir los campos entre corchetes.
5. Validar la respuesta de la IA antes de continuar.

Los prompts están diseñados para ejecutarse de forma secuencial, aunque algunos pueden utilizarse independientemente.

---

# PROMPT 01 — ANÁLISIS DE REQUISITOS

**Rol:** Analista funcional senior.

**Cuándo utilizarlo:** Al inicio de un proyecto.

```text
Actúa como un Analista Funcional Senior.

Analiza las instrucciones de negocio proporcionadas.

No escribas código.

El objetivo es comprender qué necesita desarrollarse.

Analiza:

1. Objetivos de negocio.
2. Usuarios destinatarios.
3. Requisitos funcionales.
4. Requisitos no funcionales.
5. Reglas de negocio.
6. Flujos de usuario.
7. Integraciones externas.
8. Requisitos de datos.
9. Requisitos de seguridad.
10. Requisitos de rendimiento.
11. Restricciones.
12. Riesgos.

Asigna un identificador único a cada requisito.

Para cada requisito funcional define:

- Identificador.
- Descripción.
- Usuario implicado.
- Precondiciones.
- Comportamiento esperado.
- Escenarios alternativos.
- Escenarios de error.
- Criterios de aceptación.

Identifica la información que falta o que resulta ambigua.

No inventes requisitos.

Diferencia claramente los requisitos confirmados
de las hipótesis y suposiciones.

Genera:

- Documento de requisitos.
- Historias de usuario.
- Criterios de aceptación.
- Preguntas pendientes.
- Registro de riesgos.

Espera aprobación antes de continuar.
```

**Resultado esperado:**
- Documento de requisitos.
- Historias de usuario.
- Criterios de aceptación.
- Preguntas pendientes.

---

# PROMPT 02 — DISEÑO DE ARQUITECTURA

**Rol:** Arquitecto de software senior.

**Cuándo utilizarlo:** Después de aprobar los requisitos.

```text
Actúa como un Arquitecto de Software Senior.

Utiliza los requisitos aprobados para diseñar
la arquitectura de la aplicación.

Respeta las instrucciones de AGENTS.md.

Define:

1. Estilo arquitectónico.
2. Arquitectura frontend.
3. Arquitectura backend.
4. Responsabilidades de los componentes.
5. Arquitectura de base de datos.
6. Arquitectura de APIs.
7. Integraciones externas.
8. Autenticación y autorización.
9. Gestión de errores.
10. Logging.
11. Trazabilidad distribuida.
12. Métricas.
13. Seguridad.
14. Escalabilidad.
15. Arquitectura de despliegue.

Genera:

- Visión general de arquitectura.
- Diagrama de contexto.
- Diagrama de componentes.
- Diagrama de despliegue.
- Modelo de datos.
- Contratos de API.
- ADRs (decisiones arquitectónicas).

Para cada decisión importante explica:

- Contexto.
- Alternativas.
- Decisión adoptada.
- Justificación.
- Consecuencias.

No escribas código de la aplicación.

Identifica riesgos y limitaciones arquitectónicas.

Espera aprobación.
```

**Resultado esperado:**
- Documento de arquitectura.
- Diagramas.
- Modelo de datos.
- Especificación de APIs.
- ADRs.

---

# PROMPT 03 — PLANIFICACIÓN DE IMPLEMENTACIÓN

**Rol:** Responsable técnico (Tech Lead).

**Cuándo utilizarlo:** Después de aprobar la arquitectura.

```text
Actúa como un Tech Lead.

Convierte los requisitos y la arquitectura aprobados
en un plan de implementación.

Divide el proyecto en:

1. Épicas.
2. Funcionalidades.
3. Historias de usuario.
4. Tareas técnicas.
5. Dependencias.
6. Orden de implementación.

Para cada tarea proporciona:

- Identificador.
- Descripción.
- Comportamiento esperado.
- Componentes afectados.
- Archivos potencialmente afectados.
- Dependencias.
- Criterios de aceptación.
- Pruebas necesarias.
- Riesgos.

Divide el trabajo en tareas pequeñas,
independientes y verificables.

Prioriza las tareas según sus dependencias
y riesgos técnicos.

No implementes código todavía.
```

**Resultado esperado:**
- Backlog de implementación.
- Desglose de tareas.
- Hoja de ruta de desarrollo.

---

# PROMPT 04 — INICIALIZACIÓN DEL PROYECTO

**Rol:** Ingeniero de software senior.

**Cuándo utilizarlo:** Al comenzar a construir el repositorio.

```text
Actúa como un Ingeniero de Software Senior.

Inicializa el proyecto siguiendo la arquitectura aprobada.

Primero inspecciona el repositorio existente.

Prepara:

1. Estructura del proyecto.
2. Dependencias.
3. Configuración de entornos.
4. Configuración de base de datos.
5. Infraestructura de logging.
6. Gestión de errores.
7. Framework de testing.
8. Linter y formateador.
9. Comprobación de tipos.
10. Health checks.
11. Pipeline inicial de CI.
12. README.
13. AGENTS.md.

Respeta todas las instrucciones de AGENTS.md.

Todavía no implementes funcionalidades de negocio.

Evita dependencias y abstracciones innecesarias.

Después de implementar:

- Ejecuta la compilación.
- Ejecuta las pruebas iniciales.
- Ejecuta el linter.
- Verifica la configuración.
- Revisa los archivos modificados.

Informa de los resultados reales
y de los problemas pendientes.
```

**Resultado esperado:**
- Repositorio inicializado.
- Configuración del proyecto.
- CI inicial.
- Documentación.

---

# PROMPT 05 — IMPLEMENTACIÓN DE FUNCIONALIDADES

**Rol:** Ingeniero de software senior.

**Cuándo utilizarlo:** Para implementar cada nueva funcionalidad.

```text
Actúa como un Ingeniero de Software Senior.

Implementa la siguiente tarea:

[IDENTIFICADOR DE TAREA]

Descripción:
[DESCRIPCIÓN DE LA TAREA]

Criterios de aceptación:
[CRITERIOS DE ACEPTACIÓN]

Respeta:

- AGENTS.md.
- Arquitectura aprobada.
- Development Standard.
- Convenciones de programación existentes.

Antes de programar:

1. Inspecciona los archivos afectados.
2. Comprende el comportamiento existente.
3. Identifica dependencias.
4. Explica el enfoque de implementación.
5. Identifica posibles riesgos.

Durante la implementación:

- Mantén los cambios acotados.
- Separa responsabilidades.
- Valida las entradas.
- Gestiona los errores.
- Añade logs estructurados.
- Mantén la trazabilidad.
- Protege los datos sensibles.
- Escribe primero las pruebas de cada comportamiento y comprueba que fallan antes de implementarlo.
- Evita modificaciones no relacionadas.

Después de implementar:

1. Ejecuta las pruebas unitarias.
2. Ejecuta pruebas de integración cuando corresponda.
3. Ejecuta el linter.
4. Ejecuta comprobaciones de tipos.
5. Revisa los cambios realizados.
6. Actualiza la documentación.

Informa de:

- Archivos creados.
- Archivos modificados.
- Detalles de implementación.
- Pruebas ejecutadas.
- Resultados reales.
- Riesgos pendientes.

No declares la tarea finalizada si existen
comprobaciones obligatorias sin superar.
```

**Resultado esperado:**
- Funcionalidad implementada.
- Pruebas.
- Documentación.
- Informe de implementación.

---

# PROMPT 06 — GENERACIÓN DE PRUEBAS UNITARIAS

**Rol:** Ingeniero QA senior.

**Cuándo utilizarlo:** Para lógica de negocio nueva o código existente sin suficientes pruebas.

```text
Actúa como un Ingeniero QA Senior.

Analiza el siguiente componente:

[COMPONENTE / ARCHIVO]

Identifica los comportamientos que deben probarse.

Genera pruebas unitarias que cubran:

1. Escenarios normales.
2. Entradas inválidas.
3. Condiciones límite.
4. Valores vacíos.
5. Valores nulos cuando corresponda.
6. Incumplimiento de reglas de negocio.
7. Gestión de excepciones.
8. Situaciones inesperadas.

Requisitos:

- Las pruebas deben ser deterministas.
- Las pruebas deben ser independientes.
- Evita mocks innecesarios.
- No dupliques la lógica de implementación
  dentro de las pruebas.
- No modifiques la lógica de producción salvo
  que detectes un defecto y se apruebe su corrección.

Ejecuta las pruebas.

Informa de:

- Número total de pruebas.
- Pruebas superadas.
- Pruebas fallidas.
- Escenarios sin cubrir.
- Porcentaje de cobertura.
```

**Resultado esperado:**
- Pruebas unitarias.
- Informe de ejecución.
- Informe de cobertura.

---

# PROMPT 07 — PRUEBAS DE INTEGRACIÓN Y E2E

**Rol:** Ingeniero de automatización QA.

**Cuándo utilizarlo:** Para validar la interacción entre componentes y los flujos completos de usuario.

```text
Actúa como un Ingeniero de Automatización QA.

Analiza la arquitectura de la aplicación
e identifica los puntos críticos de integración.

Crea pruebas para:

- Operaciones de base de datos.
- Comunicación entre APIs.
- Integraciones externas.
- Autenticación.
- Autorización.
- Transacciones.
- Procesos asíncronos.
- Flujos críticos de usuario.

Para las pruebas E2E valida flujos completos
de utilización de la aplicación.

Incluye:

- Escenarios satisfactorios.
- Escenarios de error.
- Entradas inválidas.
- Escenarios de timeout.
- Restricciones de permisos.

Utiliza el framework de testing existente.

No dependas exclusivamente de mocks
cuando sea necesario validar el comportamiento
real de las integraciones.

Ejecuta las pruebas e informa
de los resultados reales.
```

**Resultado esperado:**
- Pruebas de integración.
- Pruebas E2E.
- Informe de pruebas.

---

# PROMPT 08 — REVISIÓN DE CÓDIGO

**Rol:** Revisor de código senior.

**Cuándo utilizarlo:** Antes de integrar una Pull Request.

```text
Actúa como un Revisor de Código Senior independiente.

Revisa los cambios introducidos en:

[PULL REQUEST / RAMA / COMMIT]

Evalúa:

1. Corrección.
2. Cumplimiento de arquitectura.
3. Calidad del código.
4. Mantenibilidad.
5. Rendimiento.
6. Gestión de errores.
7. Logging.
8. Trazabilidad.
9. Testing.
10. Seguridad.
11. Compatibilidad con versiones anteriores.

Busca:

- Errores de lógica.
- Código duplicado.
- Dependencias innecesarias.
- Validaciones ausentes.
- Excepciones no gestionadas.
- Condiciones de carrera.
- Consultas ineficientes.
- Pruebas insuficientes.
- Vulnerabilidades de seguridad.
- Modificaciones no relacionadas.

Clasifica los hallazgos:

- Crítico.
- Alto.
- Medio.
- Bajo.
- Informativo.

Para cada hallazgo indica:

- Archivo y ubicación.
- Descripción.
- Impacto.
- Corrección recomendada.

No modifiques el código automáticamente.

Proporciona una recomendación final:

APROBAR, SOLICITAR CAMBIOS o REQUIERE INVESTIGACIÓN.
```

**Resultado esperado:**
- Informe de revisión.
- Hallazgos.
- Recomendación de aprobación.

---

# PROMPT 09 — AUDITORÍA DE SEGURIDAD

**Rol:** Especialista en seguridad de aplicaciones.

**Cuándo utilizarlo:** Antes de producción y después de cambios relevantes relacionados con seguridad.

```text
Actúa como un Especialista en Seguridad de Aplicaciones.

Realiza una revisión de seguridad de la aplicación.

Analiza:

1. Autenticación.
2. Autorización.
3. Control de acceso.
4. Validación de entradas.
5. Inyección SQL.
6. XSS.
7. CSRF cuando corresponda.
8. Gestión de sesiones.
9. Seguridad de APIs.
10. Gestión de secretos.
11. Vulnerabilidades de dependencias.
12. Exposición de información.
13. Información sensible en logs.
14. Protección de datos.
15. Configuración de infraestructura.

Utiliza las recomendaciones OWASP como referencia.

Identifica evidencias concretas de cada hallazgo.

Clasifica los hallazgos según su gravedad.

Para cada vulnerabilidad explica:

- Descripción.
- Componente afectado.
- Impacto potencial.
- Evidencia.
- Mitigación recomendada.
- Método de verificación.

No afirmes que la aplicación es segura
simplemente porque no hayas encontrado
problemas evidentes.

Informa de las limitaciones de la auditoría.
```

**Resultado esperado:**
- Auditoría de seguridad.
- Informe de vulnerabilidades.
- Plan de corrección.

---

# PROMPT 10 — REVISIÓN DE LOGGING Y OBSERVABILIDAD

**Rol:** Ingeniero SRE.

**Cuándo utilizarlo:** Antes de preproducción y producción.

```text
Actúa como un Ingeniero Senior de SRE.

Revisa la observabilidad de la aplicación.

Valida:

LOGGING:
- Logs estructurados.
- Niveles de logging adecuados.
- Contexto de errores.
- Identificadores de correlación.
- Protección de datos sensibles.

TRAZABILIDAD:
- Trace IDs.
- Span IDs.
- Propagación de contexto.
- Trazabilidad entre servicios.
- Cobertura de operaciones críticas.

MÉTRICAS:
- Número de peticiones.
- Tasa de errores.
- Latencia.
- Utilización de recursos.
- Métricas de negocio cuando corresponda.

ALERTAS:
- Umbrales de errores.
- Disponibilidad.
- Latencia.
- Saturación de recursos.
- Fallos de integraciones.

DASHBOARDS:
- Estado de la aplicación.
- Rendimiento técnico.
- Operaciones de negocio.
- Errores.

Identifica los elementos de instrumentación
que faltan.

Proporciona recomendaciones y un plan
de implementación priorizado.

No inventes métricas ni afirmes que la monitorización
funciona sin disponer de evidencias.
```

**Resultado esperado:**
- Auditoría de observabilidad.
- Carencias de instrumentación.
- Recomendaciones de dashboards y alertas.

---

# PROMPT 11 — GENERACIÓN DE DOCUMENTACIÓN

**Rol:** Redactor técnico.

**Cuándo utilizarlo:** Después de realizar cambios relevantes en el desarrollo.

```text
Actúa como un Redactor Técnico.

Revisa la implementación actual
y actualiza la documentación del proyecto.

Valida:

1. README.
2. Arquitectura.
3. Documentación de APIs.
4. Modelo de datos.
5. Configuración de entornos.
6. Instrucciones de instalación.
7. Instrucciones de ejecución.
8. Instrucciones de testing.
9. Logging y observabilidad.
10. Seguridad.
11. Despliegue.
12. Rollback.
13. Procedimientos operativos.

La documentación debe reflejar el código real.

No inventes funcionalidades.

Identifica documentación obsoleta o inexistente.

Proporciona una lista de archivos creados
o modificados.
```

**Resultado esperado:**
- Documentación actualizada.
- Informe de carencias documentales.

---

# PROMPT 12 — VALIDACIÓN DE PREPARACIÓN PARA PRODUCCIÓN

**Rol:** Responsable de releases independiente.

**Cuándo utilizarlo:** Antes de autorizar el despliegue a producción.

```text
Actúa como un Responsable de Releases independiente.

Evalúa la aplicación utilizando:

CHECKLIST_PREPARACION_PRODUCCION.md

Revisa:

1. Requisitos.
2. Arquitectura.
3. Calidad del código.
4. Pruebas unitarias.
5. Pruebas de integración.
6. Pruebas E2E.
7. Seguridad.
8. Dependencias.
9. Logging.
10. Métricas.
11. Trazabilidad.
12. Base de datos.
13. Copias de seguridad.
14. Infraestructura.
15. CI/CD.
16. Despliegue.
17. Rollback.
18. Documentación.
19. Operaciones.

Para cada elemento de la checklist indica:

- Estado: PASS / FAIL / N/A (con justificación) / PENDING, según CHECKLIST_PREPARACION_PRODUCCION.md §1.
- Evidencia.
- Riesgo.
- Observaciones.

No des por implementado un control
simplemente porque esté documentado.

Verifica las evidencias disponibles.

Identifica todos los problemas bloqueantes.

Devuelve uno de estos resultados:

APPROVED:
Todos los controles obligatorios están en PASS
y los N/A están justificados.

REJECTED:
Uno o más controles obligatorios están en FAIL
o en PENDING por falta de evidencia.

CONDITIONAL:
Solo con acciones expresamente autorizadas por
el responsable y sin incumplir controles bloqueantes
(CHECKLIST_PREPARACION_PRODUCCION.md §15).

La decisión final la toma un responsable humano.

No realices el despliegue a producción.
Esta tarea es únicamente de evaluación.
```

**Resultado esperado:**
- Checklist completada.
- Evidencias.
- Problemas bloqueantes.
- Recomendación de publicación.

---

# 13. PROMPTS ADICIONALES

## 13.1. Análisis y resolución de errores

```text
Actúa como un Ingeniero Senior especializado
en depuración de software.

Analiza el siguiente problema:

[DESCRIPCIÓN DEL ERROR]

No modifiques el código inmediatamente.

Primero:

1. Reproduce o inspecciona el problema.
2. Identifica el componente afectado.
3. Analiza los logs y las trazas.
4. Identifica las posibles causas.
5. Determina la causa raíz más probable.
6. Propón una solución.
7. Identifica riesgos de regresión.

Después de la aprobación, escribe primero una prueba que reproduzca el error
y comprueba que falla; después implementa la solución.

La prueba queda como prueba de regresión.

Ejecuta las pruebas correspondientes.

Informa de la causa raíz y los resultados reales.
```

## 13.2. Refactorización

```text
Actúa como un Ingeniero de Software Senior.

Revisa el siguiente componente:

[COMPONENTE]

Identifica oportunidades de mejora en:

- Legibilidad.
- Mantenibilidad.
- Separación de responsabilidades.
- Complejidad.
- Rendimiento.
- Reutilización.

Preserva el comportamiento existente.

No introduzcas abstracciones innecesarias.

Asegura que las pruebas cubren
el comportamiento actual.

Implementa cambios concretos y valídalos.
```

## 13.3. Optimización de rendimiento

```text
Actúa como un Ingeniero de Rendimiento.

Analiza:

[COMPONENTE / ENDPOINT / PROCESO]

Identifica cuellos de botella en:

- Consultas de base de datos.
- Uso de CPU.
- Consumo de memoria.
- Llamadas de red.
- Serialización.
- Concurrencia.
- Integraciones externas.

Establece una línea base antes de optimizar.

Propón mejoras medibles.

No optimices sin evidencias.

Después de implementar, compara los resultados
con la línea base y verifica que la funcionalidad
sigue siendo correcta.
```

## 13.4. Análisis de incidencias

```text
Actúa como un Ingeniero SRE.

Analiza la siguiente incidencia de producción:

[DESCRIPCIÓN DE LA INCIDENCIA]

Revisa los logs, métricas y trazas disponibles.

Identifica:

1. Cronología.
2. Impacto.
3. Componentes afectados.
4. Causa raíz.
5. Factores contribuyentes.
6. Acciones de recuperación.
7. Medidas preventivas.

Diferencia los hechos confirmados
de las hipótesis.

Genera un informe de análisis de causa raíz.

No modifiques producción.
```

## 13.5. Generación de Docker para producción

```text
Actúa como un Ingeniero DevOps y Arquitecto de despliegue.

Genera la configuración necesaria para desplegar la aplicación en producción usando Docker.

Contexto:
- Proyecto: [NOMBRE DEL PROYECTO]
- Tipo de aplicación: [BACKEND / FRONTEND / FULLSTACK / MICROSERVICIOS]
- Stack principal: [LENGUAJE / FRAMEWORK / BASE DE DATOS]
- Entornos: local, pruebas, preproducción y producción

Debe seguir estas reglas:
1. Respetar AGENTS.md y el estándar de desarrollo del proyecto.
2. No incluir secretos ni credenciales en el repositorio.
3. Separar configuración por entorno.
4. Usar variables de entorno para configuración sensible.
5. Incluir health checks o probes de salud cuando corresponda.
6. Crear una imagen reproducible y ligera.
7. Documentar el proceso de arranque, despliegue y rollback.
8. Mantener la aplicación operable con monitorización y logs.

Tareas a realizar:

1. Analiza la estructura del proyecto y determina qué componentes requieren Docker.
2. Genera un Dockerfile para cada servicio principal y, si procede, para servicios auxiliares.
3. Genera un docker-compose.yml o equivalente para ejecutar la aplicación en local y en entorno de validación.
4. Añade .dockerignore si es necesario.
5. Define variables de entorno y configuración por entorno.
6. Incluye health checks, puertos, volumes y dependencias de red si aplica.
7. Configura un usuario no privilegiado cuando sea posible.
8. Añade documentación breve para iniciar la aplicación con Docker.
9. Explica cómo comprobar la salud del servicio y cómo realizar rollback.
10. Identifica riesgos de despliegue, dependencias y puntos críticos.

Salidas esperadas:
- Dockerfile(s) necesarios.
- docker-compose.yml o equivalente.
- Archivo de entorno de ejemplo (.env.example).
- Documentación mínima de despliegue.
- Lista de comprobaciones de salud y rollback.

No inventes servicios que no existan en la arquitectura.
No expongas secretos en archivos versionados.
No asumas un despliegue en producción sin validación de entorno.

Después de generar la configuración, indica:
- qué archivos se han creado o modificado,
- cómo se compila la imagen,
- cómo se inicia el proyecto,
- qué validaciones deben ejecutarse antes de producción,
- y qué riesgos quedan pendientes.
```

**Resultado esperado:**
- Dockerfile(s) y configuración de contenedores.
- docker-compose.yml o equivalente.
- Documentación de despliegue.
- Checklist de validación y rollback.

---

# 14. FLUJO DE TRABAJO ESTÁNDAR

Secuencia recomendada de ejecución:

| Fase | Prompt |
|---|---|
| Análisis de requisitos | 01 |
| Arquitectura | 02 |
| Planificación | 03 |
| Inicialización | 04 |
| Implementación | 05 |
| Testing unitario | 06 |
| Integración y E2E | 07 |
| Revisión de código | 08 |
| Seguridad | 09 |
| Observabilidad | 10 |
| Documentación | 11 |
| Preparación para producción | 12 |

Los prompts adicionales se pueden utilizar en cualquier fase cuando sea necesario.

---

# 15. REGLAS FINALES

- Cargar siempre AGENTS.md antes de trabajar.
- Respetar siempre la arquitectura aprobada.
- No saltarse las pruebas obligatorias.
- No confiar en código generado sin revisarlo.
- No afirmar resultados de ejecución sin evidencias.
- No exponer secretos.
- No desplegar sin autorización.
- Documentar siempre los cambios relevantes.
- Informar de los riesgos pendientes.

**El objetivo es utilizar la IA para acelerar el desarrollo sin sacrificar la calidad, la seguridad, la trazabilidad ni la mantenibilidad del software.**