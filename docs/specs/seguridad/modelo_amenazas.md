# Modelo de amenazas — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico (`T-F02-01`, petición `P-001`).
> **Método:** inventario de activos, fronteras de confianza y análisis STRIDE por componente. Impacto y probabilidad: A (alto), M (medio), B (bajo), como en el resumen §15.
> **Citas:** comprobadas el 2026-12-14 contra el commit `73e21de`. `T-F04-03` está modificando `portal/serveix.py` en paralelo.
> **Supuesto de partida (S-001, S-002):** el servicio es un entorno de validación con datos ficticios y sin producción. Varias amenazas se aceptan solo bajo ese supuesto; un uso con datos reales invalida este documento.

## 1. Alcance

Todo lo que hay en `docs/specs/arquitectura.md`: motor, páginas, constructor, servidor, carpeta de datos, órdenes de operación a construir, y las integraciones INT-001 a INT-004. Queda fuera la seguridad interna de GitHub y de Sliplane, que se toman como proveedores.

## 2. Inventario de activos

| ID | Activo | Qué hay que proteger | Dónde | Clasificación |
|---|---|---|---|---|
| AC-01 | Reglas del motor y sus paquetes | Integridad: un cambio sin revisión altera propuestas reguladoras | `motor_cedial/`, `lock` de cada paquete | Pública |
| AC-02 | Expediente del entorno de validación | Integridad y disponibilidad; confidencialidad baja (ficticio) | Carpeta de datos (`portal/serveix.py:60-61`) | Ficticia |
| AC-03 | Credencial compartida | Confidencialidad | Variables de la plataforma (`portal/serveix.py:56`) | Secreto |
| AC-04 | Sitio construido e intérprete | Integridad: es el código que ejecuta el navegador de cada persona | `_site/`, `portal/pyodide.lock.json` | Pública |
| AC-05 | Registro de auditoría (a construir) | Integridad y disponibilidad | `<carpeta de datos>/.auditoria/` | Interna |
| AC-06 | Log y métricas (a construir) | Que no contengan secretos ni contenido | Salida estándar; `/metriques` | Interna |
| AC-07 | Copias del expediente (a construir) | Integridad; custodia | Donde las guarde el administrador | Ficticia |
| AC-08 | Repositorio y CI | Integridad del código y de los workflows | GitHub (INT-001) | Pública |
| AC-09 | Cuenta y configuración de la plataforma | Control del despliegue, de las variables y del volumen | Sliplane (INT-003) | Secreto |
| AC-10 | Identidad del hospital (marca) | Que no se interprete como respaldo institucional | `marca/` (R-009) | Pública |
| AC-11 | Navegador de cada persona | Que el sitio no ejecute ni envíe nada ajeno | Equipo del usuario | — |

Componentes e integraciones cubiertos: formulario, revisor, página del expediente, pipeline y demostración (A-06, A-07, A-15); motor y línea de órdenes (A-07, A-15, A-18); constructor y obtención de Pyodide (A-08); servidor: sitio, carpetas, acceso y salud (A-01 … A-06, A-09, A-13, A-16); registro, métricas, auditoría y límite, a construir (A-02, A-09, A-11, A-12, A-13, A-21); copia y prueba de humo, a construir (A-19, A-20); INT-001 (A-17), INT-002 (A-22), INT-003 (A-03, A-08, A-23), INT-004 (A-08).

## 3. Fronteras de confianza

