# Repositorio del proyecto

> **Estado:** BORRADOR generado fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`) y la configuración del repositorio en GitHub consultada el 2026-12-06.
> **Documento(s) de la matriz documental:** n.º 1. Es la salida que Kodex pide a la tarea `T-F00-01` (control CT-01).
> **Fuentes:** comandos `git` sobre un clon limpio y la API de GitHub (solo lectura) con una cuenta que tiene permiso `write` y **no** es administradora. Lo que esa cuenta no puede leer se indica como «no verificable con este permiso».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Resumen

| Criterio de `T-F00-01` | Situación | Evidencia |
|---|---|---|
| Repositorio git con historial propio, creado desde la plantilla Kodex | **No se cumple.** El repositorio no nació de la plantilla y es un *fork* de otro repositorio privado | §2 |
| Alojado en GitHub como **privado**, en la organización acordada | **Se cumple** (privado, organización `ailabclinic`). Que esa sea la organización «acordada» no consta por escrito | §2 |
| `origin` apunta al repositorio y la rama principal local está sincronizada | **Se cumple** en el clon usado para este informe | §3 |
| Rama principal protegida: sin push directo, sin push forzado ni borrado, Pull Request obligatorio | **No se cumple.** `main` no tiene protección ni reglas | §4 |
| Las reglas de revisión exigen la aprobación del responsable técnico | **No se cumple.** No hay reglas; las dos PR integradas las fusionó su autor sin revisión | §4, §5 |
| Escaneo de secretos y alertas de dependencias activados | **No verificable con este permiso.** Debe comprobarlo una persona administradora | §6 |
| Acceso solo para las personas del proyecto, con el mínimo permiso | **Parcial.** Cuatro cuentas con escritura y la cuenta de la organización como administradora; que correspondan a «las personas del proyecto» no consta por escrito | §7 |
| El historial no contiene secretos ni datos reales | **Secretos: sin indicios** en una búsqueda por patrones; no es una garantía. **Datos reales: por confirmar**: hay nombres de dos personas y dos borradores de dictamen sin marca de sintético | §8 |

Control CT-01: **no se cumple hoy.** Lo que falta es configuración que solo puede hacer una persona administradora del repositorio (§9).

## 2. Identificación

Salida de `gh api repos/ailabclinic/avaluador-cedial` (campos relevantes; GitHub, consultado el 2026-12-06):

```json
{"private": true, "visibility": "private", "default_branch": "main", "fork": true,
 "is_template": false, "created_at": "2026-12-05T12:04:57Z", "has_pages": false,
 "allow_auto_merge": false, "delete_branch_on_merge": false, "security_and_analysis": null}
```

- URL: `https://github.com/ailabclinic/avaluador-cedial`.
- Es un *fork* (`"fork": true`) de otro repositorio privado con el mismo nombre, alojado en una cuenta personal. El historial empieza el 2026-10-06 con el commit `e475ceb` («Initial project upload»), no con la plantilla Kodex.
- GitHub Pages no está activado (`"has_pages": false`).

## 3. Remoto y sincronización

```text
$ git remote -v
origin  https://github.com/ailabclinic/avaluador-cedial.git (fetch)
origin  https://github.com/ailabclinic/avaluador-cedial.git (push)

$ git status -sb
## feat/portal-web...origin/feat/portal-web

$ git rev-parse HEAD
4de2ff523f36400b0c76a6ab8a85cb489001db13

$ git rev-list --count origin/main
13
```

## 4. Protección de la rama principal

```text
$ gh api repos/ailabclinic/avaluador-cedial/branches/main --jq '{protected,protection}'
{"protected":false,"protection":{"enabled":false,"required_status_checks":{"checks":[],"contexts":[],"enforcement_level":"off"}}}

$ gh api repos/ailabclinic/avaluador-cedial/rulesets
[]

$ gh api repos/ailabclinic/avaluador-cedial/rules/branches/main
[]
```

`main` admite push directo, push forzado y borrado; ningún check es obligatorio para integrar. El CI existe (`.github/workflows/tests.yml:1-37`) pero no bloquea nada.

## 5. Cómo han llegado los cambios a `main`

Historial de primer padre de `origin/main` (`git log --first-parent origin/main`), sin nombres:

