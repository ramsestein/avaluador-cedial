# Diagrama de arquitectura

## Objetivo

Mostrar la vista general de la arquitectura del sistema y cómo interactúan sus componentes principales.


## Descripción
El diagrama de arquitectura representa la estructura general del sistema y cómo interactúan sus principales componentes.

## Ejemplo de arquitectura para una clínica dental

- Frontend: aplicación web para pacientes, médicos y administradores.
- Backend: API REST única con módulos de autenticación, citas e historial (ver ADR-001).
- Base de datos: almacenamiento de pacientes, citas, profesionales y resultados.
- Servicios externos: envío de correo para notificaciones.
- Seguridad: proxy, autenticación, cifrado de datos y control de acceso.

## Diagrama conceptual

```text
[Usuario: paciente]
        |
        v
[Frontend Web / App]
        |
        v
[Backend (monolito modular)]
   |----------------------|
   |                      |
   v                      v
[Módulo citas]        [Módulo usuarios]
   |                      |
   v                      v
[Base de datos SQL]  [Worker de notificaciones]
   |
   v
[Reportes y auditoría]
```

## Observación
Este artefacto ayuda a entender cómo se organiza la solución y qué dependencias existen entre sus módulos.
