# ADR-006 — El expediente se guarda en carpetas compartidas con una lista cerrada de ficheros; sin base de datos ni cuentas por usuario

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** (documenta una decisión ya implementada en `12c2ff5`) |
| Fecha | 2026-12-14; revisado el 2026-12-15 (`T-F02-01`, segunda ejecución) |
| Tarea | `T-F02-01` (petición `P-001`) |
| Commit de referencia | `5c089f8`: las citas `ruta:líneas` se refieren a ese commit, salvo las que llevan su propio ` @ <commit>` (documentos del repositorio, que cambian) |
| Requisitos y restricciones | RF-027; RF-028; RN-014; RNF-003; RNF-010; R-005, R-011 y R-012; resumen §2 («Fuera del alcance»: cuentas individuales, permisos por usuario y base de datos); control CT-65 |

## Contexto

Las páginas del circuito (formulario, revisor, expediente) comparten lo que produce cada una sin que la persona descargue y cargue ficheros entre ellas (HU-008). El servidor guarda el expediente en una carpeta de datos con una subcarpeta por etapa y una lista cerrada de nombres (`portal/serveix.py:110-115` (`CARPETES = {`)): `formulari/` (`formulari.json`, `pendent-de-revisio.txt`), `revisio/` (`revisio.json`) y `M00/` … `M18/` (`entrada.json`, `resultat.json`, `informe.md`, `resum.txt`). Hay un solo expediente, compartido por todo el que entra (`portal/serveix.py:21-23` (`No hi ha usuaris`)).

## Problema

Hay que decidir cómo se persiste el expediente y cómo se controla el acceso, en un entorno de validación con datos ficticios, hasta 10 personas y 20 €/mes (resumen §3.2 y §14).

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Base de datos y cuentas individuales con permisos | Varios expedientes; se sabe quién hizo qué; permisos por rol | Dependencias en ejecución (ADR-007), migraciones, identidades, coste y superficie de ataque que la validación no necesita; fuera del alcance |
| B. Solo el navegador (`localStorage`) | Sin datos en el servidor | No se comparte nada entre personas; era el diseño anterior |
| **C. Ficheros de texto en carpetas del servidor, lista cerrada, una credencial compartida opcional** | Sin dependencias; cada fichero se abre con su dirección; fácil de copiar e inspeccionar; escritura atómica | Un solo expediente; no se distingue a las personas; gana la última escritura |

## Decisión

Se mantiene la opción C, ya implementada, y se propone `N/A` para CT-65 (migraciones de base de datos: no hay base de datos):

- **Lista cerrada.** Solo se leen y se escriben las rutas de la lista (`portal/serveix.py:592-597` (`def fitxer`)); cualquier otra responde `404`. Lo que alguien deje en la carpeta por otra vía no se sirve (`tests/test_desplegament.py:402` (`test_nothing_but_the_files_of_the_circuit_can_be_stored`)).
- **Solo texto UTF-8, hasta 1 MiB por fichero** (`portal/serveix.py:108` (`LIMIT = 1024 * 1024`), `portal/serveix.py:1083-1095` (`def rebuig`)).
- **Escritura atómica.** Fichero provisional y `os.replace`, bajo un cerrojo del proceso (`portal/serveix.py:632-644` (`os.replace(provisional, fitxer)`)): un fichero queda entero o no se toca.
- **Acceso.** Sin variables, abierto; con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, autenticación básica con una única credencial, comparada en tiempo constante (`portal/serveix.py:690-700` (`def credencial`), `portal/serveix.py:1000-1008` (`hmac.compare_digest`)). No hay perfiles ni permisos.
- **Una sola instancia.** El cerrojo y la carpeta son del proceso: no se escala a varias instancias (RNF-003).
- **Formato versionado.** El estado que reciben las páginas declara `cedial-carpetes-1.0` (`portal/serveix.py:106` (`FORMAT_CARPETES`), `portal/serveix.py:683-688` (`def estat`)).

## Justificación

El expediente es un conjunto pequeño (como máximo 79 ficheros de texto) de datos ficticios. Una base de datos y un sistema de cuentas añadirían más riesgo y mantenimiento del que quitan, y contradicen ADR-007. Lo que se pierde —saber quién hizo qué y poder deshacer— lo compensan, en I01, la auditoría (`T-002`, RF-029) y la copia y restauración (`T-004`, RF-030).

## Consecuencias

- **Sin identidad de las personas.** La auditoría solo registra el usuario de la credencial compartida o `anonim`, y la dirección de red (R-011, `Q-022`). No hay control de acceso por rol: el Estándar §7.2 se cumple solo en la autenticación (`docs/specs/seguridad/modelo_amenazas.md` §9).
- **Gana la última escritura**, sin aviso (`portal/README.md:123 @ 5c089f8` (`Són compartides`)). Aceptado para 5 personas concurrentes (resumen §3.2).
- **Sin cifrado en reposo.** Los ficheros están en claro en el volumen. Aceptable solo con datos ficticios (S-001, R-005).
- **Sin volumen, cada despliegue vacía el expediente** (`portal/README.md:120 @ 5c089f8` (`sense volum, l’expedient es buida`); R-012).
- **Cambios de formato.** Sin migraciones: un cambio en la lista o en el formato exige subir la versión (`cedial-carpetes-1.1`) y decidir qué se hace con lo guardado (`docs/specs/modelo_datos.md` §7).
- Un uso con expedientes reales invalida este ADR.
