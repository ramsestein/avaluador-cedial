# Documento de requisitos funcionales

## Proyecto
Sistema de reservas de citas para una clínica odontológica.

## Objetivo
Permitir a los pacientes agendar citas, consultar disponibilidad, recibir recordatorios y gestionar su información de forma segura y eficiente.

## Alcance
Este documento recoge las funcionalidades que debe ofrecer el sistema. Cada requisito funcional está asociado a un comportamiento observable y enlazado con sus criterios de aceptación (ver `04_criterios_de_aceptacion.md`).

Formato conforme al Estándar §1.2 y al bloque 5 de `docs/RESUMEN_PROYECTO.md`: identificador único, descripción, actor, condiciones de entrada, resultado esperado, reglas de negocio, casos alternativos, gestión de errores, criterios de aceptación, prioridad y criticidad. Los RF críticos definen la lógica crítica (cobertura ≥ 90 %) y los flujos que requieren E2E.

## Actores
- **USR-001 Paciente:** persona que reserva y gestiona sus citas.
- **USR-002 Profesional:** odontólogo con agenda en el sistema.
- **USR-003 Administrador:** personal de la clínica que gestiona profesionales y horarios.
- **USR-004 Sistema:** cuenta técnica del proceso de notificaciones.

## Requisitos funcionales

| ID | Descripción | Actor | Entrada / precondición | Resultado esperado | Reglas de negocio | Casos alternativos y errores | Criterios | Prioridad | Crítico |
|---|---|---|---|---|---|---|---|---|---|
| RF-001 | Registro de pacientes | USR-001 | Nombre, apellidos, correo, teléfono y contraseña | Cuenta creada y pendiente de verificación de correo | RN-001 (correo único) | Correo ya registrado → mensaje genérico sin revelar si existe; datos inválidos → error por campo | CA-007, CA-008 | Must | No |
| RF-002 | Inicio de sesión | USR-001 | Correo y contraseña de una cuenta verificada | Sesión iniciada | RN-002 (bloqueo tras 5 intentos fallidos en 15 min) | Credenciales incorrectas → mensaje controlado; cuenta bloqueada → aviso y tiempo de espera | CA-009, CA-010 | Must | Sí |
| RF-003 | Reserva de citas | USR-001 | Sesión iniciada; profesional y hueco disponibles | Cita creada en estado `programada` | RN-003 (un hueco = una cita) | Hueco ocupado al confirmar → error y no se registra | CA-002, CA-003, CA-006 | Must | Sí |
| RF-004 | Cancelación de citas | USR-001 | Cita propia en estado `programada` | Cita en estado `cancelada` y hueco liberado | RN-004 (antelación mínima de 24 h) | Menos de 24 h → cancelación rechazada con mensaje | CA-011 | Must | No |
| RF-005 | Verificación de disponibilidad | USR-001 | Profesional seleccionado | Solo se muestran huecos libres | RN-003 | Sin huecos → mensaje "sin disponibilidad" | CA-001 | Must | Sí |
| RF-006 | Recordatorios por correo | USR-004 | Cita `programada` | Correo enviado 24 h antes | RN-005 (solo citas no canceladas) | Fallo del servicio de correo → reintento (máx. 3) y registro del error | CA-012 | Should | No |
| RF-007 | Historial de citas | USR-001 | Sesión iniciada | Lista de citas pasadas y futuras del paciente | Solo citas propias | Sin citas → lista vacía con mensaje | CA-005 | Should | No |
| RF-008 | Perfil del paciente | USR-001 | Sesión iniciada | Datos de contacto actualizados | Correo nuevo requiere reverificación | Datos inválidos → error por campo | CA-013 | Should | No |
| RF-009 | Consulta de profesionales | USR-001 | — | Lista de profesionales con especialidad y horario | Solo profesionales activos | Sin profesionales → mensaje | CA-014 | Could | No |
| RF-010 | Confirmación de reserva | USR-001 | Reserva completada (RF-003) | Mensaje de confirmación y evento registrado | — | Fallo al registrar el evento → la reserva no se confirma (transacción) | CA-004 | Must | Sí |

## Reglas de negocio

| ID | Regla |
|---|---|
| RN-001 | El correo electrónico es único por paciente. |
| RN-002 | Tras 5 intentos fallidos de inicio de sesión en 15 minutos, la cuenta se bloquea temporalmente 15 minutos. |
| RN-003 | Un hueco de agenda solo puede tener una cita activa. |
| RN-004 | Una cita solo puede cancelarse con al menos 24 horas de antelación. |
| RN-005 | Los recordatorios solo se envían para citas en estado `programada`. |

## Observaciones
Los criterios de aceptación de cada requisito están en `04_criterios_de_aceptacion.md`. Cada criterio cita el RF que verifica, de modo que la trazabilidad requisito → criterio → test es comprobable.