```mermaid
flowchart LR
  subgraph F0["Internet — no fiable"]
    ANON["Cualquiera con la dirección"]
    VAL["Validador con la contraseña"]
  end
  subgraph F1["Plataforma — proveedor"]
    PROXY["Proxy HTTPS"]
    subgraph F2["Proceso del servidor"]
      SRV["portal/serveix.py"]
    end
    VOL[("Volumen de datos")]
    VARS["Variables con la credencial"]
  end
  subgraph F3["Cadena de construcción"]
    GH["GitHub: código y Actions"]
    RP["Railpack"]
    PYO["Publicaciones de Pyodide"]
  end
  subgraph F4["Navegador del usuario"]
    PAG["Páginas + motor en Pyodide"]
  end
  ANON -- "① HTTPS" --> PROXY
  VAL -- "① HTTPS + credencial" --> PROXY
  PROXY -- "② HTTP" --> SRV
  SRV -- "③ ficheros" --> VOL
  VARS -- "④" --> SRV
  GH -- "⑤" --> RP --> SRV
  PYO -- "⑥ descarga verificada" --> RP
  SRV -- "⑦ sitio y estado" --> PAG
```

| Frontera | Qué la cruza | Control principal |
|---|---|---|
| ① Internet → plataforma | Toda petición | HTTPS de la plataforma (a verificar en `T-F09-05`); credencial opcional |
| ② Proxy → proceso | Peticiones HTTP; la dirección que ve el proceso puede ser la del proxy | Validación de rutas, métodos, tamaños y credencial en el proceso |
| ③ Proceso → volumen | Texto de la lista cerrada | Lista cerrada, UTF-8, 1 MiB, escritura atómica |
| ④ Plataforma → proceso | Credencial y configuración | Variables de entorno; no se registran |
| ⑤ GitHub → despliegue | El código que se ejecuta | Batería en la construcción; **rama principal sin proteger** (R-003) |
| ⑥ Pyodide → construcción | El intérprete | Tamaño y SHA-256 contra el `lock` |
| ⑦ Servidor → navegador | Código y datos guardados por terceros | CSP, tipos exactos, escapado, verificación del paquete del motor |

## 4. Actores de amenaza

| Actor | Capacidad | Motivación |
|---|---|---|
| Anónimo en Internet | Conoce o adivina la dirección; sin credencial | Curiosidad, vandalismo, automatismos |
| Persona con la contraseña | Leer, cambiar y vaciar el expediente | Error; menos probable, mala fe |
| Quien obtiene acceso a la cuenta de GitHub o de Sliplane | Cambiar el código, las variables o el volumen | Ataque dirigido |
| Tercero en la cadena de suministro | Alterar un artefacto de construcción | Ataque oportunista |
| El propio equipo | Desplegar un cambio sin segunda revisión (R-003, R-010) | Error |

## 5. Amenazas

Los controles «a construir» llevan la tarea que los construye. «Riesgo» es el residual con los controles existentes y los previstos.

