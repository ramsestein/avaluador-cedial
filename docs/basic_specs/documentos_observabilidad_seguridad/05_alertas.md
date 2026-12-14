# Alertas

## Descripción
Las alertas notifican a los responsables cuando ocurre una condición anormal o cuando una métrica supera un umbral crítico. Su objetivo es permitir una respuesta rápida para minimizar el impacto en los usuarios, la infraestructura o el negocio.

## Objetivos

- Detectar incidentes de forma temprana.
- Reducir tiempos de respuesta ante fallos.
- Coordinar la atención del equipo responsable.
- Facilitar la priorización de problemas en función de su criticidad.

## Tipos de alertas

### Alertas operativas
Se activan por anomalías técnicas del sistema.

- Error rate elevado.
- Latencia alta.
- Uso excesivo de CPU o memoria.
- Problemas de disponibilidad.
- Fallos de servicios dependientes.

### Alertas de negocio
Se activan por eventos relevantes del negocio.

- Caída del volumen de transacciones.
- Aumento anómalo de cancelaciones.
- Fallos en procesos clave.
- Disminución de usuarios activos.

## Ejemplo de alertas

| Condición | Nivel | Acción esperada |
|---|---|---|
| Error rate > 5% durante 5 minutos | Crítica | Notificar al equipo y abrir incidente |
| Latencia p95 > 1000 ms | Alta | Analizar servicio y escalar si persiste |
| Base de datos desconectada | Crítica | Ejecutar protocolo de recuperación |
| Uso de CPU > 90% durante 10 min | Media | Revisar consumo y ampliar recursos |
| Servicio sin respuesta durante 2 minutos | Crítica | Activar respuesta operativa y reintento |

## Recomendaciones

- Definir thresholds realistas y basados en historial real.
- Separar alertas por criticidad.
- Enrutar notificaciones a canales adecuados: correo, chat, PagerDuty, Slack, Teams, etc.
- Evitar alarmas duplicadas o ruido excesivo.
- Documentar la causa raíz y la respuesta a cada tipo de alerta.
- Incluir una acción clara asociada a cada notificación.

## Objetivo
Actuar con velocidad ante incidentes para reducir el impacto operativo y de negocio y mantener la plataforma estable.
