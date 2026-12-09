# Modelo de datos — Avaluador CEDIAL

> **Estado:** BORRADOR generado desde el código, fuera del flujo de tareas de Kodex (sin tarea, log ni aprobación del responsable técnico). No cierra ningún control de `docs/CHECKLIST_TECNICO.md`.
> **Describe:** `ailabclinic/avaluador-cedial` @ `4de2ff5` (rama `feat/portal-web`).
> **Documento(s) de la matriz documental:** n.º 23, 24 y 81
> **Fuentes:** solo el código y la documentación del repositorio; cada afirmación cita `ruta:líneas`. Lo que no existe se indica como «No encontrado en el código ni en specs».
> **Nota del 2026-12-09:** este borrador describe el commit `4de2ff5`. Después, el alcance pasó a ser una aplicación web completa, con el motor ejecutándose en el navegador ([README de docs](../README.md), «Actualización del 2026-12-09»), y las Pull Requests #3 a #7 se integraron en la rama principal. Lo que aquí se afirma sobre el portal sin motor y sobre la línea de órdenes como único modo de evaluar está superado; el resto no se ha revisado contra el código actual.

Los nombres de claves y los literales se dejan en catalán, como en el código. Cuando un contrato `.md` y un validador difieren se describe el validador y la diferencia se anota en §10.

## 1. Qué persiste y dónde

**No hay base de datos.** El motor solo importa biblioteca estándar (`motor_cedial/m05.py:2-5`, `motor_cedial/__main__.py:1-6`), su README lo declara sin red, cuenta ni modelo de IA (`motor_cedial/README.md:5`) y `evaluate` se define sin efectos laterales ni estado global mutable (`motor_cedial/m05.py:128`). Un «Repositori d’expedients» aparece solo como recomendación de un servicio futuro (`MANUAL-CEDIAL.md:358-367`). Esquema de base de datos, ORM o SQL: No encontrado en el código ni en specs.

Toda la persistencia son ficheros y un borrador en el navegador:

| Almacén | Contenido | Quién lo escribe | Fuente |
|---|---|---|---|
| Fichero JSON de entrada (ruta libre) | Entrada de un módulo | Persona revisora o herramienta; la CLI solo lo lee | `motor_cedial/__main__.py:75`, `motor_cedial/__main__.py:80` |
| Carpeta `--sortida` | `entrada.json`, `resultat.json`, `informe.md` | CLI, en carpeta nueva | `motor_cedial/__main__.py:82-85`, `MANUAL-CEDIAL.md:247-253` |
| `sortides/` (versionado en git) | Salidas publicadas de 11 ejemplos | `tests/actualitza_exemples.py` | `tests/actualitza_exemples.py:30-43`, `tests/actualitza_exemples.py:104-109` |
| `exemples/` | Entradas sintéticas por módulo | Mantenimiento manual y refresco de huellas | `MANUAL-CEDIAL.md:77`, `tests/actualitza_exemples.py:46-51` |
| `localStorage`, clave `cedial-formulari-preparacio` | Borrador del formulario del peticionario | `formulari/index.html` | `formulari/index.html:455-456`, `formulari/index.html:464` |
| Descarga `<expedient>-preparacio.json` | Formulario del peticionario (§5) | Navegador, a petición | `formulari/index.html:460` |
| Descargas del revisor | `registre-supervisio.json`, `…-entrada-revisada.json`, `…-M05-entrada.json`, `…-M06-entrada.json`, `…-M04-entrada.json` | Navegador, a petición | `revisor/index.html:336-337`, `revisor/index.html:346-347`, `revisor/index.html:385` |
| Pipeline | Nada: mantiene el JSON cargado en una variable | — | `pipeline/index.html:47`, `pipeline/index.html:94` |
| `motor_cedial/paquet-mXX.lock.json` | Inventario y huellas SHA-256 del paquete de reglas de cada módulo | Mantenimiento manual | `motor_cedial/m05.py:106-123`, `MANUAL-CEDIAL.md:49` |
| `motor_cedial/versions/0.1.0/` | Locks anteriores de M04, M14, M15 y M16 conservados para consulta | Mantenimiento manual | `motor_cedial/versions/0.1.0/paquet-m04.lock.json:1`, `motor_cedial/contracte-m14.md:13`, `motor_cedial/contracte-m15.md:15`, `motor_cedial/contracte-m16.md:15` |
| `disseny/MXX-*/taules-decisio.json` y `formulari.json` | Reglas y preguntas que el motor lee | Mantenimiento manual | `motor_cedial/m05.py:8`, `motor_cedial/m05.py:124`, `motor_cedial/m06.py:12-13` |
| `referencies/` | Catálogo canónico de fuentes, fichas, PDF locales y notas de verificación | Mantenimiento manual | `referencies/README.md:8`, `referencies/README.md:35-39` |
| `_site/` (ignorado por git) | Portal estático y demostración generada | `portal/construeix.py` | `portal/construeix.py:96-103`, `portal/construeix.py:109`, `.gitignore:12` |
| DOCX en una ruta absoluta fuera del repositorio | Dictamen maquetado con texto escrito en el propio script | `build_patient_discovery_dictamen.py`, `build_veuclin_cat_dictamen.py` | `build_patient_discovery_dictamen.py:13-16`, `build_patient_discovery_dictamen.py:779-780`, `build_veuclin_cat_dictamen.py:366-367` |

El revisor y el pipeline no usan `localStorage`: su única escritura es la descarga (`revisor/index.html:385`). Uso de `localStorage`, cookies o IndexedDB en `revisor/` y `pipeline/`: No encontrado en el código ni en specs.

## 2. Estructuras comunes de las entradas

