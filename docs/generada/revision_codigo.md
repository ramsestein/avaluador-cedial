# Informe de revisión de código y Pull Requests — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 73
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

## 1. Alcance, fuentes y método

Este informe describe **cómo se han integrado los cambios**, no revisa el código línea a línea. Solo recoge hechos comprobados:

- **Historial git** del clon local: `git log --first-parent origin/main`, `git rev-list --count origin/main`, `git show --stat` (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0). `origin/main` apunta a `bba3021`.
- **Pull requests** n.º 1, 2 y 3, leídas con `gh pr view <n> -R ailabclinic/avaluador-cedial --json reviews,reviewDecision,mergedBy,author,statusCheckRollup,commits,body,state,mergedAt,createdAt`. Se citan como «GitHub, PR #n, consultado el 2026-12-06».
- **Otros datos de GitHub**, solo lectura con `gh api` (peticiones GET): ejecuciones de Actions, estado de protección de `main`, reglas de rama y PR asociadas a cada commit. Se citan como «GitHub, API del repositorio, consultado el 2026-12-06».
- **Contenido de `.github/`** en el commit descrito.

Convención pedida para las personas: «autor» (quien abrió la PR), «misma persona que el autor» u «otra persona». No se dan nombres ni cuentas.

## 2. Qué pide Kodex

| Fuente de Kodex | Requisito |
|---|---|
| Estándar §8 | «Todo cambio debe pasar por un proceso de revisión antes de integrarse», con una checklist de 17 preguntas; «La revisión debe incluir tanto código generado por IA como código escrito manualmente». |
| Estándar §7.6 | «Aplicar estándares de codificación segura y revisión por otra persona en cambios sensibles». |
| Estándar §3.1 | Configurar pull requests, definir revisiones obligatorias y proteger la rama principal. |
| Control CT-51 y tarea T-F07-06 | Todo cambio integrado en la rama principal procede de una PR aprobada por el responsable técnico; los cambios sensibles (autenticación, autorización, datos personales o clínicos, secretos, infraestructura) tienen además la revisión de otra persona; cada PR cita su tarea y sus requisitos; los hallazgos de revisión están cerrados o tienen tarea; no hay dependencias sin justificar ni cambios fuera del alcance de una tarea. |
| Control CT-21 | Plantilla de PR con la checklist del §8 y rama principal protegida. |

## 3. Historia de la rama principal

`origin/main` contiene **13 commits**, de los que **6 están en la línea principal** (`--first-parent`) (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0):

| Orden | Commit | Fecha | Asunto | Cómo llegó a `main` | Tamaño |
|---:|---|---|---|---|---|
| 1 | `e475ceb` | 2026-10-06 | «Initial project upload» | Sin PR | 328 ficheros, 56 896 líneas añadidas |
| 2 | `a9e62ef` | 2026-10-06 | «Merge GitHub initial commit» | Sin PR (fusión local con el commit inicial `5f0dbd9`, creado en GitHub) | — |
| 3 | `a09a123` | 2026-10-08 | «Documenta verificacio i revisio semestral de fonts» | Sin PR | 3 ficheros, +8 −2 |
| 4 | `94bed4d` | 2026-10-08 | «Refocus CEDIAL on medical software» | Sin PR | 161 ficheros, +2 280 −13 977 |
| 5 | `85252f1` | 2026-12-05 | «Merge pull request #1 …» | PR n.º 1 (5 commits) | 99 ficheros, +999 −422 |
| 6 | `bba3021` | 2026-12-05 | «Merge pull request #2 …» | PR n.º 2 (1 commit) | 12 ficheros, +22 −22 |

Recuento:

- **Por PR:** 2 de las 6 entradas de la línea principal, que traen 6 commits. Con sus 2 commits de fusión, son 8 de los 13.
- **Sin PR:** 4 de las 6 entradas de la línea principal, más el commit inicial creado en GitHub: 5 de los 13. GitHub no asocia ninguna PR a esos cinco commits (GitHub, API del repositorio, consultado el 2026-12-06).
- **En volumen**, casi todo el código llegó sin PR: la carga inicial y la reorientación suman más de 59 000 líneas añadidas, frente a 1 021 en las dos PR fusionadas.
- Los cuatro commits sin PR de la línea principal son de octubre de 2026, anteriores al primer workflow de CI, que entra con el commit `b350c8d` de la PR n.º 1 (2026-12-05). **Ningún CI se ejecutó sobre ellos.**
- Esos cuatro commits llevan una identidad de autor git distinta de la del autor de las PR, y GitHub no los vincula a ninguna cuenta (GitHub, API del repositorio, consultado el 2026-12-06).

## 4. Pull requests

