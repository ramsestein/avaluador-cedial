# Informe de tests del incremento I01

> **Estado:** propuesto, pendiente de revisión del responsable técnico. Nada de lo que sigue está aprobado. Los estados de los criterios son los de §9 y solo pueden ser `PASS`, `FAIL`, `PENDING` o `N/A`; ningún criterio se da por superado aquí.
> **Lo escribe:** `T-I01-06` (petición `P-001`), control `CT-26`.
> **Commit de referencia (código congelado):** `5c089f8`. El último commit que cambió código, pruebas, flujos o configuración es `44207d0`; entre `44207d0` y `5c089f8` solo se movió documentación (`git diff 44207d0 5c089f8 -- tests portal motor scripts .github motor_cedial pyproject.toml` no devuelve nada). Toda cita `ruta:línea` de este informe es **@ `5c089f8`**.
> **Después de este informe:** `T-016` (corrección con código, 2026-12-15) cambió una línea de texto de `portal/expedient_demo.py` y añadió una prueba en `tests/test_portal.py`; el último cambio de código pasa a ser `a077c62`. Después, `T-017` cambió tres textos de `portal/expedient_demo.py` y el aviso de `demo/index.html:72-73`, con otra prueba en `tests/test_portal.py`; el último cambio de código es `ad6c3bd`. Lo recogen las filas nuevas de §1, §5.1 y §7; el resto del informe describe `5c089f8`.
> **Fuentes:** `docs/specs/incrementos/I01/alcance.md`, `docs/specs/estrategia_testing.md` (§3, §5, §8, §10), `docs/specs/incrementos/I01/diseno_tecnico.md` (§5, §5.14), `docs/RESUMEN_PROYECTO.md` §8 (CA-001 … CA-031), los logs `docs/logs/T-0nn_*.md` (§5.1 de cada uno), `tests/` y `.github/workflows/`.
> **Qué no es este informe:** no es un informe de ejecución en CI. Ningún flujo de GitHub Actions se ha ejecutado sobre este código (la rama no está subida: `Q-044`). Todo resultado numérico es de una ejecución local en Windows con Python 3.12, hecha por el agente que coordina este trabajo sobre `44207d0`.

## 1. Resultado de la regresión completa

| Comprobación | Resultado | Dónde consta |
|---|---|---|
| `python -m unittest discover -s tests` en `44207d0` (dentro de la ejecución de cobertura, 166 s) | 545 pruebas, todas `OK`, 0 omitidas | Salida de `python scripts/qualitat.py` guardada fuera del repositorio por quien coordina; no es un artefacto de CI |
| Puerta completa con `CEDIAL_EXIGEIX_PYODIDE=1` en `a077c62` (incluye la batería bajo cobertura) | 546 pruebas, todas `OK`, 0 omitidas; cobertura 95,0 %; código 0 | `docs/logs/T-016_20261215-0158.md` §5 (salida íntegra) |
| Puerta completa con `CEDIAL_EXIGEIX_PYODIDE=1` en `ad6c3bd` (incluye la batería bajo cobertura) | 547 pruebas, todas `OK`, 0 omitidas; cobertura 95,0 %; código 0 | `docs/logs/T-017_20261215-0238.md` §5 (salida íntegra) |
| Pruebas definidas en `tests/*.py` @ `5c089f8` (recuento de `def test_…` dentro de clases) | 545, en 46 ficheros `tests/test_*.py` (recuento con `git ls-tree -r --name-only 5c089f8 tests/`); las mismas que la ejecución | Recuento propio sobre `git show 5c089f8:<fichero>`: el total coincide |
| Cambios de código entre `44207d0` y `5c089f8` | Ninguno | Diferencia vacía, arriba |
| Python 3.9 | **No ejecutado.** El flujo lo incluye en la matriz (`.github/workflows/tests.yml`), pero en local solo hay 3.12 (y 3.11/3.13 en `T-004`) | Logs de `T-003`, `T-004`, `T-005`, `T-011`, `T-013` (§«Sin verificar») |
| Linux | **No ejecutado** (la matriz del CI incluye `ubuntu`; nunca ha corrido) | Ídem |
| CI de GitHub | **No ejecutado:** `tests.yml` corre la batería en cada Pull Request (`.github/workflows/tests.yml:42-45`), pero no hay Pull Request | `Q-044` |

Las pruebas que necesitan el intérprete del navegador (`.pyodide/`) se omiten si no está; con `CEDIAL_EXIGEIX_PYODIDE=1` omitir es un error (`tests/test_motor_navegador.py:14`, `:37`). La ejecución congelada tuvo 0 omitidas, es decir, las pruebas de `CA-026` se ejecutaron de verdad.

