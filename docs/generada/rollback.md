# Rollback y migraciones

> **Tarea:** `T-F09-03` · **Controles:** CT-65 y CT-66 · **Documentos n.º 81 y 82** de `docs/MATRIZ_DOCUMENTAL.md`.
> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`ramsestein`).
> **Describe:** el código del commit `5c089f8`. Las citas `ruta:líneas` son de ese commit.
> **Vocabulario:** el despliegue es el «entorno de validación con datos ficticios» (ADR-009); no hay producción.

**Nunca se ha desplegado y no hay entorno donde ensayar.** Este procedimiento está escrito a partir del código, del README y de los ADR. La prueba del procedimiento está en `PENDING` (§7). Lo que se dice de lo que ofrece Sliplane para volver atrás no se ha comprobado en la plataforma.

## 1. Cuándo se decide un rollback

Se propone volver a la versión anterior si, después de un despliegue (`docs/generada/despliegue.md` §6), ocurre **cualquiera** de estas cosas:

| # | Condición | Cómo se ve |
|---|---|---|
| 1 | La prueba de humo falla (alguna línea `FALLA`, código de salida 1) | `python portal/fum.py <dirección>` (`portal/fum.py:568-602`) o el flujo «Verifica el desplegament» |
| 2 | `/salut` no responde `200 ok` pasados unos minutos (responde `503` si no puede escribir en las carpetas) | `portal/serveix.py:1019-1024`; el *health check* de Sliplane |
| 3 | El motor no carga con la contraseña, o un módulo no se evalúa, en un navegador real (el defecto que corrigió `T-014`) | Comprobación manual de `despliegue.md` §6 |
| 4 | Faltan o han cambiado ficheros del expediente que no deberían | Comparar con la copia previa (`backups_y_restauracion.md`) |
| 5 | Una persona validadora no puede trabajar y no hay arreglo rápido | Aviso de la persona validadora |

Los umbrales numéricos (por ejemplo, cuántos errores `5xx` en `/metriques` bastan) **no están definidos**: «No encontrado en el código ni en specs». Se proponen como pregunta `Q-105`.

**Quién decide:** el responsable técnico, `ramsestein` (propuesta; en el entorno todos los roles los ocupa una sola persona, R-010). Fuera de su disponibilidad no hay sustituto nombrado (`Q-018`).

## 2. Qué se restaura y qué no

- **El código desplegado sí.** Es lo que se reemplaza.
- **El expediente no cambia de formato** y no se revierte con el código: está en el volumen, fuera de la imagen, y sobrevive a los despliegues si hay volumen y `CEDIAL_DADES` (`portal/README.md:120`; ADR-006). Un rollback **no devuelve** el expediente a un estado anterior: si hace falta, se restaura con `portal/copia.py` (§5).
- **Sin volumen, cada despliegue —también el de la vuelta atrás— vacía el expediente** (`portal/README.md:120`). Por eso el volumen es condición para operar.
- **El registro de auditoría** (`<carpeta de datos>/.auditoria/registre.jsonl`) está en el volumen y no forma parte de la copia (`portal/copia.py:20-22`; `docs/specs/modelo_datos.md` §3.3). Una versión anterior que no lo conozca no lo borrará según el código leído (la lista de ficheros es cerrada), pero **no se ha probado** y lo que ocurra en el servicio sin que lo anote queda fuera de la cadena (`Q-106`).

## 3. Versión estable anterior

La «versión estable anterior» es el **último commit de `main` desplegado que pasó la prueba de humo**. Hoy no existe: nunca se ha desplegado, así que **el primer despliegue no tiene a qué volver**. Si el primero falla, se corrige hacia delante o se para el servicio.

A partir del primero, en cada despliegue se anota (plantilla):

| Despliegue | Fecha | Commit de `main` | Prueba de humo | Copia previa | ¿Estable? |
|---|---|---|---|---|---|
| 1 | `PENDING` | `PENDING` | `PENDING` | `PENDING` | `PENDING` |

El commit se obtiene de lo que Sliplane muestra del despliegue; que el servicio lo diga él mismo no está garantizado (`Q-047`): sin `CEDIAL_VERSIO`, el log y `/metriques` dicen una huella del sitio (`lloc-…`), no un commit (`portal/serveix.py:267-272`).

## 4. Migraciones (CT-65)

- **No hay base de datos ni migraciones.** No existe ningún fichero ni carpeta de migraciones en el repositorio (`git ls-files` no devuelve ninguno) y el expediente son ficheros de texto (ADR-006). **`N/A` propuesto para CT-65** (lo aprueba el responsable del proyecto).
- **Lo que sí puede cambiar es el formato de los ficheros**, y tiene su estrategia escrita: subir la versión del formato (`cedial-carpetes-1.0` → `1.1`, `cedial-copia-1.0`), antes de desplegar hacer una copia, y decidir en la tarea qué se hace con lo guardado (`docs/specs/modelo_datos.md` §7, `docs/specs/adr/ADR-006_expediente_en_carpetas_compartidas.md:47`).
- **Hoy no hay cambio de formato que revertir:** `FORMAT_CARPETES = 'cedial-carpetes-1.0'` y la lista `CARPETES` entraron juntas en `646882d` y no han cambiado desde entonces (`portal/serveix.py:106`, `portal/serveix.py:111`; comprobado con `git log -S` y `git log -G` en el historial local). Una versión anterior desde `646882d` lee el mismo expediente.
- **Qué rompería esto:** una versión futura que cambie la lista o el formato. Entonces el rollback **no** puede asumir que el volumen sirve a la versión anterior: habría que restaurar la copia previa al despliegue (§5). Queda como regla del procedimiento: *un despliegue que cambie el formato del expediente exige copia previa y se anota en §3*.
- Cambios de reglas o de contrato de un módulo son una versión nueva del motor o del paquete; los resultados anteriores no se modifican (ADR-004, `modelo_datos.md` §7).

