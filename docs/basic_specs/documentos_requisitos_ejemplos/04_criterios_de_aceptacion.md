# Criterios de aceptación

## Objetivo
Definir las condiciones verificables que permiten comprobar que cada requisito funcional está implementado correctamente. Cada criterio cita el RF que verifica y el tipo de prueba con que se comprobará.

## Ejemplo desarrollado: HU-004 Reservar cita (RF-003, RF-005, RF-010)

| ID | RF | Dado… | Cuando… | Entonces… | Verificación |
|---|---|---|---|---|---|
| CA-001 | RF-005 | el paciente ha iniciado sesión y ha elegido un profesional | accede a la pantalla de reservas | ve solo los horarios libres de ese profesional | E2E |
| CA-002 | RF-003 | hay un horario libre | el paciente lo selecciona | el sistema permite continuar con la reserva | E2E |
| CA-003 | RF-003 | otro paciente ha ocupado el horario un instante antes | el paciente confirma la reserva | se muestra un error y no se registra la cita | Integración (concurrencia) |
| CA-004 | RF-010 | el horario sigue libre | el paciente confirma la reserva | la cita se guarda, se muestra confirmación y se registra el evento | Integración + E2E |
| CA-005 | RF-007 | la reserva se ha completado | el paciente abre su historial | la cita aparece como `programada` | E2E |
| CA-006 | RF-003 | el horario no está disponible | el paciente intenta reservarlo | ve un mensaje claro y puede elegir otro horario sin perder lo introducido | E2E |

## Resto de criterios del ejemplo

| ID | RF | Criterio resumido | Verificación |
|---|---|---|---|
| CA-007 | RF-001 | Con datos válidos se crea la cuenta pendiente de verificación | Integración |
| CA-008 | RF-001 | Con un correo ya registrado la respuesta no revela si existe | Integración |
| CA-009 | RF-002 | Con credenciales incorrectas se devuelve un mensaje controlado | Integración + E2E |
| CA-010 | RF-002 | Tras 5 intentos fallidos en 15 min la cuenta queda bloqueada 15 min | Unit + Integración |
| CA-011 | RF-004 | Una cancelación con menos de 24 h de antelación se rechaza | Unit |
| CA-012 | RF-006 | Se envía un recordatorio 24 h antes; si falla el correo se reintenta hasta 3 veces | Integración |
| CA-013 | RF-008 | Un cambio de correo exige reverificación | Integración |
| CA-014 | RF-009 | Solo se listan profesionales activos | Integración |

## Observación
Un requisito está terminado cuando todos sus criterios están verificados con la prueba indicada y el resultado está registrado como evidencia.
