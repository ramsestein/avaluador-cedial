# PRODUCTION READINESS CHECKLIST
## Lista de comprobación y autorización de despliegue a producción

**Versión:** 1.0  
**Aplicación:** Todos los proyectos  
## Objetivo

Impedir despliegues a producción que no cumplan los requisitos mínimos de calidad, seguridad, estabilidad y operabilidad.

Este documento exige que la monitorización quede implementada antes de publicar: logs útiles, métricas de disponibilidad y rendimiento, trazabilidad de errores y alertas con responsables definidos. Además, la producción se ejecutará en contenedores Docker con imágenes reproducibles, health checks, gestión de variables de entorno, validación previa y procedimiento de recuperación claro.

---

# 1. Objetivo y funcionamiento

Esta checklist debe completarse antes de cada primera publicación en producción y antes de despliegues posteriores cuando los cambios puedan afectar a controles críticos.

Cada control tendrá uno de estos estados:

- PASS: control superado con evidencia.
- FAIL: control incumplido.
- N/A: no aplicable, con justificación.
- PENDING: pendiente de validación.

Un control obligatorio en estado FAIL o PENDING impide la aprobación del despliegue.

No se permite utilizar N/A para evitar un control sin justificación.

# 2. Información del despliegue

| Campo | Valor |
|---|---|
| Aplicación | |
| Proyecto | |
| Versión | |
| Repositorio | |
| Commit / Tag | |
| Entorno | Production |
| Fecha prevista | |
| Responsable técnico | |
| Responsable de aprobación | |
| Responsable de operación | |
| Tipo de despliegue | |
| Riesgo estimado | |

# 3. Requisitos y funcionalidad

- [ ] PASS / FAIL / N/A — Los requisitos funcionales están documentados.
- [ ] PASS / FAIL / N/A — Los requisitos no funcionales están documentados.
- [ ] PASS / FAIL / N/A — Los criterios de aceptación están definidos.
- [ ] PASS / FAIL / N/A — Las funcionalidades están implementadas.
- [ ] PASS / FAIL / N/A — Los flujos críticos han sido validados.
- [ ] PASS / FAIL / N/A — Las reglas de negocio están verificadas.
- [ ] PASS / FAIL / N/A — No existen defectos críticos abiertos.
- [ ] PASS / FAIL / N/A — Las validaciones funcionales han sido aprobadas.

**Evidencias:**

- Documento de requisitos.
- Resultados de UAT.
- Registro de defectos.
- Evidencia de aceptación.

# 4. Arquitectura y código

- [ ] PASS / FAIL / N/A — Arquitectura documentada.
- [ ] PASS / FAIL / N/A — Código revisado.
- [ ] PASS / FAIL / N/A — Pull Requests aprobados.
- [ ] PASS / FAIL / N/A — No existen cambios no autorizados.
- [ ] PASS / FAIL / N/A — No existen dependencias innecesarias.
- [ ] PASS / FAIL / N/A — No existen errores críticos de análisis estático.
- [ ] PASS / FAIL / N/A — La aplicación compila correctamente.
- [ ] PASS / FAIL / N/A — Las convenciones de código se cumplen.
- [ ] PASS / FAIL / N/A — Las decisiones arquitectónicas están documentadas.
- [ ] PASS / FAIL / N/A — La documentación refleja el código real.

**Evidencias:**

- Pull Requests.
- Code Review.
- Informe de análisis estático.
- ADRs.
- Build.

# 5. Testing y calidad

## 5.1. Unit Tests

- [ ] PASS / FAIL / N/A — Unit Tests implementados.
- [ ] PASS / FAIL / N/A — Tests ejecutados.
- [ ] PASS / FAIL / N/A — Todos los tests obligatorios pasan.
- [ ] PASS / FAIL / N/A — Casos positivos cubiertos.
- [ ] PASS / FAIL / N/A — Casos negativos cubiertos.
- [ ] PASS / FAIL / N/A — Casos límite cubiertos.
- [ ] PASS / FAIL / N/A — Lógica crítica validada.

## 5.2. Integration Tests