| Commit | Fecha | Cómo llegó |
|---|---|---|
| `e475ceb` | 2026-10-06 | Sin Pull Request («Initial project upload»). Anterior a la creación de este repositorio |
| `a9e62ef` | 2026-10-06 | Sin Pull Request (fusión con el commit inicial creado en GitHub). Anterior a la creación de este repositorio |
| `a09a123` | 2026-10-08 | Sin Pull Request. Anterior a la creación de este repositorio |
| `94bed4d` | 2026-10-08 | Sin Pull Request. Anterior a la creación de este repositorio |
| `85252f1` | 2026-12-05 | Pull Request #1, fusionada por su propio autor, sin revisiones |
| `bba3021` | 2026-12-05 | Pull Request #2, fusionada por su propio autor, sin revisiones |

Los cuatro commits de octubre son anteriores a la creación de este repositorio (2026-12-05, §2): llegaron con el historial del repositorio de origen, sin Pull Request, sin revisión registrada y antes de que existiera el CI. Con el commit inicial que creó GitHub, son 5 de los 13 commits de `main`.

La Pull Request #3 (esta rama) está abierta, sin revisiones. Detalle en `docs/generada/revision_codigo.md`.

## 6. Escaneo de secretos y alertas de dependencias

```text
$ gh api repos/ailabclinic/avaluador-cedial --jq .security_and_analysis
null

$ gh api repos/ailabclinic/avaluador-cedial/secret-scanning/alerts
HTTP 404 Not Found

$ gh api repos/ailabclinic/avaluador-cedial/vulnerability-alerts
HTTP 404 Not Found
```

Con permiso `write` GitHub no devuelve el estado de estas funciones: `null` y `404` pueden significar «desactivado» o «sin permiso para verlo». **No verificable con este permiso.** No hay `.github/dependabot.yml` en el árbol.

## 7. Acceso

`gh api repos/ailabclinic/avaluador-cedial/collaborators` devuelve cinco cuentas: cuatro con rol `write` y la cuenta de la organización con rol `admin`. No se listan aquí por ser datos personales; la lista está en *Settings → Collaborators and teams*. El agente de IA que ha generado este informe ha trabajado con una cuenta de rol `write`, sin permisos de administración.

## 8. Secretos y datos reales en el historial

Búsqueda por patrones de credenciales habituales (claves de AWS, tokens de GitHub y de otras plataformas, claves privadas PEM) sobre todos los parches del historial, excluida la carpeta `referencies/` (documentos normativos): **0 coincidencias**.

```text
$ git log -p --all -- . ':!referencies' | grep -c -E "AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|github_pat_…|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-…|sk-[A-Za-z0-9]{32,}"
0
```

No es un escaneo de secretos completo ni sustituye al de la plataforma. Además:

- El árbol contiene **rutas locales de una persona** (nombre de usuario del sistema) en `MANUAL-CEDIAL.md:232`, `build_patient_discovery_dictamen.py:14-18` y `build_veuclin_cat_dictamen.py:13-16`.
- El árbol contiene **los nombres de dos personas**, con tratamiento profesional y como promotoras de un proyecto, y el nombre de un centro, dentro de un script que maqueta un borrador de dictamen (`build_veuclin_cat_dictamen.py:211-215`). Un segundo script contiene el texto de otro borrador de dictamen sobre un proyecto con nombre (`build_patient_discovery_dictamen.py:366-371`). Ninguno lleva marca de sintético. Si son personas y proyectos reales solo puede confirmarlo alguien del proyecto (`docs/generada/revision_seguridad.md`, hallazgo H-05).
- No se han encontrado direcciones de correo fuera de `referencies/`.
- El repositorio declara que sus ejemplos son sintéticos (`README.md:38`). El formulario de ejemplo sitúa su caso ficticio en un hospital real (`portal/README.md:22`).

## 9. Qué falta para cerrar CT-01

Solo puede hacerlo una persona administradora del repositorio:

1. Proteger `main`: Pull Request obligatorio, al menos una aprobación (la del responsable técnico), checks de CI obligatorios, sin push forzado ni borrado.
2. Activar el escaneo de secretos (con *push protection*) y las alertas de dependencias, o dejar constancia de que el plan de la organización no lo permite.
3. Confirmar por escrito que las cuentas con acceso son las del proyecto y que el permiso de cada una es el mínimo necesario.
4. Decidir cómo se trata el requisito «creado desde la plantilla Kodex» en un repositorio que ya existía (véase `docs/RESUMEN_PROYECTO.md` §16, pregunta Q-001).
