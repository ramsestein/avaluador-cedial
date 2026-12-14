# ESTÁNDAR DE DESARROLLO DE APLICACIONES CON IA

**Versión:** 1.1  
## Objetivo

Definir una metodología estándar para desarrollar aplicaciones utilizando herramientas de inteligencia artificial, garantizando calidad, seguridad, mantenibilidad, trazabilidad y fiabilidad desde el análisis inicial hasta producción.

La monitorización es un requisito de diseño, no una tarea posterior: toda aplicación debe implementar logs estructurados, métricas de disponibilidad, latencia y errores, trazas de correlación y alertas con responsables definidos. Asimismo, cualquier despliegue a producción se realizará en contenedores Docker con imágenes reproducibles, variables de entorno externas, validación de salud y procedimiento de rollback documentado.

---

# 1. Análisis y definición de requisitos

Antes de empezar a programar, hay que entender perfectamente qué se necesita construir.

### 1.1. Entender las instrucciones

Identificar:

- Objetivo de negocio de la aplicación.
- Problema que resuelve.
- Usuarios y perfiles que la utilizarán.
- Funcionalidades principales.
- Reglas de negocio.
- Integraciones con otros sistemas.
- Restricciones técnicas.
- Requisitos de seguridad.
- Requisitos de rendimiento.
- Requisitos de disponibilidad.
- Volumen estimado de usuarios y operaciones.

### 1.2. Definir requisitos funcionales

Cada funcionalidad debe tener:

- Identificador único.
- Descripción.
- Actor o usuario involucrado.
- Condiciones de entrada.
- Resultado esperado.
- Reglas de negocio.
- Casos alternativos.
- Gestión de errores.
- Criterios de aceptación.

Ejemplo:

**RF-001: Inicio de sesión**

- El usuario debe poder autenticarse mediante email y contraseña.
- Las credenciales deben validarse.
- Si son incorrectas, se debe mostrar un mensaje controlado.
- La aplicación debe registrar el intento de autenticación sin almacenar contraseñas.
- Deben existir mecanismos de protección frente a ataques de fuerza bruta.

### 1.3. Definir requisitos no funcionales

No basta con definir qué debe hacer la aplicación. También hay que definir cómo debe comportarse.

- Rendimiento y tiempos de respuesta.
- Escalabilidad.
- Disponibilidad.
- Seguridad.
- Privacidad.
- Accesibilidad.
- Compatibilidad.
- Mantenibilidad.
- Observabilidad.
- Recuperación ante errores.
- Copias de seguridad y recuperación.

### Entregables

- Documento de requisitos funcionales.
- Documento de requisitos no funcionales.
- Historias de usuario.
- Criterios de aceptación.
- Identificación de riesgos y dependencias.

---

# 2. Diseño funcional y técnico

Antes de desarrollar, hay que definir cómo se va a construir la solución.

### 2.1. Diseño funcional

Definir:

- Flujos de usuario.
- Pantallas.
- Navegación.
- Casos de uso.
- Estados de cada proceso.
- Validaciones.
- Mensajes de error.
- Permisos y roles.

### 2.2. Diseño de arquitectura

Definir:

- Arquitectura de la aplicación.
- Componentes y responsabilidades.
- Backend y frontend.
- APIs.
- Bases de datos.
- Sistemas externos.
- Gestión de autenticación.
- Gestión de autorización.
- Procesos síncronos y asíncronos.
- Gestión de ficheros.
- Estrategia de escalabilidad.

La arquitectura debe evitar acoplamientos innecesarios y favorecer la separación de responsabilidades.

### 2.3. Diseño de datos

Definir:

- Entidades.
- Relaciones.
- Tipos de datos.
- Claves primarias y foráneas.
- Restricciones.
- Índices.
- Validaciones.
- Estrategia de migraciones.
- Política de retención de datos.
- Protección de datos personales.

### 2.4. Diseño de APIs

Cada API debe tener definido:

- Endpoint.
- Método HTTP.
- Parámetros de entrada.
- Estructura de respuesta.
- Códigos HTTP.
- Validaciones.
- Autenticación y autorización.
- Gestión de errores.
- Paginación y filtros cuando corresponda.
- Versionado cuando sea necesario.

Se recomienda documentar las APIs utilizando OpenAPI/Swagger.

### 2.5. Decisiones arquitectónicas

Las decisiones importantes deben documentarse mediante ADR (Architecture Decision Records).

Cada ADR debe incluir:

- Contexto.
- Problema.
- Opciones consideradas.
- Decisión tomada.
- Justificación.
- Consecuencias y compromisos.

### Entregables

- Diagrama de arquitectura.
- Diagrama de componentes.
- Modelo de datos.
- Contratos de APIs.
- ADRs.
- Diseño funcional y prototipos.

---

# 3. Preparación del proyecto

Antes de implementar funcionalidades hay que preparar una estructura de desarrollo adecuada.

### 3.1. Repositorio

- Crear repositorio Git.
- Definir estrategia de ramas.
- Establecer convenciones de commits.
- Configurar Pull Requests.
- Definir revisiones obligatorias.
- Proteger la rama principal.

### 3.2. Estructura del proyecto

Definir una estructura coherente que separe:

- Lógica de negocio.
- Acceso a datos.
- Controladores o endpoints.
- Servicios.
- Modelos.
- Configuración.
- Integraciones.
- Tests.
- Documentación.

Estructura canónica del repositorio para los proyectos creados con Kodex (es la de la plantilla de proyecto; la organización interna de `src/` depende de la arquitectura aprobada):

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

No se deben crear carpetas vacías o capas artificiales si no aportan valor.

### 3.3. Configuración de entornos

Deben existir entornos diferenciados:

- Local / Development.
- Testing.
- Staging / Preproducción.
- Production.

Cada entorno debe tener su propia configuración. No todos los proyectos necesitan todos los entornos: los necesarios se deciden y justifican en `docs/RESUMEN_PROYECTO.md` §12.

Nunca se deben incluir credenciales, contraseñas, tokens o secretos directamente en el código.

Utilizar variables de entorno o un gestor seguro de secretos.

Si utilizas AWS, para cada entorno una cuenta. No se piden todas a la vez sino conforme vaya avanzando el proyecto.

### 3.4. Estándares de desarrollo

Definir:

- Convenciones de nomenclatura.
- Formato del código.
- Linter.
- Tipado cuando corresponda.
- Gestión de excepciones.
- Estrategia de logging.
- Estructura de tests.
- Gestión de dependencias.
- Reglas de seguridad.

### Entregables

- Repositorio preparado.
- Estructura inicial.
- Configuración de entornos.
- Reglas de desarrollo.
- README inicial.

---

# 4. Desarrollo asistido por IA

La IA debe trabajar siguiendo las especificaciones, la arquitectura y los estándares definidos previamente. El [PLAYBOOK_DESARROLLO_CON_IA.md](./PLAYBOOK_DESARROLLO_CON_IA.md) establece el procedimiento operativo y la [BIBLIOTECA_PROMPTS.md](./BIBLIOTECA_PROMPTS.md) proporciona instrucciones reutilizables para cada fase. Este capítulo define los requisitos mínimos que debe cumplir ese trabajo.

