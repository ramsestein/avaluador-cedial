# Ejemplo de evidencias de entrega

## Objetivo

Mostrar un ejemplo mínimo de evidencia que acompaña a una entrega técnica antes de producción. Cada afirmación de la entrega debe estar respaldada por una evidencia localizable: una afirmación sin evidencia no cuenta (Estándar §4.9; Checklist §16).

## Contenido sugerido

- resumen de la entrega,
- requisitos cumplidos,
- entregables generados,
- pruebas ejecutadas,
- cobertura y resultados,
- riesgos detectados y mitigados,
- observabilidad implementada,
- validación de despliegue,
- aprobación del responsable.

## Ejemplo de evidencia de entrega

### Resumen de la entrega

| Campo | Valor |
|---|---|
| Funcionalidad | Gestión de citas: alta de pacientes, programación, validación de horario y notificaciones básicas |
| Versión | 1.4.2 |
| Commit / tag | `v1.4.2` (`a3f9c1e`) |
| Entorno validado | Staging |
| Fecha | 2026-11-14 |

### Requisitos cumplidos

| Requisito | Criterios | Evidencia |
|---|---|---|
| RF-001 Registro de pacientes | CA-007, CA-008 | `tests/integration/test_registro.py` — ejecución de CI `<enlace>` |
| RF-003 Reserva de citas | CA-002, CA-003, CA-006 | `tests/e2e/reserva.spec.ts` + `tests/integration/test_reservas.py` — `<enlace>` |
| RF-005 Verificación de disponibilidad | CA-001 | `tests/e2e/reserva.spec.ts` — `<enlace>` |
| RF-006 Recordatorios | CA-012 | `tests/integration/test_recordatorios.py` — `<enlace>` |

### Entregables asociados

| Entregable | Ubicación |
|---|---|
| Requisitos y criterios de aceptación | `docs/RESUMEN_PROYECTO.md` (v1.2) |
| Arquitectura y modelo de datos | `docs/specs/arquitectura.md`, `docs/generada/modelo_datos.md` |
| Contratos de API | `docs/generada/api/openapi.yaml` |
| Docker y despliegue | `infra/`, `docs/generada/despliegue.md` |

### Validación realizada

| Control | Resultado | Evidencia |
|---|---|---|
| Pruebas unitarias | 42/42 superadas | Informe de tests de CI `<enlace>` |
| Pruebas de integración | 16/16 superadas | Informe de tests de CI `<enlace>` |
| E2E del flujo principal | Superado | Informe de Playwright `<enlace>` |
| Cobertura | 89,9 % global; 93 % en lógica de reservas | Informe de cobertura `<enlace>` |
| Análisis estático | 0 hallazgos críticos o altos | Informe de SonarQube `<enlace>` |
| Escaneo de dependencias y secretos | 0 críticos o altos | Informe de Trivy / secret scanning `<enlace>` |
| Health checks en staging | Correctos | Log de despliegue en staging `<enlace>` |
| Logs y métricas disponibles | Verificados | Captura del dashboard de staging `<enlace>` |

### Riesgos y mitigación

| Riesgo | Mitigación | Evidencia |
|---|---|---|
| R-003 Doble reserva | Restricción única + transacción | `CA-003` superado en integración `<enlace>` |
| R-006 Fallo de notificaciones | Cola y reintento | `CA-012` superado `<enlace>` |
| R-004 Exposición de datos | Enmascarado en logs y control de acceso por rol | Revisión de seguridad `docs/auditorias/T-F07-07.md` |

### Limitaciones conocidas
- No se ha realizado prueba de carga; RNF-007 queda en PENDING para la siguiente release.

### Aprobación final

| Rol | Nombre | Fecha | Decisión |
|---|---|---|---|
| Responsable técnico | | | APPROVED / REJECTED / CONDITIONAL |

La entrega queda aprobada solo tras revisar las evidencias enlazadas, completar la validación funcional y comprobar la preparación para producción con la checklist.