- [ ] PASS / FAIL / N/A — Integration Tests implementados.
- [ ] PASS / FAIL / N/A — Integraciones críticas verificadas.
- [ ] PASS / FAIL / N/A — Persistencia validada.
- [ ] PASS / FAIL / N/A — Transacciones verificadas.
- [ ] PASS / FAIL / N/A — Manejo de errores comprobado.

## 5.3. E2E y regresión

- [ ] PASS / FAIL / N/A — Flujos E2E críticos ejecutados.
- [ ] PASS / FAIL / N/A — Regression Tests ejecutados.
- [ ] PASS / FAIL / N/A — No existen regresiones críticas.

## 5.4. Cobertura

- [ ] PASS / FAIL / N/A — Cobertura calculada.
- [ ] PASS / FAIL / N/A — Objetivo global de cobertura cumplido.
- [ ] PASS / FAIL / N/A — Lógica crítica suficientemente cubierta.
- [ ] PASS / FAIL / N/A — No existen exclusiones injustificadas.

Referencia inicial: 80 % global y 90 % en lógica crítica, ajustables según riesgo y tecnología.

## 5.5. Rendimiento

- [ ] PASS / FAIL / N/A — Pruebas de rendimiento realizadas cuando corresponda.
- [ ] PASS / FAIL / N/A — Tiempos de respuesta aceptables.
- [ ] PASS / FAIL / N/A — Capacidad de concurrencia validada.
- [ ] PASS / FAIL / N/A — Consultas críticas optimizadas.
- [ ] PASS / FAIL / N/A — Timeouts definidos.

**Evidencias:**

- Test Reports.
- Coverage Report.
- CI Pipeline.
- Performance Report.

# 6. Seguridad y ciberseguridad

## 6.1. Gobierno y riesgos

- [ ] PASS / FAIL / N/A — Activos, servicios, APIs, datos e integraciones inventariados.
- [ ] PASS / FAIL / N/A — Clasificación de la información y requisitos de privacidad revisados.
- [ ] PASS / FAIL / N/A — Modelo de amenazas actualizado.
- [ ] PASS / FAIL / N/A — Registro de riesgos con responsables y tratamiento definido.
- [ ] PASS / FAIL / N/A — Las excepciones de seguridad tienen aprobación, controles compensatorios y fecha de caducidad.

## 6.2. Identidad y aplicación

- [ ] PASS / FAIL / N/A — Autenticación validada.
- [ ] PASS / FAIL / N/A — MFA aplicado a accesos privilegiados cuando corresponde.
- [ ] PASS / FAIL / N/A — Autorización comprobada en servidor y por recurso.
- [ ] PASS / FAIL / N/A — Permisos revisados y ajustados al mínimo privilegio.
- [ ] PASS / FAIL / N/A — Sesiones, tokens y recuperación de credenciales protegidos.
- [ ] PASS / FAIL / N/A — Validación de entradas y límites de tamaño, tiempo y consumo definidos.
- [ ] PASS / FAIL / N/A — Protección frente a inyecciones, XSS, CSRF, SSRF y traversal cuando corresponde.
- [ ] PASS / FAIL / N/A — APIs protegidas con autenticación, autorización, CORS y rate limiting adecuados.
- [ ] PASS / FAIL / N/A — Gestión de errores sin revelar información interna.

## 6.3. Datos, secretos e infraestructura

- [ ] PASS / FAIL / N/A — TLS habilitado y cifrado en reposo aplicado cuando corresponde.
- [ ] PASS / FAIL / N/A — Claves gestionadas, rotadas y separadas por entorno.
- [ ] PASS / FAIL / N/A — Secretos correctamente protegidos.
- [ ] PASS / FAIL / N/A — No existen credenciales en el repositorio, imágenes, artefactos ni logs.
- [ ] PASS / FAIL / N/A — Dependencias, licencias y procedencia revisadas.
- [ ] PASS / FAIL / N/A — Imágenes Docker, infraestructura y configuración endurecidas y escaneadas.
- [ ] PASS / FAIL / N/A — SBOM y procedencia del artefacto disponibles cuando corresponde.
- [ ] PASS / FAIL / N/A — Copias de seguridad cifradas, aisladas y restauradas en una prueba.

## 6.4. Pruebas y vulnerabilidades