Por fichero (545 en total): `test_m05` … `test_m18` 129 en total (22, 23, 14, 11, 6, 5, 10, 11, 3, 6, 9, 5, 2, 2), `test_m00` … `test_m04` 18 (2, 3, 3, 3, 7), `test_accessibilitat` 23, `test_auditoria` 15, `test_metriques` 10, `test_observabilitat` 27, `test_limits` 27, `test_copia` 25, `test_fum` 14, `test_desplegament` 28, `test_expedient_navegador` 29, `test_motor_navegador` 25, `test_portal` 10, `test_pipeline` 11, `test_qualitat` 24, `test_workflows` 22, `test_sbom` 7, y el resto (formulario, revisor, CLI, contratos, ejemplos, escapament) 101.

## 2. Trazabilidad de requisitos y criterios de aceptación a pruebas

El resumen asocia cada `CA-nnn` al `RF-nnn` del mismo número (`docs/RESUMEN_PROYECTO.md` §8). I01 verifica `RF-001 … RF-028` (heredados) y construye `RF-029 … RF-031` (`docs/specs/incrementos/I01/alcance.md`). Los números de línea del propio resumen §8 han derivado respecto al código actual; **la tabla usa las líneas reales @ `5c089f8`**, y la corrección de §8 del resumen queda como discordancia (§8 de este informe).

Tipo: el que fija el resumen §8, comprobado contra lo que la prueba hace. «Unit» = función o módulo del motor sin red; «Integración» = proceso o varios módulos; «DOM simulado» = JavaScript de la página ejecutado con Node sin navegador (`tests/dom_minim.js`); «Intérprete real» = el motor dentro de Pyodide bajo Node; «HTTP» = servidor real en un puerto libre y cliente real; «E2E» = recorrido de extremo a extremo del sitio construido.

### 2.1. Motor, RF-001 … RF-019 y RF-025 (heredados)

| CA / RF | Tipo | Pruebas (`ruta:línea`) |
|---|---|---|
| CA-001 / RF-001 | Unit | `tests/test_m00.py:13` (`test_snapshot_is_deterministic_and_complete`), `tests/test_m00.py:24` (`test_invalid_input_is_rejected`) |
| CA-002 / RF-002 | Unit | `tests/test_m01.py:30` (`test_delimits_complete_expedient`), `tests/test_m01.py:34` (`test_missing_conflict_declaration_is_pending`) |
| CA-003 / RF-003 | Unit | `tests/test_m02.py:40` (`test_statuses_are_separated`), `tests/test_m02.py:56` (`test_invalid_evidence_and_dates_are_rejected`) |
| CA-004 / RF-004 | Unit | `tests/test_m03.py:60` (`test_reuses_only_matching_dimension`), `tests/test_m03.py:65` (`test_missing_and_unit_mismatch_are_safe`) |
| CA-005 / RF-005 | Unit | `tests/test_m04.py:55` (`test_empty_inventory_or_actor_without_role_is_pending`), `tests/test_m04.py:62` (`test_conflicts_take_priority_over_missing_information`), `tests/test_m04.py:106` (`test_unknown_actor_and_invalid_role_are_rejected`) |
| CA-006 / RF-006 (crítico) | Unit | `tests/test_m05.py:27` (`test_every_rule_exercised`), `tests/test_m05.py:37` (`test_missing_material_facts_never_default_negative`), `tests/test_m05.py:57` (`test_declarations_not_verified`) |
| CA-007 / RF-007 (crítico) | Unit | `tests/test_m06.py:55` (`test_missing_clinical_inputs_never_become_low_risk`), `tests/test_m06.py:81` (`test_forged_or_stale_m05_rejected`), `tests/test_m06.py:209` (`test_ivdr_payload_is_rejected_not_classified`) |
| CA-008 / RF-008 (crítico) | Integración (cadena M05→M06→M07) | `tests/test_m07.py:49` (`test_real_chain_ordinary_classes`), `tests/test_m07.py:108` (`test_special_routes_never_imply_exemption`), `tests/test_m07.py:143` (`test_forged_and_stale_upstream`) |
| CA-009 / RF-009 (crítico) | Unit | `tests/test_m08.py:73` (`test_positive_ml_and_logic_with_or_without_adaptiveness`), `tests/test_m08.py:101` (`test_boundary_techniques_require_expert_review`), `tests/test_m08.py:108` (`test_unknown_or_declared_material_facts_never_become_non_ai`) |
| CA-010 / RF-010 (crítico) | Unit | `tests/test_m09.py:76` (`test_scope_and_no_territorial_connection`), `tests/test_m09.py:84` (`test_exclusions_are_limited_and_personal_is_partial`) |
| CA-011 / RF-011 (crítico) | Unit | `tests/test_m10.py:26` (`test_all_negative_is_only_no_indicator`), `tests/test_m10.py:32` (`test_indicators_never_confirm_infringement`) |
| CA-012 / RF-012 (crítico) | Unit | `tests/test_m11.py:139` (`test_accumulates_article_6_1_conditions`), `tests/test_m11.py:150` (`test_safe_gates_for_unknown_conflict_and_non_applicable_scope`) y las de `T-008` (`tests/test_m11.py:169` a `:319`) |
| CA-013 / RF-013 (crítico) | Unit | `tests/test_m12.py:64` (`test_annex_iii_and_profiling_are_resolved_conservatively`), `tests/test_m12.py:73` (`test_filter_and_missing_data_do_not_close_the_case`) y las de `T-008` |
| CA-014 / RF-014 | Unit | `tests/test_m13.py:45` (`test_transparency_and_gpai_are_review_triggers`) |
| CA-015 / RF-015 | Unit | `tests/test_m14.py:26` (`test_m14_bloca_sense_paquet_aprovat`), `tests/test_m14.py:32` (`test_m14_no_accepta_un_paquet_autodeclarat_aprovat`) |
| CA-016 / RF-016 | Unit | `tests/test_m15.py:59` (`test_m15_bloqueja_sense_matriu_m14`), `tests/test_m15.py:71` (`test_m15_rebutja_empremta_m14_alterada`) |
| CA-017 / RF-017 | Unit | `tests/test_m16.py:47` (`test_m16_pendent_sense_paquets`), `tests/test_m16.py:58` (`test_m16_no_accepta_politica_i_plantilla_autodeclarades`), `tests/test_m16.py:71` (`test_m16_prepara_proposta_sense_decidir`) |
| CA-018 / RF-018 | Unit | `tests/test_m17.py:25` (`test_m17_pendent_fins_decisio`), `tests/test_m17.py:28` (`test_m17_registra_decisio_adoptada`) |
| CA-019 / RF-019 | Unit | `tests/test_m18.py:18` (`test_m18_no_reavaluacio_si_no_hi_ha_canvis`), `tests/test_m18.py:24` (`test_m18_obre_tasca_per_font_nova`) |
| CA-025 / RF-025 (crítico) | Unit | `tests/test_m05.py:194` (`test_lock_detects_modified_source`), `tests/test_m06.py:238` (`test_locked_file_mutation_and_manifest_omission_detected`), `tests/test_m07.py:201` (`test_tampering_does_not_repair_lock`), `tests/test_m12.py:257` (`test_changed_package_stops_the_module_and_the_lock_is_not_repaired`); M11 en `tests/test_m11.py:319` |