| Estructura | Forma que valida el código | Fuente |
|---|---|---|
| Cabecera | `schema_version` (literal exacto por módulo), `expedient` (texto no vacío), `data_avaluacio` (fecha ISO `AAAA-MM-DD`) | `motor_cedial/m02.py:34-35`, `motor_cedial/m05.py:48-52` |
| `unitat` | Exactamente `id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`, todos texto no vacío | `motor_cedial/m05.py:61-62` |
| `evidencies` | Lista de objetos con exactamente `id`, `referencia`, `localitzador`, no vacíos, con `id` único | `motor_cedial/m05.py:63-69` |
| Observación (cada entrada de `fets`) | Claves permitidas: `valor`, `estat`, `evidencies`, `revisor`, `data_revisio`, `justificacio` | `motor_cedial/m05.py:74`, `motor_cedial/m06.py:28` |
| `estat` de la observación | `verificat`, `declarat`, `desconegut`, `contradictori` | `motor_cedial/m05.py:76` |
| Observación `desconegut` | `valor` debe ser nulo | `motor_cedial/m05.py:80` |
| Observación `verificat` | Exige valor, al menos una evidencia existente, `revisor`, `justificacio` y `data_revisio` no posterior a `data_avaluacio` | `motor_cedial/m05.py:81-86` |
| Hecho ausente | Se trata como `desconegut` con valor nulo al evaluarse | `motor_cedial/m05.py:140` |
| Estado `derivat` | Solo en las filas de `cribratge` de M06, con `origen` y `derivacio`, sin evidencias ni revisor | `motor_cedial/m06.py:29`, `motor_cedial/m06.py:94-95`, `motor_cedial/m06.py:104-116` |

## 3. Entrada de cada módulo (M00–M18)

«CAB» = `schema_version`, `expedient`, `data_avaluacio`. Salvo M05 y M06, el validador exige el conjunto exacto de claves raíz (por ejemplo `motor_cedial/m02.py:33`); M05 acepta un subconjunto de las conocidas (`motor_cedial/m05.py:56`) y M06 las obligatorias más dos opcionales (`motor_cedial/m06.py:73`).

| Mód. | `schema_version` | Claves raíz obligatorias | Opcionales | Antecedente embebido → huella | Validador | Contrato |
|---|---|---|---|---|---|---|
| M00 | `M00-1.0` | CAB | — | — | `motor_cedial/m00.py:31-34` | `motor_cedial/contracte-m00.md:3` |
| M01 | `M01-1.0` | CAB, `unitat`, `fase`, `sollicitant`, `responsables`, `conflictes_interes`, `derivacions_inicials`, `evidencies` | — | — | `motor_cedial/m01.py:30-32` | `motor_cedial/contracte-m01.md:3` |
| M02 | `M02-1.0` | CAB, `unitat`, `evidencies`, `fets` | — | — | `motor_cedial/m02.py:32-35` | `motor_cedial/contracte-m02.md:3` |
| M03 | `M03-1.0` | CAB, `unitat`, `classificacio_previa`, `evidencies`, `fets` | — | — | `motor_cedial/m03.py:33-35` | `motor_cedial/contracte-m03.md:3` |
| M04 | `M04-1.0` | CAB, `unitat`, `actors`, `evidencies`, `rols` | — | — | `motor_cedial/m04.py:43-45` | `motor_cedial/contracte-m04.md:3` |
| M05 | `2.0` | `schema_version`, `data_avaluacio`, `unitat`, `fets` (sin `expedient`) | `evidencies`, `context`, `qualificacio_previa` | — | `motor_cedial/m05.py:56-60`, `motor_cedial/m05.py:63`, `motor_cedial/m05.py:70-71`, `motor_cedial/m05.py:87`, `motor_cedial/m05.py:98-99` | `motor_cedial/contracte-entrada.md:7-13` |
| M06 | `M06-2.0` | CAB, `unitat`, `entrada_m05`, `resultat_m05_sha256`, `evidencies`, `fets`, `cribratge` | `dispositiu_controlat`, `classe_previa` | `entrada_m05` → `resultat_m05_sha256` | `motor_cedial/m06.py:71-75` | `motor_cedial/contracte-m06.md:13` |
| M07 | `M07-2.0` | CAB, `unitat`, `entrada_m06`, `resultat_m06_sha256`, `evidencies`, `fets` | — | `entrada_m06` → `resultat_m06_sha256` | `motor_cedial/m07.py:41-44` | `motor_cedial/contracte-m07.md:5` (ver §10) |
| M08 | `M08-1.0` | CAB, `unitat`, `evidencies`, `fets`, `models` | — | — | `motor_cedial/m08.py:51-53` | `motor_cedial/contracte-m08.md:5` |
| M09 | `M09-1.0` | CAB, `unitat`, `entrada_m08`, `resultat_m08_sha256`, `evidencies`, `fets` | — | `entrada_m08` → `resultat_m08_sha256` | `motor_cedial/m09.py:50-53` | `motor_cedial/contracte-m09.md:5` |
| M10 | `M10-1.0` | CAB, `unitat`, `entrada_m09`, `resultat_m09_sha256`, `evidencies`, `fets` | — | `entrada_m09` → `resultat_m09_sha256` | `motor_cedial/m10.py:22` | `motor_cedial/contracte-m10.md:3` |
| M11 | `M11-1.0` | CAB, `unitat`, `entrada_m07`, `sha_m07`, `entrada_m09`, `sha_m09`, `entrada_m10`, `sha_m10`, `evidencies`, `fets` | — | `entrada_m07` → `sha_m07`; `entrada_m09` → `sha_m09`; `entrada_m10` → `sha_m10` | `motor_cedial/m11.py:41-46` | `motor_cedial/contracte-m11.md:3` |
| M12 | `M12-1.0` | CAB, `unitat`, `entrada_m09`, `sha_m09`, `entrada_m10`, `sha_m10`, `evidencies`, `fets` | — | `entrada_m09` → `sha_m09`; `entrada_m10` → `sha_m10` | `motor_cedial/m12.py:42-46` | `motor_cedial/contracte-m12.md:3` |
| M13 | `M13-1.0` | CAB, `unitat`, `entrada_m08`, `sha_m08`, `entrada_m09`, `sha_m09`, `entrada_m10`, `sha_m10`, `evidencies`, `fets` | — | `entrada_m08` → `sha_m08`; `entrada_m09` → `sha_m09`; `entrada_m10` → `sha_m10` | `motor_cedial/m13.py:46-50` | `motor_cedial/contracte-m13.md:3` |
| M14 | `M14-1.0` | CAB, `unitat`, `resultats_parcials`, `fase`, `rols_revisats`, `paquet_obligacions`, `dates_rellevants` | — | — | `motor_cedial/m14.py:24-25` | `motor_cedial/contracte-m14.md:3` |
| M15 | `M15-2.0` | CAB, `unitat`, `entrada_m14`, `resultat_m14_sha256`, `evidencies`, `revisions`, `derivacions` | — | `entrada_m14` → `resultat_m14_sha256` | `motor_cedial/m15.py:32-34` | `motor_cedial/contracte-m15.md:3` |
| M16 | `M16-2.0` | CAB, `unitat`, `entrada_m15`, `resultat_m15_sha256`, `resultats`, `bloquejos`, `politica_conclusio`, `plantilla_versionada`, `seguiment` | — | `entrada_m15` → `resultat_m15_sha256` | `motor_cedial/m16.py:25-28` | `motor_cedial/contracte-m16.md:3` |
| M17 | `M17-1.0` | CAB, `proposta_id`, `deliberacio`, `participants`, `abstencions`, `decisio_institucional`, `condicions` (sin `unitat`) | — | — | `motor_cedial/m17.py:19-21` | `motor_cedial/contracte-m17.md:3` (no enumera campos) |
| M18 | `M18-1.0` | CAB, `decisio_m17`, `condicions`, `incidents`, `canvis`, `fonts_noves` (sin `unitat`) | — | — (`decisio_m17` es un objeto declarado, sin huella) | `motor_cedial/m18.py:27-30` | `motor_cedial/contracte-m18.md:3` |

