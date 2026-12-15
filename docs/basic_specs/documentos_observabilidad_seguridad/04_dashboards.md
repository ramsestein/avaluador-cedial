# Dashboards

## Descripción
Los dashboards son pantallas de visualización que permiten ver el estado del sistema en tiempo real y detectar anomalías, tendencias y puntos de riesgo de forma rápida. Son una herramienta clave de observabilidad que ayuda a convertir datos en decisiones operativas.

## Objetivo

- Visualizar el estado de la infraestructura y la aplicación.
- Detectar degradación o disponibilidad reducida.
- Facilitar el diagnóstico de incidentes.
- Monitorear indicadores clave de negocio y tecnología.
- Proporcionar una vista común para el equipo de operación y desarrollo.

## Paneles recomendados

### Panel de infraestructura
- Uso de CPU
- Uso de memoria
- Conexiones activas a base de datos
- Número de procesos ejecutándose
- Disponibilidad del servicio
- Tasa de errores del sistema

### Panel de rendimiento
- Latencia media y p95
- Número de peticiones por minuto
- Tiempos de respuesta por endpoint
- Tasa de errores por servicio
- Cola de jobs o mensajes pendientes

### Panel de negocio
- Usuarios activos
- Número de reservas creadas
- Citas canceladas
- Procesos completados
- Conversión o actividad por módulo

## Ejemplo de dashboard

```text
Sistema de reservas - panel principal
-------------------------------------
Requests/min: 1,250
Error rate: 0.8%
Latency p95: 420 ms
Uptime: 99.95%
CPU usage: 62%
Memory usage: 71%
Citas creadas hoy: 134
```

## Semáforos de estado

- Verde: servicio estable y sin anomalías relevantes.
- Amarillo: degradación leve o riesgo operativo.
- Rojo: fallo crítico o pérdida funcional importante.

## Recomendaciones

- Mantener los dashboards centrados en indicadores clave.
- Evitar sobrecargar la vista con demasiadas métricas.
- Agrupar por servicio, entorno o región cuando sea necesario.
- Usar filtros para facilitar el diagnóstico.
- Documentar qué indica cada panel y qué umbrales activan alertas.

## Observación
Los dashboards permiten transformar logs y métricas en información accionable para operar mejor la aplicación y responder rápidamente antes de que el problema impacte a los usuarios.
