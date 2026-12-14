# ADR-006 — El expediente se guarda en carpetas compartidas con una lista cerrada de ficheros; sin base de datos ni cuentas por usuario

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** (documenta una decisión ya implementada en `12c2ff5`) |
| Fecha | 2026-12-14 |
| Tarea | `T-F02-01` (petición `P-001`) |
| Requisitos y restricciones | RF-027; RF-028; RN-014; RNF-003; RNF-010; R-005, R-011 y R-012; resumen §2 («Fuera del alcance»: cuentas individuales, permisos por usuario y base de datos); control CT-65 |

## Contexto

Las páginas del circuito (formulario, revisor, expediente) necesitan compartir lo que produce cada una sin que la persona descargue y cargue ficheros entre ellas (HU-008). El servidor guarda el expediente en una carpeta de datos con una subcarpeta por etapa y una lista cerrada de nombres (`portal/serveix.py:73-77`): `formulari/` (`formulari.json`, `pendent-de-revisio.txt`), `revisio/` (`revisio.json`) y `M00/` … `M18/` (`entrada.json`, `resultat.json`, `informe.md`, `resum.txt`). Hay un solo expediente, compartido por todo el que entra (`portal/serveix.py:22-23`).

## Problema

Hay que decidir cómo se persiste el expediente y cómo se controla el acceso, en un entorno de validación con datos ficticios, hasta 10 personas y un presupuesto de 20 €/mes (resumen §3.2 y §14).

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Base de datos y cuentas individuales con permisos | Varios expedientes; se sabe quién hizo qué; permisos por rol | Dependencias en ejecución (ADR-007), migraciones, gestión de identidades y recuperación de contraseñas, coste y superficie de ataque que la validación no necesita; el resumen lo deja fuera del alcance |
| B. Solo el navegador (`localStorage`), sin servidor que guarde | Sin datos en el servidor | No se comparte nada entre personas ni entre equipos; era el diseño anterior y se abandonó |
| **C. Ficheros de texto en carpetas del servidor, lista cerrada, una contraseña compartida opcional** | Sin dependencias; cada fichero se abre con su dirección; fácil de copiar y de inspeccionar; escritura atómica | Un solo expediente; no se distingue a las personas; gana la última escritura |

## Decisión

Se mantiene la opción C, ya implementada, y se propone `N/A` para CT-65 (migraciones de base de datos y su reversión: no hay base de datos):

- **Lista cerrada.** Solo se leen y se escriben las rutas de la lista (`portal/serveix.py:172-177`); cualquier otra responde `404`. Lo que alguien deje en la carpeta por otra vía no se sirve (`tests/test_desplegament.py:399`).
- **Solo texto UTF-8, hasta 1 MiB por fichero** (`portal/serveix.py:70`, `portal/serveix.py:384-393`).
- **Escritura atómica.** Se escribe en un fichero provisional y se sustituye con `os.replace`, bajo un cerrojo del proceso (`portal/serveix.py:186-191`): un fichero queda entero o no se toca.
- **Acceso.** Sin variables, abierto a quien tenga la dirección; con `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA`, autenticación básica con una única credencial, comparada en tiempo constante (`portal/serveix.py:223-233`, `portal/serveix.py:304-309`). No hay perfiles ni permisos: quien entra puede leer, cambiar y vaciar.
- **Una sola instancia.** El cerrojo y la carpeta son del proceso: no se escala a varias instancias (RNF-003).
- **Formato versionado.** El estado que reciben las páginas declara `cedial-carpetes-1.0` (`portal/serveix.py:68`, `portal/serveix.py:216-220`).

## Justificación

El expediente es un conjunto pequeño (como máximo 79 ficheros de texto) de datos ficticios. Una base de datos y un sistema de cuentas añadirían más riesgo y más mantenimiento del que quitan, y contradicen la restricción de ejecutar solo con la biblioteca estándar (ADR-007). Lo que se pierde —saber quién hizo qué y poder deshacer— se compensa en I01 con la auditoría (RF-029) y la copia y restauración (RF-030).

## Consecuencias

- **Sin identidad de las personas.** La auditoría solo puede registrar el usuario de la credencial compartida o `anonim` (R-011). No hay control de acceso por rol: el Estándar §7.2 se cumple solo en la parte de autenticación. Se declara como limitación del entorno de validación en `docs/specs/seguridad/modelo_amenazas.md` §5.
- **Gana la última escritura.** Dos personas que guardan el mismo fichero no reciben aviso (`portal/README.md:122`). Aceptado para 5 personas concurrentes (resumen §3.2).
- **Sin cifrado en reposo.** Los ficheros están en claro en el volumen (`portal/README.md:50`). Aceptable solo con datos ficticios (S-001, R-005).
- **Sin volumen, cada despliegue vacía el expediente** (`portal/README.md:119`; R-012).
- **Cambios de formato.** No hay migraciones: un cambio en la lista de ficheros o en el formato exige subir la versión del formato (`cedial-carpetes-1.1`) y decidir qué se hace con lo guardado (`docs/specs/modelo_datos.md` §7).
- Un uso con expedientes reales invalida este ADR: exigiría identidades, permisos, cifrado y, probablemente, una base de datos.