La IA es una herramienta de análisis, generación y asistencia técnica. No es la autoridad del proyecto, no puede aprobar sus propios resultados y no sustituye la responsabilidad del equipo humano sobre los requisitos, el código, la seguridad, los datos ni la operación.

### 4.1. Principios y responsabilidad

El uso de IA debe cumplir estos principios:

- Mantener una persona responsable de cada decisión técnica y de cada entrega.
- Utilizar la IA para analizar, proponer, implementar, probar, documentar y diagnosticar, siempre dentro de un alcance definido.
- Separar los hechos verificados de las hipótesis, las recomendaciones y las preguntas pendientes.
- No aceptar una respuesta por su apariencia de corrección: toda salida debe contrastarse con el repositorio, los requisitos y las comprobaciones disponibles.
- Mantener la revisión humana para cambios de arquitectura, seguridad, datos, contratos públicos, costes y producción.
- No conceder a la IA acceso autónomo a producción ni permisos destructivos.
- Preferir cambios pequeños, reversibles y trazables frente a modificaciones masivas.

La autorización para utilizar una herramienta o modelo de IA debe ajustarse a la política de la organización, a la clasificación de la información y a los requisitos legales aplicables.

### 4.2. Preparación del contexto y de las instrucciones

Antes de solicitar trabajo a la IA, el responsable debe proporcionar, cuando corresponda:

1. Objetivo de negocio y alcance de la tarea.
2. Requisitos funcionales y no funcionales aprobados.
3. Arquitectura, ADRs y restricciones técnicas relevantes.
4. Estructura del proyecto y convenciones existentes.
5. Ficheros o componentes que se pueden modificar.
6. Criterios de aceptación y casos límite.
7. Comandos de validación disponibles.
8. Restricciones de seguridad, privacidad, rendimiento y despliegue.
9. Resultado esperado y formato de la respuesta.
10. Instrucciones permanentes del proyecto, como `AGENTS.md` o su equivalente.

La petición debe indicar explícitamente qué no debe modificarse. Si falta información crítica, la IA debe formular preguntas antes de implementar. No debe completar silenciosamente los huecos con requisitos inventados.

El contexto de trabajo debe distinguir entre:

- **Hechos:** información comprobada en la documentación, el código o la ejecución.
- **Supuestos:** decisiones provisionales que requieren confirmación.
- **Preguntas abiertas:** información necesaria para continuar.
- **Riesgos:** consecuencias posibles y controles propuestos.

No se deben incluir en el contexto secretos, credenciales, tokens, datos personales innecesarios, información confidencial o contenido sujeto a restricciones de transferencia. Cuando el uso de una herramienta externa esté autorizado, se debe minimizar, anonimizar o redactar la información antes de enviarla.

### 4.3. Flujo de trabajo por fases y puertas de control

El desarrollo asistido por IA debe seguir las fases del playbook. Cada fase tiene un resultado verificable y una puerta de control; no se debe avanzar por el mero hecho de haber generado una respuesta.

| Fase | Uso principal de la IA | Entregable mínimo | Puerta de control |
|---|---|---|---|
| 1. Requisitos | Analizar instrucciones, detectar ambigüedades, riesgos e integraciones | Requisitos, criterios de aceptación y preguntas abiertas | Requisitos validados |
| 2. Diseño | Proponer arquitectura, datos, APIs, seguridad y observabilidad | Diseño, diagramas y ADRs | Arquitectura y tecnologías aprobadas |
| 3. Planificación | Descomponer el trabajo y sus dependencias | Backlog, plan y criterios de finalización | Plan aprobado |
| 4. Preparación | Crear estructura, configuración, calidad, logging, health checks y CI inicial | Repositorio preparado y `AGENTS.md` | Build y comprobaciones iniciales correctas |
| 5. Implementación | Desarrollar una tarea acotada y sus pruebas | Código, tests, logs y documentación afectados | Funcionalidad revisada y validada |
| 6. Testing | Relacionar requisitos con pruebas y buscar defectos | Resultados, cobertura y defectos | Sin defectos críticos ni controles obligatorios fallidos |
| 7. Revisión técnica y seguridad | Revisar código, dependencias, secretos, permisos y vulnerabilidades | Informe de revisión y hallazgos | Hallazgos bloqueantes resueltos |
| 8. Documentación | Sincronizar README, APIs, arquitectura, configuración y operación | Documentación coherente con la implementación | Documentación validada |
| 9. Despliegue | Preparar artefactos, Docker, configuración, health checks y rollback | Plan de despliegue y evidencias de staging | Aprobación explícita para producción |
| 10. Operación | Analizar métricas, logs, trazas, alertas e incidencias | Informe operativo y acciones de mejora | Riesgos comunicados y seguimiento definido |

Las puertas de control requieren evidencia real. Una salida generada por IA, un build local o una afirmación del agente no constituyen por sí mismos una validación.

**Aplicación incremental.** Las fases 2 a 7 se aplican de forma incremental. Tras un diseño base común (arquitectura base, mapa de incrementos y convenciones), cada módulo se desarrolla en un incremento que recorre a su escala el diseño, la planificación, la implementación, el testing y la revisión de seguridad, con sus puertas de control, y termina con una revisión de lo aprendido que decide el siguiente paso. Las verificaciones completas de las fases 6 y 7, la documentación final (fase 8), el despliegue a producción (fase 9) y la operación (fase 10) se realizan sobre el producto completo, tras el último incremento.

### 4.4. Trabajo iterativo por tarea

No se debe pedir a la IA que desarrolle toda la aplicación de una sola vez. Cada tarea debe ejecutarse con este ciclo:

1. Leer los requisitos, la arquitectura, las instrucciones del proyecto y los componentes afectados.
2. Confirmar el alcance, las dependencias, los riesgos y los criterios de aceptación.
3. Proponer el enfoque antes de modificar código cuando la tarea tenga impacto técnico relevante.
4. Escribir primero las pruebas de cada comportamiento (positivos, negativos y casos límite) y comprobar que fallan por el motivo esperado.
5. Implementar únicamente la tarea aprobada, con el código mínimo para que esas pruebas pasen, y mantener el diff enfocado.
6. Incorporar gestión de errores, logs estructurados y trazabilidad cuando corresponda.
7. Ejecutar las comprobaciones disponibles: tests, linter, tipos, análisis estático y seguridad.
8. Revisar el diff, los ficheros generados, las dependencias y las migraciones.
9. Comparar el resultado con los requisitos y criterios de aceptación.
10. Documentar cambios, decisiones, resultados reales, limitaciones y riesgos pendientes.
11. Solicitar aprobación humana antes de integrar o cerrar la tarea.

Si una comprobación obligatoria no puede ejecutarse, la tarea debe quedar abierta y la limitación debe quedar registrada.

### 4.5. Estructura mínima de una petición a la IA

Las peticiones deben ser concretas, verificables y limitadas en alcance. Como mínimo deben incluir:

```text
Rol: [rol técnico que debe asumir la IA]
Contexto: [requisitos, arquitectura, estado real y ficheros relevantes]
Objetivo: [resultado concreto]
Alcance: [qué puede modificar y qué queda fuera]
Restricciones: [seguridad, compatibilidad, rendimiento y dependencias]
Criterios de aceptación: [comportamientos que deben cumplirse]
Validaciones: [comandos o comprobaciones que debe ejecutar]
Formato de salida: [plan, cambios, evidencias, riesgos y preguntas]
```

En las fases de análisis y diseño se debe indicar que no se implemente código hasta validar la propuesta. En las fases de implementación se debe exigir que la IA informe de los ficheros modificados, las decisiones tomadas, los resultados reales de las comprobaciones y cualquier riesgo no resuelto.

### 4.6. Reglas obligatorias para el código generado

Todo código generado o transformado con IA debe:

- Seguir la arquitectura, las convenciones y las versiones aprobadas.
- Mantener la separación de responsabilidades y las interfaces existentes.
- Reutilizar componentes del proyecto antes de crear abstracciones nuevas.
- Evitar duplicación, código muerto, complejidad accidental y patrones innecesarios.
- Validar todos los datos de entrada y gestionar explícitamente las excepciones.
- No ocultar errores mediante respuestas genéricas ni silenciar excepciones.
- No incluir secretos, datos sensibles, configuraciones inseguras ni dependencias sin justificación.
- Mantener compatibilidad hacia atrás cuando corresponda y documentar los cambios incompatibles.
- Tratar las migraciones de datos como cambios revisables, versionados y recuperables.
- Añadir tests para la lógica nueva y actualizar los flujos afectados.
- Añadir logs estructurados, métricas y trazabilidad sin registrar información sensible.
- No modificar código, documentación o configuración no relacionados con la tarea.
- Respetar las licencias y la procedencia del código, ejemplos o dependencias incorporados.

La IA no debe inventar APIs, versiones, resultados de ejecución, vulnerabilidades corregidas ni comportamientos de una dependencia. Cuando no pueda verificar un dato, debe declararlo como no verificado.

### 4.7. Validación independiente de las salidas

La revisión del resultado debe ser proporcional al riesgo. Como mínimo se debe:

- Revisar manualmente el diff y confirmar que cada cambio responde a una necesidad.
- Relacionar requisitos y criterios de aceptación con pruebas concretas.
- Revisar casos positivos, negativos, límites, regresión y errores de integración.
- Ejecutar las pruebas y controles disponibles, conservando sus resultados.
- Revisar dependencias nuevas, permisos, secretos, consultas, migraciones y contratos públicos.
- Aplicar análisis estático, escaneo de dependencias y controles de seguridad cuando corresponda.
- Utilizar una revisión independiente para funcionalidades críticas, seguridad, datos, pagos, autenticación o cambios de infraestructura.
- No considerar suficientes los tests generados por el mismo contexto que produjo el código; deben revisarse y, cuando el riesgo lo justifique, diseñarse o ejecutarse con una perspectiva independiente.

Una validación debe diferenciar claramente resultado observado, resultado esperado e hipótesis. No se debe informar de una comprobación que no se haya ejecutado.

### 4.8. Seguridad, privacidad y uso responsable

El uso de IA debe respetar los controles de seguridad del proyecto:

- Utilizar únicamente herramientas, modelos y extensiones autorizados.
- Aplicar el principio de mínimo privilegio y limitar el acceso al repositorio y al sistema de ficheros.
- No enviar secretos, credenciales, datos personales o información regulada a proveedores no autorizados.
- Revisar retención, entrenamiento, ubicación y acceso a los datos cuando el proveedor externo procese contexto del proyecto.
- Analizar las dependencias y el código sugerido antes de incorporarlos.
- Revisar licencias, atribución y restricciones de uso del código o contenido externo.
- Proteger los prompts, instrucciones internas y resultados que puedan contener información confidencial.
- Registrar los incidentes de exposición, generación de contenido inseguro o incumplimiento de política y detener la integración hasta resolverlos.

La IA no puede aprobar excepciones de seguridad, cambios destructivos, acceso a producción ni transferencias de datos.

### 4.9. Trazabilidad del uso de IA y evidencias

Cada entrega que utilice IA debe dejar evidencia suficiente para reconstruir qué se solicitó, qué se aceptó y cómo se validó, sin almacenar secretos ni datos innecesarios. Según la política del proyecto, se debe registrar:

- Identificador de la tarea, requisito o incidencia.
- Fecha, herramienta, modelo y versión utilizados, cuando estén disponibles.
- Resumen del contexto y de las instrucciones relevantes, evitando copiar información sensible.
- Ficheros modificados y dependencias añadidas o actualizadas.
- Decisiones humanas, supuestos confirmados y aprobaciones.
- Comandos ejecutados, resultados reales y controles omitidos con su justificación.
- Hallazgos, riesgos, limitaciones y acciones pendientes.
- Relación entre requisito, commit, Pull Request, despliegue y evidencia de operación.

La evidencia debe ser reproducible por otra persona del equipo y debe conservarse con la entrega o en el sistema de trazabilidad definido por el proyecto.

### 4.10. Control del desarrollo y niveles de autonomía

La IA puede proponer cambios y ejecutar acciones acotadas en un entorno controlado, pero no debe tener autonomía para modificar indiscriminadamente todo el proyecto. Se aplican estas reglas:

- **Análisis y propuesta:** la IA puede explorar documentación y sugerir alternativas; la decisión la toma el responsable técnico.
- **Implementación:** la IA solo puede modificar el alcance y los ficheros autorizados, con cambios revisables.
- **Validación:** la IA puede ejecutar comprobaciones no destructivas y presentar sus resultados; no puede falsearlos ni omitir fallos.
- **Integración:** requiere revisión y aprobación humana, incluyendo cambios de arquitectura, seguridad, datos o dependencias.
- **Producción:** requiere autorización expresa, procedimiento aprobado, monitorización activa y rollback probado.

Antes de integrar se debe comprobar:

- Que no se han eliminado funcionalidades ni controles existentes.
- Que los ficheros modificados corresponden al alcance.
- Que los cambios de base de datos son seguros y recuperables.
- Que las nuevas dependencias, permisos y configuraciones están justificadas.
- Que los tests cubren los nuevos comportamientos.
- Que la documentación, la observabilidad y el procedimiento operativo están actualizados.

La responsabilidad de aceptar el código siempre corresponde al desarrollador o responsable técnico designado.

### 4.11. Entregables mínimos del desarrollo con IA

Cuando se utilice IA, la entrega debe incluir, según corresponda:

- Contexto, requisitos y alcance validados.
- Propuesta o decisión de diseño y ADRs afectados.
- Plan de implementación y dependencias.
- Código y configuración con diff revisado.
- Tests y resultados reales de ejecución.
- Resultados de linter, tipos, análisis estático y seguridad.
- Logs, métricas y trazabilidad incorporados.
- Documentación actualizada.
- Evidencia de revisión humana, riesgos y limitaciones.
- Plan de despliegue, health checks, rollback y validación operativa.

Una tarea asistida por IA no se considera terminada si falta una validación obligatoria, no existe evidencia suficiente o la responsabilidad humana no está identificada.

---

# 5. Estrategia de testing y calidad