### 3.1 Subestructuras propias de cada módulo

| Mód. | Subestructura y dominio | Fuente |
|---|---|---|
| M01 | `fase` ∈ 7 fases; `derivacions_inicials` ⊂ 7 destinos; `responsables` lista no vacía de textos; `conflictes_interes` lista de textos | `motor_cedial/m01.py:10-11`, `motor_cedial/m01.py:35-38` |
| M02 | `fets` con nombres libres; el valor no se tipa | `motor_cedial/m02.py:46-53` |
| M03 | `classificacio_previa`: `id`, `regim`, `categoria`, `emissor`, `data`, `document`, `versio`, `unitat`, `justificacio`; 5 hechos booleanos | `motor_cedial/m03.py:10`, `motor_cedial/m03.py:38-41`, `motor_cedial/m03.py:47-51` |
| M04 | `actors[]`: `id`, `nom`, `entitat_juridica`, `pais`, `activitats`, `revisio`; `rols[]`: `actor_id`, `regim`, `rol`, `activitat_sustentadora`, `evidencies`, `revisio`; `revisio` es una observación sin `valor`; `regim` ∈ `MDR`, `AI_ACT`, `COMU`; el rol debe existir en `criteris-rols.json` | `motor_cedial/m04.py:11`, `motor_cedial/m04.py:29-38`, `motor_cedial/m04.py:42`, `motor_cedial/m04.py:56-66` |
| M05 | 14 hechos tipados (booleanos y dos enumeraciones); `context` con 7 claves opcionales; `qualificacio_previa`: `qualificacio`, `regim`, `evidencia` | `motor_cedial/m05.py:12-27`, `motor_cedial/m05.py:88-97`, `motor_cedial/m05.py:100-103` |
| M06 | 9 hechos; `cribratge.MDR` con claves `1`–`22` (la 11 como `11a`, `11b`, `11c`) y valores `aplicable`/`no_aplicable`; `dispositiu_controlat`: `unitat`, `regim`, `classe`, `revisio`; `classe_previa` añade `autor`, `data`, `regles` | `motor_cedial/m06.py:16-27`, `motor_cedial/m06.py:129-150` |
| M07 | Los hechos admitidos y su tipo salen de `disseny/M07-via-reguladora/formulari.json`; `via_solicitada` es una enumeración | `motor_cedial/m07.py:60-67`, `motor_cedial/contracte-m07.md:13` |
| M08 | 11 hechos (`tecnica` es enumeración); `models[]`: `id`, `nom`, `versio`, `procedencia`, `tipus`, `funcio`, `revisio` | `motor_cedial/m08.py:14-20`, `motor_cedial/m08.py:78-85` |
| M09 | 16 hechos booleanos | `motor_cedial/m09.py:14-22`, `motor_cedial/m09.py:67-72` |
| M10 | 12 hechos booleanos | `motor_cedial/m10.py:9`, `motor_cedial/m10.py:26-28` |
| M11 | 4 hechos booleanos, iguales a los campos de su formulario | `motor_cedial/m11.py:13-14`, `motor_cedial/m11.py:67-75` |
| M12 | 4 hechos; `cas_annex_iii` ∈ 9 casos | `motor_cedial/m12.py:13-15`, `motor_cedial/m12.py:65-74` |
| M13 | 11 hechos booleanos | `motor_cedial/m13.py:14-17`, `motor_cedial/m13.py:68-75` |
| M14 | Solo se comprueba el tipo: `resultats_parcials` y `dates_rellevants` objetos, `rols_revisats` lista, `fase` texto, `paquet_obligacions` objeto (del que se leen `id`, `versio`, `estat`) | `motor_cedial/m14.py:27-28`, `motor_cedial/m14.py:32`, `motor_cedial/m14.py:37` |
| M15 | `revisions[]`: `obligacio_id`, `estat`, `revisor`, `data`, `justificacio`, `evidencies`; `derivacions[]`: `id`, `destinatari`, `motiu`, `estat` | `motor_cedial/m15.py:44-52` |
| M16 | `resultats` objeto sin la clave `m15`; `bloquejos` lista de textos; `seguiment` lista; `politica_conclusio` y `plantilla_versionada`: `id`, `versio`, `estat` | `motor_cedial/m16.py:33-36` |
| M17 | `deliberacio` objeto libre; `participants` y `abstencions` listas de textos; `decisio_institucional`: `estat`, `data`, `responsable`, `justificacio`, `signatura` | `motor_cedial/m17.py:22-25` |
| M18 | `decisio_m17`: `estat`, `proposta_id`, `versio`; `condicions[]`: `id`, `text`, `termini`, `estat`; `incidents[]`: `id`, `gravetat`, `descripcio`, `estat`; `canvis[]`: `id`, `tipus`, `descripcio`, `data`; `fonts_noves[]`: `id`, `versio`, `estat` | `motor_cedial/m18.py:30-38` |

