# Catálogo de métricas

## Descripción
El catálogo de métricas define qué indicadores se van a recoger, cómo se interpretan y qué umbrales sirven para determinar el estado del sistema. Las métricas son esenciales para monitorizar rendimiento, disponibilidad, salud del servicio y comportamiento funcional del negocio.

## Objetivos

- Medir la salud del sistema en tiempo real.
- Detectar cuellos de botella y degradación del rendimiento.
- Identificar fallos antes de que impacten a los usuarios.
- Proporcionar indicadores del negocio y de la infraestructura.
- Mantener consistencia y trazabilidad entre servicios.

## Tipos de métricas

### Técnicas
Se usan para observar infraestructura y comportamiento operativo del sistema.

- Requests por segundo.
- Tasa de errores.
- Latencia de peticiones.
- Uso de CPU y memoria.
- Conexiones abiertas a base de datos.
- Disponibilidad del servicio.
- Volumen de colas y mensajes pendientes.

### De negocio
Se usan para medir la evolución funcional del producto.

- Número de reservas creadas.
- Citas canceladas.
- Usuarios activos.
- Tasa de conversión.
- Tiempo medio de procesamiento de una operación.

## Ejemplo de catálogo

| Métrica | Tipo | Descripción | Umbral recomendado |
|---|---|---|---|
| api.requests.total | Counter | Número total de peticiones recibidas | N/A |
| api.latency.p95 | Histogram | Latencia del percentil 95 de las peticiones | < 500 ms |
| api.error.rate | Gauge | Porcentaje de peticiones fallidas | < 1% |
| db.connections.active | Gauge | Número de conexiones activas a la base de datos | < 80 |
| cpu.usage.percent | Gauge | Uso de CPU del servicio | < 80% |
| memory.usage.percent | Gauge | Uso de memoria del servicio | < 80% |
| citas.creadas.total | Counter | Total de citas creadas | N/A |
| citas.canceladas.total | Counter | Total de citas canceladas | N/A |
| usuarios.activos | Gauge | Usuarios activos por periodo | N/A |

## Recomendaciones

- Definir métricas con nombres claros y consistentes.
- Separar indicadores técnicos y de negocio.
- Usar etiquetas o dimensiones cuando sea necesario (servicio, entorno, región, versión, etc.).
- Evitar métricas redundantes o difíciles de interpretar.
- Establecer alertas con umbrales realistas y útiles.
- Mantener un catálogo actualizado conforme evoluciona la aplicación.

## Observación
Un catálogo de métricas bien definido permite al equipo tomar decisiones basadas en datos, detectar incidentes con rapidez y mantener la plataforma estable en producción.
