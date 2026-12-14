# Contratos de APIs

## Objetivo

Especificar los contratos de integración del sistema para asegurar una comunicación clara entre clientes y servicios.


## Descripción
Los contratos de API especifican cómo se consumen los servicios del sistema, incluyendo rutas, parámetros, métodos HTTP y formatos de respuesta.

## Ejemplo: API de citas

### 1. Crear cita
- Método: POST
- Ruta: /api/citas
- Body:

```json
{
  "idPaciente": 12,
  "idProfesional": 5,
  "fecha": "2026-12-10",
  "hora": "10:30"
}
```

### Respuesta exitosa
```json
{
  "status": "success",
  "mensaje": "Cita creada correctamente",
  "idCita": 88
}
```

### Respuestas de error (formato normalizado)
| Código | Caso | Criterio |
|---|---|---|
| 400 | Datos de entrada inválidos | — |
| 401 | Sin sesión válida | — |
| 403 | El paciente intenta operar sobre una cita ajena | — |
| 409 | El hueco ya está ocupado al confirmar | CA-003 |

```json
{
  "status": "error",
  "error_code": "CITA_HUECO_OCUPADO",
  "mensaje": "El horario seleccionado ya no está disponible",
  "correlation_id": "abc123"
}
```

La respuesta de error no incluye trazas, consultas ni detalles internos (Estándar §7.3).

### 2. Consultar citas por paciente
- Método: GET
- Ruta: /api/pacientes/12/citas
- Autorización: el paciente solo puede consultar sus propias citas (comprobación en servidor por recurso)

### Respuesta
```json
[
  {
    "idCita": 88,
    "fecha": "2026-12-10",
    "hora": "10:30",
    "estado": "programada"
  }
]
```

## Observación
Los contratos de API ayudan a sincronizar frontend, backend y equipos de desarrollo evitando malentendidos.