## 4. Estructura común del resultado (`resultat.json`) y del informe

Claves presentes en todos los resultados: `modul`, `versio_motor`, `mode`, `habilitat_per_dictamens` (siempre `false`), `data_avaluacio`, `estat`, `reproduccio` y `limits` (`motor_cedial/m02.py:75-85`, `motor_cedial/m05.py:294-312`). Excepciones: el resultado de M05 no lleva `expedient` y sí `schema_version` (`motor_cedial/m05.py:295-297`); los de M00, M17 y M18 no llevan `unitat` (`motor_cedial/m00.py:46-52`, `motor_cedial/m17.py:30`, `motor_cedial/m18.py:48`); `mode` vale `prototip_no_aprovat` salvo en M17, `institucional_no_automatitzable` (`motor_cedial/m02.py:75`, `motor_cedial/m17.py:30`).

`reproduccio` contiene `entrada_sha256` (huella de la entrada), `paquet_sha256` (huella del lock leído) y `motor_sha256` (SHA-256 de los bytes del fichero `.py` del propio módulo); M05–M13 añaden `politica` y M05 además `paquet` (`motor_cedial/m05.py:307-309`, `motor_cedial/m06.py:366-368`, `motor_cedial/m02.py:81-82`).

| Mód. | Valores de `estat` | Campos de conclusión | Derivación / siguiente módulo | Resultados antecedentes embebidos | Fuente |
|---|---|---|---|---|---|
| M00 | `resolt` | `paquets` | — | — | `motor_cedial/m00.py:44-48` |
| M01 | `resolt`, `pendent_informacio` | `abast_cedial`, `mancances` | `derivacions_inicials` (copia de la entrada) | — | `motor_cedial/m01.py:50-51` |
| M02 | `resolt`, `pendent_informacio`, `revisio_experta` | `fets_validats`, `mancances`, `contradiccions` | — | — | `motor_cedial/m02.py:74-79` |
| M03 | ídem | `dimensions_reutilitzables` | — | — | `motor_cedial/m03.py:72-76` |
| M04 | ídem | `rols_revisats`, `rols_pendents`, `rols_contradictoris` | `seguent_modul` fijo y `traspassos` | — | `motor_cedial/m04.py:79-88` |
| M05 | `resolt`, `pendent_informacio`, `revisio_experta`, `fora_cobertura`, `fora_abast` | `qualificacio`, `regim` | `derivacions` | — | `motor_cedial/m05.py:281-286`, `motor_cedial/m05.py:298-305` |
| M06 | `resolt`, `pendent_informacio`, `revisio_experta`, `no_aplicable` | `classe_proposada`, `classes_candidates` | `seguent_modul` (solo si `resolt`) | `resultat_m05`, `resultat_m05_sha256` | `motor_cedial/m06.py:341-345`, `motor_cedial/m06.py:358-369` |
| M07 | ídem M06 | `via_producte`, `avaluacio_tercers_requerida`, `abast_tercers`, `estat_in_house` | — | `resultat_m06`, `resultat_m06_sha256` | `motor_cedial/m07.py:171-182` |
| M08 | `sistema_ia`, `no_sistema_ia`, `pendent_informacio`, `revisio_experta` | `es_sistema_ia` | `seguent_modul` (solo si `sistema_ia`) | — | `motor_cedial/m08.py:121-141` |
| M09 | `resolt`, `pendent_informacio`, `revisio_experta`, `no_aplicable` | `ambit_ia`, `exclusions_justificades` | — | `resultat_m08`, `resultat_m08_sha256` | `motor_cedial/m09.py:169-186` |
| M10 | ídem M09 | `estat_cribratge`, `bloqueig_resolutiu`, `indicis` | — | `resultat_m09`, `resultat_m09_sha256` | `motor_cedial/m10.py:41`, `motor_cedial/m10.py:50-57` |
| M11 | ídem M09 | `alt_risc_via_producte` | — | `resultats_antecedents` (`m07`, `m09`, `m10`) | `motor_cedial/m11.py:133-173` |
| M12 | ídem M09 | `alt_risc_via_us` | — | `resultats_antecedents` (`m09`, `m10`) | `motor_cedial/m12.py:126-168` |
| M13 | ídem M09 | `disparadors_transparencia`, `perfil_models` | — | `resultats_antecedents` (`m08`, `m09`, `m10`) | `motor_cedial/m13.py:118-161` |
| M14 | `resolt`, `pendent_informacio` | `matriu_obligacions`, `paquet_registrat`, `bloqueig_resolutiu` | — | — | `motor_cedial/m14.py:43-44` |
| M15 | `resolt`, `pendent_informacio`, `revisio_experta` | `estat_compliment`, `verificacions` | `derivacions` (copia de la entrada) | `resultat_m14`, `resultat_m14_sha256` | `motor_cedial/m15.py:108-119` |
| M16 | `proposta_preparada`, `pendent_informacio` | `proposta` (su `conclusio` es siempre `valoracio_pendent`) | — | `resultat_m15`, `resultat_m15_sha256` | `motor_cedial/m16.py:56-57` |
| M17 | `registre_preparat`, `pendent_informacio` | `decisio_registrada`, `registre` | — | — | `motor_cedial/m17.py:29-30` |
| M18 | `reavaluacio_requerida`, `seguiment_actiu` | `tasques_seguiment`, `necessitat_nova_avaluacio` | — | — | `motor_cedial/m18.py:48` |

