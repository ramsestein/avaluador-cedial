---
id: T-F09-01
fase: 9
tipo: preparacion
titulo: "Pipeline de despliegue continuo (CD)"
controles: [CT-63]
depende_de: [T-F08-05]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F09-01 — Pipeline de despliegue continuo (CD)

**Fase:** 9 · Despliegue · **Tipo:** preparación técnica · **Cierra:** CT-63 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Configurar el pipeline de CD del Estándar §9.2: selección de la versión aprobada, despliegue en staging, smoke tests, validaciones de integración, aprobación manual para producción, migraciones controladas, despliegue, verificación de servicios, métricas y logs.

## Cuándo se ejecuta
Con la documentación auditada (`T-F08-05`). El agente nunca despliega en producción.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F08-05.

## Fuentes que debe leer
- `docs/specs/arquitectura.md`
- `infra/`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §9.2, §9.3

## Salida esperada
- `.github/workflows/cd.yml` (o equivalente)

## Criterios de aceptación
- [ ] El despliegue a producción exige aprobación humana explícita.
- [ ] Solo se despliegan artefactos versionados y validados por la CI.
- [ ] Las migraciones se ejecutan como paso controlado y separado.
- [ ] El agente no ejecuta el despliegue a producción.

## Validaciones obligatorias
Ejecución del pipeline hasta staging con resultado enlazado en el log.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F09-01_20261214-2349.md`](../../docs/logs/T-F09-01_20261214-2349.md) | Flujo manual «Verifica el desplegament» (prueba de humo contra el servicio desplegado), con 5 pruebas; rojo b83313e, verde b569296. No es un CD clásico: despliega Sliplane desde main. Sin ejecutar en GitHub ni contra un despliegue. CT-63 PENDING. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
