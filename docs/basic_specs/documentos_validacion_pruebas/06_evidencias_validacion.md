# Evidencias de validación

## Descripción
Las evidencias de validación son los artefactos que demuestran que el sistema fue probado y cumple con los requisitos. Una evidencia debe ser **localizable y reproducible**: indica el commit validado y dónde está el resultado original.

## Ejemplos de evidencias
- Reportes de pruebas automatizadas del pipeline de CI
- Informe de cobertura de código
- Resultados de análisis estático
- Logs de ejecución
- Capturas de pantalla de pruebas manuales o UAT
- Evidencia de despliegue en entorno de pruebas

## Ejemplo de evidencia

```text
Fecha: 2026-11-14
Proyecto: Sistema de gestión de clínica
Commit validado: a3f9c1e
Ejecución de CI: <enlace a la ejecución del pipeline>
Pruebas ejecutadas: 120
Pruebas exitosas: 118
Pruebas fallidas: 2  (tests/integration/test_reservas.py::test_doble_reserva, ...::test_cancelacion_24h)
Cobertura: 89.9 %  (informe: <enlace al artefacto de cobertura>)
Análisis estático: 0 errores críticos  (informe: <enlace>)
Resultado: REJECTED — 2 tests obligatorios fallidos (bloqueante según Checklist §5.1 y §14)
Acción: corregir los defectos, volver a ejecutar el pipeline y generar una nueva evidencia
```

## Regla
Un test obligatorio fallido bloquea la aprobación aunque el resto de indicadores sea bueno. No se aprueba una release con controles obligatorios en FAIL o PENDING.

## Objetivo
Dejar trazabilidad del proceso de validación para auditoría y entrega del sistema.