Donde el resultado no declara `seguent_modul` ni `derivacions`, el pipeline aplica una tabla fija de encadenamiento (`pipeline/index.html:36`, `pipeline/index.html:61-64`).

`informe.md` es el texto que devuelve `report(result)`, en Markdown y con el aviso de prototipo no aprobado (`motor_cedial/__main__.py:85`, `motor_cedial/m05.py:314-317`). La CLI serializa los dos JSON con claves ordenadas, sangría de 2, sin escapar no-ASCII, en UTF-8 y con salto de línea LF (`motor_cedial/__main__.py:24-25`, `motor_cedial/__main__.py:69-71`).

## 5. Formato del formulario del peticionario

Identificador de formato: `cedial-formulari-preparacio-1.0`. No es una entrada ejecutable del motor (`formulari/README.md:5`).

| Clave | Contenido | Fuente |
|---|---|---|
| `format` | Literal `cedial-formulari-preparacio-1.0`; la importación rechaza cualquier otro | `formulari/index.html:435`, `formulari/index.html:438` |
| `creat_localment` | Marca de tiempo ISO del momento de exportar o guardar | `formulari/index.html:435` |
| `estat` | Literal `declaracions_pendents_de_revisio` | `formulari/index.html:435` |
| `identitat` | `expedient`, `data_avaluacio`, `unitat_id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`, `sollicitant`, `organitzacio` | `formulari/index.html:179-185`, `formulari/index.html:434` |
| `respostes` | Por identificador de pregunta: `declaracio` y `evidencies_declarades`; una pregunta sin respuesta no se exporta | `formulari/index.html:432`, `MANUAL-CEDIAL.md:293` |
| `notes` | Texto libre para el revisor | `formulari/index.html:162`, `formulari/index.html:435` |
| `revisio` | `revisor`, `data`, `estat` (literal `no_validada`) | `formulari/index.html:435` |
| `avís` | Texto fijo de advertencia | `formulari/index.html:435` |

El borrador de `localStorage` tiene la misma forma e incluye además las respuestas de preguntas ocultas, que no se exportan (`formulari/index.html:427-430`, `formulari/index.html:456`). Ejemplo completo: `exemples/formulari-peticionari-complet-sintetic.json:1-17` y `exemples/formulari-peticionari-complet-sintetic.json:604-610`.

## 6. Formato del registro de supervisión del revisor

| Clave | Contenido | Fuente |
|---|---|---|
| `tipus` | Literal `registre-supervisio-cedial-1.0` | `revisor/index.html:336` |
| `font` | El JSON original cargado, íntegro | `revisor/index.html:336` |
| `entrada_revisada` | Copia de la fuente con `unitat`, `evidencies`, `fets`, `revisio` y `notes` sobrescritos; si la fuente era `M04-1.0`, también `actors` y `rols` | `revisor/index.html:299` |
| `entrada_revisada.fets.<clau>` | `declaracio`, `valor`, `estat`, `evidencies`, `revisor`, `data_revisio`, `justificacio` y, si existen, `declaracions_peticionari` e `identitat_m05` | `revisor/index.html:299` |
| `entrada_revisada.revisio` | `revisor`, `data`, `estat` (`supervisada` si todos los hechos están `verificat` o `derivat`; si no, `parcial`) | `revisor/index.html:299` |

Al recargar un registro, el revisor desenvuelve `entrada_revisada` (`revisor/index.html:292`). El registro no es una entrada del motor: el pipeline lo reconoce y lo rechaza como tal (`pipeline/index.html:50-52`, `pipeline/index.html:77`), y el propio README lo califica de base de hechos revisados, no de entrada ejecutable universal (`revisor/README.md:22`). Las entradas ejecutables se exportan aparte: M05 (`revisor/index.html:300`), M06 (`revisor/index.html:301-332`) y M04 (`revisor/actors-rols.js:37`).

## 7. Restricciones e integridad