- [ ] PASS / FAIL / N/A — SAST, DAST, SCA, Secret Scanning y otros análisis aplicables ejecutados.
- [ ] PASS / FAIL / N/A — Pruebas de autorización, sesiones, entradas y APIs realizadas.
- [ ] PASS / FAIL / N/A — Pruebas de penetración o revisión especializada realizadas cuando el riesgo lo exige.
- [ ] PASS / FAIL / N/A — No existen vulnerabilidades críticas o altas sin resolver o sin una excepción formal de riesgo vigente.
- [ ] PASS / FAIL / N/A — Hallazgos corregidos, reprobados y documentados con evidencia.

## 6.5. Respuesta y uso de IA

- [ ] PASS / FAIL / N/A — Procedimiento de respuesta a incidentes, contactos y escalado definidos.
- [ ] PASS / FAIL / N/A — RTO, RPO, rollback y recuperación probados cuando corresponda.
- [ ] PASS / FAIL / N/A — Si se usa IA, la herramienta, el proveedor y el tratamiento de datos están autorizados.
- [ ] PASS / FAIL / N/A — Si se usa IA, no se han enviado secretos, datos personales ni información confidencial sin autorización.
- [ ] PASS / FAIL / N/A — Si la aplicación incorpora IA, se han revisado fuga de datos, inyección de prompts, permisos de herramientas, salidas y límites de abuso.

**Evidencias:**

- Modelo de amenazas y registro de riesgos.
- Security Scan, SAST, DAST y Dependency Scan.
- Secret Scanning, SBOM y revisión de procedencia.
- Informe de vulnerabilidades y excepciones aprobadas.
- Revisión de permisos, configuración e infraestructura.
- Pruebas de backups, restauración, rollback y respuesta a incidentes.
- Evidencia de autorización y protección del uso de IA cuando corresponda.

# 7. Logs y observabilidad

## 7.0. Requisitos de producción

- [ ] PASS / FAIL / N/A — La monitorización está prevista desde el diseño y no como tarea posterior.
- [ ] PASS / FAIL / N/A — La aplicación registra logs estructurados con contexto operativo suficiente.
- [ ] PASS / FAIL / N/A — La aplicación expone métricas mínimas de tráfico, errores, latencia y recursos.
- [ ] PASS / FAIL / N/A — Existen dashboards y alertas con responsables definidos.
- [ ] PASS / FAIL / N/A — La operación en producción incluye procedimientos de diagnóstico y respuesta a incidentes.
- [ ] PASS / FAIL / N/A — El despliegue se realiza mediante Docker o un equivalente documentado y validado.
- [ ] PASS / FAIL / N/A — Se han definido health checks, variables de entorno y validación de salud antes de aprobar la publicación.
- [ ] PASS / FAIL / N/A — Existe procedimiento de rollback y recuperación probado.

## 7.1. Logging

- [ ] PASS / FAIL / N/A — Logging implementado.
- [ ] PASS / FAIL / N/A — Logs estructurados.
- [ ] PASS / FAIL / N/A — Niveles de log definidos.
- [ ] PASS / FAIL / N/A — Errores relevantes registrados.
- [ ] PASS / FAIL / N/A — Logs de operaciones críticas.
- [ ] PASS / FAIL / N/A — No se registran secretos.
- [ ] PASS / FAIL / N/A — No se registran datos sensibles innecesarios.
- [ ] PASS / FAIL / N/A — Política de retención definida.
- [ ] PASS / FAIL / N/A — Acceso a logs controlado.

## 7.2. Trazabilidad

- [ ] PASS / FAIL / N/A — Correlation ID implementado.
- [ ] PASS / FAIL / N/A — Trace ID implementado cuando corresponda.
- [ ] PASS / FAIL / N/A — Propagación entre servicios.
- [ ] PASS / FAIL / N/A — Operaciones críticas trazables.
- [ ] PASS / FAIL / N/A — Errores correlacionables.
- [ ] PASS / FAIL / N/A — Trazas verificadas.

## 7.3. Métricas

- [ ] PASS / FAIL / N/A — Métricas de disponibilidad.
- [ ] PASS / FAIL / N/A — Métricas de errores.
- [ ] PASS / FAIL / N/A — Métricas de latencia.
- [ ] PASS / FAIL / N/A — Métricas de recursos.
- [ ] PASS / FAIL / N/A — Métricas de negocio cuando corresponda.

