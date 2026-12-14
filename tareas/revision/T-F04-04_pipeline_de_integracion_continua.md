---
id: T-F04-04
fase: 4
tipo: preparacion
titulo: "Pipeline de integración continua"
controles: [CT-18]
depende_de: [T-F04-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F04-04 — Pipeline de integración continua

**Fase:** 4 · Preparación · **Tipo:** preparación técnica · **Cierra:** CT-18 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Configurar el pipeline de CI con los pasos del Estándar §9.1 que apliquen: instalación reproducible, build, linter y análisis estático, tipos, tests unitarios e integración con cobertura, SAST, análisis de dependencias y licencias, escaneo de secretos, escaneo de contenedores e IaC, SBOM, build reproducible y publicación controlada del artefacto versionado.

## Cuándo se ejecuta
Antes de abrir el primer incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F04-02.

## Fuentes que debe leer
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §5.6, §9.1
- `docs/specs/estrategia_testing.md`

## Salida esperada
- `.github/workflows/ci.yml` (o equivalente)

## Criterios de aceptación
- [ ] El pipeline ejecuta cada paso aplicable del Estándar §9.1; los no aplicables se justifican en el log.
- [ ] Un fallo en cualquier paso obligatorio impide integrar.
- [ ] Los informes (tests, cobertura, escaneos, SBOM) se conservan como artefactos.
- [ ] El artefacto se versiona y se publica de forma controlada.

## Validaciones obligatorias
Ejecución del pipeline en una rama de prueba con resultado enlazado en el log.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F04-04_20261214-2154.md`](../../docs/logs/T-F04-04_20261214-2154.md) | CT-18: PENDING. Flujos de calidad, seguridad, SBOM y procedencia configurados y con pruebas de guarda; sin ejecutar en GitHub y main sin proteger. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