| Restricción | Cómo se aplica | Fuente |
|---|---|---|
| Huella de contenido (`digest`) | SHA-256 del JSON canónico: claves ordenadas, separadores compactos, sin escapar no-ASCII, sin NaN | `motor_cedial/m05.py:35-39` |
| Huella de antecedente | El campo debe ser texto de 64 hexadecimales en minúscula; el motor recalcula el antecedente y rechaza la entrada si la huella no coincide | `motor_cedial/m06.py:82-83`, `motor_cedial/m06.py:157-158`, `motor_cedial/m07.py:83-84`, `motor_cedial/m09.py:88-89`, `motor_cedial/m11.py:96-100`, `motor_cedial/m12.py:95-98`, `motor_cedial/m13.py:92-95`, `motor_cedial/m15.py:94-95`, `motor_cedial/m16.py:40-41` |
| Huella de M09 en M10 | Solo se valida que sea texto de longitud 64 (no que sea hexadecimal); la comparación posterior sí se hace | `motor_cedial/m10.py:24`, `motor_cedial/m10.py:32` |
| Enlaces sin huella | `decisio_m17` (M18), `proposta_id` (M17) y `resultats_parcials` (M14) son datos declarados que no se recalculan | `motor_cedial/m18.py:30`, `motor_cedial/m17.py:21`, `motor_cedial/m14.py:27` |
| Claves duplicadas | Las rechaza el cargador JSON de la CLI, no los validadores (que reciben ya un diccionario) | `motor_cedial/__main__.py:10-16`, `motor_cedial/__main__.py:80`, `tests/test_cli.py:45-49` |
| Claves desconocidas | Rechazadas por igualdad o inclusión de conjuntos de claves | `motor_cedial/m02.py:33`, `motor_cedial/m05.py:56`, `motor_cedial/m05.py:74` |
| `data_revisio ≤ data_avaluacio` | En cada observación con fecha de revisión | `motor_cedial/m05.py:86`, `motor_cedial/m06.py:120-121`, `motor_cedial/m02.py:60-62`, `motor_cedial/m04.py:37` |
| Fecha del módulo ≥ fecha del antecedente | En todos los módulos con antecedente | `motor_cedial/m06.py:78`, `motor_cedial/m07.py:47`, `motor_cedial/m09.py:56`, `motor_cedial/m10.py:23`, `motor_cedial/m11.py:51-53`, `motor_cedial/m12.py:49-51`, `motor_cedial/m13.py:52-54`, `motor_cedial/m15.py:36`, `motor_cedial/m16.py:30` |
| Otras fechas ≤ `data_avaluacio` | `classe_previa.data` (M06), `revisions[].data` (M15), fecha de la decisión adoptada (M17), `canvis[].data` (M18) | `motor_cedial/m06.py:149`, `motor_cedial/m15.py:47`, `motor_cedial/m17.py:25`, `motor_cedial/m18.py:37` |
| Integridad referencial interna | Cada evidencia enlazada debe existir; actor de cada rol existente y rol no duplicado (M04); `id` de modelo único (M08); cada revisión se refiere a una obligación de la matriz M14 recalculada (M15); `id` único por lista (M18) | `motor_cedial/m05.py:82`, `motor_cedial/m04.py:61-63`, `motor_cedial/m08.py:83`, `motor_cedial/m15.py:105`, `motor_cedial/m18.py:18-24` |
| Identidad a lo largo de la cadena | Si `unitat` o `expedient` difieren del antecedente recalculado no se rechaza la entrada: se registra un conflicto y el estado pasa a `revisio_experta`; M10 sí rechaza una `unitat` distinta | `motor_cedial/m06.py:230-231`, `motor_cedial/m07.py:110-111`, `motor_cedial/m09.py:107-108`, `motor_cedial/m15.py:98-99`, `motor_cedial/m10.py:23` |
| Integridad del paquet (lock) | Versión y módulo del lock, inventario exacto de ficheros, fichero dentro de la raíz y SHA-256 de sus bytes; si falla, el módulo no evalúa | `motor_cedial/m05.py:108-123`, `tests/test_m05.py:142-153` |
| Finales de línea | Git fuerza LF porque los locks fijan huellas de bytes | `.gitattributes:1-3` |
| Locks encadenados | El lock de un módulo incluye el lock de sus antecedentes; M00 incluye los de M05–M13 | `motor_cedial/m06.py:51`, `motor_cedial/m07.py:23`, `motor_cedial/m11.py:22-23`, `motor_cedial/m15.py:17`, `motor_cedial/m00.py:10`, `motor_cedial/m00.py:16` |
| Registros de aprobación | Un paquete, política o plantilla solo cuenta como aprobado si figura en la tabla bloqueada; hoy las tres listas están vacías | `motor_cedial/m14.py:32`, `motor_cedial/m16.py:44-45`, `disseny/M14-obligacions/taules-decisio.json:1`, `disseny/M16-proposta-dictamen/taules-decisio.json:6-7` |
| Integridad del catálogo de fuentes | Cada fuente registra `integritat_fitxers` con ruta y SHA-256; los manifiestos `fonts-verificades.json` repiten la huella | `referencies/cataleg-fonts.json:34-39`, `referencies/04_notes/verificacio-m05-2026-09-17/fonts-verificades.json:19` |
| No sobrescritura | La CLI crea la carpeta de salida con `exist_ok=False`; la entrada no se muta (se trabaja sobre una copia) | `motor_cedial/__main__.py:82`, `motor_cedial/m06.py:159` |
| Salidas publicadas coherentes con el motor | Un test falla si `sortides/` no coincide con lo que el motor calcula | `tests/test_exemples.py:25-30` |

Las huellas identifican contenido; no firman ni autentican un dictamen, ni a quien revisa (`motor_cedial/README.md:62`, `MANUAL-CEDIAL.md:549`, `motor_cedial/m05.py:311`).

## 8. Versionado y migraciones

