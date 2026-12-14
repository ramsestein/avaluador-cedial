# Mapa de incrementos — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F03-01`, petición `P-001`).
> **Contrato:** `docs/RESUMEN_PROYECTO.md` v0.3 (borrador). **Arquitectura:** `docs/specs/arquitectura.md`.

## 1. Por qué hay un solo incremento

El producto ya estaba construido cuando el proyecto adoptó Kodex: RF-001 … RF-028 existen en el commit `12c2ff5` y tienen pruebas (resumen §4 y §8). Repartirlos ahora en varios incrementos por módulo simularía un historial que no existió. Lo que queda por hacer es de dos clases, y las dos atraviesan todo el producto:

1. **Regularizar** lo heredado: darle diseño, verificarlo contra sus criterios de aceptación, revisarlo y documentarlo (ADR-001).
2. **Construir** lo que falta frente al resumen y frente a Kodex: RF-029, RF-030, RF-031 y las carencias de calidad (accesibilidad, rendimiento, cobertura).

Por eso se propone un único incremento, `I01`. Un incremento posterior solo nacería de una petición nueva (una versión nueva del motor, reglas IVDR, un uso con expedientes reales): hoy no hay ninguna y quedan fuera de este mapa.

## 2. Incremento I01

| Campo | Valor |
|---|---|
| ID | `I01` |
| Nombre | Regularización de la base heredada y carencias frente a Kodex |
| Objetivo | Que la aplicación completa —formulario, revisor, expediente, motor y servidor— quede diseñada, verificada, auditada y documentada según Kodex, y que el entorno de validación se pueda operar: saber qué pasa en el servidor, copiar y restaurar el expediente y comprobar un despliegue con una orden (HU-010) |
| Módulos | Todos: motor (`motor_cedial/`), páginas (`formulari/`, `revisor/`, `motor/`, `pipeline/`, `demo/`), constructor y servidor (`portal/`) |
| Requisitos funcionales | RF-001 … RF-031 (§3) |
| Historias | HU-001 … HU-010 |
| Criterios de aceptación | CA-001 … CA-031 |
| Requisitos no funcionales | RNF-001, RNF-003 … RNF-006, RNF-008 … RNF-012 (§4) |
| Integraciones | INT-003 (prueba de humo del despliegue), INT-004 (verificación) (§5) |
| OKR y KPI que mueve | OKR-01.1 y KPI-01: da la métrica y la prueba de humo con las que se comprueban los 19 módulos en el entorno desplegado; alcanzar la meta exige además desplegar (`T-F09-05`). OKR-02.1: mantiene el 100 % de resultados idénticos byte a byte. KPI-03: da la salud y las métricas que la miden. KPI-04: lo mide por primera vez |
| Dependencias | La base: `T-F03-02` (auditoría de este mapa) y `T-F04-07` (auditoría de preparación), que incluye `T-F04-03` (log, correlación, códigos de error y salud), sobre la que se apoyan las métricas, la auditoría y el límite de peticiones. Ningún incremento anterior |
| Orden | 1 (único) |
| Entrega un flujo de extremo a extremo | Sí: el circuito formulario → revisor → expediente → resultado ya funciona y se verifica entero (CA-026, CA-027, CA-028); al terminar, además, se puede operar |

## 3. Requisitos funcionales

Todos los RF del resumen se asignan a `I01`. «Verificar» significa que el código ya existe y el incremento lo audita y lo comprueba contra su criterio de aceptación, sin reescribirlo; «construir», que hoy no existe.

| RF | Qué es | Incremento | Forma | CA |
|---|---|---|---|---|
| RF-001 … RF-019 | Módulos M00 … M18 del motor | I01 | Verificar | CA-001 … CA-019 |
| RF-020 | Línea de órdenes | I01 | Verificar | CA-020 |
| RF-021 | Formulario | I01 | Verificar | CA-021 |
| RF-022 | Revisor | I01 | Verificar | CA-022 |
| RF-023 | Pipeline | I01 | Verificar | CA-023 |
| RF-024 | Construcción del sitio | I01 | Verificar | CA-024 |
| RF-025 | Integridad del paquete de reglas | I01 | Verificar | CA-025 |
| RF-026 | Expediente completo en el navegador | I01 | Verificar | CA-026 |
| RF-027 | Expediente en las carpetas del servidor | I01 | Verificar; se completan los dos casos de error sin test que señala CA-027 | CA-027 |
| RF-028 | Servir la aplicación, salud y contraseña opcional | I01 | Verificar. La ampliación de la salud (`503`) la construye la base, `T-F04-03` | CA-028 |
| RF-029 | Log estructurado, códigos de error, métricas y auditoría | I01 | **Construir**, repartido: log, correlación y códigos de error, en la base (`T-F04-03`); métricas, auditoría y límite de peticiones, en I01 (`T-001`, `T-002`, `T-003`). I01 verifica el conjunto contra CA-029 | CA-029 |
| RF-030 | Copia y restauración | I01 | **Construir** (`T-004`) | CA-030 |
| RF-031 | Prueba de humo de un despliegue | I01 | **Construir** (`T-005`) | CA-031 |

**Sobre RF-029.** El resumen (v0.3) reparte su construcción igual que este mapa: la base del registro en `T-F04-03`, y las métricas y la auditoría en I01. El requisito sigue asignado a I01, que es donde se verifica completo contra CA-029.