| ID | STRIDE | Amenaza | Activo | Impacto | Prob. | Controles existentes | Controles a construir | Riesgo residual | R |
|---|---|---|---|---|---|---|---|---|---|
| A-01 | S | El servicio se despliega sin `CEDIAL_USUARI` y `CEDIAL_CONTRASENYA` y queda abierto: cualquiera con la dirección lee, cambia y vacía el expediente | AC-02 | M | M | Con una sola de las dos variables no arranca (`portal/serveix.py:223-233`; `tests/test_desplegament.py:585`); `X-Robots-Tag: noindex` (`portal/serveix.py:123`) | La línea de arranque del log dice si el acceso es abierto (`T-F04-03`); la prueba de humo avisa si el sitio responde sin credencial (`T-005`); RS-03 | M — abrir el sitio es una opción legítima del diseño; depende de la configuración | R-011, R-005 |
| A-02 | S | Fuerza bruta contra la contraseña compartida | AC-03 | M | M | Comparación en tiempo constante (`portal/serveix.py:304-309`) | Auditoría de cada autenticación fallida (`T-002`); métrica y alerta (`T-001`); bloqueo tras 10 fallos en 5 minutos (`T-003`). **El bloqueo no impide el ataque** (una credencial correcta pasa también durante el bloqueo): la defensa es la longitud de la contraseña (RS-03) | M | R-016 (propuesto) |
| A-03 | I | La credencial se expone: viaja sin HTTPS, queda en un log o entra en el repositorio | AC-03 | A | B | Variables fuera del repositorio; escaneo de secretos en el CI (`.github/workflows/qualitat.yml:53-63`) | El log no escribe nunca `Authorization`, el cuerpo ni la consulta (`T-F04-03`; `tests/test_observabilitat.py:192`); las órdenes de operación leen la credencial de variables de entorno (`T-004`, `T-005`); HTTPS obligatorio, a verificar en `T-F09-05` | B | R-016 (propuesto) |
| A-04 | T | Alguien con acceso cambia o vacía el expediente, por error o a propósito | AC-02 | M | A | Solo datos ficticios; «vaciar» es una acción explícita (`GUIA-VALIDACIO.md:18`) | Auditoría con huella de antes y después (`T-002`); copia y restauración (`T-004`); límite de escrituras (`T-003`) | M — se detecta y se recupera, no se impide | R-011 |
| A-05 | T, E | Escritura o lectura fuera de la lista cerrada (recorrido de directorios, nombres inesperados) | AC-02, servidor | A | B | Una ruta solo es válida si tiene exactamente dos tramos y los dos están en la lista (`portal/serveix.py:172-177`); nada ajeno se sirve (`tests/test_desplegament.py:399`); el sitio se sirve desde memoria, no desde el disco (`portal/serveix.py:133-151`; `tests/test_desplegament.py:153`) | — | B | — |
| A-06 | T, E | Un texto guardado en las carpetas se ejecuta en el navegador de otra persona (XSS almacenado) | AC-11 | A | M | El estado viaja como JSON en ASCII, que no puede cerrar el script (`portal/serveix.py:219-220`; `tests/test_desplegament.py:484`); los ficheros se sirven como `application/json` o `text/plain` con `nosniff`, nunca como HTML (`portal/serveix.py:82-96`); las páginas escapan lo que insertan (`tests/test_escapament_html.py:104-129`; `tests/test_motor_navegador.py:367`; `tests/test_portal.py:252`); CSP sin orígenes externos y `connect-src 'self'` (`portal/serveix.py:102-115`) | Revisión de seguridad del incremento (`T-I01-07`) y análisis dinámico en el CI (`.github/workflows/qualitat.yml:92-98`) | M — la CSP admite `'unsafe-inline'` en scripts (`portal/serveix.py:105`): un fallo de escapado se ejecutaría. La CSP impide enviar datos fuera, no la ejecución | R-005 |
| A-07 | T | Un fichero del motor llega alterado al navegador | AC-01, AC-04 | A | B | El navegador verifica la huella de cada fichero contra el manifiesto antes de montarlo (`motor/executor.mjs:79-99`; `tests/test_motor_navegador.py:578`) y solo pide ficheros de su origen (`motor/treballador.mjs:10-17`; `tests/test_motor_navegador.py:324`); cada módulo verifica su paquete contra el `lock` (RN-005) | — | B frente a corrupción; **no protege frente a un servidor comprometido**, que serviría manifiesto y ficheros coherentes. El contraste es la línea de órdenes desde el repositorio | — |
| A-08 | T | Un artefacto de construcción se altera: Pyodide, una herramienta de desarrollo, una acción de GitHub o la imagen de Railpack | AC-04, AC-08 | A | B | Pyodide: tamaño y SHA-256 del archivo y de cada fichero (`portal/obte_pyodide.py:65-83`; `tests/test_motor_navegador.py:169-221`). Herramientas: versiones y huellas fijadas en `requirements-dev.txt`, fuera de la aplicación (ADR-007). SBOM en `docs/generada/sbom.json` | Auditoría de dependencias y SBOM en cada cambio (`T-F04-04`, `T-F07-02`) | M — las acciones de GitHub están fijadas por etiqueta, no por huella (`.github/workflows/tests.yml:28-33`), y la imagen la produce un tercero (ADR-003) | R-014, R-018 (propuestos) |
| A-09 | D | Agotamiento de recursos: conexiones lentas que retienen hilos, ráfagas de peticiones, lecturas repetidas del estado completo, crecimiento de la auditoría | Servidor, AC-02 | M | M | 1 MiB por fichero y cuerpo que no se lee si lo supera (`portal/serveix.py:368-369`, `:386-387`); la lista cerrada acota el expediente a 79 ficheros; el sitio se sirve desde memoria | Tiempo máximo por conexión de 30 s y límite de 300 escrituras por minuto (`T-003`); métricas de latencia y de tamaño (`T-001`); medida de la capacidad (`T-007`) | M — no hay tope de hilos ni de lecturas; el servidor confía en el proxy de la plataforma, que no se ha verificado | R-015 (propuesto) |
| A-10 | D | El bloqueo por autenticaciones fallidas deja fuera a los usuarios legítimos que comparten dirección detrás del proxy | Disponibilidad | M | B | — | El bloqueo solo afecta a peticiones con credencial no válida; la petición sin credencial sigue recibiendo `401` y la credencial correcta pasa (`docs/specs/api/README.md` §6) | B | — |
| A-11 | R | Nadie puede demostrar quién hizo un cambio: no hay identidades individuales | AC-02 | M | A | — | Auditoría con actor (cuenta compartida o `anonim`), origen, momento y `correlation_id` (`T-002`) | M — se sabe qué y cuándo, no quién. Aceptado en validación (ADR-006) | R-011 |
| A-12 | T, R | Alguien con acceso al volumen altera o borra el registro de auditoría | AC-05 | M | B | — | Encadenamiento por huellas y orden de verificación; el fichero no se sirve por HTTP ni lo borra «vaciar» (`T-002`) | M — borrar el fichero entero, o un despliegue sin volumen, elimina el registro sin dejar rastro, salvo que la última huella se haya guardado fuera | R-017 (propuesto) |
| A-13 | I | Un error revela detalles internos | Servidor | B | A | La cabecera `Server` no dice versiones (`portal/serveix.py:262-263`) | **Defecto existente:** el `500` de escritura devuelve el texto de la excepción del sistema, que puede incluir la ruta de la carpeta de datos (`portal/serveix.py:397`). Lo corrige `T-F04-03`: `DAD-500` e `INT-500` sin detalle, que va solo al log (`tests/test_observabilitat.py:179`) | B, una vez corregido | — |
| A-14 | I | Alguien introduce datos personales reales o de pacientes en un expediente compartido y sin cifrar | AC-02 | A | M | Avisos de uso (`formulari/index.html:93`; `GUIA-VALIDACIO.md:8-9`); «vaciar» lo borra para todos | Ninguno técnico. Procedimiento de incidente en `T-F10-02` | A/M, el del resumen | R-005 |
| A-15 | E, D | Una entrada maliciosa hace que el motor ejecute algo o bloquee el navegador | AC-11 | M | B | El motor valida la entrada contra su contrato; rechaza claves duplicadas y más de 100 niveles (`motor_cedial/__main__.py:14`, `:58-70`; `tests/test_cli.py:149`); 5 MiB como máximo en el navegador (`motor/executor.mjs:10`; `tests/test_motor_navegador.py:585`); 120 s de tiempo máximo (`motor/expedient.js:25`, `:471`); se ejecuta en un hilo aparte. **El servidor nunca interpreta lo guardado** (RN-015) | — | B | — |
| A-16 | S, T | Una página de otro sitio hace que el navegador de un validador cambie o vacíe el expediente (CSRF), o lo enmarca (clickjacking) | AC-02 | M | B | El estado solo cambia con `PUT` y `DELETE`, que desde otro origen exigen una comprobación previa `OPTIONS`: responde `501` y no hay cabeceras CORS (`tests/test_desplegament.py:435-436`); `form-action 'none'` y `frame-ancestors 'none'` (`portal/serveix.py:112-113`); `X-Frame-Options: DENY` | Test explícito de que ninguna respuesta lleva `Access-Control-Allow-Origin` (`T-003`) | B | — |
| A-17 | T, E | Un cambio llega a la rama desplegada sin revisión de otra persona, o un workflow se modifica | AC-08 | A | A | Ni el CI ni la construcción publican una versión con un test en rojo (`tests/test_desplegament.py:42`; `tests/test_workflows.py:43-87`); los workflows declaran permisos mínimos (`.github/workflows/tests.yml:8-9`); CodeQL y escaneo de secretos | Depende de una decisión del responsable (Q-018, Q-019): el agente no cambia la configuración del repositorio | A | R-003, R-010 |
| A-18 | T | Un resultado guardado se presenta como calculado por el motor sin serlo | AC-01, AC-02 | M | M | La página solo da un módulo por evaluado si el resultado corresponde a su entrada (`motor/expedient.js:71-84`); un expediente cargado se vuelve a evaluar (`motor/expedient.js:379`; `motor/index.html:160`); todo resultado se marca «prototip no aprovat» (`motor_cedial/__main__.py:159`) | KPI-01 cuenta ficheros `resultat.json`: **no verifica que sean auténticos** (`docs/specs/observabilidad.md` §5) | M | R-001 |
| A-19 | T, I | Una copia del expediente se altera o se pierde; una copia manipulada escribe fuera de la lista al restaurar | AC-07 | M | B | — | El manifiesto detecta corrupción; `restaura` valida todo antes de escribir y solo escribe rutas de la lista cerrada, sin extraer el zip al disco (`T-004`). La copia no va cifrada | M — quien altera la copia puede rehacer el manifiesto: la integridad depende de la custodia | — |
| A-20 | T | La prueba de humo, lanzada contra el entorno compartido, destruye trabajo de los validadores | AC-02 | M | B | — | Por defecto solo lee; con `--escriu`, solo usa `formulari/pendent-de-revisio.txt`, y únicamente si no existe (`T-005`) | B | — |
| A-21 | T | Inyección en el log a través de la ruta, de la consulta o del identificador de correlación | AC-06 | B | M | — | Una línea JSON en ASCII por petición; ruta sin la consulta y de 200 caracteres como máximo; `X-Correlation-ID` solo si cumple el patrón (`T-F04-03`; `tests/test_observabilitat.py:135`, `:282`) | B | — |
| A-22 | T | Una fuente normativa queda obsoleta o se registra mal | AC-01 | A | M | Revisión semestral de vigencia (`referencies/README.md:3`) | — (fuera del software) | El del resumen | R-006 |
| A-23 | D, T | El volumen no existe o se pierde: cada despliegue vacía el expediente y la auditoría | AC-02, AC-05 | M | A | Aviso en la documentación (`portal/README.md:119`) | Copia antes de cada despliegue (`T-004`); comprobación del volumen en `T-F09-05`; `SAL-503` si no se puede escribir (`T-F04-03`) | M | R-012 |

