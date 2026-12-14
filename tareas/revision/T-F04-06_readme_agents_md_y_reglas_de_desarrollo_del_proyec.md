---
id: T-F04-06
fase: 4
tipo: preparacion
titulo: "README, AGENTS.md y reglas de desarrollo del proyecto"
controles: [CT-20, CT-21]
depende_de: [T-F04-01, T-F04-02]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F04-06 — README, AGENTS.md y reglas de desarrollo del proyecto

**Fase:** 4 · Preparación · **Tipo:** preparación técnica · **Cierra:** CT-20, CT-21 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Completar el README y el `AGENTS.md` del proyecto, documentar las reglas de desarrollo del Estándar §3.1 y §3.4 y crear la plantilla de Pull Request con la checklist de revisión del Estándar §8.

## Cuándo se ejecuta
Antes de abrir el primer incremento.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F04-01, T-F04-02.

## Fuentes que debe leer
- `docs/RESUMEN_PROYECTO.md` §1, §2, §12
- `docs/specs/arquitectura.md`
- `AGENTS.md` (secciones 1 y 2)
- Configuración de calidad de código de `T-F04-02` (umbrales de complejidad, tamaño de funciones y duplicación)
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §3, §8, Anexo A.3
- `docs/basic_specs/documentos_preparacion_repositorio/04_reglas_desarrollo.md`, `05_readme_inicial.md`

## Salida esperada
- `README.md`
- `AGENTS.md`
- `docs/generada/reglas_desarrollo.md`
- `.github/pull_request_template.md`

## Criterios de aceptación
- [ ] El README permite instalar y ejecutar el proyecto desde cero.
- [ ] Las secciones 1 y 2 de `AGENTS.md` reflejan el contexto, el stack y los comandos reales del proyecto.
- [ ] Las reglas cubren ramas (una por fase o incremento), commits, Pull Requests (uno por grupo), revisión obligatoria, nomenclatura, formato, linter, tipado, excepciones, logging, estructura de tests, dependencias y seguridad.
- [ ] Las reglas fijan el ciclo de test primero (rojo → verde → refactorizar, con el test en rojo en un commit anterior al del código) y recogen los umbrales de complejidad, tamaño de funciones y duplicación tal como los configuró `T-F04-02`.
- [ ] La plantilla de PR es la del Pull Request de cada grupo (fase o incremento): reúne el apartado "Qué tienes que revisar" de cada tarea, enlaza sus logs, señala los cambios sensibles e incluye la checklist del Estándar §8 y los IDs de requisito.
- [ ] La protección de la rama principal está configurada (evidencia de la configuración).

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F04-06_20261214-2201.md`](../../docs/logs/T-F04-06_20261214-2201.md) | CT-20: propuesto PASS. CT-21: FAIL mientras main no esté protegida. README, AGENTS §1-§2-§17, reglas de desarrollo y plantilla de PR. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