- **Versión de esquema.** Cada validador compara `schema_version` por igualdad con un único literal (columna de §3; por ejemplo `motor_cedial/m15.py:34`), de modo que una entrada con otro esquema se rechaza. Aceptación simultánea de varias versiones de esquema: No encontrado en el código ni en specs.
- **Versión de módulo.** Constante `VERSION` por módulo, copiada al resultado como `versio_motor`: 0.1.0 en M00–M03, M08–M11, M13, M17 y M18 (`motor_cedial/m00.py:9`, `motor_cedial/m01.py:8`, `motor_cedial/m02.py:8`, `motor_cedial/m03.py:8`, `motor_cedial/m08.py:10`, `motor_cedial/m09.py:11`, `motor_cedial/m10.py:8`, `motor_cedial/m11.py:11`, `motor_cedial/m13.py:11`, `motor_cedial/m17.py:6`, `motor_cedial/m18.py:6`); 0.1.1 en M12 (`motor_cedial/m12.py:11`); 0.2.0 en M05–M07 y M14–M16 (`motor_cedial/m05.py:10`, `motor_cedial/m06.py:11`, `motor_cedial/m07.py:10`, `motor_cedial/m14.py:6`, `motor_cedial/m15.py:9`, `motor_cedial/m16.py:8`); 0.3.0 en M04 (`motor_cedial/m04.py:8`). El paquete declara `__version__` 0.1.0 (`motor_cedial/__init__.py:2`).
- **Versión de lock.** El lock debe declarar la misma versión que el módulo (`motor_cedial/m06.py:44`); M05 usa el literal `M05-0.2.0-prototip` (`motor_cedial/m05.py:108`).
- **Cambios de esquema documentados.** M15-2.0 sustituyó `obligacions` por `entrada_m14` y `resultat_m14_sha256` (`motor_cedial/contracte-m15.md:11-15`); M16-2.0 dejó de aceptar `resultats.m15` (`motor_cedial/contracte-m16.md:11-15`); M14 0.2.0 cambió cómo se comprueba la aprobación sin cambiar el esquema (`motor_cedial/contracte-m14.md:9-13`).
- **Regla de incremento.** El manual la da como regla práctica y pide regenerar el lock sin editarlo a mano para silenciar un error (`MANUAL-CEDIAL.md:466-474`). Orden o script que genere un lock: no existe, según el contrato M06 (`motor_cedial/contracte-m06.md:55`).
- **Refresco de huellas (no es una migración de esquema).** `tests/actualitza_exemples.py` recalcula las huellas de antecedentes en `exemples/` y regenera `sortides/`, porque cualquier cambio de código o de paquete altera las huellas (`tests/actualitza_exemples.py:7-9`, `tests/actualitza_exemples.py:58-76`).
- **Formatos de las herramientas HTML.** `cedial-formulari-preparacio-1.0` y `registre-supervisio-cedial-1.0` llevan la versión en el literal (`formulari/index.html:438`, `revisor/index.html:336`). El catálogo de fuentes declara `versio_esquema` 2 (`referencies/cataleg-fonts.json:712`).
- **Migraciones (documento n.º 81).** Scripts o procedimiento para convertir entradas, resultados, borradores o registros de una versión de esquema a otra: No encontrado en el código ni en specs. Migraciones de base de datos: no aplican (§1).

## 9. Inventario de datos personales

El motor no tiene campos tipados como dato personal; los que siguen son texto libre o identificadores que **pueden** contenerlo. Los ejemplos del repositorio se declaran sintéticos (`README.md:38`, `portal/expedient_demo.py:3`).

| Campo | Qué puede contener | Dónde queda | Fuente |
|---|---|---|---|
| `revisor` de cada observación (`fets.*`, `revisio` de actores, roles, modelos, dispositivo y clase previa) | Identificador o nombre de la persona revisora; el contrato y el revisor piden el identificador real | `entrada.json` y `resultat.json` (hechos consultados o utilizados) | `motor_cedial/m05.py:85`, `motor_cedial/m05.py:301`, `motor_cedial/contracte-entrada.md:26`, `revisor/index.html:33` |
| `justificacio`, `context.notes`, campos de `unitat` | Texto libre | Entrada y resultado | `motor_cedial/m05.py:62`, `motor_cedial/m05.py:96-97`, `motor_cedial/m05.py:297-300` |
| `evidencies[].referencia` y `.localitzador` | Título y localizador de documentos | Entrada y resultado | `motor_cedial/m05.py:67`, `motor_cedial/m05.py:301` |
| `sollicitant`, `responsables`, `conflictes_interes` (M01) | Nombres de personas o equipos y declaraciones de conflicto | Entrada y resultado (`objecte_avaluacio`, `conflictes_interes`) | `motor_cedial/m01.py:35-37`, `motor_cedial/m01.py:51` |
| `classificacio_previa.emissor` (M03), `classe_previa.autor` (M06) | Nombre del emisor o autor | Entrada y resultado | `motor_cedial/m03.py:38-40`, `motor_cedial/m03.py:76`, `motor_cedial/m06.py:149`, `motor_cedial/m06.py:360` |
| `actors[].nom`, `.entitat_juridica`, `.pais`, `.activitats` (M04) | Identidad de actores, que pueden ser personas físicas | Entrada y resultado (`actors`, `rols_revisats`) | `motor_cedial/m04.py:56-57`, `motor_cedial/m04.py:88` |
| `revisions[].revisor`, `derivacions[].destinatari` (M15) | Persona revisora y destinatario de una derivación | Entrada; `derivacions` también en el resultado | `motor_cedial/m15.py:46-51`, `motor_cedial/m15.py:118` |
| `participants`, `abstencions`, `deliberacio` (M17) | Asistentes y contenido de la deliberación | Entrada y resultado (`registre`) | `motor_cedial/m17.py:22`, `motor_cedial/m17.py:30` |
| `decisio_institucional.responsable`, `.signatura`, `.justificacio` (M17) | Responsable y firma de la decisión | Solo en la entrada conservada (el resultado registra únicamente el `estat`) | `motor_cedial/m17.py:23-25`, `motor_cedial/m17.py:30` |
| `incidents[].descripcio`, `canvis[].descripcio`, `condicions[].text` (M18) | Texto libre | Solo en la entrada conservada (las tareas del resultado llevan identificadores) | `motor_cedial/m18.py:35-37`, `motor_cedial/m18.py:42-45` |
| Formulario: `identitat.sollicitant`, `identitat.organitzacio`, `revisio.revisor`, `respostes.*.declaracio`, `notes` | Persona o equipo solicitante, organización, revisor y texto libre | `localStorage` del navegador y fichero descargado | `formulari/index.html:184`, `formulari/index.html:167`, `formulari/index.html:435`, `formulari/index.html:456` |
| Registro del revisor: `revisio.revisor`, `fets.*.revisor`, actores y roles, `notes`, y la fuente íntegra en `font` | Lo anterior, duplicado | Ficheros descargados | `revisor/index.html:299`, `revisor/index.html:336` |
| Código fuente | Nombres propios de dos personas escritos en un script de dictamen; rutas locales con un nombre de usuario del sistema | Repositorio git | `build_veuclin_cat_dictamen.py:211`, `build_patient_discovery_dictamen.py:13-20`, `MANUAL-CEDIAL.md:232` |