## 7.4. Dashboards y alertas

- [ ] PASS / FAIL / N/A — Dashboard preparado.
- [ ] PASS / FAIL / N/A — Alertas configuradas.
- [ ] PASS / FAIL / N/A — Umbrales definidos.
- [ ] PASS / FAIL / N/A — Responsables de alertas definidos.
- [ ] PASS / FAIL / N/A — Alertas probadas.
- [ ] PASS / FAIL / N/A — Procedimientos de actuación disponibles.

## 7.5. Auditoría

- [ ] PASS / FAIL / N/A — Auditoría implementada para acciones sensibles.
- [ ] PASS / FAIL / N/A — Identificación del actor.
- [ ] PASS / FAIL / N/A — Registro de acciones.
- [ ] PASS / FAIL / N/A — Integridad de registros.
- [ ] PASS / FAIL / N/A — Política de retención y acceso.

**Evidencias:**

- Logs de prueba.
- Capturas de dashboards.
- Trazas.
- Configuración de alertas.
- Prueba de auditoría.

# 8. Base de datos y persistencia

- [ ] PASS / FAIL / N/A — Modelo de datos validado.
- [ ] PASS / FAIL / N/A — Migraciones versionadas.
- [ ] PASS / FAIL / N/A — Migraciones revisadas.
- [ ] PASS / FAIL / N/A — Compatibilidad con versiones anteriores comprobada cuando corresponda.
- [ ] PASS / FAIL / N/A — Integridad referencial.
- [ ] PASS / FAIL / N/A — Índices revisados.
- [ ] PASS / FAIL / N/A — Consultas críticas optimizadas.
- [ ] PASS / FAIL / N/A — Backups configurados.
- [ ] PASS / FAIL / N/A — Restauración probada.
- [ ] PASS / FAIL / N/A — Política de retención definida.
- [ ] PASS / FAIL / N/A — Permisos de acceso revisados.

**Evidencias:**

- Modelo de datos.
- Migraciones.
- Resultados de pruebas.
- Backup y Restore Test.

# 9. Infraestructura y configuración

- [ ] PASS / FAIL / N/A — Los entornos decididos en `docs/RESUMEN_PROYECTO.md` §12 existen y están separados entre sí.
- [ ] PASS / FAIL / N/A — Configuración de producción revisada.
- [ ] PASS / FAIL / N/A — Variables de entorno definidas.
- [ ] PASS / FAIL / N/A — Secretos externalizados.
- [ ] PASS / FAIL / N/A — Recursos suficientes.
- [ ] PASS / FAIL / N/A — Límites de recursos definidos.
- [ ] PASS / FAIL / N/A — Health Checks configurados.
- [ ] PASS / FAIL / N/A — Dependencias externas disponibles.
- [ ] PASS / FAIL / N/A — DNS, certificados y conectividad revisados.
- [ ] PASS / FAIL / N/A — Accesos de infraestructura controlados.

# 10. CI/CD y despliegue

- [ ] PASS / FAIL / N/A — Pipeline CI operativo.
- [ ] PASS / FAIL / N/A — Pipeline CD operativo.
- [ ] PASS / FAIL / N/A — Build reproducible.
- [ ] PASS / FAIL / N/A — Artefacto versionado.
- [ ] PASS / FAIL / N/A — Artefacto validado.
- [ ] PASS / FAIL / N/A — Despliegue en staging realizado.
- [ ] PASS / FAIL / N/A — Smoke Tests superados.
- [ ] PASS / FAIL / N/A — Integraciones verificadas.
- [ ] PASS / FAIL / N/A — Migraciones preparadas.
- [ ] PASS / FAIL / N/A — Estrategia de despliegue definida.
- [ ] PASS / FAIL / N/A — Aprobación de producción obtenida.
- [ ] PASS / FAIL / N/A — Rollback documentado.
- [ ] PASS / FAIL / N/A — Rollback probado cuando el riesgo lo requiere.

# 11. Operación y soporte

