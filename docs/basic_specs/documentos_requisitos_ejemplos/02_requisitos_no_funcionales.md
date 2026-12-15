# Documento de requisitos no funcionales

## Proyecto
Sistema de reservas de citas para una clínica odontológica.

## Objetivo
Garantizar que la solución sea fiable, segura, eficiente, mantenible y usable.

## Alcance
Este documento define atributos de calidad, no funcionalidades. Cada requisito tiene un **umbral medible** y un **método de verificación**; un requisito sin umbral no es verificable y no se acepta (Estándar §1.3).

## Requisitos no funcionales

| ID | Categoría | Requisito | Umbral / métrica | Cómo se verifica |
|---|---|---|---|---|
| RNF-001 | Rendimiento | Carga de la interfaz principal | < 3 s (p95) en banda ancha estándar | Prueba de rendimiento en staging |
| RNF-002 | Seguridad | Almacenamiento de contraseñas | Derivación adaptativa (Argon2id o bcrypt con coste ≥ 12); nunca cifrado reversible ni en logs, respuestas o configuración | Revisión de código + test unitario + escaneo de logs |
| RNF-003 | Disponibilidad | Disponibilidad del servicio | ≥ 99,5 % mensual, excluidas ventanas de mantenimiento planificado | Métrica de disponibilidad en producción |
| RNF-004 | Usabilidad y accesibilidad | Uso en móvil y escritorio | Cumplimiento WCAG 2.1 nivel AA; reserva completable en ≤ 4 pasos | Auditoría de accesibilidad automatizada + prueba con usuarios |
| RNF-005 | Compatibilidad | Navegadores soportados | Chrome, Edge y Firefox en sus dos últimas versiones estables | Tests E2E en los tres navegadores |
| RNF-006 | Mantenibilidad | Calidad del código | Linter sin errores; cobertura global ≥ 80 % y ≥ 90 % en lógica crítica; sin hallazgos críticos de análisis estático | Pipeline de CI |
| RNF-007 | Escalabilidad | Crecimiento de usuarios | Soportar 3× los usuarios concurrentes de referencia con latencia p95 < 1 s | Prueba de carga |
| RNF-008 | Copias de seguridad | Backups de base de datos | Copia diaria automática; RPO ≤ 24 h; restauración probada al menos trimestralmente | Registro de backups + informe de prueba de restauración |
| RNF-009 | Privacidad | Protección de datos personales | Minimización, acceso restringido por rol, datos de salud cifrados en reposo | Revisión de modelo de datos y permisos |
| RNF-010 | Observabilidad | Monitorización | Logs estructurados, métricas de tráfico/errores/latencia y alertas con responsable según el Estándar §6.7 | Auditoría de observabilidad |

## Observaciones
Los umbrales son de ejemplo. En un proyecto real se fijan en `docs/RESUMEN_PROYECTO.md` §5 y se ajustan al riesgo del proyecto.
