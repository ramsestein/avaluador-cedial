# Repositorio del proyecto

> **Tarea:** `T-F00-01` · **Control:** CT-01 · **Documento n.º 1** de `docs/MATRIZ_DOCUMENTAL.md`.
> **Describe:** `ramsestein/avaluador-cedial`, consultado el 2026-12-14 con `git` y con la API de GitHub (solo lectura), desde la cuenta `ramsestein`, que es administradora del repositorio.
> **Sustituye** al borrador del 2026-12-06, que describía otro repositorio (`ailabclinic/avaluador-cedial`), hoy inaccesible.

## 1. Resumen

| Criterio de `T-F00-01` | Estado | Evidencia |
|---|---|---|
| Repositorio git con historial propio, creado desde la plantilla Kodex | `FAIL` | El historial empieza el 2026-10-05, antes de Kodex. La plantilla se incorporó el 2026-12-14 en `f2ad4d4` (§2). No puede cumplirse hacia atrás: excepción propuesta en `docs/specs/adr/` (ADR-001) |
| En GitHub como **privado**, en la cuenta acordada | `FAIL` | Es **público** por decisión del responsable del 2026-12-14 (§3) |
| `origin` apunta al repositorio y la rama principal está sincronizada | `PASS` | §4 |
| Rama principal protegida: sin push directo, forzado ni borrado; Pull Request obligatorio | `FAIL` | Sin protección ni reglas (§5) |
| Las reglas de revisión exigen la aprobación del responsable técnico | `FAIL` | No hay reglas (§5) |
| Escaneo de secretos y alertas de dependencias activados | `PASS` parcial | Escaneo de secretos y protección de push: activados. Alertas de dependencias: desactivadas (§6) |
| Acceso solo para las personas del proyecto, con el mínimo permiso; el agente sin permisos de administración | `PASS` parcial | Un solo colaborador, administrador (§7). El agente trabaja con las credenciales de esa cuenta: no tiene una identidad propia con menos permisos |
| El historial no contiene secretos ni datos reales | `PENDING` | Secretos: sin indicios. Datos reales: el historial conserva dos scripts antiguos con nombres de profesionales (§8) |

**CT-01: no se cumple.** Lo que falta es configuración del repositorio en GitHub. El responsable indicó el 2026-12-14 «No toques el repo» (`docs/peticiones/P-001_20261214-2108.md` §6): no se ha cambiado nada y la decisión queda abierta (§9).

## 2. Identificación e historial

```text
$ gh api repos/ramsestein/avaluador-cedial
{"private": false, "visibility": "public", "fork": false, "default_branch": "main",
 "created_at": "2026-12-14T11:25:00Z", "has_issues": true, "has_pages": false, "license": null,
 "allow_merge_commit": true, "allow_squash_merge": true, "allow_rebase_merge": true,
 "delete_branch_on_merge": false}
```

- URL: `https://github.com/ramsestein/avaluador-cedial`. No es un *fork*. Sin fichero de licencia. GitHub Pages no está activado.
- El repositorio de GitHub se creó el 2026-12-14; su historial es anterior: 37 commits en `main`, el primero del 2026-10-05, con tres firmas de autor distintas. No nació de la plantilla Kodex.
- El repositorio donde se trabajó hasta el 2026-12-10, `ailabclinic/avaluador-cedial`, responde 404 por API, por `git` y en el navegador del responsable. El clon de trabajo lo conserva como remoto `ailabclinic`, con siete ramas que no existen en ningún otro sitio.

## 3. Visibilidad

El repositorio es **público**. El responsable lo decidió el 2026-12-14 al subir el historial («Sube tal cual, público»), sabiendo que incluye el código del motor, las tablas de decisión, las fuentes, el logotipo del hospital y el historial completo. Kodex pide que sea privado (Estándar §3.1; CT-01). Riesgos asociados en `docs/RESUMEN_PROYECTO.md` §15 (R-004, R-009, R-013).

## 4. Remoto y sincronización