Los tests son obligatorios y deben formar parte del desarrollo, no dejarse para el final.

### 5.1. Unit Tests

Validan unidades pequeñas de código de forma aislada.

Deben comprobar:

- Lógica de negocio.
- Cálculos.
- Validaciones.
- Condiciones.
- Casos límite.
- Comportamientos esperados.
- Comportamientos ante errores.

Los tests unitarios deben ser rápidos, independientes y deterministas.

Ejemplo: comprobar que una función calcula correctamente un descuento, incluyendo descuentos del 0 %, 100 % y valores no válidos.

### 5.2. Integration Tests

Comprueban que diferentes componentes funcionan correctamente juntos.

Deben validar:

- Acceso a base de datos.
- Consultas.
- Transacciones.
- Integraciones con servicios externos.
- Comunicación entre módulos.
- APIs.
- Autenticación.
- Procesos asíncronos.

### 5.3. End-to-End Tests (E2E)

Validan flujos completos desde el punto de vista del usuario.

Ejemplos:

- Registro de usuario.
- Inicio de sesión.
- Creación de un registro.
- Modificación de información.
- Eliminación.
- Flujos completos de negocio.
- Gestión de errores en los flujos.

### 5.4. Otros tipos de testing

- Regression Testing: comprobar que los cambios no rompen funcionalidades existentes.
- Performance Testing: comprobar tiempos de respuesta y capacidad.
- Load Testing: comprobar comportamiento bajo carga.
- Stress Testing: identificar límites del sistema.
- Security Testing: identificar vulnerabilidades.
- Accessibility Testing: comprobar accesibilidad.
- UAT: validación por parte del usuario o negocio.

### 5.5. Cobertura de tests

Establecer objetivos de cobertura.

Como referencia inicial:

- Cobertura global: objetivo mínimo del 80 %.
- Lógica crítica de negocio: objetivo del 90 % o superior.
- Código de seguridad y cálculos críticos: cobertura especialmente rigurosa.

La cobertura no debe utilizarse como única medida de calidad. Es más importante comprobar que los tests validan comportamientos y escenarios relevantes.

### 5.6. Automatización de calidad

Cada Pull Request debe ejecutar automáticamente:

- Compilación o validación de build.
- Linter.
- Análisis estático.
- Unit Tests.
- Integration Tests.
- Comprobaciones de tipos.
- Escaneo de dependencias.
- Comprobaciones de seguridad.

Los fallos deben impedir la integración del código cuando afecten a los controles obligatorios.

### Entregables

- Tests unitarios.
- Tests de integración.
- Tests E2E.
- Informe de cobertura.
- Resultados de análisis estático.
- Evidencias de validación.

---

# 6. Logs, trazabilidad y observabilidad

Toda aplicación que vaya a producción debe disponer de mecanismos que permitan conocer qué está pasando, detectar errores y analizar incidencias.

Es importante diferenciar tres conceptos:

- Logs: explican qué ha sucedido.
- Métricas: indican cómo está funcionando el sistema.
- Traces: permiten seguir una operación a través de distintos componentes.

Los tres forman parte de la observabilidad.

## 6.1. Logging

Los logs deben ser estructurados, preferiblemente en formato JSON.

Cada registro debería incluir:

- timestamp: fecha y hora en UTC.
- level: nivel del registro.
- service: nombre del servicio.
- environment: entorno.
- version: versión desplegada.
- message: descripción del evento.
- correlation_id: identificador de correlación.
- trace_id: identificador de trazabilidad distribuida, cuando exista.
- user_id: identificador interno del usuario, solo cuando sea necesario y permitido.
- operation: operación ejecutada.
- duration_ms: duración, cuando aplique.
- error_code: código del error, cuando aplique.

### Niveles de logging

- DEBUG: información detallada para desarrollo y diagnóstico.
- INFO: operaciones normales y eventos relevantes.
- WARN: situaciones anómalas que no impiden continuar.
- ERROR: errores que impiden completar una operación.
- FATAL: fallos críticos que comprometen el funcionamiento del sistema.

### Qué se debe registrar

- Inicio y finalización de operaciones relevantes.
- Errores y excepciones.
- Fallos de integraciones.
- Operaciones críticas de negocio.
- Cambios importantes de estado.
- Fallos de autenticación y eventos relevantes de seguridad.
- Duración de operaciones importantes.

### Qué NO se debe registrar

- Contraseñas.
- Tokens de autenticación.
- API keys.
- Datos completos de tarjetas.
- Información personal sensible.
- Información confidencial innecesaria.
- Contenido completo de peticiones cuando pueda contener datos sensibles.

### 6.2. Trazabilidad de operaciones

Se debe poder seguir una petición desde que entra en la aplicación hasta que termina.

Ejemplo:

Un usuario crea un pedido.

1. La petición llega al API Gateway.
2. Se genera o propaga un Trace ID.
3. El servicio de pedidos recibe la petición.
4. Se valida la información.
5. Se consulta la base de datos.
6. Se invoca el servicio de pagos.
7. Se actualiza el estado del pedido.
8. Se devuelve la respuesta.

Todos los componentes deben propagar el contexto de trazabilidad.

Esto permite identificar en qué punto se ha producido un error, cuánto ha tardado cada operación y qué servicios han intervenido.

Recomendación: utilizar OpenTelemetry como estándar de instrumentación.

### 6.3. Correlation ID y Trace ID

No son exactamente lo mismo:

- Correlation ID: agrupa eventos relacionados con una misma operación o flujo de negocio.
- Trace ID: identifica una traza distribuida completa.
- Span ID: identifica un segmento concreto de esa traza.

Estos identificadores deben propagarse entre servicios cuando corresponda.

### 6.4. Métricas

La aplicación debe recoger métricas técnicas y de negocio.

**Métricas técnicas:**

- Número de peticiones.
- Tasa de errores.
- Tiempo de respuesta.
- CPU.
- Memoria.
- Uso de conexiones.
- Latencia de base de datos.
- Longitud de colas.
- Disponibilidad.

**Métricas de negocio:**

- Usuarios activos.
- Operaciones realizadas.
- Pedidos procesados.
- Transacciones fallidas.
- Procesos completados.
- Tiempo medio de procesamiento.

### 6.5. Alertas

Configurar alertas para situaciones como:

- Incremento anormal de errores.
- Aumento de latencia.
- Caída de servicios.
- Saturación de recursos.
- Fallos de integraciones.
- Procesos bloqueados.
- Errores de procesamiento.
- Problemas de disponibilidad.

Las alertas deben tener umbrales, responsables y procedimientos de actuación.

### 6.6. Auditoría

Para operaciones sensibles o críticas, implementar un registro de auditoría independiente del logging técnico.

Debe permitir conocer:

- Quién realizó la acción.
- Qué acción realizó.
- Cuándo ocurrió.
- Sobre qué entidad actuó.
- Qué estado tenía antes y después, cuando corresponda.
- Desde qué contexto o proceso se realizó.

Los registros de auditoría deben protegerse contra modificaciones no autorizadas y disponer de una política de retención.

### 6.7. Monitorización mínima obligatoria

Toda aplicación que llegue a producción debe tener, como mínimo:

