---
id: T-F08-02
fase: 8
tipo: documentacion
titulo: "Documentación de configuración, instalación, ejecución y testing"
controles: [CT-60]
depende_de: [T-F07-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F08-02 — Documentación de configuración, instalación, ejecución y testing

**Fase:** 8 · Documentación · **Tipo:** documentación · **Cierra:** CT-60 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Generar desde el código y la configuración la documentación de la estructura del repositorio, entornos, variables, instalación, ejecución local, ejecución de tests y pipeline de CI.

## Cuándo se ejecuta
Con el código congelado tras `T-F07-07`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F07-07.

## Fuentes que debe leer
- Código
- `.env.example`
- `infra/`
- Configuración de CI

## Salida esperada
- `docs/generada/configuracion_entornos.md`
- `docs/generada/instalacion_y_ejecucion.md`
- `docs/generada/testing.md`

## Criterios de aceptación
- [ ] Cada variable de `.env.example` está documentada.
- [ ] Los entornos documentados coinciden con el resumen §12.
- [ ] Se documenta la estructura real del repositorio.
- [ ] Los comandos documentados existen en el proyecto; los pasos de CI coinciden con la configuración.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F08-02_20261215-0048.md`](../../docs/logs/T-F08-02_20261215-0048.md) | Entornos (10 variables, comprobado qué pasa con valores no válidos), instalación y ejecución (comandos verificados) y testing. Sin Python 3.9. CT-60 PENDING, propuesto PASS. Preguntas Q-119, Q-120. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
