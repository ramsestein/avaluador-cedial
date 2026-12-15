# Estructura inicial

## Objetivo

Mostrar cómo queda la estructura canónica del repositorio (Estándar §3.2) en un proyecto concreto, para mantener orden, separación de responsabilidades y trazabilidad.

## Ejemplo para un proyecto Node.js (sistema de reservas)

```text
reservas-clinica/
├── AGENTS.md
├── CLAUDE.md
├── README.md
├── .env.example
├── .gitignore
├── package.json
├── package-lock.json
├── docs/
│   ├── RESUMEN_PROYECTO.md
│   ├── CHECKLIST_TECNICO.md
│   ├── basic_specs/
│   ├── specs/
│   │   ├── arquitectura.md
│   │   └── adr/
│   │       └── ADR-001_monolito_modular.md
│   ├── prompts/
│   ├── generada/
│   ├── auditorias/
│   └── logs/
├── tareas/
│   ├── pendientes/
│   ├── revision/
│   └── terminadas/
├── src/
│   ├── modules/
│   │   ├── usuarios/
│   │   ├── citas/
│   │   └── notificaciones/
│   ├── shared/
│   └── server.js
├── worker/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── infra/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── docker-compose.yml
├── scripts/
├── config/
└── .github/
    └── workflows/
        └── ci.yml
```

## Descripción
- `docs/`: capa de documentación revisable por personas (ver `docs/README.md` de la plantilla).
- `tareas/`: tablero de trabajo; el estado de cada tarea es la carpeta en la que está.
- `docs/logs/`: un log por cada ejecución de tarea, para auditar qué se hizo.
- `src/`: código fuente, organizado según la arquitectura aprobada (aquí, módulos de un monolito modular según ADR-001).
- `tests/`: pruebas automatizadas por tipo.
- `infra/`: contenedores e infraestructura.
- `.env.example`: variables de entorno documentadas, sin valores de secretos.

## Observación
La estructura inicial ayuda a mantener el proyecto ordenado y permite que las auditorías encuentren cada entregable en un lugar predecible.