- Logs estructurados con nivel, timestamp, servicio, entorno y correlación.
- Trazas distribuidas con Trace ID y Span ID, propagadas entre servicios.
- Métricas de tráfico, errores, latencia, ocupación de recursos y disponibilidad.
- Dashboards con indicadores clave de negocio y de infraestructura.
- Alertas con umbrales, responsables y plan de respuesta.
- Revisión periódica de incidentes y métricas.

### 6.8. Operación continua

La monitorización no debe quedarse solo en un entorno de pruebas. En producción debe existir un proceso operativo que permita:

- diagnosticar fallos sin adivinar,
- detectar degradaciones antes de que afecten a usuarios,
- actuar con prioridad sobre incidentes críticos,
- registrar causa raíz y medidas preventivas,
- validar que el servicio sigue operativo tras cada despliegue.

Este proceso incluye:

- revisión de logs y métricas,
- seguimiento de errores y alertas,
- análisis de incidentes,
- gestión de cambios y parches,
- mantenimiento y revisión de dependencias,
- validación de backups y continuidad del servicio.

### Entregables

- Estándar de logging.
- Instrumentación de trazas.
- Catálogo de métricas.
- Dashboards.
- Alertas.
- Política de auditoría.
- Procedimiento operativo de monitorización y respuesta.

---

# 7. Seguridad

La seguridad debe incorporarse desde el diseño y durante todo el desarrollo.

Controles mínimos:

- Autenticación segura.
- Autorización basada en roles y permisos.
- Principio de mínimo privilegio.
- Validación de entradas.
- Protección frente a SQL Injection.
- Protección frente a XSS.
- Protección frente a CSRF cuando aplique.
- Gestión segura de sesiones.
- Cifrado de comunicaciones mediante TLS.
- Protección de secretos.
- Gestión de dependencias vulnerables.
- Control de acceso a APIs.
- Rate limiting.
- Protección frente a ataques de fuerza bruta.
- Gestión de errores sin revelar información interna.
- Copias de seguridad protegidas.
- Registro de eventos de seguridad.

También se deben realizar análisis de vulnerabilidades y revisar las dependencias de terceros.

Como referencia, utilizar OWASP Top 10 y OWASP ASVS.

## Ampliación de seguridad y ciberseguridad

La seguridad debe incorporarse desde el diseño y mantenerse durante todo el ciclo de vida: requisitos, arquitectura, desarrollo, pruebas, despliegue y operación. El objetivo no es únicamente evitar vulnerabilidades conocidas, sino reducir la superficie de ataque, limitar el impacto de un incidente y asegurar que la aplicación puede detectarlo, responder y recuperarse.

El proyecto debe aplicar, según su riesgo y contexto, los principios de **secure by design**, defensa en profundidad, mínimo privilegio, zero trust, separación de funciones, configuración segura por defecto y fallo seguro. Las medidas deben ser proporcionales a la criticidad de los activos, los datos tratados, la exposición y las obligaciones legales.

### 7.0. Resumen ejecutivo

La seguridad de la aplicación debe garantizar, como mínimo:

- Identidades, sesiones y permisos correctamente protegidos.
- Entradas, APIs y datos validados frente a abusos y ataques conocidos.
- Secretos, datos personales y comunicaciones protegidos durante todo su ciclo de vida.
- Dependencias, código, contenedores e infraestructura revisados antes del despliegue.
- Vulnerabilidades detectadas, clasificadas y corregidas con evidencia.
- Logs, alertas y auditoría suficientes para detectar e investigar incidentes.
- Backups, rollback y procedimientos de respuesta preparados y probados.
- Uso de herramientas de IA autorizado, controlado y sin exposición indebida de información.

Las secciones siguientes convierten este resumen en controles de diseño, desarrollo, validación y operación.

### 7.1. Gobierno, alcance y gestión de riesgos

Antes de implementar, se debe establecer una base de seguridad verificable:

- Designar un responsable de seguridad o una persona con autoridad equivalente.
- Inventariar aplicaciones, servicios, APIs, datos, usuarios privilegiados, dependencias e integraciones.
- Clasificar la información según sensibilidad, impacto y requisitos de protección.
- Identificar actores, límites de confianza, puntos de entrada, flujos de datos y superficie de ataque.
- Definir requisitos de seguridad medibles y criterios de aceptación específicos.
- Realizar un análisis de amenazas, utilizando STRIDE u otra metodología adecuada, antes de aprobar la arquitectura.
- Mantener un registro de riesgos con impacto, probabilidad, responsable, tratamiento y fecha de revisión.
- Revisar el modelo de amenazas cuando cambien la arquitectura, los datos, las integraciones o el nivel de exposición.
- Documentar toda excepción de seguridad con justificación, riesgo residual, controles compensatorios, responsable, fecha de caducidad y aprobación explícita.

No se debe aceptar una solución por cumplir únicamente controles técnicos aislados si el riesgo global continúa sin tratar.

### 7.2. Identidad, autenticación y autorización

Los controles de identidad deben aplicarse en el servidor y no confiar únicamente en el cliente:

- Utilizar mecanismos de autenticación estándar y proveedores autorizados; evitar implementar criptografía o protocolos propios.
- Exigir MFA para administradores, cuentas privilegiadas y operaciones de alto impacto cuando corresponda.
- Almacenar contraseñas únicamente mediante funciones adaptativas de derivación aprobadas; nunca en texto plano ni mediante hashes débiles.
- Diseñar recuperación, cambio y bloqueo de credenciales sin permitir enumeración de usuarios ni facilitar ataques de fuerza bruta.
- Aplicar expiración, rotación, revocación y audiencia adecuada a tokens y sesiones.
- Proteger las sesiones con cookies `Secure`, `HttpOnly` y `SameSite` cuando se utilicen cookies, además de rotar el identificador después de autenticarse.
- Verificar autorización en cada operación y cada objeto; aplicar denegación por defecto y evitar referencias directas inseguras a recursos.
- Usar RBAC, ABAC u otro modelo documentado según el dominio, con permisos mínimos y separación de funciones.
- Gestionar las cuentas de servicio con identidad individual, alcance limitado, credenciales rotadas y sin permisos interactivos innecesarios.
- Revisar periódicamente permisos, cuentas inactivas, accesos privilegiados y delegaciones.
- Registrar los accesos administrativos y las decisiones de autorización sin almacenar credenciales ni tokens.

### 7.3. Seguridad de aplicaciones, APIs y entradas

Toda entrada externa debe considerarse no confiable, incluso si procede de otro servicio interno. Como mínimo se debe:

- Validar tipo, formato, tamaño, rango, codificación y estructura mediante listas permitidas cuando sea posible.
- Normalizar y canonicalizar datos antes de validarlos o utilizarlos.
- Utilizar consultas parametrizadas, APIs seguras y codificación contextual para prevenir inyecciones.
- Evitar ejecución dinámica, deserialización insegura, interpolación de comandos y construcción de rutas con datos no confiables.
- Proteger contra SQL Injection, NoSQL Injection, OS Command Injection, XSS, CSRF, SSRF, path traversal, XXE y subidas de ficheros peligrosas cuando correspondan.
- Validar contenido y extensión de ficheros, almacenarlos fuera de rutas ejecutables y aplicar límites de tamaño y análisis antimalware cuando el riesgo lo requiera.
- Definir autenticación, autorización, validación, límites, paginación, timeouts y códigos de error para cada API.
- Configurar CORS de forma explícita y restrictiva; no usar comodines en contextos autenticados sin una justificación documentada.
- Aplicar cabeceras de seguridad, políticas de contenido y controles de transporte adecuados al tipo de cliente.
- Implementar rate limiting, cuotas, protección frente a fuerza bruta y controles contra abuso en endpoints expuestos.
- Evitar revelar información de infraestructura, consultas, rutas, tokens, trazas internas o detalles de configuración en las respuestas de error.
- Aplicar límites de concurrencia, tamaño, tiempo y consumo para reducir riesgos de denegación de servicio.

### 7.4. Protección de datos y privacidad

Los datos deben protegerse durante su tránsito, almacenamiento, procesamiento, copia y eliminación:

- Aplicar minimización de datos y recoger únicamente lo necesario para una finalidad definida.
- Mantener un inventario de datos personales, confidenciales y regulados, con propietario y política de retención.
- Utilizar TLS correctamente configurado para comunicaciones y cifrado en reposo cuando el riesgo o la normativa lo exijan.
- Gestionar claves mediante un servicio seguro, con rotación, control de acceso, separación por entorno y registro de uso.
- No almacenar secretos en el código, repositorio, imágenes Docker, logs, artefactos ni variables expuestas accidentalmente.
- Enmascarar o anonimizar datos en logs, entornos de prueba, soporte y evidencias.
- Definir procedimientos para acceso, rectificación, exportación, conservación y eliminación cuando sean aplicables.
- Proteger copias de seguridad con cifrado, control de acceso, aislamiento y pruebas de restauración.
- Revisar transferencias de datos a terceros, proveedores cloud, herramientas de IA y servicios de analítica.
- Cumplir la normativa aplicable, incluyendo RGPD cuando exista tratamiento de datos personales sujeto a dicha normativa.

### 7.5. Infraestructura, cloud, contenedores y cadena de suministro

La infraestructura y el proceso de entrega forman parte de la superficie de ataque:

- Mantener sistemas operativos, runtimes, librerías, imágenes y herramientas soportadas y actualizadas.
- Fijar versiones y verificar la procedencia de dependencias, imágenes y acciones de CI/CD.
- Ejecutar análisis de dependencias y mantener un SBOM cuando el contexto lo requiera.
- Escanear código, dependencias, imágenes Docker, infraestructura como código y configuración antes de desplegar.
- Construir imágenes mínimas, reproducibles y sin secretos; ejecutar procesos con usuario no root, filesystem de solo lectura y capacidades reducidas cuando sea viable.
- Separar redes, entornos, cuentas y permisos; evitar que un compromiso local implique acceso lateral innecesario.
- Aplicar límites de CPU, memoria, conexiones, disco y tiempo de ejecución para evitar abuso de recursos.
- Proteger runners, credenciales de CI/CD, artefactos y registros de imágenes; limitar el uso de código de Pull Requests no confiables.
- Firmar o verificar artefactos y registrar su procedencia cuando la criticidad lo justifique.
- Aplicar configuración segura por defecto, eliminar servicios innecesarios y revisar puertos, reglas de firewall y endpoints administrativos.
- Gestionar parches y vulnerabilidades de terceros con prioridades y plazos definidos.

### 7.6. Desarrollo seguro y controles automatizados

La seguridad debe integrarse en el flujo de desarrollo y no depender solo de una revisión final:

- Aplicar estándares de codificación segura y revisión por otra persona en cambios sensibles.
- Ejecutar, según tecnología y riesgo, SAST, DAST, SCA, escaneo de secretos, análisis de imágenes, análisis de infraestructura como código y pruebas de APIs.
- Incorporar pruebas de autorización, validación de entradas, gestión de sesiones, errores y límites en la estrategia de testing.
- Realizar pruebas de penetración, fuzzing o revisión especializada cuando la exposición o criticidad lo justifique.
- Clasificar los hallazgos por severidad, impacto, explotabilidad y alcance afectado.
- Bloquear la entrega ante vulnerabilidades críticas o altas, salvo una excepción formal de riesgo aprobada, acotada y con fecha de vencimiento.
- Definir un plan y plazo de corrección para vulnerabilidades medias y bajas, sin ocultarlas mediante exclusiones injustificadas.
- Corregir, volver a probar y documentar la evidencia de cierre de cada hallazgo relevante.
- Evitar que los escáneres sustituyan al razonamiento técnico: los falsos positivos y negativos deben revisarse.

### 7.7. Registro, detección y auditoría de seguridad

La aplicación debe facilitar la detección y la investigación de incidentes:

- Registrar autenticaciones fallidas y exitosas cuando corresponda, cambios de permisos, acciones administrativas, cambios de configuración, accesos a datos sensibles, exportaciones y eventos de seguridad relevantes.
- Incluir timestamp fiable, servicio, entorno, operación, actor o cuenta técnica, resultado, código de evento, `correlation_id` y `trace_id` cuando existan.
- No registrar contraseñas, tokens, claves, payloads sensibles completos ni información personal innecesaria.
- Proteger los logs contra acceso no autorizado, modificación y borrado; definir retención y acceso por roles.
- Sincronizar el tiempo de los sistemas y conservar el contexto necesario para correlacionar eventos.
- Definir alertas para patrones anómalos, repetición de fallos, escalada de privilegios, cambios no autorizados, exfiltración posible y caída de controles.
- Documentar responsables, umbrales, procedimientos de escalado y evidencias necesarias para investigar.

### 7.8. Respuesta a incidentes, continuidad y recuperación

Cada proyecto debe tener una capacidad de respuesta proporcional a su riesgo:

- Definir qué constituye un incidente, cómo se clasifica y quién debe ser avisado.
- Mantener procedimientos para detección, análisis, contención, erradicación, recuperación y lecciones aprendidas.
- Preservar evidencias sin alterar innecesariamente los sistemas afectados.
- Definir RTO, RPO, estrategia de rollback y dependencias de recuperación.
- Mantener backups cifrados, aislados y protegidos contra borrado accidental o malicioso.
- Probar restauraciones, recuperación de servicios y rotación de credenciales comprometidas.
- Realizar ejercicios o simulaciones para escenarios relevantes y actualizar los procedimientos con sus resultados.
- Comunicar incidentes, limitaciones y riesgo residual a las partes responsables conforme a la política aplicable.

### 7.9. Seguridad específica del uso de IA

Cuando se utilicen herramientas de IA durante el desarrollo o la aplicación incorpore modelos de IA, deben aplicarse controles adicionales:

