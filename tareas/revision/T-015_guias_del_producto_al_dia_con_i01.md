---
id: T-015
fase: incremento
incremento: "01"
tipo: correccion
titulo: "Las guías del producto dicen lo que añadió el incremento I01"
controles: [CT-26]
depende_de: [T-I01-04]
requisitos: [RF-028, RF-029, RF-030, RF-031, CA-028]
origen: proyecto
peticion: P-001
---

# T-015 — Las guías del producto dicen lo que añadió el incremento I01

**Petición que la origina:** [`P-001`](../../docs/peticiones/P-001_20261214-2108.md) — «Ahora, revisa el repositorio kodex de mi github que dice que revisiones, test y documentación debe tener un proyecto. Pasalo entero por aquí, debemos pasarlo y cumplorlo todo»

**Origen:** la documentación del incremento (`T-I01-08`, [`docs/generada/incrementos/I01/documentacion.md`](../../docs/generada/incrementos/I01/documentacion.md) §§ de documentos del producto, y pregunta `Q-159`) propone `FAIL` para «los documentos del producto afectados por I01 están al día»: `portal/README.md` no dice nada de `/metriques`, la auditoría, los `429`, el tope de 30 s, la copia, la prueba de humo ni el flujo «Verifica el desplegament», y su línea 107 afirma que la contraseña compartida «no identifica qui hi entra ni en deixa registre», que es falso desde `T-002`; `GUIA-VALIDACIO.md` no dice que los cambios quedan anotados ni qué significa «Massa peticions seguides».

## Objetivo
Que quien despliega y quien valida lean en las guías del producto lo que el servidor hace de verdad desde el incremento I01, con las órdenes y opciones exactas, sin cambiar código. El texto sale del código congelado (`44207d0`), no de las specs.

## Cuándo se ejecuta
Antes de la auditoría del incremento (`T-I01-09`) y de la revisión final (`T-F11-02`).

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-04.

## Alcance
- **Puede modificar:** `portal/README.md`, `GUIA-VALIDACIO.md`
- **No debe modificar:** código (`portal/*.py`, páginas, `motor/`, `tests/`: el código está congelado), `motor_cedial/` (ADR-004), `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `railpack.json`, y cualquier fichero que no esté en la lista anterior

## Fuentes que debe leer
- `docs/generada/incrementos/I01/documentacion.md` (qué falta en cada guía) y `Q-158`, `Q-159`
- Código: `portal/serveix.py` (cabecera, `LIMIT_ESCRIPTURES`, `LIMIT_ENTRADES`, `TEMPS_CONNEXIO`, `Entrada`, `autoritzada`, `publica_metriques`, mensaje de `LIM-429`), `portal/auditoria.py` (cabecera y `verifica`), `portal/copia.py`, `portal/fum.py`, `.env.example`, `.github/workflows/desplegament.yml`, `motor/expedient.js` (el aviso que ve la persona cuando el servidor no guarda)

## Comportamientos a implementar
| # | Comportamiento (función, endpoint, regla) | Hallazgo | Test que lo verifica |
|---|---|---|---|
| 1 | `portal/README.md` dice qué queda registrado (registro del servicio y auditoría, con `python portal/auditoria.py verifica`), que `/metriques` pide la credencial, los límites (300 escrituras por minuto, 10 intentos fallidos cada 5 minutos, `429` con su mensaje, 30 s para recibir una petición entera) y deja de decir que no hay registro | `T-I01-08`, filas 9 y del documento | Sin test: es documentación. Se comprueba leyendo cada frase contra el código citado; el log da la línea de código de cada dato |
| 2 | `portal/README.md` explica cómo comprobar un despliegue (navegador, `portal/fum.py` con sus opciones, flujo «Verifica el desplegament») y cómo copiar y restaurar el expediente (`portal/copia.py desa / comprova / restaura`) | `T-I01-08` | Igual que 1; las opciones son las de `--help` de cada orden |
| 3 | `GUIA-VALIDACIO.md` dice que los cambios quedan anotados en una auditoría que solo ve quien administra la aplicación, y qué hacer ante «Massa peticions seguides» | `T-I01-08` | Igual que 1 |

## Ciclo obligatorio para cada comportamiento (test primero)
1. **Rojo:** escribe el test que expresa el comportamiento o el CA. Ejecútalo y comprueba que **falla por el motivo esperado**. Copia la salida en el log.
2. **Verde:** escribe el código mínimo para que pase. Ejecuta el test y copia la salida en el log.
3. **Refactorizar:** simplifica sin cambiar el comportamiento, con el test en verde.
4. **Regresión:** ejecuta la suite completa antes de pasar al siguiente comportamiento.

En las tareas de corrección, el primer test reproduce el defecto (rojo) antes de corregirlo. **Esta tarea solo cambia documentación del producto:** no hay comportamiento ejecutable que un test pueda poner en rojo, y añadir una prueba cambiaría el código congelado. El log lo declara y da, para cada dato nuevo, la línea de código de la que sale.

## Criterios de aceptación
- [ ] Cada dato nuevo de las dos guías tiene su fuente en el código, citada en el log.
- [ ] Ninguna guía afirma algo que el código no hace (en particular, la línea 107 de `portal/README.md`).
- [ ] El código no cambia (`git diff 44207d0 -- portal/*.py motor tests formulari revisor pipeline demo marca` vacío).
- [ ] Las guías siguen en catalán, sin presentar las páginas como prototipo.

## Validaciones obligatorias
```text
git diff --stat 44207d0 -- portal/*.py motor tests formulari revisor pipeline demo marca motor_cedial
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-015_20261215-0101.md`](../../docs/logs/T-015_20261215-0101.md) | Guías del producto al día con I01: auditoría (incluida la dirección que guarda), métricas con credencial, límites y 429, 30 s por petición, comprobar un despliegue (navegador, fum.py, flujo) y copia. Corregida la frase falsa de portal/README.md:107. Solo documentación, sin test (declarado). Q-159 en parte. |
| 2026-12-15 | [`T-015_20261215-0146`](../../docs/logs/T-015_20261215-0146.md) | Corregidas las cinco inexactitudes que encontró la segunda ejecución de T-I01-08 (N-1…N-5): intentos de entrada anotados como anonim, 408 solo si llega la primera línea, entradas del flujo, salida de desa, límite por dirección de red. Código sin cambios. CT-26 PENDING. |
| 2026-12-15 | [`T-015_20261215-0243`](../../docs/logs/T-015_20261215-0243.md) | Tercera ejecución, por TP-2 de T-F08-05: la tabla de carpetas de la guía nombra pendent-de-revisio.txt y resum.txt. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
