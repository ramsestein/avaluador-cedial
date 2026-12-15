# Diseño funcional y prototipos

## Objetivo

Presentar el diseño funcional y los prototipos que guían la experiencia de usuario y la validación del sistema.


## Descripción
El diseño funcional define cómo se comportará la aplicación desde la perspectiva del usuario, mientras que los prototipos permiten visualizar la interfaz antes de implementar.

## Ejemplo de flujo funcional

### Caso de uso: reservar una cita
1. El paciente inicia sesión.
2. Selecciona la especialidad y profesional.
3. El sistema muestra los horarios disponibles.
4. El paciente elige una fecha y hora.
5. Confirma la reserva.
6. El sistema guarda la cita y muestra un mensaje de confirmación.
7. Se envía un recordatorio por correo.

## Prototipo de interfaz (esquema)

```text
+--------------------------------------+
| Clínica Dental                       |
| Login | Registro                     |
+--------------------------------------+
| Especialidad: Odontología           |
| Profesional: Dr. García             |
| Fecha: 10/12/2026                   |
| Horarios disponibles:               |
| 09:00 | 09:30 | 10:00 | 11:00       |
+--------------------------------------+
| [Confirmar cita]                    |
+--------------------------------------+
```

## Observación
Los prototipos ayudan a validar la experiencia del usuario antes del desarrollo y reducen cambios costosos durante la implementación.