## 6. Requisitos de seguridad

Cada uno es medible y tiene su criterio de aceptación y su verificación. «Existente» significa que el test ya está en la batería.

| ID | Requisito | Criterio de aceptación | Verificación | Amenazas | RNF |
|---|---|---|---|---|---|
| RS-01 | El 100 % de las respuestas lleva las cabeceras de seguridad | Dada cualquier petición (200, 301, 401, 404, 501), la respuesta lleva CSP, `nosniff`, `no-cache` y `Server: CEDIAL` | Existente: `tests/test_desplegament.py:170` | A-06, A-16 | RNF-004 |
| RS-02 | 0 ficheros guardados fuera de la lista cerrada o de más de 1 MiB | Dado un `PUT` a una ruta ajena, sin tamaño, de más de 1 MiB o no UTF-8, responde 404, 411, 413 o 400 y no se guarda nada | Existente: `tests/test_desplegament.py:399`, `:446` | A-05, A-09 | RNF-004, RNF-010 |
| RS-03 | La contraseña del entorno de validación tiene al menos 20 caracteres aleatorios, no está en el repositorio y se cambia cuando alguien deja de validar o hay sospecha de filtración | La configuración del servicio lo cumple y `gitleaks` no encuentra secretos | Lista de comprobación de `T-F09-05`; `.github/workflows/qualitat.yml:53-63` | A-01, A-02, A-03 | RNF-004 |
| RS-04 | 0 credenciales, cuerpos de petición o consultas en el log y en la auditoría | Dada una escritura con credencial y con consulta en la dirección, ninguna línea contiene la contraseña, la cabecera, el texto guardado ni la consulta | `tests/test_observabilitat.py:192` (`T-F04-03`); test de la auditoría (`T-002`) | A-03, A-21 | RNF-005 |
| RS-05 | El 100 % de las respuestas de error lleva un código del catálogo y ningún detalle interno | Dado un fallo de escritura simulado, la respuesta lleva `DAD-500`, el cuerpo no contiene el texto del sistema ni la ruta, y el log sí lleva el detalle | `tests/test_observabilitat.py:152`, `:179` (`T-F04-03`) | A-13 | RNF-009 |
| RS-06 | El 100 % de las acciones sensibles deja un registro de auditoría, y cualquier alteración posterior se detecta | Dada una escritura, un borrado, un vaciado y una autenticación fallida, hay un registro por cada una; al alterar, quitar o reordenar un registro, la verificación termina con código 1 | Tests de `T-002` | A-04, A-11, A-12 | RNF-009 |
| RS-07 | Las escrituras y las autenticaciones fallidas están limitadas por dirección | La escritura 301 en un minuto y el intento con credencial no válida posterior al décimo fallo en 5 minutos reciben `429` con `Retry-After` | Tests de `T-003` | A-02, A-09 | RNF-004 |
| RS-08 | El estado solo cambia con `PUT` y `DELETE`, y ninguna respuesta habilita el uso desde otro origen | `POST`, `PATCH` y `OPTIONS` responden 501; ninguna respuesta lleva `Access-Control-Allow-Origin` | Existente: `tests/test_desplegament.py:435-436`; la comprobación de CORS, en `T-003` | A-16 | RNF-004 |
| RS-09 | 0 hallazgos críticos o altos sin excepción vigente en análisis estático, dependencias y secretos | Los trabajos del CI terminan sin hallazgos de esa gravedad, o cada uno tiene su excepción registrada | `scripts/qualitat.py` (reglas `S` de `ruff`, `pip-audit`), CodeQL, `gitleaks`; informe en `T-F07-02` | A-08, A-17 | RNF-004 |
| RS-10 | El intérprete y el paquete del motor solo se publican y se ejecutan si coinciden con sus huellas | Dado un archivo o un fichero que no coincide con el `lock`, no se copia ni se monta | Existente: `tests/test_motor_navegador.py:169`, `:180`, `:310`, `:578` | A-07, A-08 | RNF-012 |
| RS-11 | Una restauración no escribe nada si la copia no coincide con su manifiesto o trae rutas ajenas a la lista | Dada una copia alterada o con una ruta de fuera, `restaura` termina con código 1 y las carpetas quedan como estaban | Tests de `T-004` | A-19 | RNF-011 |
| RS-12 | Ninguna conexión inactiva retiene un hilo más de 30 s | Dada una conexión que no envía la petición completa, el servidor la cierra antes de 35 s | Test de `T-003` | A-09 | RNF-002 |
| RS-13 | El entorno de validación solo es accesible por HTTPS | La dirección `http://` no sirve el sitio o redirige a `https://` | `T-F09-05`; `portal/fum.py` avisa si la dirección no es `https` ni local (`T-005`) | A-03 | RNF-004 |
| RS-14 | Ningún valor de un fichero cargado llega a una página sin escapar, y las páginas no cargan nada de otro origen | 0 inserciones sin escapar; 0 recursos externos | Existente: `tests/test_escapament_html.py:104-129`, `tests/test_formulari.py:66`, `tests/test_portal.py:164` | A-06 | RNF-004, RNF-005 |

