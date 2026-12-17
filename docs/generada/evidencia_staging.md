# Evidencia del entorno de validación

> **Tarea:** `T-F09-05` · **Controles:** CT-68 y CT-69 · **Documentos n.º 79 y 80** de `docs/MATRIZ_DOCUMENTAL.md`.
> **Estado:** plantilla de evidencia. **Todo está en `PENDING`.** Propuesto, pendiente de aprobación del responsable técnico.
> **Describe:** el código del commit `5c089f8`. Las citas `ruta:líneas` son de ese commit.

## 0. Situación

**No hay entorno desplegado.** El servicio no existe en Sliplane, la rama `kodex/arranque-y-cierre` no se ha subido a GitHub y el responsable indicó «No toques el repo» (`docs/RESUMEN_PROYECTO.md:384`: «Todavía no está desplegado ni verificado (`T-F09-05`)»; `Q-044`). Por tanto **este documento no contiene resultados**: contiene lo que hay que comprobar, en qué orden, qué guardar y quién lo hace. No se ha rellenado ningún campo con datos inventados ni deducidos del código.

En este proyecto el «staging» es el único entorno desplegado, «Validación», con datos ficticios (ADR-009). No hay producción y esta tarea no ejecuta nada en ella.

**Quién lo hace:** `ramsestein`, el responsable técnico y administrador del servicio (USR-008, `docs/RESUMEN_PROYECTO.md:132`), cuando haya creado el servicio con `docs/generada/despliegue.md` §5.1. Ningún agente puede cerrar este documento sin él: necesita la cuenta de Sliplane, la dirección y la credencial, y un navegador real. Cada resultado se acompaña de la salida o de una captura; **sin salida, el criterio sigue en `PENDING`**.

## 1. Qué se despliega (criterio 1)

| Campo | Valor |
|---|---|
| Fecha y hora del despliegue | `PENDING` |
| Quién | `PENDING` |
| Dirección del servicio | `PENDING` |
| Commit de `main` desplegado | `PENDING` (Sliplane construye de `main`; ver `despliegue.md` §8, riesgo 3) |
| Versión que dice el servicio (`cedial_info{versio=…}` en `/metriques`, o `version` en el log) | `PENDING` |
| ¿La versión del servicio coincide con el commit? | `PENDING` (sin `CEDIAL_VERSIO` es `lloc-<huella>` y no coincide; `portal/serveix.py:267-272`, `Q-047`) |
| Artefacto | No hay artefacto propio: Sliplane construye con Railpack (`railpack.json`). Guardar el identificador de la construcción que muestre Sliplane: `PENDING` |
| Resultado de la construcción (la batería entera pasa, `railpack.json:13`) | `PENDING`: pegar las últimas líneas del registro de construcción |
| Variables fijadas (solo los **nombres**, nunca los valores) | `PENDING` (lista de `despliegue.md` §4) |
| Volumen montado y valor de `CEDIAL_DADES` | `PENDING` |

## 2. Orden de las comprobaciones

1. Registrar el despliegue (§1) y haber hecho la copia previa (`backups_y_restauracion.md` §2).
2. Infraestructura (§3).
3. Salud y prueba de humo (§4).
4. Motor con contraseña en un navegador real y 20 módulos: los 19 de la cadena y M19, con su firma interna (§5).
5. Integraciones (§6).
6. Logs y métricas (§7).
7. Ensayo de rollback y de restauración si hay tiempo (`rollback.md` §7; `backups_y_restauracion.md` §5).

## 3. Infraestructura verificada (CT-68, criterio 2)

El control CT-68 pide recursos, límites, DNS, certificados, conectividad, accesos y dependencias. La infraestructura es de Sliplane y de Railpack y **no se verifica desde el repositorio** (ADR-003, última fila de su tabla). Cada fila se rellena con lo que muestre la plataforma o con una comprobación externa.

