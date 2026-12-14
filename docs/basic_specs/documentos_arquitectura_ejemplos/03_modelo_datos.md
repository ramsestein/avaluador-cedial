# Modelo de datos

## Objetivo

Definir las entidades, relaciones y reglas de persistencia que soportan la solución.


## Descripción
El modelo de datos define las entidades, atributos y relaciones que soportan la solución.

## Entidades principales

### Usuario
- idUsuario: int
- nombre: string
- apellido: string
- correo: string
- telefono: string
- passwordHash: string (derivación adaptativa, p. ej. Argon2id; nunca la contraseña en claro)
- tipoUsuario: enum (paciente, doctor, administrador)

### Profesional
- idProfesional: int
- nombre: string
- especialidad: string
- horarioTrabajo: string

### Paciente
- idPaciente: int
- idUsuario: int
- fechaNacimiento: date
- historialMedico: text (dato de salud, categoría especial RGPD: cifrado en reposo y acceso restringido por rol)

### Cita
- idCita: int
- idPaciente: int
- idProfesional: int
- fecha: date
- hora: time
- estado: enum (programada, completada, cancelada)
- restricción única: (idProfesional, fecha, hora) para citas no canceladas (RN-003)

### Recordatorio
- idRecordatorio: int
- idCita: int
- tipo: enum (correo, sms)
- fechaEnvio: datetime
- enviado: boolean

## Relación sugerida
- Un usuario puede ser paciente, profesional o administrador.
- Un paciente puede tener muchas citas.
- Un profesional puede atender muchas citas.
- Una cita puede generar varios recordatorios.

## Observación
El modelo de datos es esencial para definir la integridad y la estructura de la información del sistema.