### 2.2. Línea de órdenes, páginas, portal y navegador, RF-020 … RF-026 (heredados)

| CA / RF | Tipo | Pruebas (`ruta:línea`) |
|---|---|---|
| CA-020 / RF-020 | Integración (proceso real) | `tests/test_cli.py:74` (`test_writes_the_outputs_and_prints_the_result_fingerprint`), `tests/test_cli.py:96` (`test_refuses_an_existing_output_folder_and_invalid_input`) |
| CA-021 / RF-021 | DOM simulado | `tests/test_formulari_respostes.py:98` (`test_unanswered_questions_are_not_exported`), `tests/test_formulari_respostes.py:117` (`test_import_replaces_the_form_and_reports_what_it_could_not_apply`), `tests/test_formulari.py:71` (`test_no_network_dependency_is_declared`) |
| CA-022 / RF-022 | DOM simulado + motor | `tests/test_revisor_exportacions.py:190` (`test_m05_exports_are_resolved_by_the_engine`), `tests/test_revisor_exportacions.py:217` (`test_m06_export_with_pending_facts_is_accepted_by_the_engine`), `tests/test_revisor_actors.py:49` (`test_q02_exports_executable_m04_with_multiple_regimes`), `tests/test_escapament_html.py:104` (`test_revisor_escapa_els_valors_carregats`) |
| CA-023 / RF-023 | DOM simulado | `tests/test_pipeline.py:144` (`test_every_engine_entry_and_result_is_recognised`), `tests/test_pipeline.py:153` (`test_unresolved_results_are_flagged_before_proposing_steps`), `tests/test_pipeline.py:160` (`test_next_steps_follow_what_the_engine_declares`) |
| CA-024 / RF-024 | E2E del sitio construido | `tests/test_portal.py:106` (`test_site_contains_only_the_allowlist_and_the_generated_demo`), `tests/test_portal.py:132` (`test_published_files_are_byte_identical_copies`), `tests/test_portal.py:164` (`test_every_link_resolves_inside_the_site_and_nothing_is_loaded_from_the_network`), `tests/test_portal.py:227` (`test_build_is_reproducible_and_embeds_no_machine_paths`); y, desde `T-016` y `T-017`, `tests/test_portal.py:273` (`test_the_synthetic_case_page_does_not_call_the_application_a_prototype`) y `tests/test_portal.py:281` (`test_the_example_case_page_and_its_files_do_not_call_it_a_demonstration`) |
| CA-026 / RF-026 | Intérprete real (Pyodide bajo Node) | `tests/test_motor_navegador.py:487` (`test_the_engine_of_the_built_site_loads_and_verifies_itself`), `tests/test_motor_navegador.py:495` (`test_every_entry_gives_the_same_bytes_as_the_command_line`), `tests/test_expedient_navegador.py:447` (`test_each_entry_gets_the_antecedents_evaluated_in_the_session`) |