## 7. Riesgos nuevos propuestos

Se proponen para el registro de riesgos del resumen (§15). No están aprobados: los incorpora, cambia o descarta el responsable.

| ID propuesto | Riesgo | Impacto | Prob. | Tratamiento propuesto |
|---|---|---|---|---|
| R-014 | La imagen que se despliega la produce Railpack en Sliplane y no se puede inspeccionar desde el repositorio; un cambio de la plataforma puede cambiarla sin que cambie el código (ADR-003) | M | B | Verificar en `T-F09-05` el usuario del proceso y la versión de Python efectiva; prueba de humo tras cada despliegue |
| R-015 | No hay un sistema que evalúe las alertas de forma continua: una caída o una degradación fuera de la comprobación de salud puede pasar inadvertida (ADR-008) | M | M | Vigilancia programada en la fase 9 (`Q-024`); mientras tanto, revisión manual semanal de métricas y auditoría |
| R-016 | La credencial compartida es débil, se filtra o no se rota; el límite de intentos no impide la fuerza bruta | M | M | RS-03; alerta de autenticaciones fallidas; rotación al cambiar el grupo de validadores |
| R-017 | La auditoría se pierde entera (mismo volumen que los datos; sin volumen, en cada despliegue) | M | M | Guardar fuera la última huella tras cada verificación; volumen obligatorio en el entorno de validación |
| R-018 | Las acciones de GitHub se fijan por etiqueta y no por huella: una etiqueta movida ejecutaría otro código en el CI | M | B | Fijar por huella en `T-F04-04`, o aceptar el riesgo con fecha de revisión |
| R-019 | No hay ninguna prueba automática en un navegador real: una regresión de compatibilidad o de uso con teclado puede pasar la batería (`motor/README.md:86`; `docs/specs/estrategia_testing.md` §10) | M | M | Revisión manual en `T-F06-05` y en la UAT antes de cada entrega a los validadores |