| Qué | Cómo se comprueba | Resultado |
|---|---|---|
| Recursos y límites (CPU, memoria, disco del volumen) | Panel de Sliplane: plan, límites y tamaño del volumen. Comparar con RNF-001 (20 clientes) | `PENDING` |
| DNS | La dirección `https://NOMBRE.sliplane.app` resuelve (`nslookup`) | `PENDING` |
| Certificado y HTTPS | El navegador muestra candado y certificado válido; `portal/fum.py` avisa (`AVÍS`) si la dirección no es `https` (comprobación «Accés») (`portal/fum.py:1-30`) | `PENDING` |
| Conectividad | El servicio responde desde fuera de la red del responsable (por ejemplo, desde el flujo de GitHub «Verifica el desplegament») | `PENDING` |
| Accesos controlados | Con `CEDIAL_USUARI`/`CEDIAL_CONTRASENYA`, la página y `/dades/` piden credencial y `/salut` no (`portal/serveix.py:28-32`, `tests/test_desplegament.py:247`). Quién tiene acceso al panel de Sliplane y al repositorio: lista nominal en el registro de la persona responsable | `PENDING` |
| Usuario que ejecuta el proceso, imagen mínima | Lo pide ADR-003 («Se comprueba en el propio entorno en `T-F09-05`»). Si Sliplane no lo muestra, anotar «No comprobable» | `PENDING` |
| Región de alojamiento | Panel de Sliplane (dato que falta en `Q-029`) | `PENDING` |
| Dependencias externas disponibles | Ninguna en ejecución: el servidor no consulta otros servicios (`portal/serveix.py:26`). La descarga de Pyodide es solo en la construcción (INT-004) | `PENDING` (confirmar construcción correcta) |
| Aislamiento del entorno de pruebas | No hay otro entorno desplegado (ADR-009) | `N/A` propuesto |

## 4. Salud y prueba de humo (CT-69, criterio 3)

Guardar la salida **íntegra**; contiene la identificación de la prueba (`fum-<prueba>-<número>`) con la que se busca en el log del servicio (`portal/fum.py:1-30`).

| Prueba | Orden | Qué guardar | Resultado |
|---|---|---|---|
| Salud | `GET <dirección>/salut` → `200` y `ok` sin credencial | Salida de `curl -i` | `PENDING` |
| Prueba de humo, solo lectura | `python portal/fum.py <dirección>` (credencial en variables de entorno) | Las nueve líneas y la última («La prova de fum ha passat: no falla cap comprovació.», `portal/fum.py:601 @ 5c089f8`) y el código de salida | `PENDING` |
| Prueba de humo con escritura y 20 módulos | `python portal/fum.py <dirección> --escriu --exigeix-moduls 20`, **después** de evaluar los 20 módulos en el navegador (§5) | Ídem | `PENDING` |
| La misma, desde GitHub | Flujo «Verifica el desplegament» (`.github/workflows/desplegament.yml`), con los secretos `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` si el servicio tiene contraseña | Enlace a la ejecución | `PENDING` |

Nota: `--escriu` solo escribe el fichero `formulari/pendent-de-revisio.txt` si no existe y lo quita al terminar (`portal/fum.py:21-27`); entre comprobarlo y escribirlo no hay protección, y si alguien envía el formulario en ese instante puede pisarse su aviso (`Q-066`).

## 5. Motor con contraseña y 20 módulos (criterio 3, T-014 y T-032)

El defecto de `T-014` (con contraseña el motor no cargaba) se corrigió en el código: `motor/treballador.mjs:15` y `motor/index.html:381` piden los ficheros con `credentials: 'same-origin'`. La batería lo comprueba leyendo el código, **no en un navegador contra un servicio con contraseña**; solo se vio en el navegador del entorno de desarrollo (`docs/logs/T-014_20261215-0023.md`, «Qué tienes que revisar»). Esta es la primera comprobación real con contraseña y con el servicio de Sliplane.

| Paso | Qué hacer | Qué guardar | Resultado |
|---|---|---|---|
| 1 | En un navegador real (Chrome o Edge, RNF-007; opcionalmente Firefox y Safari, `Q-041`), abrir la dirección y entrar con la credencial | Navegador y versión | `PENDING` |
| 2 | Abrir «Obre l’expedient». La página tiene que decir «Motor a punt» | Captura | `PENDING` |
| 3 | Con el servicio con contraseña, comprobar en la consola de red que los ficheros del motor se piden con credencial y responden 200 (no 401) | Captura de red | `PENDING` |
| 4 | Poner la entrada del expediente sintético y pulsar «Avalua tots els mòduls que tenen entrada» | Captura de la tabla con los 19 módulos de la cadena con resultado | `PENDING` |
| 4b | En «Avalua un mòdul», elegir M19, pulsar «Fes servir l’entrada de l’expedient sintètic» y «Avalua»; después, firmar con datos ficticios en «Signa el dictamen» | Captura del dictamen firmado y de la carpeta `M19` con `dictamen-signat.md` y `signatura.json` | `PENDING` |
| 5 | Recargar: los 20 módulos siguen evaluados, con la firma de M19, y la tabla tiene la columna «Carpeta» (`portal/README.md:97`) | Captura | `PENDING` |
| 6 | `python portal/fum.py <dirección> --exigeix-moduls 20` | Salida (§4) | `PENDING` |

KPI-01: 19 de 19 módulos de la cadena evaluables en el entorno desplegado, y M19 además (`docs/RESUMEN_PROYECTO.md:107`). Rendimiento: lo medido en `T-007` es en local, no aquí (`Q-071`); si se quiere, `tests/performance/carrega.py` con `--adreca` mide solo lectura.