### 4.1. Resumen

| | PR n.º 1 | PR n.º 2 | PR n.º 3 |
|---|---|---|---|
| Estado | Fusionada | Fusionada | **Abierta** (esta rama) |
| Quién la abrió | autor | autor | autor |
| Quién la fusionó | misma persona que el autor | misma persona que el autor | — |
| Autoría de los commits | todos atribuidos al autor | atribuido al autor | todos atribuidos al autor |
| Revisiones registradas | 0 | 0 | 0 |
| Revisiones aprobatorias | 0 | 0 | 0 |
| `reviewDecision` | vacío | vacío | vacío |
| Revisores solicitados | 0 | 0 | 0 |
| Comentarios de revisión en el código | 0 | 0 | 0 |
| Commits | 5 | 1 | 3 |
| Tamaño | 99 ficheros, +999 −422 | 12 ficheros, +22 −22 | 23 ficheros, +1 615 −57 |
| Tiempo entre apertura y fusión | 30 min 56 s | 15 s | — |
| CI al fusionar | En verde (4 de 4) | **Sin terminar** | — (en verde a fecha de consulta) |
| Cita tarea o requisito | No | No | No |

Fuente: GitHub, PR #1, PR #2 y PR #3, consultado el 2026-12-06. Las tres PR son obra de la misma persona; el repositorio tiene 5 colaboradores (GitHub, API del repositorio, consultado el 2026-12-06).

### 4.2. PR n.º 1 — «Portabilitat a Windows, exemples reproduïbles, governança M14–M16 i XSS al revisor»