### 2.3. Servidor y operación, RF-027 … RF-031

| CA / RF | Tipo | Pruebas (`ruta:línea`) |
|---|---|---|
| CA-027 / RF-027 (crítico) | HTTP real | `tests/test_desplegament.py:332` (`test_there_is_one_folder_for_each_part_of_the_circuit`), `tests/test_desplegament.py:402` (`test_nothing_but_the_files_of_the_circuit_can_be_stored`), `tests/test_desplegament.py:449` (`test_a_file_is_text_of_limited_size`), `tests/test_desplegament.py:511` (`test_with_a_password_the_folders_are_closed_too`), `tests/test_expedient_navegador.py:556` (`test_the_server_folders_give_the_state_and_get_every_change_file_by_file`); escritura fallida y cuerpo incompleto en `tests/test_observabilitat.py:213` y `:256` |
| CA-028 / RF-028 | HTTP real | `tests/test_desplegament.py:247` (`test_with_a_password_nothing_is_served_without_it`), `tests/test_desplegament.py:568` (`test_it_does_not_start_if_the_folders_cannot_be_written`), `tests/test_desplegament.py:589` (`test_one_variable_alone_does_not_leave_the_site_open`), `tests/test_observabilitat.py:300` (`test_health_answers_for_the_process_and_the_folders_without_filling_the_log`), `tests/test_observabilitat.py:551` (`test_health_notices_a_folder_that_exists_but_cannot_be_written`) |
| CA-029 / RF-029 | HTTP real | `tests/test_observabilitat.py:97`, `:137`, `:186`, `:279` (línea por petición, correlación, códigos de error); `tests/test_metriques.py:69` a `:222` (10 pruebas de `/metriques`); `tests/test_auditoria.py:67` a `:323` (15 pruebas de la cadena de auditoría); `tests/test_limits.py:60` a `:418` (27, límites y tiempos) |
| CA-030 / RF-030 | Integración (órdenes contra un servidor real) | `tests/test_copia.py:276` (`test_a_restored_copy_is_byte_for_byte_what_was_stored`), `tests/test_copia.py:306` (`test_an_altered_copy_is_refused_and_nothing_is_written`); resto de las 25 pruebas desde `tests/test_copia.py:228` |
| CA-031 / RF-031 | E2E contra servidor local | `tests/test_fum.py:301` (`test_a_healthy_service_passes_every_check`), `tests/test_fum.py:318` (`test_a_service_that_is_not_healthy_fails_and_says_so`); resto de las 14 pruebas desde `tests/test_fum.py:355`; paso del CI en `tests/test_workflows.py` |

**Cubierto por los 31 CA:** hay al menos una prueba nombrada para cada uno de `CA-001 … CA-031`. **No cubierto por ningún CA** y, por tanto, trazable solo a la tarea que lo creó: límite de peticiones y tiempos (`T-003`, `T-011`, `T-013`; `Q-026` y `Q-042` piden un RF o CA que no existe), accesibilidad (`RNF-006`, `tests/test_accessibilitat.py`, 23 pruebas), puerta de calidad y cadena de suministro (`T-010`: `tests/test_qualitat.py`, `tests/test_sbom.py`, `tests/test_workflows.py`) y rendimiento (`T-007`, fuera de la batería).

## 3. RF críticos y E2E

Los RF críticos son los de la lógica del motor `M05 … M12` y el lock (`RF-006 … RF-013`, `RF-025`) y el servidor (`RF-027`, `portal/serveix.py`), medidos con umbral del 90 % (§4).

- **E2E:** no hay una prueba de navegador real que recorra el flujo completo. Lo más próximo es la identidad byte a byte de las 19 entradas del expediente sintético entre el intérprete del navegador y la línea de órdenes (`tests/test_motor_navegador.py:495`, `CA-026`) y el sitio construido y servido (`tests/test_portal.py:106`, `CA-024`), que ejercitan `M05 … M12` de forma indirecta con el motor real. El resumen reconoce que no hay prueba automática en navegador real (`R-019`, `T-F06-05`).
- **Propuesta de lectura:** el criterio «los RF críticos tienen E2E» **no puede darse por cumplido con rigor**: queda `PENDING` hasta que el responsable técnico acepte la equivalencia (identidad byte a byte con el intérprete real) o se añada la prueba en navegador (`T-F06-05`). Pregunta propuesta `Q-153`.

## 4. Cobertura

Medida en `44207d0` con `python scripts/qualitat.py cobertura` (ramas incluidas, `pyproject.toml:79-80`); la misma que la de `5c089f8` porque solo cambió documentación. Umbrales de `docs/specs/estrategia_testing.md` §5: 80 % global, 90 % en lógica crítica.

