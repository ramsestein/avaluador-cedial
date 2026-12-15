# Estándar de logging

## Descripción
El logging estándar define cómo y en qué formato se registran los eventos del sistema para facilitar la observabilidad, la depuración, la auditoría y la resolución de incidencias. Un estándar claro permite que todos los servicios generen trazas homogéneas y que un equipo pueda analizar rápidamente fallos, patrones de uso o anomalías operativas.

## Objetivos

- Mantener trazabilidad de eventos relevantes del sistema.
- Facilitar la detección y resolución de errores.
- Reducir el tiempo de diagnóstico de incidentes.
- Garantizar que los logs sean útiles para auditoría y análisis.
- Evitar la exposición de datos sensibles.

## Reglas generales

- Todo registro debe incluir timestamp, nivel, servicio y mensaje. 
- Debe incluir un identificador de correlación (`correlation_id`) cuando la operación lo requiera.
- El formato debe ser uniforme en todos los servicios.
- Los logs deben ser comprensibles por personas distintas del autor original.
- No se deben registrar contraseñas, tokens, claves API ni datos personales sensibles.
- Los errores técnicos deben separarse claramente de los eventos de negocio.
- Los logs de diagnóstico deben tener un nivel adecuado, según su criticidad.

## Niveles de logging

- DEBUG: información detallada útil para desarrollo y diagnóstico.
- INFO: eventos normales, inicializaciones y operaciones relevantes.
- WARN: condiciones anómalas, pero sin interrupción funcional.
- ERROR: errores que afectan a una operación o a una funcionalidad concreta.
- FATAL: fallos críticos que pueden comprometer el funcionamiento del sistema.

## Campos recomendados

Cada evento debe incluir, cuando corresponda:

- timestamp: fecha y hora en UTC.
- level: nivel del evento.
- service: nombre del servicio o componente.
- environment: entorno (dev, test, staging, prod).
- version: versión desplegada.
- message: descripción del evento.
- correlation_id: identificador de la operación o petición.
- trace_id: identificador de trazabilidad distribuida.
- user_id: identificador del usuario si es necesario y permitido.
- operation: operación realizada.
- duration_ms: duración de la operación, si aplica.
- error_code: código del error, si procede.

## Qué se debe registrar

- Inicio y finalización de procesos relevantes.
- Validación de peticiones y errores de entrada.
- Fallos de autenticación o autorización.
- Errores de conexión con bases de datos o APIs externas.
- Respuestas de servicios dependientes.
- Cambios de estado relevantes del negocio.
- Cierres anómalos, timeouts o reintentos.
- Operaciones críticas de negocio, como reserva, pago o cancelación.

## Qué NO se debe registrar

- Contraseñas.
- Tokens JWT u otros secretos.
- Claves API.
- Datos bancarios completos.
- Información personal sensible innecesaria.
- Cuerpos de peticiones con contenido confidencial.
- PII no necesaria para diagnóstico.

## Formato recomendado

Se recomienda un formato estructurado, preferiblemente JSON, para facilitar la búsqueda y análisis automatizado.

```json
{
  "timestamp": "2026-11-14T18:25:30Z",
  "level": "INFO",
  "service": "api-reservas",
  "environment": "prod",
  "version": "1.4.2",
  "correlation_id": "abc123",
  "trace_id": "9f4a2e1c-3c2a-44a5-b2d9-4dfb81f846cb",
  "user_id": 45,
  "operation": "crear_cita",
  "message": "Cita creada correctamente"
}
```

## Ejemplo de log en texto plano

```text
2026-11-14T18:25:30Z INFO api-reservas environment=prod version=1.4.2 correlation_id=abc123 trace_id=9f4a2e1c-3c2a-44a5-b2d9-4dfb81f846cb user_id=45 operation=crear_cita message="Cita creada correctamente"
```

## Reglas de calidad

- Mantener la misma estructura en todos los servicios.
- Evitar mensajes ambiguos o genéricos como “algo falló”.
- Incluir contexto suficiente para diagnosticar el problema.
- Definir una política de retención de logs según el entorno y la normativa aplicable.
- Revisar los registros para detectar eventos repetitivos o patrones de error.

## Objetivo
Mejorar la trazabilidad operativa, reducir el tiempo de resolución de incidentes y garantizar que la solución sea auditable, mantenible y segura.