- Utilizar únicamente proveedores, modelos, extensiones y conectores autorizados; revisar retención, entrenamiento, ubicación y acceso a los datos.
- No enviar secretos, credenciales, código confidencial o datos personales a servicios no autorizados; minimizar y anonimizar el contexto.
- Limitar permisos de agentes, herramientas y funciones a lo estrictamente necesario, especialmente para escritura de ficheros, ejecución de comandos y acceso a datos.
- Revisar el código, las dependencias y la configuración generados por IA mediante controles independientes.
- Si la aplicación usa modelos, proteger las instrucciones, controlar inyección de prompts, fuga de datos, abuso de herramientas, manipulación de contexto y generación de contenido no autorizado.
- Validar y filtrar las salidas del modelo antes de utilizarlas en decisiones, consultas, comandos, respuestas a usuarios o cambios de datos.
- Aplicar autenticación, autorización, rate limiting, límites de coste, timeouts, trazabilidad y mecanismos de degradación o fallback.
- Evaluar la seguridad y calidad del modelo con casos adversariales y datos representativos, sin utilizar información real innecesaria.
- No delegar en la IA la aprobación de excepciones, permisos, despliegues ni decisiones de seguridad.

### 7.10. Evidencias y referencias de seguridad

Antes de aprobar una entrega, se debe conservar, según corresponda:

- Requisitos de seguridad y clasificación de datos.
- Modelo de amenazas y registro de riesgos actualizado.
- Revisión de autenticación, autorización, APIs, configuración y permisos.
- Resultados de SAST, DAST, SCA, escaneo de secretos, contenedores e infraestructura.
- SBOM, revisión de licencias y procedencia de artefactos cuando aplique.
- Informe de vulnerabilidades, decisiones de tratamiento y excepciones aprobadas.
- Pruebas de backups, restauración, rollback y respuesta a incidentes.
- Evidencia de revisión humana y de corrección o aceptación formal de hallazgos.

Como referencias se pueden utilizar OWASP Top 10, OWASP ASVS, OWASP API Security Top 10, OWASP Software Supply Chain Security, NIST Secure Software Development Framework, NIST Cybersecurity Framework, CIS Benchmarks e ISO/IEC 27001, seleccionando los controles aplicables al contexto.

---

# 8. Revisión de código y Pull Requests

Todo cambio debe pasar por un proceso de revisión antes de integrarse.

### Checklist de revisión

- ¿Cumple los requisitos?
- ¿Respeta la arquitectura?
- ¿La lógica está correctamente implementada?
- ¿Se gestionan las excepciones?
- ¿Se validan las entradas?
- ¿Se han añadido los tests necesarios?
- ¿Pasan todos los tests?
- ¿Se han generado logs adecuados?
- ¿Se mantiene la trazabilidad?
- ¿Se ha revisado el modelo de amenazas y el registro de riesgos?
- ¿Se han validado autenticación, autorización, sesiones y permisos?
- ¿Se han ejecutado los análisis de código, dependencias, secretos y configuración aplicables?
- ¿Se han revisado los hallazgos de seguridad y sus excepciones formales?
- ¿Se han identificado riesgos de seguridad?
- ¿Se han añadido dependencias innecesarias?
- ¿Se ha actualizado la documentación?
- ¿Se mantiene la compatibilidad?

La revisión debe incluir tanto código generado por IA como código escrito manualmente.

---

# 9. CI/CD y despliegue

El proceso de integración y despliegue debe estar automatizado siempre que sea posible.

### 9.1. Pipeline de CI

Cada cambio debe ejecutar, según corresponda al proyecto:

1. Checkout del repositorio.
2. Instalación reproducible de dependencias.
3. Compilación o validación del paquete.
4. Linter y análisis estático.
5. Unit Tests.
6. Integration Tests.
7. SAST y comprobaciones de seguridad del código.
8. Dependency Scanning y revisión de licencias.
9. Secret Scanning.
10. Escaneo de APIs, contenedores e infraestructura como código.
11. Generación o verificación del SBOM y la procedencia del artefacto.
12. Build reproducible del artefacto.
13. Publicación controlada del artefacto.

Los controles obligatorios deben bloquear la integración cuando detecten riesgos no aceptados formalmente.

### 9.2. Pipeline de CD

Proceso de despliegue:

1. Seleccionar la versión aprobada.
2. Desplegar en testing o staging.
3. Ejecutar pruebas de humo.
4. Ejecutar validaciones de integración.
5. Aprobar el despliegue a producción.
6. Ejecutar migraciones de base de datos de forma controlada.
7. Desplegar la aplicación.
8. Verificar el estado de los servicios.
9. Comprobar métricas y logs.
10. Confirmar el despliegue.

### 9.3. Estrategia de despliegue

Elegir según el riesgo y la infraestructura:

- Rolling Deployment.
- Blue-Green Deployment.
- Canary Deployment.

### 9.4. Rollback

Debe existir un procedimiento para volver a una versión estable.

Definir:

- Qué condiciones provocan un rollback.
- Quién puede ejecutarlo.
- Cómo recuperar la versión anterior.
- Cómo gestionar cambios de base de datos.
- Cómo verificar la recuperación.

### 9.5. Despliegue con contenedores y Docker

Toda aplicación que vaya a producción debe ejecutarse en un entorno reproducible y controlado. El uso de Docker no es un detalle opcional ni una buena práctica aislada: es una base para estabilidad, despliegue consistente y recuperación operativa.

Se debe disponer de:

- Dockerfile del servicio principal y, cuando proceda, de servicios auxiliares.
- docker-compose.yml o equivalente para entornos locales, pruebas y preproducción.
- Configuración separada por entorno.
- Variables de entorno gestionadas fuera del repositorio.
- Health checks y readiness probes para comprobar disponibilidad real.
- Imágenes ligeras, reproducibles y versionadas.
- Procedimiento claro de arranque, actualización y parada del servicio.
- Validación del estado del contenedor tras el despliegue.

No se considera una aplicación preparada para producción si no puede desplegarse de forma consistente con contenedores o una alternativa equivalente documentada y validada.

### 9.6. Configuración de entornos y secretos

La aplicación debe separar claramente su configuración por entorno, para cada uno de los entornos que necesite el proyecto (ver §3.3):

- Local.
- Development.
- Testing.
- Staging / Preproducción.
- Production.

Las configuraciones deben externalizarse y gestionarse con variables de entorno, perfiles o secretos seguros. No se debe guardar información sensible en el repositorio, scripts públicos, ficheros de configuración de ejemplo ni logs.

La infraestructura debe permitir:

- cambiar la configuración sin recompilar el código,
- desplegar la misma aplicación en distintos entornos,
- verificar la integridad del entorno antes de producción,
- y limitar la exposición de secretos.

### 9.7. Monitorización en producción y continuidad del servicio

No basta con desplegar la aplicación: también hay que garantizar que pueda operar y responder ante fallos.

El despliegue a producción debe incluir:

- métricas de disponibilidad, latencia, tráfico y errores,
- logs con correlación y trazabilidad,
- dashboards de operación para servicios críticos,
- alertas por degradación o caídas,
- procedimientos de rollback y recuperación,
- revisión periódica de métricas e incidencias,
- y análisis de causa raíz ante incidentes.

La continuidad del servicio exige definir, al menos:

- cómo se recupera la aplicación si un contenedor falla,
- cómo se reintenta una operación fallida y cuándo se desactiva,
- cómo se gestionan backups y restauraciones,
- cómo se confirma que el servicio sigue saludable tras un despliegue,
- y quién es responsable de responder a alertas y de aprobar la recuperación.