```text
$ git remote -v
ailabclinic  https://github.com/ailabclinic/avaluador-cedial.git (fetch)
ailabclinic  https://github.com/ailabclinic/avaluador-cedial.git (push)
origin       https://github.com/ramsestein/avaluador-cedial.git (fetch)
origin       https://github.com/ramsestein/avaluador-cedial.git (push)

$ git ls-remote origin
12c2ff5e5c68ef852fe0fd837def8ab3f1767bcd  HEAD
12c2ff5e5c68ef852fe0fd837def8ab3f1767bcd  refs/heads/main

$ git rev-parse --short main origin/main
12c2ff5
12c2ff5
```

En GitHub solo existe `main`. La rama de trabajo `kodex/arranque-y-cierre` es local: no se ha subido.

## 5. Protección de la rama principal y reglas de revisión

```text
$ gh api repos/ramsestein/avaluador-cedial/branches/main --jq '{protected, protection_enabled: .protection.enabled}'
{"protected": false, "protection_enabled": false}

$ gh api repos/ramsestein/avaluador-cedial/branches/main/protection
{"message": "Branch not protected", …}

$ gh api repos/ramsestein/avaluador-cedial/rulesets --jq length
0
```

`main` admite push directo, push forzado y borrado; no se exige Pull Request ni aprobación, y ninguna comprobación de CI es obligatoria. Los dos últimos commits de `main` (`646882d`, `12c2ff5`) se subieron directamente.

## 6. Escaneo de secretos y dependencias

```text
$ gh api repos/ramsestein/avaluador-cedial --jq .security_and_analysis
{"secret_scanning": {"status": "enabled"},
 "secret_scanning_push_protection": {"status": "enabled"},
 "secret_scanning_non_provider_patterns": {"status": "disabled"},
 "secret_scanning_validity_checks": {"status": "disabled"},
 "dependabot_security_updates": {"status": "disabled"}}

$ gh api repos/ramsestein/avaluador-cedial/vulnerability-alerts -i
HTTP/2.0 404 Not Found        ← las alertas de dependencias no están activadas
```

La aplicación no tiene dependencias en ejecución; las herramientas de desarrollo se auditan en el CI (`scripts/qualitat.py`, comprobación `dependencies`). Además, el workflow `Qualitat` busca secretos en todo el historial en cada cambio.

## 7. Personas con acceso

```text
$ gh api repos/ramsestein/avaluador-cedial/collaborators --jq '.[] | {login, role_name}'
{"login": "ramsestein", "role_name": "admin"}

$ gh api repos/ramsestein/avaluador-cedial/actions/permissions/workflow
{"default_workflow_permissions": "read", "can_approve_pull_request_reviews": false}
```

Una sola cuenta, administradora. Al ser público, cualquiera puede leerlo. El testigo de los workflows es de solo lectura por defecto y no puede aprobar Pull Requests.

## 8. Secretos y datos reales en el historial

- **Secretos.** Búsqueda por patrones (claves privadas, testigos de GitHub, de AWS y de Slack) en los 80 commits más recientes de todas las ramas: sin resultados. GitHub tiene activado el escaneo de secretos y no ha bloqueado ninguna subida. No es una garantía: es una búsqueda por patrones.
- **Datos reales.** Los ejemplos del repositorio se declaran sintéticos. El historial conserva dos scripts de dictamen eliminados del árbol en `646882d`, uno de ellos con los nombres de dos profesionales. Siguen siendo públicos en el historial (R-013). Quitarlos exige reescribir el historial: es una decisión del responsable.

## 9. Qué falta para cumplir CT-01

Todo es configuración en GitHub y decisión del responsable; nada puede hacerlo el agente sin su permiso.

| Qué | Dónde | Observación |
|---|---|---|
| Decidir si el repositorio vuelve a ser privado | Settings → General | En una cuenta gratuita, un repositorio privado no admite protección de ramas ni escaneo de secretos |
| Proteger `main`: Pull Request obligatorio, sin push forzado ni borrado, comprobaciones obligatorias (`Proves`, `Portal`, `Qualitat`, `CodeQL`) | Settings → Rules | Con una sola persona no hay quien apruebe un Pull Request propio: GitHub no deja aprobarse a uno mismo (Q-018) |
| Activar las alertas de dependencias | Settings → Advanced Security | — |
| Decidir qué se hace con el historial que contiene los scripts eliminados | — | R-013 |
