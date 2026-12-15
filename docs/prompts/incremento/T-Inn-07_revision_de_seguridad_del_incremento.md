---
id: T-Inn-07
fase: incremento
tipo: documentacion
titulo: "Revisión de seguridad del incremento"
controles: [CT-26]
depende_de: [T-Inn-05]
requisitos: []
origen: incremento
peticion: P-nnn            # petición que abrió el incremento (docs/peticiones/)
---

# T-Inn-07 — Revisión de seguridad del incremento

**Incremento:** `nn` · **Etapa:** Comprobar · **Tipo:** documentación · **Cierra:** CT-26 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Revisar con evidencia en el código la autenticación, autorización por recurso, validación de entradas, tratamiento de datos y errores del módulo, las amenazas de su diseño y los resultados de SAST, SCA y secretos de la CI.

## Cuándo se ejecuta
Tras la limpieza del incremento.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-Inn-05.

## Fuentes que debe leer
- `docs/specs/incrementos/Inn/diseno_tecnico.md`
- `docs/specs/seguridad/modelo_amenazas.md`
- Código del incremento
- Artefactos de CI
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §7.2–§7.4, §7.6

## Salida esperada
- `docs/generada/incrementos/Inn/revision_seguridad.md`

## Criterios de aceptación
- [ ] Cada amenaza del módulo tiene su control verificado con evidencia `ruta:líneas` o un hallazgo.
- [ ] Sin vulnerabilidades críticas o altas sin corrección o excepción propuesta.
- [ ] Los hallazgos tienen criticidad y tarea de corrección.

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