---

# 10. Preparación para producción

Antes de publicar, realizar una revisión formal de preparación para producción.

### Checklist

- [ ] Requisitos funcionales validados.
- [ ] Requisitos no funcionales validados.
- [ ] Arquitectura documentada.
- [ ] Código revisado.
- [ ] Unit Tests ejecutados.
- [ ] Integration Tests ejecutados.
- [ ] E2E ejecutados.
- [ ] Cobertura revisada.
- [ ] Modelo de amenazas y registro de riesgos revisados.
- [ ] Análisis de seguridad completado.
- [ ] Escaneo de código, secretos, dependencias y configuración ejecutado.
- [ ] Vulnerabilidades críticas y altas corregidas o aceptadas mediante una excepción formal vigente.
- [ ] SBOM y procedencia del artefacto revisados cuando corresponda.
- [ ] Logs implementados.
- [ ] Métricas implementadas.
- [ ] Trazabilidad implementada.
- [ ] Dashboards preparados.
- [ ] Alertas configuradas.
- [ ] Auditoría implementada cuando corresponda.
- [ ] Gestión de secretos validada.
- [ ] Backups configurados y probados.
- [ ] Migraciones revisadas.
- [ ] Configuración de producción validada.
- [ ] Pruebas de rendimiento realizadas cuando corresponda.
- [ ] Procedimiento de rollback probado.
- [ ] Documentación actualizada.
- [ ] Responsables de soporte definidos.

---

# 11. Operación y mantenimiento

El trabajo no termina cuando la aplicación está en producción.

Hay que establecer un proceso de operación continua.

### Actividades

- Monitorización continua.
- Revisión de logs.
- Seguimiento de métricas.
- Gestión de alertas.
- Resolución de incidencias.
- Análisis de causa raíz (RCA).
- Actualización de dependencias.
- Parches de seguridad.
- Seguimiento de vulnerabilidades y avisos de seguridad.
- Revisión periódica de accesos y permisos.
- Gestión de deuda técnica.
- Revisión de rendimiento.
- Verificación de backups y restauraciones.
- Ejercicios de respuesta a incidentes cuando corresponda.
- Control de costes de infraestructura.

### Gestión de incidencias

Cada incidencia relevante debe documentar:

- Identificador.
- Fecha y hora.
- Impacto.
- Descripción.
- Servicio afectado.
- Causa raíz.
- Solución aplicada.
- Medidas preventivas.

---

# 12. Documentación obligatoria

Cada proyecto debe mantener actualizada la siguiente documentación:

1. Requisitos funcionales.
2. Requisitos no funcionales.
3. Arquitectura.
4. Modelo de datos.
5. Documentación de APIs.
6. Decisiones arquitectónicas (ADRs).
7. Instrucciones de instalación y ejecución.
8. Configuración de entornos.
9. Estrategia de testing.
10. Estándar de logging y observabilidad.
11. Procedimientos de despliegue.
12. Procedimientos de rollback.
13. Manual de operación.
14. Gestión de incidencias.

La documentación debe actualizarse con cada cambio relevante.

---

# 13. Definition of Done (DoD)

Una funcionalidad no se considera terminada simplemente porque funcione en el entorno de desarrollo.

Debe cumplir todos los criterios aplicables:

- Requisitos implementados.
- Criterios de aceptación cumplidos.
- Código revisado.
- Tests unitarios implementados.
- Tests de integración implementados cuando corresponda.
- Tests E2E actualizados cuando corresponda.
- Todos los controles de CI superados.
- Gestión de errores implementada.
- Logs adecuados.
- Trazabilidad implementada cuando corresponda.
- Seguridad revisada.
- Documentación actualizada.
- Cambios integrados en el repositorio.
- Validación funcional completada.

---

# 14. Principios fundamentales del desarrollo con IA

1. La IA ayuda a desarrollar, pero no sustituye la responsabilidad técnica del desarrollador.
2. No desarrollar sin requisitos claros.
3. No implementar sin una arquitectura definida.
4. Desarrollar en pequeñas funcionalidades independientes.
5. Generar tests junto con el código.
6. No aceptar código que no haya sido revisado.
7. No confiar exclusivamente en los tests generados por la misma IA que genera el código.
8. Mantener separación entre lógica de negocio e infraestructura.
9. Diseñar para facilitar el diagnóstico de errores.
10. Implementar observabilidad desde el principio.
11. Incorporar seguridad desde el diseño.
12. Automatizar los controles de calidad.
13. Mantener documentación actualizada.
14. No desplegar sin validaciones.
15. Tener siempre una estrategia de recuperación.

**Principio final:** una aplicación no está terminada cuando el código está escrito; está terminada cuando cumple los requisitos, ha sido validada, es segura, se puede desplegar y se puede operar correctamente en producción.

---

# Anexo A. Notas de aplicación

Este anexo recoge, de forma resumida, criterios prácticos ya desarrollados en los capítulos anteriores.

### A.1. Política de testing

No se exige un 100 % de cobertura, porque puede generar tests de poco valor. Objetivos iniciales por tipo de test:

| Tipo de test | Objetivo |
|---|---|
| Unit Tests | Lógica de negocio |
| Integration Tests | Integraciones y persistencia |
| E2E | Flujos críticos |
| Security Tests | Vulnerabilidades |
| Performance Tests | Operaciones críticas |

Como referencia, 80 % de cobertura global, con mayor exigencia en la lógica crítica (ver §5.5).

### A.2. Ejemplo de log estructurado

```json
{
  "timestamp": "2026-11-12T09:30:00Z",
  "level": "INFO",
  "service": "order-service",
  "environment": "production",
  "version": "1.2.0",
  "message": "Order created successfully",
  "operation": "create_order",
  "correlation_id": "abc-123",
  "trace_id": "trace-456",
  "duration_ms": 125
}
```

Permite buscar todos los eventos de una misma operación y reconstruir lo sucedido (ver §6.1).

### A.3. Contenido mínimo del fichero de instrucciones para la IA

Cada proyecto tiene un `AGENTS.md` (o equivalente) que contiene:

- Arquitectura y estructura del proyecto.
- Tecnologías permitidas.
- Convenciones de código.
- Reglas de seguridad.
- Cómo implementar logs.
- Cómo implementar trazabilidad.
- Cómo escribir tests.
- Cómo ejecutar el proyecto.
- Qué comprobaciones deben realizarse antes de dar una tarea por terminada.

Así no es necesario repetir las mismas reglas a la IA en cada conversación.

### A.4. Puertas de calidad (Quality Gates)

Secuencia de control de un cambio:

1. Desarrollo con IA.
2. Build, linter y análisis estático.
3. Unit e Integration Tests.
4. Security y Dependency Scanning.
5. Code Review y E2E.
6. Quality Gate: código aprobado.
7. Staging → Producción.
8. Monitorización, alertas y trazabilidad.

### A.5. Documentos complementarios

Este estándar se complementa con el `PLAYBOOK_DESARROLLO_CON_IA.md` (cómo trabajar con la IA en cada fase) y la `CHECKLIST_PREPARACION_PRODUCCION.md` (checklist obligatoria antes de cualquier despliegue).