## 4. Requisitos no funcionales

| RNF | Base | I01 | Cierre |
|---|---|---|---|
| RNF-001 Rendimiento | — | Medida y prueba de carga (`T-007`) | Informe en `T-F06-04` |
| RNF-002 Disponibilidad | Salud ampliada (`T-F04-03`) | Métricas para medirla (`T-001`) | Entorno y vigilancia: fases 9 y 10 |
| RNF-003 Escalabilidad | — | Prueba con 20 y 100 clientes (`T-007`) | `T-F06-04` |
| RNF-004 Seguridad | Análisis estático, de dependencias y de secretos (`T-F04-02`, `T-F04-04`) | Verificación de lo existente; límite de peticiones (`T-003`); revisión de seguridad del incremento (`T-I01-07`) | Fase 7 |
| RNF-005 Privacidad | El log no escribe cuerpos ni credenciales (`T-F04-03`) | La auditoría guarda huellas, no contenido (`T-002`) | Fase 7 |
| RNF-006 Accesibilidad | — | Tests automáticos y corrección de lo que encuentren (`T-006`) | Revisión manual en `T-F06-05` |
| RNF-007 Compatibilidad | Matriz del CI (existente; `T-F04-04`) | — | Navegadores: `T-F06-05` y UAT |
| RNF-008 Mantenibilidad | Linter, tipos, complejidad, duplicación y cobertura configurados (`T-F04-02`) | Cobertura de M11 y M12 hasta el 90 % (`T-008`); limpieza (`T-I01-05`) | Fase 5 |
| RNF-009 Observabilidad | Log y correlación (`T-F04-03`) | Métricas y auditoría (`T-001`, `T-002`) | Evidencia en el entorno: fases 8 y 9 |
| RNF-010 Recuperación ante errores | — | Verificación de lo existente (CA-020, CA-027) | — |
| RNF-011 Copias de seguridad | — | Copia y restauración (`T-004`) | Prueba de restauración en `T-F09-04` |
| RNF-012 Determinismo | — | Verificación de lo existente (CA-001, CA-024, CA-026) | — |

## 5. Integraciones

| INT | Asignación | Motivo |
|---|---|---|
| INT-001 GitHub | **Base** (`T-F00-01`, `T-F04-04`) | Repositorio e integración continua |
| INT-002 Fuentes normativas | **Fuera de la ejecución.** I01 solo verifica que el motor no consulta nada durante el cálculo (RN-010) | Consulta manual; su vigencia es el riesgo R-006 |
| INT-003 Sliplane | **Base** para la definición del despliegue (`railpack.json`, ADR-003); **I01** para la prueba de humo (`T-005`); **fase 9** para el entorno (`T-F09-05`) | El entorno no está desplegado |
| INT-004 Pyodide | **I01**, verificar: la descarga verificada ya existe (CA-024) | Sin cambios previstos |

## 6. Orden y dependencias

```mermaid
flowchart LR
  F02["T-F02-01 / T-F02-02<br/>diseño base y su auditoría"] --> F03["T-F03-01 / T-F03-02<br/>este mapa y su auditoría"]
  F03 --> I0101["T-I01-01 alcance"]
  F04["T-F04-01 … T-F04-07<br/>preparación (incluye T-F04-03)"] --> I0101
  I0101 --> I0102["T-I01-02 diseño"] --> I0103["T-I01-03 tareas"] --> I0104["T-I01-04 auditoría de diseño y plan"]
  I0104 --> IMPL["T-001 … T-008<br/>implementación"]
  IMPL --> I0105["T-I01-05 limpieza"]
  I0105 --> I0106["T-I01-06 tests y calidad"]
  I0105 --> I0107["T-I01-07 seguridad"]
  I0105 --> I0108["T-I01-08 documentación"]
  I0106 --> I0109["T-I01-09 auditoría"]
  I0107 --> I0109
  I0108 --> I0109
  I0109 --> I0110["T-I01-10 revisión y decisión"]
  I0110 --> F05["T-F05-01 … fases 5 a 11"]
```

No hay ciclos: cada tarea depende solo de tareas anteriores en el grafo. Dentro de la implementación, `T-002` y `T-003` se apoyan en el registro que deja `T-F04-03`, y `T-005` usa la ruta de métricas de `T-001`; el detalle está en `docs/generada/plan_implementacion.md`.

El responsable decidió que las fases se ejecuten seguidas y se aprueben al final (`docs/peticiones/P-001_20261214-2108.md`, §6): el orden del grafo se respeta, pero las tareas se ejecutan sin esperar a que las anteriores estén en `tareas/terminadas/`.

## 7. Comprobación de cobertura

| Elemento del resumen | Cuántos | Asignados |
|---|---|---|
| RF | 31 (RF-001 … RF-031) | 31, todos a I01 |
| RNF | 12 (RNF-001 … RNF-012) | 12, a la base, a I01 o a ambos (§4) |
| INT | 4 (INT-001 … INT-004) | 4 (§5) |
| HU | 10 (HU-001 … HU-010) | 10, todas a I01 |
| CA | 31 (CA-001 … CA-031) | 31, todos a I01 |

## 8. Discordancias y preguntas

Ninguna de esta tarea. El reparto de RF-029 y la definición de lógica crítica coinciden con el resumen v0.3 (RF-029, RNF-008, RNF-009).