**Propagación.** Una entrada con antecedentes incluye la entrada completa de cada antecedente, y su resultado incluye el resultado completo de cada antecedente; los campos anteriores se copian así en todos los ficheros posteriores de la cadena (`motor_cedial/contracte-m06.md:17`, `motor_cedial/m06.py:359`, `motor_cedial/m11.py:172-173`).

**Datos de pacientes.** Las herramientas y el manual piden no introducir datos identificativos de pacientes (`formulari/index.html:88`, `revisor/index.html:49`, `MANUAL-CEDIAL.md:291`). Control técnico que lo impida o lo detecte: No encontrado en el código ni en specs.

**Salida del equipo.** El formulario declara que no envía información a ningún servicio (`formulari/README.md:3`), el portal que ninguna página envía datos a un servidor (`portal/README.md:13`) y los tests del motor comprueban que no se abre ningún socket (`tests/test_m05.py:71-73`). El portal publica solo una lista cerrada de ficheros y la demostración sintética (`portal/construeix.py:30-43`); su README advierte de que el formulario de ejemplo, aunque ficticio, sitúa el piloto en un hospital real (`portal/README.md:22`).

| Aspecto exigido por el estándar | Lo que consta |
|---|---|
| Propietario de cada dato | No encontrado en el código ni en specs. El manual solo recomienda roles operativos (`MANUAL-CEDIAL.md:551-561`) |
| Retención y borrado | No encontrado en el código ni en specs. El manual lista la política de retención y borrado como requisito previo a un despliegue institucional (`MANUAL-CEDIAL.md:536-542`) y el formulario declara que no la implementa (`formulari/README.md:9`). Únicos mecanismos existentes: el botón que elimina el borrador de `localStorage` (`formulari/index.html:462`) y la negativa de la CLI a sobrescribir una salida (`motor_cedial/__main__.py:82`) |
| Cifrado en reposo o en tránsito | No encontrado en el código ni en specs (pendiente según `MANUAL-CEDIAL.md:540`) |
| Control y registro de acceso | No encontrado en el código ni en specs (pendiente según `MANUAL-CEDIAL.md:538-541`) |
| Base jurídica, categorías especiales, registro de actividades de tratamiento | No encontrado en el código ni en specs |

## 10. Discordancias detectadas

1. **Esquema de M07.** El contrato fija `schema_version` = `M07-1.0` (`motor_cedial/contracte-m07.md:1`, `motor_cedial/contracte-m07.md:5`); el validador exige `M07-2.0` (`motor_cedial/m07.py:44`). Comprobado ejecutando la CLI: una entrada `M07-1.0` se rechaza con «Esquema/expedient M07 invàlid.».
2. **Observaciones de M10.** El contrato dice que cada hecho sigue el mismo contrato que M09 (`motor_cedial/contracte-m10.md:5`). M09 rechaza `revisor` o `justificacio` vacíos y valida `data_revisio` siempre que aparezca (`motor_cedial/m09.py:76-80`); M10 solo exige que esas claves existan cuando el hecho está `verificat` y no comprueba que no estén vacías (`motor_cedial/m10.py:28-29`). Comprobado con la API: M10 acepta un hecho verificado con `revisor` vacío y M09 no.
3. **Modelos de M08.** El contrato dice que, si `models_integrats` es `false` verificado, `models` «ha de ser buida» (`motor_cedial/contracte-m08.md:11`); el validador no lo rechaza: la evaluación registra un conflicto y devuelve `revisio_experta` (`motor_cedial/m08.py:110`, `motor_cedial/m08.py:121-122`).
4. **Claves de una observación en M02.** El contrato dice que cada hecho tiene `valor`, `estat` y `evidencies` (`motor_cedial/contracte-m02.md:3`); el validador solo exige `estat` y trata las otras dos como opcionales (`motor_cedial/m02.py:48-56`). Comprobado ejecutando la CLI con un hecho que solo tenía `estat`.
5. **Estados de M09 y M10.** Los contratos enumeran en una sola lista valores que el código reparte entre `estat` y el campo de conclusión, y no mencionan el valor `resolt` de `estat` (`motor_cedial/contracte-m09.md:11`, `motor_cedial/contracte-m10.md:7`, frente a `motor_cedial/m09.py:169-182` y `motor_cedial/m10.py:50-53`).
6. **Borrador en el navegador.** El README del portal afirma que las herramientas guardan el borrador en `localStorage` (`portal/README.md:23`); solo el formulario lo hace (`formulari/index.html:455-456`), el revisor únicamente descarga ficheros (`revisor/index.html:385`).

## 11. No verificado

- Las herramientas HTML no se han ejecutado en un navegador ni se ha lanzado la batería de tests: lo descrito de `formulari/`, `revisor/` y `pipeline/` procede de la lectura del código citado.
- No se ha revisado el contenido de cada uno de los 24 registros de `referencies/cataleg-fonts.json` ni el de los PDF; solo su estructura.
- El inventario de §9 identifica campos que pueden contener datos personales por su forma; no se ha comprobado si los ficheros de `exemples/` y `sortides/` contienen datos de personas reales más allá de lo que declaran sus propios textos.