| Alcance | Medida | Umbral | Resultado |
|---|---|---|---|
| Global | 95,0 % (3944 sentencias, 170 sin ejecutar; 1232 ramas, 83 parciales) | 80 % | Cumple |
| `motor_cedial/m05.py` | 95,2 % | 90 % | Cumple |
| `motor_cedial/m06.py` | 92,4 % | 90 % | Cumple |
| `motor_cedial/m07.py` | 97,2 % | 90 % | Cumple |
| `motor_cedial/m08.py` | 94,6 % | 90 % | Cumple |
| `motor_cedial/m09.py` | 93,9 % | 90 % | Cumple |
| `motor_cedial/m10.py` | 97,5 % | 90 % | Cumple |
| `motor_cedial/m11.py` | 100 % (88,0 % antes de `T-008`) | 90 % | Cumple |
| `motor_cedial/m12.py` | 100 % (88,1 % antes de `T-008`) | 90 % | Cumple |
| `motor_cedial/__main__.py` | 97,5 % | 90 % | Cumple |
| `portal/serveix.py` | 98,1 % | 90 % | Cumple |

Archivos nuevos o tocados por I01, fuera de la lista crítica: `portal/copia.py` 97,0 %, `portal/fum.py` 93,7 %, `portal/auditoria.py` 89,1 %, `portal/construeix.py` 84,9 %, `portal/obte_pyodide.py` 88,1 %, `motor_cedial/m13.py` 87,4 %, `motor_cedial/m15.py` 88,6 %, `expedient_demo` 97,7 %. Los que quedan bajo 90 % no son lógica crítica según la lista del proyecto y cumplen el 80 % global; `portal/auditoria.py` (89,1 %) es código sensible de I01 y queda a un punto del umbral crítico: se señala sin proponer cambio.

**Lo que la cobertura no mide, dicho sin adornos:**
- Cobertura de líneas y ramas no es calidad de pruebas (`AGENTS.md` §10, Estándar §14.7): el informe de `T-I01-04` ya pidió contrastarla con auditoría. Ver la lista de pruebas «que describen código existente» en §5.2.
- El JavaScript de las páginas y del hilo del motor no tiene medida de cobertura (`ADR-010`): se ejecuta con Node y 19 comprobaciones de sintaxis (`scripts/qualitat.py js`), sin porcentaje.
- `scripts/` queda fuera de la cobertura (`Q-076`, abierta).
- La cobertura se midió una vez, en `44207d0`, en la máquina local; no hay artefacto de CI.

## 5. Evidencia de test primero, tarea a tarea

Fuente: §5.1 y «Qué tienes que revisar» del log de cada tarea. Rojo = commit con las pruebas antes del código; verde = commit del código. Cualquier persona puede reproducir el rojo con `git checkout <commit rojo>`.

### 5.1. Tabla por tarea

