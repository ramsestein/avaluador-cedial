# Política de auditoría

## Descripción
La política de auditoría define cómo se registran, revisan y conservan los eventos relevantes del sistema para asegurar trazabilidad, cumplimiento normativo y protección de los activos digitales. La auditoría es esencial en sistemas con datos sensibles, procesos críticos o requisitos regulatorios.

## Objetivos

- Mantener evidencia de acciones relevantes realizadas por usuarios o sistemas.
- Garantizar la trazabilidad de cambios críticos.
- Apoyar la investigación de incidentes, fraude o errores.
- Cumplir requisitos legales, regulatorios y de seguridad.
- Proteger la integridad de los registros de auditoría.

## Qué debe registrarse

- Acciones de usuarios con permisos elevados.
- Cambios críticos de configuración.
- Creación, modificación o eliminación de registros sensibles.
- Acceso a datos personales o confidenciales.
- Inicio y fin de procesos de negocio relevantes.
- Cambios en roles, permisos, credenciales y políticas de seguridad.
- Integraciones con servicios externos.
- Fallos de seguridad o actividades sospechosas.

## Campos recomendados

Cada evento de auditoría debe incluir, como mínimo:

- timestamp
- user_id o principal que realiza la acción
- action: acción ejecutada
- resource: recurso afectado
- result: éxito o fallo
- ip_address o origen de la petición
- actor_type: usuario, servicio o proceso
- old_value y new_value cuando aplique
- correlation_id o trace_id

## Reglas de auditoría

- Los registros deben ser inmutables o difíciles de modificar.
- Deben conservarse durante el periodo requerido por la normativa o la política interna.
- No se deben eliminar registros de auditoría sin autorización expresa.
- Se debe restringir el acceso a los logs de auditoría a usuarios autorizados.
- El registro debe ser independiente del logging técnico usual para evitar pérdida de evidencia.
- Cualquier cambio crítico debe quedar asociado al responsable y al momento en que ocurrió.

## Ejemplo de evento de auditoría

```text
2026-11-14T18:35:00Z user_id=12 actor_type=user action="cambiar_estado_cita" resource="Cita 455" result="success" old_value="programada" new_value="cancelada" trace_id=9f4a2e1c-3c2a-44a5-b2d9-4dfb81f846cb
```

## Recomendaciones

- Usar un almacenamiento seguro para auditoría.
- Definir una política de retención según la sensibilidad de los datos.
- Revisar los registros periódicamente para detectar actividades sospechosas.
- Separar auditoría funcional y auditoría de seguridad cuando sea necesario.
- Integrar alertas para actividades críticas o inusuales.

## Objetivo
Garantizar trazabilidad, responsabilidad y cumplimiento, reforzando la seguridad del sistema y la confianza operativa del negocio.