## 8. IA

- **En la aplicación:** no hay modelos ni llamadas a servicios de IA (resumen §11.2; `portal/serveix.py:25`; RN-010). El análisis de amenazas específicas de IA (inyección de instrucciones, fuga por el modelo, salidas no verificadas) es `N/A`.
- **En el desarrollo:** el código lo escribe un agente de IA a petición del responsable técnico (resumen §11.1). Riesgos: código plausible pero incorrecto, y cambios que nadie más revisa (R-010). Controles: test primero con evidencia en el log, CI, auditorías independientes de Kodex y revisión del responsable. El agente no recibe credenciales ni datos reales (resumen §11.1).

## 9. Limitaciones aceptadas y lo que no se ha verificado

**Aceptadas mientras el supuesto S-001 sea cierto:** sin identidades ni permisos (ADR-006); expediente y copias sin cifrar en reposo; sitio abierto si no se configuran las variables; una sola persona en todos los roles (R-010); rama principal sin proteger (R-003, Q-019).

**No verificado** (el entorno no está desplegado): que la plataforma termine HTTPS y no sirva HTTP; qué dirección de cliente ve el proceso detrás del proxy; el tiempo máximo del proxy; el usuario con el que corre el proceso; la retención de los logs en la plataforma; la región de alojamiento. Todo ello se comprueba en `T-F09-05`.

**No hay prueba de penetración ni revisión externa:** corresponde a `T-F07-05`.