- [ ] PASS / FAIL / N/A — Responsable de operación definido.
- [ ] PASS / FAIL / N/A — Responsable de soporte definido.
- [ ] PASS / FAIL / N/A — Procedimiento de incidencias.
- [ ] PASS / FAIL / N/A — Procedimiento de escalado.
- [ ] PASS / FAIL / N/A — Runbooks disponibles.
- [ ] PASS / FAIL / N/A — Contactos de proveedores disponibles.
- [ ] PASS / FAIL / N/A — Procedimiento de recuperación.
- [ ] PASS / FAIL / N/A — Objetivos RTO y RPO definidos cuando corresponda.
- [ ] PASS / FAIL / N/A — Costes y consumo monitorizados.

# 12. Documentación

- [ ] PASS / FAIL / N/A — README actualizado.
- [ ] PASS / FAIL / N/A — Arquitectura actualizada.
- [ ] PASS / FAIL / N/A — APIs documentadas.
- [ ] PASS / FAIL / N/A — Modelo de datos actualizado.
- [ ] PASS / FAIL / N/A — Configuración documentada.
- [ ] PASS / FAIL / N/A — Testing documentado.
- [ ] PASS / FAIL / N/A — Seguridad documentada.
- [ ] PASS / FAIL / N/A — Observabilidad documentada.
- [ ] PASS / FAIL / N/A — Despliegue documentado.
- [ ] PASS / FAIL / N/A — Rollback documentado.
- [ ] PASS / FAIL / N/A — Runbooks disponibles.

# 13. Plan de despliegue

Antes de ejecutar el despliegue se debe definir:

**Secuencia de ejecución**

1. Confirmar aprobación.
2. Verificar versión y artefacto.
3. Comprobar estado de infraestructura.
4. Verificar backups.
5. Ejecutar migraciones aprobadas.
6. Desplegar aplicación.
7. Ejecutar health checks.
8. Ejecutar smoke tests.
9. Verificar logs y métricas.
10. Confirmar disponibilidad.
11. Comunicar resultado.

**Plan de rollback**

Definir:

- Condiciones que activan rollback.
- Responsable de decisión.
- Versión estable anterior.
- Procedimiento técnico.
- Impacto de las migraciones.
- Recuperación de datos si fuera necesaria.
- Verificaciones posteriores.

No asumir que revertir el código revierte automáticamente una modificación de base de datos.

# 14. Criterios de aprobación

El despliegue solamente puede aprobarse cuando:

1. Todos los controles obligatorios están en PASS.
2. Los controles N/A están justificados.
3. No existen defectos críticos abiertos.
4. No existen vulnerabilidades bloqueantes sin tratamiento formal.
5. Los tests obligatorios están superados.
6. La observabilidad está operativa.
7. Existe un procedimiento de recuperación.
8. La documentación está actualizada.
9. Existe aprobación del responsable correspondiente.

Las excepciones deben documentarse indicando riesgo, justificación, responsable que acepta el riesgo, medidas compensatorias y fecha de revisión.

Las excepciones no pueden utilizarse para omitir obligaciones legales o controles de seguridad no dispensables.

# 15. Resultado final

**Estado del despliegue:**

- [ ] APPROVED — Aprobado.
- [ ] REJECTED — Rechazado.
- [ ] CONDITIONAL — Aprobación condicionada a acciones expresamente autorizadas y sin incumplir controles bloqueantes.

**Resumen de controles:**

| Estado | Número |
|---|---:|
| PASS | |
| FAIL | |
| N/A | |
| PENDING | |

**Incidencias o excepciones:**

| ID | Descripción | Riesgo | Responsable | Resolución |
|---|---|---|---|---|
| | | | | |

**Aprobaciones:**

| Rol | Responsable | Fecha | Aprobación |
|---|---|---|---|
| Tech Lead | | | |
| QA | | | |
| Security | | | |
| DevOps / Operations | | | |
| Product Owner | | | |

---

# 16. Regla final

Un despliegue no se considera aprobado porque la aplicación funcione en el ordenador del desarrollador.

Debe existir evidencia de que:

- Cumple los requisitos.
- Funciona correctamente.
- Ha sido probada.
- Es segura.
- Se puede monitorizar.
- Se puede diagnosticar.
- Se puede recuperar ante un fallo.
- Puede ser mantenida.

**La autorización de producción es una decisión basada en evidencias, no en la percepción de que el desarrollo está terminado.**

---

**Fin del documento — Production Readiness Checklist v1.0**