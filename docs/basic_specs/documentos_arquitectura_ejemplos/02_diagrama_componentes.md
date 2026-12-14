# Diagrama de componentes

## Objetivo

Describir los componentes del sistema, sus responsabilidades y las relaciones entre ellos.


## Descripción
El diagrama de componentes muestra los módulos del sistema y las relaciones entre ellos sin entrar en detalles de implementación física.

## Ejemplo

```text
+--------------------+
| Cliente Web        |
| (Pacientes)        |
+---------+----------+
          |
          v
+--------------------+
| UI de Reservas     |
| - Login            |
| - Agenda           |
| - Historial        |
+---------+----------+
          |
          v
+--------------------+
| Módulo citas       |
| - Crear cita       |
| - Cancelar cita    |
| - Consultar horario|
+---------+----------+
          |
          v
+--------------------+
| Módulo usuarios    |
| - Registro         |
| - Login            |
| - Perfil           |
+---------+----------+
          |
          v
+--------------------+
| Base de datos      |
| - Pacientes        |
| - Citas            |
| - Profesionales    |
+--------------------+
```

## Observación
Un diagrama de componentes permite visualizar cómo se descompone la funcionalidad y qué partes interactúan entre sí.