## 6. Integraciones (criterio 4)

Las integraciones de `docs/RESUMEN_PROYECTO.md:314-317`:

| INT | Qué es | Cómo se verifica en el entorno | Resultado |
|---|---|---|---|
| INT-001 | GitHub: repositorio y Actions | La construcción lee el repositorio; el flujo «Verifica el desplegament» llega a la dirección | `PENDING` |
| INT-002 | Fuentes normativas (consulta manual, fuera de la ejecución) | No se ejecuta en el servicio | `N/A` propuesto |
| INT-003 | Sliplane: construcción, HTTPS, *health check* `/salut` | Construcción correcta (§1); el panel muestra el servicio sano (captura) | `PENDING` |
| INT-004 | Pyodide: descarga durante la construcción, verificada contra `portal/pyodide.lock.json` | Registro de construcción: paso `obte_pyodide.py` correcto | `PENDING` |

## 7. Logs y métricas (criterio 5)

| Qué | Cómo | Qué guardar | Resultado |
|---|---|---|---|
| Log del servicio | En Sliplane, ver el log: una línea JSON por petición, con `service`, `environment`, `version`, `correlation_id`, `operation`, `status` y `duration_ms`, sin contenido del expediente ni credenciales (`portal/serveix.py:34-38`). Buscar el identificador que escribió la prueba de humo | Tres líneas de ejemplo (sin datos) y la línea de la prueba de humo | `PENDING` |
| Línea de arranque | `Servei engegat a …: N fitxers, amb contrasenya.` (`portal/serveix.py:1235-1247`) | La línea | `PENDING` |
| Métricas | `GET <dirección>/metriques` (con credencial si la hay): `cedial_info{versio,entorn}`, `cedial_peticions_total`, `cedial_errors_total`, `cedial_moduls_avaluats`, etc. (`portal/serveix.py:445-526`) | La respuesta completa | `PENDING` |
| Entorno y versión correctos | `entorn="validacio"` | Línea `cedial_info` | `PENDING` |
| Límite de escrituras en vigor | No hay métrica que lo diga (`Q-086`); anotar el valor de la variable | Valor | `PENDING` |
| Alertas: `AL-01` (`/salut` sin `200`), `AL-02` (`503` `SAL-503`) y `AL-14` (`access: obert`) como mínimo | No hay evaluador continuo de alertas (ADR-008; `Q-024`), pero el catálogo `AL-01`…`AL-14` está en el diseño (`docs/specs/observabilidad.md:195-208 @ 5c089f8`) y `docs/generada/observabilidad/alertas.md` pide, tras el primer despliegue, anotar qué avisos y métricas de recursos ofrece Sliplane (`AL-01`, `AL-02`, `AL-05`, `AL-06`) y ejecutar su procedimiento de prueba (§4 y §5, punto 3). Mirar: (1) en el panel de Sliplane, qué hace la comprobación de salud sobre `/salut` ante un fallo y a quién avisa (`AL-01`, `AL-02`); (2) provocar `AL-01`/`AL-02` como dice `alertas.md` §4 y anotar qué aviso llega y en cuánto tiempo; (3) `AL-14`: la línea de arranque dice `access: amb contrasenya` y `fum.py` no avisa de acceso abierto; (4) qué métricas de CPU, memoria y volumen ofrece el plan (`AL-05`, `AL-06`) | Captura o texto del aviso (o de su ausencia), la hora de la prueba y los avisos que ofrece el plan; la salida de `fum.py` y la línea de arranque para `AL-14` | `PENDING` |

## 8. Resultado propuesto

| Criterio de `T-F09-05` | Estado | Quién lo cierra |
|---|---|---|
| Versión, commit y artefacto desplegado | `PENDING` | `ramsestein`, §1 |
| Infraestructura verificada | `PENDING` | `ramsestein`, §3 (con datos de Sliplane) |
| Health checks y smoke tests con evidencia | `PENDING` | `ramsestein`, §4 y §5 |
| Cada integración INT verificada | `PENDING` | `ramsestein`, §6 |
| Logs y métricas visibles tras el despliegue | `PENDING` | `ramsestein`, §7 |

CT-68: `PENDING` (la fila actual del checklist propone `N/A`; ya hay infraestructura ajena —Sliplane— que verificar, ADR-003). CT-69: `PENDING`.

Preguntas relacionadas: `Q-008`, `Q-024`, `Q-029`, `Q-044`, `Q-047`, `Q-066`, `Q-071`, `Q-086`; propuesta: `Q-109` (quién y cuándo despliega y firma esta evidencia, y quién comprueba con un navegador real distinto del de desarrollo).
