---
id: T-F00-01
fase: 0
tipo: preparacion
titulo: "Repositorio git privado del proyecto"
controles: [CT-01]
depende_de: []
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F00-01 — Repositorio git privado del proyecto

**Fase:** 0 · Repositorio · **Tipo:** preparación técnica · **Cierra:** CT-01 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Comprobar y dejar listo el repositorio del proyecto antes de cualquier otra tarea: repositorio git creado desde la plantilla Kodex, alojado en GitHub como privado, con la rama principal protegida, Pull Request obligatorio con la aprobación del responsable técnico, escaneo de secretos activado y acceso solo para las personas del proyecto. Todo se hace con comandos `git`; otras herramientas (como `gh`) son opcionales. Si aún no hay repositorio git, se inicializa con historial propio (`git init`, primer commit con la plantilla). Si no hay conexión, se deja el repositorio local listo y la parte de GitHub pendiente; cuando la haya, el responsable técnico crea en GitHub un repositorio privado y vacío, y se añade como `origin` y se sube la rama principal.

## Cuándo se ejecuta
Lo primero de todo, en cuanto el responsable técnico ha copiado la plantilla (paso 0 del README). La parte local puede hacerse sin conexión; la de GitHub, en cuanto la haya. Puede ejecutarse aunque la puerta 1 no esté superada.

## Antes de empezar
- Esta tarea puede ejecutarse aunque la puerta 1 no esté superada: prepara el repositorio donde se trabaja.
- Tareas de las que depende, en `tareas/terminadas/`: ninguna.

## Fuentes que debe leer
- `README.md` (paso 0)
- `AGENTS.md`
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §3.1, §7.5, §8

## Salida esperada
- `docs/generada/repositorio.md` (URL, visibilidad, protección de la rama principal, reglas de revisión, escaneo de secretos y personas con acceso, con la salida de `git` y capturas de la configuración en GitHub)

## Criterios de aceptación
- [ ] El proyecto es un repositorio git con historial propio, creado desde la plantilla Kodex (sin el historial de la plantilla).
- [ ] El repositorio está en GitHub como **privado**, en la cuenta u organización acordada para el proyecto.
- [ ] El remoto `origin` apunta a ese repositorio y la rama principal local está sincronizada con él.
- [ ] La rama principal está protegida: sin push directo, sin push forzado ni borrado, y con Pull Request obligatorio.
- [ ] Las reglas de revisión exigen la aprobación del responsable técnico antes de integrar.
- [ ] El escaneo de secretos y las alertas de dependencias están activados, si la plataforma lo permite.
- [ ] Solo tienen acceso las personas del proyecto, con el mínimo permiso necesario; el agente no tiene permisos de administración.
- [ ] El historial no contiene secretos ni datos reales.

## Validaciones obligatorias
`git status`, `git log --oneline`, `git remote -v`, `git ls-remote origin` y `git status -sb` tras `git fetch` (rama sincronizada); la visibilidad privada, la protección de la rama principal y el escaneo de secretos se comprueban en la configuración del repositorio en GitHub (captura o, si está disponible, la herramienta de línea de comandos de GitHub). Sin conexión, se registra que la parte de GitHub queda pendiente y la tarea no pasa a revisión.

## Reglas de esta tarea
- Modifica solo lo indicado en la salida esperada.
- Ejecuta las validaciones y registra el resultado real en el log.
- No añadas dependencias que no estén justificadas en `docs/specs/`.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-14 | [`T-F00-01_20261214-2132.md`](../../docs/logs/T-F00-01_20261214-2132.md) | CT-01: FAIL propuesto. Repositorio público y main sin proteger; no se ha tocado por indicación del responsable. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
