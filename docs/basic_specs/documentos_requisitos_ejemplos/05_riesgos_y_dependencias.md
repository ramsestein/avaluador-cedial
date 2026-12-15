# Identificación de riesgos y dependencias

## Proyecto
Sistema de reservas de citas para una clínica odontológica.

## Objetivo
Identificar los riesgos del proyecto y sus dependencias, con responsable y tratamiento definidos, para reducir su impacto sobre el desarrollo, la operación y la disponibilidad del sistema (Estándar §7.1: el registro de riesgos debe tener impacto, probabilidad, responsable, tratamiento y fecha de revisión).

## 1. Registro de riesgos

| ID | Riesgo | Tipo | Impacto | Probabilidad | Responsable | Tratamiento | Revisión |
|---|---|---|---|---|---|---|---|
| R-001 | Caída del sistema por fallo de la plataforma | Operativo | Alto | Media | Responsable de operación | Monitorización, alertas y procedimiento de recuperación | Mensual |
| R-002 | Pérdida o corrupción de datos | Técnico | Alto | Baja | Responsable técnico | Backups automáticos y pruebas de restauración (RNF-008) | Trimestral |
| R-003 | Doble reserva por peticiones simultáneas | Funcional | Alto | Media | Responsable técnico | Restricción única en base de datos + transacción (RN-003, CA-003) | En cada release |
| R-004 | Exposición de datos personales o de salud | Legal / seguridad | Alto | Media | Responsable de seguridad | Cifrado, autenticación robusta, auditoría y control de acceso (RNF-009) | Trimestral |
| R-005 | Baja adopción por los pacientes | Funcional | Medio | Media | Responsable funcional | Pruebas de usabilidad y comunicación (RNF-004) | Tras piloto |
| R-006 | Fallo en el envío de recordatorios | Técnico | Medio | Media | Responsable técnico | Reintentos, monitorización y alerta (CA-012) | Mensual |
| R-007 | Dependencia de proveedores externos (hosting, correo) | Operativo | Medio | Media | Responsable de operación | Contratos claros, alternativas documentadas y revisión periódica | Anual |

## 2. Dependencias

| ID | Dependencia | Tipo | Impacto si falla | Riesgo asociado |
|---|---|---|---|---|
| INT-001 | Servicio de autenticación | Interna | No se puede acceder al sistema | R-004 |
| INT-002 | Servicio de correo | Externa | No se envían recordatorios | R-006 |
| INT-003 | Base de datos | Interna | Sistema no operativo | R-001, R-002 |
| INT-004 | Agenda de profesionales | Interna | Disponibilidad incorrecta | R-003 |
| INT-005 | Hosting / infraestructura | Externa | Sistema no disponible | R-001, R-007 |
| INT-006 | Herramientas de monitorización | Externa | Incidentes no detectados | R-001 |
| — | Validación por negocio / clínica | Organizativa | Requisitos sin confirmar | R-005 |

## 3. Observación
Cada riesgo tiene un responsable nominal en el proyecto real (aquí se indica el rol). Los riesgos de seguridad aceptados sin mitigar completamente requieren una excepción formal con fecha de caducidad (Estándar §7.1; Checklist §14).
