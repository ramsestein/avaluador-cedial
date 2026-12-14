---
id: T-F02-01
fase: 2
tipo: diseno
titulo: "Diseño base"
controles: [CT-06, CT-07, CT-08, CT-09, CT-10, CT-11, CT-12, CT-75]
depende_de: [T-F01-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F02-01 — Diseño base

**Fase:** 2 · Diseño · **Tipo:** diseño (spec) · **Cierra:** CT-06, CT-07, CT-08, CT-09, CT-10, CT-11, CT-12, CT-75 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Proponer, en una sola tarea, todo el diseño que comparten los módulos: arquitectura base, modelo de datos base, convenciones y contrato base de API, ADR iniciales, inventario de activos y modelo de amenazas, observabilidad base y estrategia de testing. Solo lo necesario para no condicionar mal los incrementos: el detalle de cada módulo se diseña en su incremento (`T-Inn-02`).

Cada parte se escribe en su propio fichero (ver "Salida esperada") para que los incrementos y las tareas posteriores puedan leer solo la que necesitan. Se redactan en este orden, porque cada una se apoya en las anteriores: arquitectura → modelo de datos → API → ADR → amenazas, observabilidad y testing.

## Cuándo se ejecuta
Tras superar la puerta 1. Los incrementos amplían el diseño con sus módulos (`T-Inn-02`) sin invalidar esta tarea; cambiar una decisión base, sí.

Al repetirla tras una invalidación, se revisan las siete partes, pero solo se modifican las afectadas por el cambio; el log indica qué partes cambian.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F01-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` (completo; en especial §2–§13 y §15)
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §2.2–§2.5, §5, §6, §7.1–§7.5, §7.7, §7.9, §9.7
- `docs/basic_specs/ESTANDAR_DESARROLLO_FORMAL.md` §3, §5, §13, §15.3
- `docs/basic_specs/documentos_arquitectura_ejemplos/`
- `docs/basic_specs/documentos_observabilidad_seguridad/`

## Salida esperada

| Parte | Fichero | Control |
|---|---|---|
| A · Arquitectura base | `docs/specs/arquitectura.md` (diagramas en Mermaid) | CT-06 |
| B · Modelo de datos base | `docs/specs/modelo_datos.md` | CT-07 |
| C · Convenciones y contrato base de API | `docs/specs/api/openapi.yaml` (esqueleto común) y `docs/specs/api/README.md` (convenciones y catálogo base de códigos de error) | CT-08 |
| D · ADR iniciales | `docs/specs/adr/ADR-001_<tema>.md`, `ADR-002_…` | CT-09 |
| E · Activos, requisitos de seguridad y amenazas | `docs/specs/seguridad/modelo_amenazas.md` | CT-10 |
| F · Observabilidad base | `docs/specs/observabilidad.md` | CT-11, CT-75 |
| G · Estrategia y plan de testing | `docs/specs/estrategia_testing.md` | CT-12 |

## Criterios de aceptación

**A · Arquitectura base**
- [ ] Incluye diagrama de contexto, de componentes principales y de despliegue objetivo.
- [ ] Cada integración INT del resumen aparece con su protocolo y su tratamiento de fallos.
- [ ] Define autenticación, autorización y separación de responsabilidades comunes a todos los módulos.
- [ ] Define timeouts, reintentos, idempotencia, circuit breakers y degradación donde aplique, y la estrategia de escalabilidad frente al volumen del resumen §3.2.
- [ ] El stack respeta las restricciones del resumen §12; la complejidad está justificada por los RNF.
- [ ] Lo que se decide en la base y lo que se deja para cada incremento está explícito.

**B · Modelo de datos base**
- [ ] Las entidades transversales tienen restricciones e integridad referencial definidas.
- [ ] Inventario de categorías de datos personales y de salud con propietario, protección (cifrado, acceso por rol) y retención.
- [ ] La política de retención coincide con el resumen §10.
- [ ] Se define la estrategia de migraciones versionadas y su compatibilidad con la versión anterior.

**C · Convenciones y contrato base de API**
- [ ] Los errores siguen un formato normalizado sin información interna, con códigos identificables catalogados.
- [ ] Se definen autenticación, autorización por recurso, paginación y versionado.
- [ ] El fichero OpenAPI es válido sintácticamente.

**D · ADR iniciales**
- [ ] Cada ADR tiene contexto, problema, opciones, decisión, justificación, consecuencias y estado.
- [ ] Cada ADR cita los RF/RNF o restricciones que lo motivan.
- [ ] No hay decisiones en `arquitectura.md`, `modelo_datos.md` ni `api/` sin su ADR, y la lista de ADR de `arquitectura.md` coincide con los ficheros de `docs/specs/adr/`.

**E · Activos, requisitos de seguridad y amenazas**
- [ ] Cada componente e integración de la arquitectura base está en el inventario.
- [ ] Requisitos de seguridad medibles con criterio de aceptación.
- [ ] Cada amenaza tiene impacto, probabilidad, control propuesto y riesgo R asociado.
- [ ] Si la aplicación usa IA (resumen §11.2), se analizan inyección de prompts, fuga de datos, abuso de herramientas y manipulación de contexto.
- [ ] Los riesgos nuevos se proponen como `R-xxx` para incorporarlos al resumen.

**F · Observabilidad base**
- [ ] Los campos de log siguen el Estándar §6.1 (snake_case) y se listan los eventos a registrar y los prohibidos.
- [ ] Cada SLO del resumen tiene su SLI definido; cada RNF de disponibilidad, rendimiento u observabilidad tiene métrica y alerta.
- [ ] Cada KPI del resumen (§2.2) tiene su métrica, su fuente de datos y su lugar en un dashboard, o se indica cómo se medirá si no sale del sistema.
- [ ] Incluye alertas de seguridad del Estándar §7.7 (fallos repetidos, escalada de privilegios, cambios no autorizados, exfiltración).
- [ ] Cada alerta tiene umbral, responsable (del resumen §13) y acción.
- [ ] Las acciones sensibles a auditar están identificadas, con retención y acceso.

**G · Estrategia y plan de testing**
- [ ] Cada tipo de CA tiene asignado el tipo de prueba que lo verificará.
- [ ] Se distingue la verificación de cada incremento (tests, regresión completa, seguridad del módulo) de la del cierre (rendimiento, accesibilidad, UAT, pentest).
- [ ] Umbrales: ≥ 80 % global y ≥ 90 % en lógica crítica, con la definición de lógica crítica.
- [ ] Plan de UAT con participantes y criterios de aceptación de negocio.
- [ ] Los datos de prueba son los autorizados en el resumen §10 (nunca datos reales sin autorización).

**Conjunto**
- [ ] Las siete partes son coherentes entre sí: ninguna contradice a otra y las decisiones que aparecen en varias (catálogo de errores, campos de log, operaciones, ADR) coinciden.

## Validaciones obligatorias
Validar el fichero OpenAPI con un linter de OpenAPI.

## Reglas de esta tarea
- Es una propuesta: no es válida hasta que el responsable técnico aprueba la tarea y pasa a `terminadas/`.
- Cada decisión cita el requisito (`RF`, `RNF`, `INT`…) o la restricción del resumen que la justifica.
- No inventes requisitos: lo que falte se propone como pregunta `Q-xxx`.
- No escribas código de la aplicación.
- Si la revisión de una parte obliga a cambiar otra ya redactada, cámbiala dentro de esta misma ejecución: hasta que la tarea esté terminada no hay nada que invalidar.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar". En el log, organiza "Qué tienes que revisar" por partes (A–G).

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F02-01_20261214-2201.md`](../../docs/logs/T-F02-01_20261214-2201.md) | Siete partes del diseño base escritas en `docs/specs/` (arquitectura, modelo de datos, OpenAPI y catálogo de errores, diez ADR, amenazas, observabilidad y pruebas). CT-06, CT-07, CT-09, CT-10, CT-11, CT-12: propuesto PASS tras la auditoría `T-F02-02`. CT-08: PENDING (OpenAPI sin validar con una herramienta estándar). CT-75: PENDING. Preguntas propuestas Q-020 … Q-025; riesgos propuestos R-014 … R-019. Pendiente de aprobación |
| 2026-12-15 | [`T-F02-01_20261215-0113`](../../docs/logs/T-F02-01_20261215-0113.md) | Specs base re-sincronizadas con el código congelado (5c089f8): arquitectura, modelo de datos, contrato OpenAPI generado desde el código y validado (7 rutas, 43 operaciones, 20 códigos), amenazas con su riesgo, observabilidad, testing y diez ADR al día (Propuesto). Resueltos H-01…H-07, H-10, H-11 de T-F02-02. CT-06…CT-12 PENDING. Pregunta Q-176. |
| 2026-12-15 | [`T-F02-01_20261215-0157`](../../docs/logs/T-F02-01_20261215-0157.md) | Tercera ejecución, por la auditoría repetida T-F02-02 (N-01…N-06): ADR-005 con la credencial del motor, 408 solo si llega la primera línea, contrato con las respuestas DAD-404 que faltaban (propuesta, Q-191), citas fijadas a su commit, cifras con su log, riesgos de la base renumerados R-027…R-030 (Q-190). CT-06, CT-08…CT-12 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