| Tarea | Rojo → verde | Pruebas | Rojo observado | Con rojo real | Sin rojo o sin commit propio |
|---|---|---|---|---|---|
| `T-001` métricas | `c5676e1` → `77d3cf3` | `tests/test_metriques.py`, 10 | `Ran 10`, 9 fallos y 1 error (404 en vez de 200) | Las 10 | Ninguno |
| `T-002` auditoría | `b1fc5e9` → `9bdff5a` | `tests/test_auditoria.py`, 15 | `ImportError: cannot import name 'auditoria' from 'portal'` (1 error: el módulo no existía) | Las 15, por una causa única (el módulo) | La fila «411 rechazada» **no tiene prueba propia** (diseño §5.2, `tests/test_auditoria.py:187` cubre 400 y 413) |
| `T-003` límites | `32c80e5` → `552385d` y `18c153e` → `645d45e` | `tests/test_limits.py`, 11 y después 17 en total (6 añadidas en el segundo par) | Primer par: 11 errores (`AttributeError`, no existe `Limit`). Segundo: 1 fallo y 4 errores de las 6 nuevas | 16 de 17 | La del no-CORS (fila 13, `test_no_answer_opens_the_service_to_pages_of_another_origin`) pasó a la primera: es una guarda. «Evaluar un expediente entero no alcanza el límite» no tiene prueba (se midió en `T-007`) |
| `T-004` copia | `b49fd32` → `7b63a07` | `tests/test_copia.py`, 25 | R1 `ImportError`; R2, con el módulo vacío, `FAILED (errors=64)`. Filas 22–25 añadidas después del primer verde | Las de las filas 1–21 | Las 4 pruebas y el caso añadidos tras el primer verde **no tienen commit de rojo propio** (rojo anotado en el log: 2 y 3 fallos); la fila 25 pasó a la primera. Control con mutaciones: 10 de 10 detectadas |
| `T-005` prueba de humo | `68103c6` → `dc402cd` y, para el paso del CI, `b3c48fa` → `39e4636` | `tests/test_fum.py`, 14; `tests/test_workflows.py`, 1 más | `ImportError: cannot import name 'fum'` (1 error); `AssertionError: 0 != 1` en el segundo | Las del módulo y la del paso del CI | Dos pruebas añadidas más tarde, con su rojo (2 fallos) pero **sin commit propio**; dos guardas pasaron a la primera. La segunda ejecución tocó ficheros de `T-010` fuera de su lista (`Q-087`) |
| `T-006` accesibilidad | `a1461b6` → `c67b045` | `tests/test_accessibilitat.py`, 19 (hoy 23) | `Ran 19`, 1 fallo (2 infracciones: `motor/index.html:96`, `revisor/index.html:73`) | **1 de 8** comprobaciones (controles de formulario sin nombre) | Las otras 7 **no tuvieron rojo**: describen el HTML que ya cumplía; se acompañan de pruebas de detección |
| `T-007` rendimiento | `22e91a9` → `b70896c` | `tests/performance/carrega.py` (fuera de la batería) | Esqueleto: «L’escenari … no existeix encara», salida 2 | Sí, de forma nominal (el escenario no existía) | No es una prueba que pase o falle del código: **mide**; hallazgos → `T-013` (`Q-068`) |
| `T-008` motor M11/M12 | `2b15109` (solo pruebas) | `tests/test_m11.py`, `tests/test_m12.py`: `Ran 21 tests OK` en los dos | **Ninguno**: no hay commit de código y no hay rojo | No | Son pruebas de caracterización de código que ya existía; M11 y M12 pasan de 88,0 / 88,1 % a 100 %. Control con mutaciones: 21 líneas, todas detectadas (`Q-050`, `Q-051`) |
| `T-009` endurecimiento | `334b08e` → `037db92` | `tests/test_observabilitat.py`, 27 | `FAILED (failures=28, errors=1)` | La mayoría | Guardas sin rojo: `test_the_health_probe_leaves_nothing_in_the_expedient`, `PET-400`, `PET-414`, `PET-431` |
| `T-010` puerta de calidad | `e560ac7` → `a415f0d` | `tests/test_qualitat.py` 24, `tests/test_sbom.py` 7, `tests/test_workflows.py` 22 | `test_qualitat`: 20 fallos y 11 errores; `test_sbom`: 1 error (`KeyError 'cedial:abast'`); `test_workflows`: 33 fallos | 7 de 24 de `test_qualitat`, 3 de `test_workflows` | 17 de `test_qualitat` pasan sin rojo; filas 2–4 sin rojo; `docs/generada/sbom.json` se regeneró después, no en este commit (hasta entonces `qualitat.py sbom` daba MALAMENT) |
| `T-011` tiempo total | `e42b1b0` → `9efc532` | `tests/test_limits.py`, 21 (acumuladas) | 3 fallos | Las de tope total y de trozos | La de descarga lenta **no puede fallar en Windows** (pasó antes y después): su rojo en Linux es razonamiento, no ejecución |
| `T-012` accesibilidad dinámica | `916ce60` → `7f20de0` | `tests/test_accessibilitat.py`, 23, y `tests/dom_minim.js` | 2 fallos (filas 1 y 2) | Filas 1 y 2 | Fila 3 (revisor) sin rojo; fila 4 (detección) sin rojo con el fichero final; cambia el ancla `#expedient` → `#identificacio` (`Q-080`) |
| `T-013` cola y límite configurable | `fc1e5fa` → `f75e6c3` | `tests/test_limits.py`, 27 (acumuladas) | 1 fallo y 12 errores | Las nuevas | La cola tiene su rojo: `test_sixty_connections_at_once_are_not_refused` (`tests/test_limits.py:341 @ fc1e5fa`) falla con `ConnectionRefusedError` antes de la corrección (`docs/logs/T-013_20261214-2345.md:86`). La medida de rendimiento se repitió después en `T-F06-04` (`Q-068`, `Q-070`, `Q-086`, `Q-110`) |
| `T-014` credencial `same-origin` | `8ee2b73` → `5d5d973` | `CredencialTests` (2) en `tests/test_motor_navegador.py` | 2 fallos (`omit` en `motor/treballador.mjs:16` y `motor/index.html:381` en el commit rojo) | Las 2 | Las pruebas son **estáticas** (leen el código y exigen `same-origin`); el comportamiento real se vio a mano solo en Chromium (no Firefox, Safari ni el entorno desplegado) |
| `T-015` guías del producto | — (solo documentación del producto) | Ninguna | Ninguno | N/A | Sin rojo, declarado: ninguna prueba lee las guías (`docs/logs/T-015_20261215-0101.md` §5.1) |
| `T-016` la página del expediente sintético no llama prototipo a la aplicación | `908cf97` → `a077c62` | `tests/test_portal.py`, 1 (`test_the_synthetic_case_page_does_not_call_the_application_a_prototype`) | 3 fallos (M14, M15, M16, campo `nota`: «Regex matched: 'prototip'») | La única | Ninguno |
| `T-017` el expediente de ejemplo no se llama demostración | `3a86318` → `ad6c3bd` | `tests/test_portal.py`, 1 (`test_the_example_case_page_and_its_files_do_not_call_it_a_demonstration`, 25 subpruebas) | 25 fallos (`demo/index.html`, fuente y copia construida, y `entrada.json`/`resultat.json` de M01–M13: «Regex matched: 'demostraci'») | La única | Ninguno |
| `T-I01-05` limpieza | `72eb708` (solo pruebas; refactor) | batería de 534 pruebas | Sin rojo (es refactor) | N/A | Batería de la copia limpia: 534 `OK` antes y después |

