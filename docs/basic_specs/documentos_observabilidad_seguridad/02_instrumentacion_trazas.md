# Instrumentación de trazas

## Descripción
La instrumentación de trazas permite seguir una operación completa a través de distintos servicios, componentes, APIs y procesos internos. Su objetivo es ofrecer visibilidad del flujo real de ejecución para detectar cuellos de botella, fallos, latencias y puntos de degradación del sistema.

## Objetivo

- Identificar la ruta exacta de una petición o proceso.
- Diagnosticar fallos en sistemas distribuidos.
- Medir tiempos en cada etapa de la ejecución.
- Mejorar la resolución de incidencias y la observabilidad del sistema.
- Aumentar la trazabilidad operativa entre servicios.

## Conceptos clave

### Trace ID
Identificador único de una operación o flujo completo.

### Span ID
Identificador de un paso concreto dentro de la traza.

### Correlation ID
Identificador utilizado para agrupar eventos asociados a una operación de negocio o a una petición que atraviesa varios componentes.

### Parent/Child span
Relación entre un paso principal y sus suboperaciones, útil para representar jerarquías dentro de una ejecución.

## ¿Qué debe instrumentarse?

- Llamadas HTTP entrantes y salientes.
- Acceso a base de datos.
- Consumo de colas o mensajería.
- Operaciones de negocio críticas.
- Integraciones con servicios externos.
- Tiempos de ejecución y errores relevantes.

## Ejemplo de trazado de una reserva

```text
trace_id: 9f4a2e1c-3c2a-44a5-b2d9-4dfb81f846cb
root_span_id: a1dd12e3
api: POST /api/citas
service: api-reservas
start: 2026-11-14T18:30:00Z
end: 2026-11-14T18:30:02Z
duration_ms: 2000
status: success
steps:
  - validar paciente
  - consultar disponibilidad
  - crear cita
  - enviar recordatorio
```

## Ejemplo distribuido

```text
trace_id: 9f4a2e1c-3c2a-44a5-b2d9-4dfb81f846cb
service: api-reservas
span_id: a1dd12e3
operation: crear_cita
status: success

trace_id: 9f4a2e1c-3c2a-44a5-b2d9-4dfb81f846cb
service: servicio-citas
span_id: b4ef75a1
operation: guardar_cita
status: success

trace_id: 9f4a2e1c-3c2a-44a5-b2d9-4dfb81f846cb
service: servicio-notificaciones
span_id: c7da92ff
operation: enviar_recordatorio
status: success
```

## Beneficios

- Identificación rápida de cuellos de botella.
- Diagnóstico preciso de fallos distribuidos.
- Análisis de latencias por componente.
- Mejora del monitoreo y la resolución de incidencias.
- Reducción del tiempo necesario para entender una operación compleja.

## Recomendaciones prácticas

- Usar un estándar común para trace_id, span_id y correlation_id.
- Propagar el contexto de trazabilidad entre servicios.
- Registrar la duración y el resultado de cada paso relevante.
- Incluir atributos útiles como usuario, operación, recurso y estado.
- Usar herramientas de observabilidad para analizar la trazabilidad en conjunto.
- Recomendar OpenTelemetry como estándar de instrumentación.

## Objetivo
Rastrear una operación completa desde su origen hasta su finalización, permitiendo ver qué componentes han intervenido, cuánto ha tardado cada paso y dónde se ha producido una anomalía.
