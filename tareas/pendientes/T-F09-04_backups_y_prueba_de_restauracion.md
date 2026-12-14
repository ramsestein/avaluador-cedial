---
id: T-F09-04
fase: 9
tipo: documentacion
titulo: "Backups y prueba de restauración"
controles: [CT-67]
depende_de: [T-F09-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F09-04 — Backups y prueba de restauración

**Fase:** 9 · Despliegue · **Tipo:** documentación · **Cierra:** CT-67 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Documentar la política de backups y registrar una prueba de restauración.

## Cuándo se ejecuta
Tras el plan de despliegue.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F09-02.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §5, §13
- `infra/`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §7.8

## Salida esperada
- `docs/generada/backups_y_restauracion.md`

## Criterios de aceptación
- [ ] Backups cifrados, aislados, protegidos contra borrado y con la frecuencia que exige el RPO.
- [ ] Política de retención y acceso a los backups.
- [ ] Prueba de restauración realizada con fecha, duración y resultado frente al RTO.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| | | |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