El cierre de `T-I01-04` (`docs/auditorias/T-I01-04.md`) ya señaló que hay tareas sin rojo o sin commits separados (`Q-055`), y que el código de `T-001`, `T-002` y el primer límite de `T-003` se escribió antes de que existieran sus tareas y la auditoría (`Q-027`). Este informe confirma el recuento de arriba y **no lo suaviza**: de las 17 tareas, 15 tienen commits de rojo y de verde separados, `T-008` no tiene commit de código ni rojo y `T-015` es solo documentación del producto (sin rojo, declarado); `T-016` y `T-017` tienen rojo real con commit propio; pero dentro de las 13 primeras, en `T-003`, `T-004`, `T-005`, `T-006`, `T-009`, `T-010`, `T-011`, `T-012` y `T-014` una parte de los comportamientos no tuvo rojo real o su rojo no tiene commit propio, y `T-007` es una medida, no una prueba que falle. Si `AGENTS.md` §10 («sin excepciones») debe leerse de forma literal o admite esas pruebas de caracterización es la `Q-055`, abierta; la decisión es del responsable técnico.

### 5.2. Pruebas que describen código ya existente

El diseño (`docs/specs/incrementos/I01/diseno_tecnico.md` §5.14) las declara de antemano: `T-008`, 7 de las 8 comprobaciones de `T-006`, las guardas de `T-003`, `T-009` y `T-011`, las filas 2–4 de `T-010`, el guion de `T-007` y la fila 3 de `T-012`. Son pruebas legítimas de regresión; **no prueban que el código se escribiera para ellas**. Una prueba en verde desde el primer momento puede no distinguir un comportamiento correcto de uno equivocado; el contraste con mutaciones se hizo solo en `T-004` (10 de 10) y `T-008` (21 de 21).

## 6. Resultados de las demás comprobaciones automáticas (`44207d0`, local)

Salida de `python scripts/qualitat.py` entero: código de salida 0.

| Comprobación | Resultado |
|---|---|
| `lint` (ruff, con reglas de seguridad `S`; `pyproject.toml:27`) | bé |
| `tipus` (mypy; `pyproject.toml:48-77`) | bé |
| `motor` (complejidad frente a línea base 57/13/163/12/4; no puede empeorar) | bé, sin cambios |
| `duplicacio` | bé: 0 bloques duplicados fuera del motor |
| `js` | bé: 19 scripts comprobados |
| `cobertura` | bé: §4 |
| `dependencies` (`pip-audit --require-hashes`, `scripts/qualitat.py:289-290`) | bé: «No known vulnerabilities found» |
| `llicencies` | bé: 43 de 43 componentes con licencia admitida |
| `sbom` | bé: inventario vigente |

Rendimiento (`T-007`): medido el 2026-12-14 en la máquina local, no en el entorno desplegado. Cumple los umbrales medibles de RNF-001, RNF-003 y RNF-010 (`docs/logs/T-007_20261214-2332.md` §6.1); KPI-04 y el «navegador» de RNF-001 no se pueden verificar tal como están escritos (`Q-069`); la medida del entorno desplegado es de `T-F06-04` (`Q-071`). Tras `T-013` (cola de 128) no se repitió la medida.

## 7. Defectos detectados en el incremento y su corrección

| Defecto | Dónde se detectó | Corrección | Estado |
|---|---|---|---|
| Controles de formulario sin nombre accesible (2 infracciones) | `T-006` | En la misma tarea (`c67b045`) | Corregido; verificado por prueba |
| Controles creados por JavaScript sin etiqueta (`textarea`, etc.) | `T-006` (`Q-059`, `Q-060`) | `T-012` | Corregido para las páginas que cubre; `Q-081`: motor, demo y pipeline sin esa batería |
| Cola de escucha de 5: rechazos con 100 clientes y esperas con 20 | `T-007` (`Q-068`) | `T-013` (cola de 128) | Corregido en el código; sin repetir la medida |
| Límite de escrituras fijo | `T-007` (`Q-070`) | `T-013` (`CEDIAL_ESCRIPTURES_PER_MINUT`) | Variable añadida; el valor del entorno lo decide el responsable (`Q-070`) |
| Longitud mal formada aceptada o con `INT-500`; salud sin comprobar la escritura; campos del log sin tope | Auditoría `T-F04-07` (H-05, H-16) | `T-009` | Corregido; guardas sin rojo (§5.1) |
| Puerta de calidad que fallaba abierta; acciones sin fijar | Auditoría `T-F04-07` (H-18, H-23) | `T-010` | Corregido en el código; sin ejecución en GitHub; H-23 queda como excepción propuesta (`Q-079`) |
| Tiempo máximo por lectura y no por petición | Dictamen `T-I01-04` (`Q-052`) | `T-011` | Corregido según las specs; `Q-052` sigue abierta |
| Credencial no enviada a los ficheros del motor (`credentials: 'omit'`) | Lectura del código en `T-F06-06` (nadie lo había visto: la batería no ejecuta las páginas contra un servidor con contraseña) | `T-014` | Corregido; comprobación en navegador solo manual en Chromium |
| La página del expediente sintético llamaba «prototip» a la aplicación (nota de M14–M16) | Limpieza `T-F05-01` (`Q-101`) y registro de defectos (`DEF-131`) | `T-016` | Corregido; verificado por prueba (rojo `908cf97`, verde `a077c62`). El texto del motor «Prototip no aprovat» no cambia (ADR-004) |
| El expediente de ejemplo se llamaba «cas de demostració» en sus ficheros y en el aviso de la página sin construir | Auditoría de tests repetida `T-F06-07` (N-13) | `T-017` | Corregido; verificado por prueba (rojo `3a86318`, verde `ad6c3bd`). El identificador `EXP-DEMO-2026-001` y la ruta `/demo/` no cambian (`Q-206`) |