- Abierta el 2026-12-05 a las 12:58:18 UTC y fusionada a las 13:29:14 UTC por la misma persona que el autor. Sin revisiones (GitHub, PR #1, consultado el 2026-12-06).
- Un único comentario en la conversación, del propio autor, de seis caracteres y sin contenido técnico, 15 segundos antes de la fusión (GitHub, PR #1, consultado el 2026-12-06).
- **CI:** la primera ejecución, sobre `b350c8d`, **falló**; la segunda, sobre `19b09bd`, terminó en verde a las 13:05:36 UTC, antes de la fusión. Las cuatro combinaciones figuran en `SUCCESS` (GitHub, API del repositorio y PR #1, consultado el 2026-12-06). El fallo y su arreglo están descritos en el commit `19b09bd` y se ven en `.github/workflows/tests.yml:20-25`.
- La descripción habla de «quatre commits que es poden revisar per separat» y de verificación «en cadascun dels tres commits»; la PR fusionada tiene cinco (GitHub, PR #1, consultado el 2026-12-06).
- Declara un cambio incompatible: «les entrades M15-1.0 i M16-1.0 ja no s’accepten», y que los cambios de contrato y de paquete «continuen pendents d’aprovació institucional» (GitHub, PR #1, consultado el 2026-12-06).

### 4.3. PR n.º 2 — «Corregeix dues etiquetes desactualitzades»

- Abierta a las 13:42:01 UTC y fusionada a las 13:42:16 UTC, quince segundos después, por la misma persona que el autor. Sin revisiones (GitHub, PR #2, consultado el 2026-12-06).
- **Se fusionó antes de que terminara el CI.** La ejecución de la PR empezó a las 13:42:05 UTC y terminó a las 13:43:10 UTC; al fusionar, ninguna de las cuatro comprobaciones había acabado. Terminaron después en `SUCCESS`, igual que la ejecución sobre `main` tras la fusión (GitHub, API del repositorio y PR #2, consultado el 2026-12-06).
- Cambia el texto de un resultado del motor (`motor_cedial/m07.py:187`) y una etiqueta de la CLI (hoy en `motor_cedial/__main__.py:64-66`), y regenera diez ficheros de `sortides/M07/` (commit `9f1aed7`).

### 4.4. PR n.º 3 — «Portal web per a GitHub Pages i correccions del formulari, el revisor i el pipeline»

- Abierta el 2026-12-05 a las 14:48:00 UTC; sigue abierta, sin revisiones ni revisores solicitados (GitHub, PR #3, consultado el 2026-12-06).
- **CI:** las cuatro combinaciones de «Proves» y el job «Construeix el lloc» en `SUCCESS`; «Publica a GitHub Pages» en `SKIPPED` (GitHub, PR #3, consultado el 2026-12-06).
- La descripción separa lo corregido de lo pendiente y de lo no verificado, y avisa de que la publicación requiere la decisión de una persona administradora (GitHub, PR #3, consultado el 2026-12-06; `portal/README.md:42`).

## 5. Reglas del repositorio

| Elemento | Situación en `4de2ff5` |
|---|---|
| Contenido de `.github/` | Solo dos workflows: `.github/workflows/tests.yml:1` y `.github/workflows/portal.yml:1`. |
| Plantilla de PR (`pull_request_template`) | No encontrado en el código ni en specs. |
| `CODEOWNERS` | No encontrado en el código ni en specs. |
| Guía de contribución o reglas de ramas y commits escritas | No encontrado en el código ni en specs. |
| Protección de `main` | La rama figura como **no protegida** y sin comprobaciones obligatorias (GitHub, API del repositorio, consultado el 2026-12-06). |
| Reglas de rama (*rulesets*) | Ninguna: la lista de rulesets y la de reglas activas sobre `main` están vacías (GitHub, API del repositorio, consultado el 2026-12-06). |
| CI en PR | Sí: los dos workflows se disparan en cada pull request (`.github/workflows/tests.yml:3-6`, `.github/workflows/portal.yml:3-7`). No es obligatorio para fusionar. |
| Responsable técnico designado | No encontrado en el código ni en specs. El manual solo lista el rol (`MANUAL-CEDIAL.md:558`). |

Consecuencia comprobable: nada en GitHub impide fusionar sin revisión, fusionar con el CI en curso (ocurrió en la PR n.º 2) o subir commits directamente a `main`. Los cuatro commits sin PR de la línea principal no prueban esto último: son de octubre de 2026, anteriores a la creación de este repositorio en la organización (2026-12-05), y llegaron con el historial del repositorio de origen.

Lo que el propio repositorio recomienda y no aplica todavía: una pipeline institucional debería «requerir revisió de la persona responsable» y aprobación jurídica o institucional cuando el cambio afecta a una regla (`MANUAL-CEDIAL.md:394-395`), y ningún rol debería poder cambiar una regla aprobada y desplegarla «sense una segona revisió» (`MANUAL-CEDIAL.md:563`).

## 6. Cambios sensibles

Kodex exige la revisión de otra persona en los cambios sensibles. Los que constan en el historial:

| Cambio | Dónde | Por qué es sensible | Revisión de otra persona |
|---|---|---|---|
| Corrección de XSS en revisor y pipeline | Commit `95d8400`, PR n.º 1; `revisor/index.html:237`, `pipeline/index.html:35` | Seguridad de entradas | No consta |
| Puertas de gobernanza M14–M16 | Commit `5ffe580`, PR n.º 1; `motor_cedial/m14.py:32-43`, `motor_cedial/m15.py:94-95`, `motor_cedial/m16.py:40-48` | Autorización: qué cuenta como aprobado | No consta |
| Alta del CI | Commits `b350c8d` y `19b09bd`, PR n.º 1; `.github/workflows/tests.yml:8-9` | Infraestructura | No consta |
| Workflow de publicación con permisos de escritura | Commit `4de2ff5`, PR n.º 3 (abierta); `.github/workflows/portal.yml:59-61` | Infraestructura; el sitio sería público aunque el repositorio sea privado (`portal/README.md:21`) | Pendiente: la PR no tiene revisores |
| Carga inicial y reorientación del proyecto | Commits `e475ceb` y `94bed4d`, sin PR | Incluyen todo el motor y sus reglas | No consta; ni siquiera hubo PR |

## 7. Checklist del Estándar §8: evidencia disponible

Respuesta de un revisor a la checklist del §8 para alguna PR: No encontrado en el código ni en specs. Lo que sí se puede leer en el historial:

| Pregunta del §8 | Evidencia en el historial |
|---|---|
| ¿Se han añadido los tests necesarios? | La PR n.º 1 añade `tests/test_exemples.py:1` y `tests/test_escapament_html.py:1` y declara pasar de 147 a 164 tests; la n.º 3 declara 31 nuevos (GitHub, PR #1 y PR #3, consultado el 2026-12-06). |
| ¿Pasan todos los tests? | CI en verde para las tres, con la salvedad de la PR n.º 2 (§4.3). En local, 195 de 195 sobre `4de2ff5` (ejecución local, 2026-12-06, Windows 11, Python 3.12.10, node 24.15.0). |
| ¿Se validan las entradas? | Hay tests de escape y de rechazo de entradas (`tests/test_escapament_html.py:52-60`, `tests/test_m14.py:51-54`). |
| ¿Se han ejecutado los análisis de código, dependencias, secretos y configuración? | No: el CI solo ejecuta los tests y la construcción del sitio (`.github/workflows/tests.yml:27-37`, `.github/workflows/portal.yml:31-32`). |
| ¿Se han añadido dependencias innecesarias? | No hay manifiesto de dependencias; el motor usa solo la biblioteca estándar (`motor_cedial/README.md:5`). Las PR añaden acciones de GitHub (`.github/workflows/tests.yml:28-33`, `.github/workflows/portal.yml:50`, `.github/workflows/portal.yml:68`). |
| ¿Se ha actualizado la documentación? | Los commits de las PR tocan documentación: `motor_cedial/README.md:70` (CI), `portal/README.md:1` y `MANUAL-CEDIAL.md:303` (commits `b350c8d` y `4de2ff5`). |
| ¿Se mantiene la compatibilidad? | La PR n.º 1 declara una incompatibilidad de entradas (§4.2). |
| ¿Se ha revisado el modelo de amenazas y el registro de riesgos? | No encontrado en el código ni en specs. |
| ¿Se han revisado los hallazgos de seguridad y sus excepciones formales? | No encontrado en el código ni en specs. |

**Código generado con IA.** Los nueve commits de las tres PR llevan un trailer `Co-Authored-By` de un asistente de IA (`git log`, ejecución local) y las tres descripciones terminan con la marca de generación del mismo asistente (GitHub, PR #1, PR #2 y PR #3, consultado el 2026-12-06). El Estándar §8 exige revisar también el código generado por IA. Como no hay ninguna revisión registrada y quien fusiona es la misma persona que el autor, **no consta ninguna revisión humana independiente de ese código**.

## 8. Comparación con Kodex y dictamen propuesto

Propuesta de quien redacta, pendiente de la decisión del responsable técnico.

| Requisito | Hecho | Dictamen |
|---|---|---|
| Todo cambio integrado procede de una PR | 5 de 13 commits sin PR, que aportan casi todo el código. | `FAIL` |
| Cada PR está aprobada por el responsable técnico | 0 aprobaciones en 3 PR; no hay responsable técnico designado. | `FAIL` |
| Revisión de otra persona en cambios sensibles | Ninguna revisión de otra persona; cambios sensibles en la PR n.º 1 y en la n.º 3 (§6). | `FAIL` |
| Cada PR cita su tarea y sus requisitos | Ninguna cita tareas ni requisitos; el repositorio no usa tareas de Kodex. | `FAIL` |
| Hallazgos de revisión cerrados o con tarea | No hay hallazgos porque no hay revisiones. Lo que las PR declaran pendiente no tiene tarea ni *issue* (las *issues* están desactivadas). | `FAIL` |
| Sin dependencias injustificadas ni cambios fuera del alcance de una tarea | Sin dependencias de Python nuevas. El alcance no se puede evaluar sin tareas. | `PENDING` |
| CI superado antes de integrar | PR n.º 1: sí. PR n.º 2: fusionada con el CI en curso. Commits sin PR: sin CI. | `FAIL` |
| Plantilla de PR y rama principal protegida | Sin plantilla; `main` sin proteger y sin reglas. | `FAIL` |

**Control CT-51 (propuesto): `FAIL`.** No es una cuestión de matiz: no existe ninguna aprobación registrada de ningún cambio de `main`.

La PR n.º 3 está abierta: es la primera ocasión de aplicar el requisito antes de integrar, con la revisión de otra persona por su workflow de publicación.

## 9. Prácticas que sí constan

- Desde el 2026-12-05 los cambios entran por ramas y PR con descripción, sección de verificación y lista de pendientes (GitHub, PR #1, PR #2 y PR #3, consultado el 2026-12-06).
- Commits pequeños y con mensaje explicativo; la PR n.º 1 separa portabilidad, gobernanza, seguridad y CI en commits distintos (`git log`, ejecución local).
- CI en cuatro combinaciones de sistema y versión en cada PR (`.github/workflows/tests.yml:22-26`), con permisos mínimos por defecto (`.github/workflows/tests.yml:8-9`, `.github/workflows/portal.yml:9-10`).
- Los arreglos llegan con tests que fallaban antes del cambio, según declara el commit `95d8400`.

## 10. No verificado

- **Revisiones fuera de GitHub** (en persona, por mensajería o en otra herramienta): no dejan rastro y no se pueden afirmar ni descartar.
- **Protección de `main`:** la consulta se hizo con una cuenta con permiso de escritura pero sin administración. El detalle de la protección devolvió «Not Found»; el resumen de la rama dice que no está protegida y las reglas activas salen vacías. Una persona administradora debería confirmarlo en la configuración.
- **Quién es el responsable técnico** y si coincide con el autor de las PR: no consta en el repositorio.
- **Cómo se subieron** los cuatro commits sin PR (push directo u otro medio): solo consta que están en la línea principal y que GitHub no les asocia ninguna PR.
- **Calidad del código** en sí: este informe no la valora; véanse el informe de calidad y el registro de defectos, en esta misma carpeta.
