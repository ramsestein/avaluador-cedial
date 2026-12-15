---
id: T-F11-02
fase: 11
tipo: documentacion
titulo: "Revisión final y README del proyecto"
controles: [CT-78]
depende_de: [T-F11-01]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F11-02 — Revisión final y README del proyecto

**Fase:** 11 · Cierre · **Tipo:** documentación · **Cierra:** CT-78 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Revisar el repositorio completo al terminar y dejar un README claro para quien llegue sin contexto: qué es el proyecto y para quién, estado, requisitos previos, cómo instalar, configurar, ejecutar y probar, cómo desplegar y operar, qué hay en cada carpeta, dónde está cada documento, roles responsables y limitaciones conocidas.

## Cuándo se ejecuta
Al final, con la trazabilidad completa y antes de la auditoría de cierre.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F11-01.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md`
- `README.md`
- `.env.example`
- `infra/`
- Código y tests
- `docs/generada/`
- `docs/auditorias/`
- `docs/generada/trazabilidad_completa.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §3, §12

## Salida esperada
- `README.md` (final)
- `docs/generada/revision_final.md` (qué se ha revisado, incoherencias encontradas y cómo se han resuelto)

## Criterios de aceptación
- [ ] Una persona sin contexto puede instalar, configurar, ejecutar y probar el proyecto siguiendo solo el README: se comprueba siguiendo los pasos en un entorno limpio y el resultado real queda en el log.
- [ ] Cada comando del README funciona y cada enlace apunta a un fichero existente.
- [ ] Explica qué hay en cada carpeta y enlaza el resumen, la documentación generada, los runbooks y la evidencia de entrega.
- [ ] Recoge el estado del proyecto, las limitaciones y los riesgos residuales conocidos.
- [ ] No contiene secretos ni datos reales.
- [ ] Las incoherencias entre README, código y documentación se listan en la revisión final; las que afectan al código se resuelven con tareas de corrección.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F11-02_20261215-0308.md`](../../docs/logs/T-F11-02_20261215-0308.md) | README final (requisitos, configuración, despliegue y operación, carpetas, documentos, responsables, limitaciones y riesgos) seguido en dos clones limpios: 547 pruebas y puerta en verde. Revisión final con 19 incoherencias: 10 resueltas (README, T-018, resumen del checklist…), 5 ligadas a preguntas abiertas, 2 de código propuestas sin tarea (Q-218). CT-78 PENDING (propuesto FAIL por el criterio 6). |
| 2026-12-15 | [`T-F11-02_20261215-0344`](../../docs/logs/T-F11-02_20261215-0344.md) | Índice docs/README.md reescrito (decía lo de antes de adoptar Kodex), enlace del README a la evidencia de entrega y resumen del checklist recalculado tras la auditoría de cierre. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
