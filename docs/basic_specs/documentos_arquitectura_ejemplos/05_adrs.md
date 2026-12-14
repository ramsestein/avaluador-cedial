# ADRs (Architecture Decision Records)

## Objetivo

Registrar las decisiones arquitectónicas clave, su contexto y sus consecuencias para facilitar cambios futuros.


## Descripción
Los ADRs documentan decisiones arquitectónicas relevantes, el contexto que las motivó y las consecuencias derivadas de ese enfoque. Su finalidad es dejar trazabilidad para que futuras decisiones, cambios o revisiones del sistema se realicen con conocimiento del porqué de la solución actual.

## ¿Qué incluye un ADR?

Un ADR suele contener:

- Título y identificador.
- Estado de la decisión (propuesta, aceptada, rechazada o obsoleta).
- Contexto del problema o necesidad.
- Opciones consideradas.
- Decisión adoptada.
- Justificación técnica y de negocio.
- Consecuencias esperadas.
- Riesgos, dependencias y seguimiento.

## Ejemplo de ADR formal

### ADR-001: Monolito modular para reservas, usuarios y notificaciones

### Estado
Aceptado

### Contexto
La clínica necesita una plataforma fiable, fácil de mantener y con separación clara entre módulos. El sistema debe gestionar:

- Registro e identificación de usuarios.
- Gestión de pacientes y profesionales.
- Reservas y disponibilidad.
- Recordatorios y notificaciones.
- Integración con servicios externos, como correo.

El volumen previsto es moderado (una clínica, decenas de profesionales, cientos de reservas diarias) y el equipo es pequeño. Se espera crecimiento, pero no a corto plazo una escala que exija despliegues independientes por dominio.

### Problema
Los dominios de negocio deben poder evolucionar sin interferir entre sí, pero el equipo y la operación no justifican, por ahora, el coste de un sistema distribuido (Estándar §2.2; Estándar formal §3.1: "No todas las aplicaciones necesitan microservicios").

### Opciones consideradas

#### Opción A: Monolito modular
- Una sola aplicación desplegable, con módulos por dominio (usuarios, citas, notificaciones) y fronteras explícitas entre ellos.
- Una base de datos con esquemas o tablas separadas por módulo.
- Ventajas: menor complejidad operativa, despliegue y observabilidad más sencillos, transacciones locales para evitar dobles reservas.
- Desventajas: escalado conjunto; exige disciplina para que los módulos no se acoplen.

#### Opción B: Arquitectura basada en servicios
- Cada dominio como servicio independiente con su propia base de datos.
- Ventajas: despliegues aislados y escalado por dominio.
- Desventajas: mayor complejidad de infraestructura, consistencia distribuida (la reserva y la notificación dejan de ser una transacción local), observabilidad distribuida obligatoria y mayor coste inicial.

### Decisión
Se adopta un **monolito modular** (opción A):

- Frontend independiente.
- Backend único con módulos `usuarios`, `citas` y `notificaciones`, que solo se comunican a través de interfaces internas definidas.
- Notificaciones procesadas por un worker asíncrono con cola, para no bloquear la reserva si falla el correo.
- Una base de datos PostgreSQL con restricción única sobre el hueco de agenda (RN-003).
- Logs, métricas y trazas con el mismo estándar en backend y worker.

### Justificación
- Ajusta la complejidad al tamaño real del problema y del equipo.
- Permite garantizar la regla "un hueco = una cita" con una transacción local.
- Mantiene fronteras de módulo que permitirían extraer un servicio más adelante si los datos lo justifican.

### Consecuencias

#### Positivas
- Despliegue, operación y diagnóstico más simples.
- Coste inicial menor.
- Consistencia de datos sin coordinación distribuida.

#### Negativas
- El backend escala como una unidad.
- Un fallo grave en un módulo puede afectar a todo el backend.
- Hay que vigilar que no se creen dependencias directas entre módulos.

### Riesgos y mitigaciones

- Riesgo: acoplamiento entre módulos con el tiempo.
  - Mitigación: reglas de dependencias comprobadas en CI y revisión en cada Pull Request.
- Riesgo: necesidad de escalar un dominio por separado.
  - Mitigación: revisar este ADR si la carga supera RNF-007; extraer el módulo como servicio en un ADR nuevo.

### Seguimiento

- Revisar esta decisión si cambia el volumen, el número de clínicas o el equipo.
- Cualquier cambio se registra en un ADR nuevo que sustituya a este (estado: `Sustituido por ADR-00X`).

## Observación
Los ADRs son útiles para registrar decisiones críticas y facilitar futuras modificaciones sin perder el contexto original. No solo describen la solución elegida, sino también por qué se eligió y qué impacto tiene en el sistema a largo plazo.