**Defectos o huecos sin tarea de corrección** (propuestos, no creados; el informe no crea tareas):

1. El servidor lee hasta 1 MiB del cuerpo antes de comprobar la credencial (`portal/serveix.py:1104-1110`): `Q-056`, abierta, sin tarea.
2. La fila «411 rechazada» de la auditoría no tiene prueba que compruebe el registro (`tests/test_auditoria.py:187` cubre 400 y 413; el 411 solo se prueba en `tests/test_desplegament.py:469` y `tests/test_observabilitat.py:192`, sin mirar la auditoría). Propuesta `Q-154`.
3. El comentario de `TEMPS_CONNEXIO` dice «sense enviar ni rebre» (`portal/serveix.py:212-213`) cuando desde `T-011` el tope es total; `T-I01-05` debía corregirlo y no lo hizo. Sin pregunta registrada: propuesta en `Q-158`.
4. `ACCIONS` sin uso (`portal/auditoria.py:43`): `Q-099`, ya registrada.
5. La prueba de humo con `--escriu` usa un fichero que el producto trata como «formulario pendiente» (`Q-057`, abierta).
6. Sin verificar en ningún sistema ajeno al local: Python 3.9, Linux, CI de GitHub, Sliplane, navegadores distintos de Chromium.

## 8. Discordancias detectadas al preparar el informe

- Las citas `ruta:línea` de `docs/RESUMEN_PROYECTO.md` §8 (columna de criterios) han derivado respecto a las pruebas de `5c089f8` (por ejemplo `tests/test_m11.py:60` frente a `:139`). No se corrigen aquí (el resumen no se toca); queda como pregunta propuesta `Q-155`.
- `docs/specs/incrementos/I01/diseno_tecnico.md` y `docs/generada/plan_implementacion.md` hablan de «trece tareas»; hay catorce desde `T-014`. El plan lo declara con fecha de `75224f2`.
- El número de pruebas del diseño y de los logs (356, 374, 389 … 543) corresponde a cada momento; el actual es 545.

## 9. Resultado frente a los criterios de `T-I01-06`

Estados propuestos; los confirma el responsable técnico. «Propuesto `PASS`» no es aprobación.

| Criterio | Estado | Evidencia |
|---|---|---|
| Cada RF y CA del incremento está trazado a pruebas (ruta y nombre) con el tipo esperado | `PENDING`. Propuesto `PASS` | §2: los 31 CA con pruebas nombradas, líneas @ `5c089f8` |
| Los RF críticos tienen pruebas E2E | `PENDING` | §3: no hay E2E en navegador real; solo identidad byte a byte con el intérprete real (`Q-153`) |
| La regresión completa pasa en el commit del incremento | `PENDING`. Propuesto `PASS` para la ejecución local | §1: 545 de 545 en `44207d0`, sin cambio de código hasta `5c089f8`. Sin ejecución en CI (`Q-044`) y sin 3.9/Linux |
| Cobertura global y de lógica crítica frente a umbrales | `PENDING`. Propuesto `PASS` | §4: 95,0 % global; las 10 críticas entre 92,4 % y 100 % |
| Los defectos detectados están registrados con su tarea de corrección | `PENDING` | §7: los de las tareas 009 a 014 sí; 3 huecos sin tarea (`Q-056`, 411 sin prueba, comentario obsoleto) |
| Evidencia de test primero por tarea | `PENDING` | §5.1: 13 de 14 con rojo y verde en commits separados; `T-008` sin rojo; en 9 de las 13 hay comportamientos sin rojo real o sin commit propio; decide `Q-055` |

**Qué queda `PENDING` y de quién depende:** el responsable técnico (`Q-055`, `Q-052`, E2E); una persona con acceso a GitHub (ejecutar el CI, `Q-044`); el responsable técnico y, para lo manual, `T-F06-05` (navegador real).