Criterios de `T-F09-03` sobre migraciones: «cada migración es versionada, revisada y con estrategia de compatibilidad» → no hay migraciones (`N/A` propuesto); la estrategia del formato está escrita y es revisable (`modelo_datos.md` §7).

## 5. Procedimiento técnico

Antes de nada (**si el servicio responde**): haz una copia del estado actual, aunque esté mal: `python portal/copia.py desa --origen <dirección> --sortida antes-rollback-AAAAMMDD.zip` (credencial en las variables de entorno; `backups_y_restauracion.md` §3). Así se puede volver a este estado si la vuelta atrás empeora algo. Si el servicio no responde, el volumen sigue ahí (los ficheros no se han tocado).

### Opción A: redesplegar el commit anterior

1. En Sliplane, abre el servicio y busca el despliegue o el commit anterior estable (§3).
2. Redespliega ese commit.
3. Espera a que la construcción termine (pasa la batería entera, `railpack.json:10-15`) y el servicio arranque.

**No verificado:** si Sliplane ofrece redesplegar un commit anterior desde su panel, y con qué pasos, no consta en el código ni en las specs; ADR-009 lo da como el plan (`ADR-009:47`). Si no existe, usa la opción B.

### Opción B: revertir con un Pull Request

1. En GitHub, abre el Pull Request que introdujo el cambio y usa **Revert** (crea un Pull Request nuevo que deshace el cambio) o prepara un commit de reversión en una rama.
2. El responsable técnico lo revisa y lo integra en `main`. Sliplane construye y despliega solo (`portal/README.md:97`).
3. Es más lenta que la A, pero deja el rollback en el historial y pasa por el mismo camino que cualquier cambio. Con `main` sin proteger (CT-21), el responsable podría empujar la reversión directamente; es peor práctica y no se recomienda.

**Ambas dependen de internet en la construcción:** `portal/obte_pyodide.py` descarga el intérprete (INT-004). Si esa descarga no está disponible, la vuelta atrás no construye.

### Verificación posterior (las dos opciones)

1. `python portal/fum.py <dirección> --escriu --exigeix-moduls <N>` sin `FALLA` (`despliegue.md` §6).
2. Navegador: entrar con la contraseña, «Motor a punt», un módulo se evalúa y sigue evaluado tras recargar.
3. Comparar el expediente con la copia previa si hay sospecha de pérdida: `python portal/copia.py desa` y revisar el número de ficheros.
4. Anotar en §3 qué commit queda desplegado y que el despliegue fallido **no** es estable.

### Recuperación del expediente (solo si hace falta)

Si el expediente se perdió o cambió (por ejemplo, un despliegue sin volumen): `python portal/copia.py restaura --copia <zip> --desti <dirección> [--substitueix]`. Comprueba la copia, no escribe nada si la copia es mala y, si falla a mitad, vuelve a dejar lo que había (`portal/copia.py:547-572`). Detalle y prueba en `docs/generada/backups_y_restauracion.md`.

## 6. Comunicación

Avisar a las personas validadoras de que el servicio vuelve a la versión anterior y de que el trabajo posterior a la última copia puede haberse perdido: «No encontrado en el código ni en specs» el canal (`Q-125`).

## 7. Prueba del procedimiento

| Prueba | Estado | Qué hace falta |
|---|---|---|
| Rollback en el entorno de validación (despliegue → versión anterior → prueba de humo) | `PENDING` | Que exista el servicio en Sliplane y al menos dos despliegues: lo hace `ramsestein`, sin tocar el expediente de los validadores (o con una copia previa). Registrar fecha, commits, duración y la salida de `portal/fum.py` |
| Restauración del expediente (la parte de datos) | Probada **en local** el 2026-12-15, no en el entorno | `backups_y_restauracion.md` §4 |

**No hay evidencia de una prueba de rollback**; el criterio «hay evidencia de una prueba de rollback en staging» queda `PENDING`. La razón: no hay staging (ADR-009: un único entorno, aún sin crear).

Plantilla de registro de la prueba (rellena quien la haga):

| Campo | Valor |
|---|---|
| Fecha y hora | `PENDING` |
| Quién | `PENDING` |
| Commit desplegado antes / después de la vuelta atrás | `PENDING` |
| Opción usada (A o B) | `PENDING` |
| Duración hasta que la prueba de humo pasa | `PENDING` |
| Salida de `portal/fum.py` | `PENDING` |
| ¿Se conservó el expediente? (nº de ficheros antes y después) | `PENDING` |

## 8. Estado propuesto de los controles

| Control | Estado | Por qué |
|---|---|---|
| CT-65 | `N/A` propuesto | No hay base de datos ni migraciones (ADR-006, §4). Formato versionado y estrategia escrita |
| CT-66 | `PENDING` | Procedimiento escrito (§1–§6); no está probado, y la primera vuelta atrás no existe. Impacto de migraciones: ninguno (§4) |

Preguntas: `Q-018`, `Q-047`, `Q-125` (canal de aviso); propuestas: `Q-105` (umbrales para decidir un rollback), `Q-106` (qué pasa con la cadena de auditoría si se vuelve a una versión que no la conoce).
