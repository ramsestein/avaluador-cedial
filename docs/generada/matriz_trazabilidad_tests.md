# Matriz de trazabilidad requisitos → tests — Avaluador CEDIAL

> **Estado:** propuesto, pendiente de aprobación del responsable técnico. Tarea `T-F06-01` (controles CT-31, CT-32, CT-33 y CT-34). Nada de lo que sigue está aprobado.
> **Segunda ejecución** (tras `docs/auditorias/T-F06-07.md`): corrige N-2 (recuento de pruebas que citan su requisito), N-3 (cobertura de H-7) y N-4 (pruebas que replican el fuente, §7). Las citas de documentos son @ `a7dee0e`.
> **Describe:** el código y las pruebas del commit congelado `5c089f8` (rama `kodex/arranque-y-cierre`; el último cambio de código es `44207d0`). Las citas `ruta:líneas` son @ `5c089f8`, salvo las del resumen §8 (ver §1).
> **Documento de la matriz documental:** n.º 4, 9 y 47 (`docs/MATRIZ_DOCUMENTAL.md`).
> **Fuentes:** `docs/RESUMEN_PROYECTO.md` §4, §8 y §9; `tests/`; `docs/specs/estrategia_testing.md`; `docs/specs/incrementos/I01/diseno_tecnico.md` §8.1; logs de las tareas. Los requisitos del resumen son propuesta sin aprobar (Q-006), igual que su lista de «críticos».

## 1. Qué es esta matriz y cómo se ha hecho

Relaciona cada `RF` (31), cada `CA` (31) y cada `INT` (4) del resumen con las pruebas que los verifican, y dice dónde no hay prueba. Se ha generado con un guion que **lee las pruebas** (no sus nombres: su sintaxis, con `ast` y `tokenize`) en el commit congelado; el guion está en el apéndice A. Una relación puede venir de cinco fuentes, y la matriz dice de cuál:

| Etiqueta | Fuente | Fiabilidad |
|---|---|---|
| **R** | El resumen §8 lista, para cada `CA`, las líneas de sus pruebas (`tests/x.py:N`). Esas líneas **no** valen en `5c089f8`: caen en un `def test` en `12c2ff5` (81 de 81) y en `5c089f8` solo 2 de 81 (el formateo de `e77f15f` y las pruebas nuevas las movieron). El guion las resuelve en `12c2ff5`, saca el nombre de la prueba y lo busca en `5c089f8`: las 81 referencias dan 81 pruebas distintas, y ninguna ha desaparecido ni cambiado de nombre. | Alta: es la relación que el resumen declara, con el nombre vigente. |
| **C** | La propia prueba cita el identificador (`RF-nnn`, `CA-nnn`, `INT-00n`) en su docstring o en un comentario de su cuerpo o justo encima del `def`. | Alta. |
| **C-clase** y **C-fichero** | La docstring de la clase o la del fichero cita el identificador: vale para todas las pruebas de esa clase o fichero. | Media: dice el componente, no la prueba. |
| **D** | El diseño de I01 asigna el fichero de pruebas al requisito (`docs/specs/incrementos/I01/diseno_tecnico.md:829-839`). | Media. |
| **M** | Asignación manual de quien redacta, por lo que dice el nombre de la prueba frente a lo que dice el `CA`. Solo para `CA-027`, `CA-028`, `CA-029`, `CA-030` y `CA-031`, que el resumen no pudo enlazar porque sus pruebas no existían. | Media: se ha leído el nombre y, en cuatro casos, el cuerpo (§6). |

El resumen empareja cada `RF` con un solo `CA` (§4 y §8); la matriz los trata como una fila. **El tipo de prueba previsto** es el que da el resumen §8 («Tipo de verificación»); `docs/specs/estrategia_testing.md` §3 lo traduce a tipos de prueba.

**Lo que la matriz no es:** no mide que la prueba sea buena, solo que existe y dice cubrir el requisito (§7 señala las débiles). No ejecuta nada: la batería entera (545 pruebas, todas bien) la midió quien coordina en `44207d0` (`docs/generada/informe_calidad.md`).

## 2. Resultado en pocas líneas

- **Pruebas leídas:** 545 en 46 ficheros `tests/test_*.py` (el recuento coincide con las 545 que ejecuta la batería).
- **RF y CA sin ninguna prueba:** ninguno. Los 31 `RF` y los 31 `CA` tienen al menos una prueba enlazada (tablas de §3). **Pero** `RF-029`, `RF-030` y `RF-031` solo están enlazados porque la docstring del fichero de pruebas los cita (C-fichero) o por la asignación manual M: el resumen no lista pruebas para ellos.
- **Partes de un RF o CA sin prueba**, dichas sin rodeos (§5): `RF-025` (detener el cálculo si el paquete cambia) solo tiene la prueba de alteración en 7 de los 19 módulos; no hay ninguna prueba en un navegador real para `RF-021`, `RF-022`, `RF-023`, `RF-026` ni `RF-027`; el JavaScript de `RF-026` no se mide; `INT-003` (Sliplane) no tiene ninguna prueba contra el entorno; el rechazo `411` del servidor no tiene prueba de su registro de auditoría.
- **Granularidad:** solo 157 de las 545 pruebas están citadas por un `RF` o `CA` (por R o por C, a nivel de prueba, clase o fichero). El resto se relaciona con su requisito por el nombre del fichero (`test_m05.py` ↔ `RF-006`), no por una cita. Es una carencia de trazabilidad, no de pruebas.
- **Citas de requisito dentro de las pruebas:** solo **76** de las 545 pruebas citan un `RF`, `CA` o `INT` (la primera ejecución decía 157, que mezclaba estas con las 81 de R; corregido por `docs/auditorias/T-F06-07.md` N-2): **5** en su propio texto (docstring, comentarios de su cuerpo o los de justo encima del `def`), **7** solo en la docstring de su clase y **64** solo en la docstring de su fichero (4 ficheros citan en su docstring). Las 81 relaciones de R existen porque el resumen las escribió, no porque las pruebas las nombren. Método: el recuento del apéndice A.1, con la misma expresión regular de identificadores y la regla «propio, si no clase, si no fichero» (cada prueba cuenta una vez), sobre `git show 5c089f8:tests/…`: 46 ficheros, 545 pruebas, 5 + 7 + 64 = 76; las 81 de R y las 76 no comparten ninguna prueba, y 81 + 76 = **157** es la cifra de la línea anterior (R o C a cualquier nivel).

### Estado propuesto de los controles

| Control | Estado propuesto | Por qué |
|---|---|---|
| CT-31 (unitarias de la lógica de negocio, con casos positivos, negativos y límite) | `PENDING`. Propuesto `PASS` para la lógica de los 19 módulos | Cada `RF-001…RF-019` tiene su `CA` con pruebas unitarias que el resumen cita (§3), con casos negativos, desconocidos y contradictorios; ver hueco H-1 para la alteración del paquete; y §7: siete pruebas o partes de prueba exigen frases literales del fuente (`Q-186`, la decide el responsable) |
| CT-32 (integración y contrato) | `PENDING`. Propuesto `PASS` con reservas | Hay integración con peticiones HTTP reales (`CA-027`…`CA-029`), línea de órdenes (`CA-020`) y operación (`CA-030`, `CA-031`). Persistencia y transacciones: `N/A` propuesto (no hay base de datos, ADR-006). Reservas: `INT-001` y `INT-003` solo se prueban por lectura de la configuración (H-4, H-5); no hay comprobación automática del servidor contra `openapi.yaml` (`docs/specs/estrategia_testing.md` §3, fila «Contrato») |
| CT-33 (E2E de los RF críticos) | `PENDING`. Propuesto `FAIL` parcial: no se cumple del todo | Los E2E existen bajo `node` con el intérprete real (`CA-024`, `CA-026`) y cubren `RF-024` y `RF-026`; los `RF-006…RF-013` solo los recorren indirectamente (la cadena de 19 módulos); ninguno se prueba en un navegador real (H-2). Los «críticos» son propuesta (Q-006) |
| CT-34 (matriz sin huecos) | `PENDING` | Esta matriz existe y no deja ningún `RF`/`CA` sin prueba, pero lista huecos (§5) y las tareas que los cerrarían están propuestas, no creadas (§8); §7 añade, tras la auditoría `T-F06-07`, las pruebas que replican el fuente y la tensión de CA-021 con la página publicada (`Q-186`) |

## 3. Matriz RF/CA → pruebas

Columnas: **Crít.** es la propuesta del resumen (Q-006); **Tipo previsto** es el del resumen §8; entre paréntesis, la fuente de cada relación (§1). `nn` pruebas = pruebas distintas enlazadas por R, C o M/D a nivel de prueba; las de nivel de fichero se indican aparte.

| RF · CA | Qué verifica | Crít. | Tipo previsto | Pruebas (fichero:línea nombre) | Pruebas citadas / del fichero | Huecos |
|---|---|---|---|---|---|---|
| **RF-001** · **CA-001** | M00: fijar fecha, versiones, expediente y huellas (`MANUAL-CEDIAL.md:107`) | No | Unit | `tests/test_m00.py:13` `test_snapshot_is_deterministic_and_complete` (R)<br>`tests/test_m00.py:24` `test_invalid_input_is_rejected` (R) | 2 citadas por R/C; 2 en total · `tests/test_m00.py` tiene 2 | — |
| **RF-002** · **CA-002** | M01: admitir y delimitar el expediente (`MANUAL-CEDIAL.md:108`) | No | Unit | `tests/test_m01.py:30` `test_delimits_complete_expedient` (R)<br>`tests/test_m01.py:34` `test_missing_conflict_declaration_is_pending` (R) | 2 citadas por R/C; 2 en total · `tests/test_m01.py` tiene 3 | — |
| **RF-003** · **CA-003** | M02: estructurar hechos y evidencias (`MANUAL-CEDIAL.md:109`) | No | Unit | `tests/test_m02.py:40` `test_statuses_are_separated` (R)<br>`tests/test_m02.py:56` `test_invalid_evidence_and_dates_are_rejected` (R) | 2 citadas por R/C; 2 en total · `tests/test_m02.py` tiene 3 | — |
| **RF-004** · **CA-004** | M03: revisar clasificaciones previas (`MANUAL-CEDIAL.md:110`) | No | Unit | `tests/test_m03.py:60` `test_reuses_only_matching_dimension` (R)<br>`tests/test_m03.py:65` `test_missing_and_unit_mismatch_are_safe` (R) | 2 citadas por R/C; 2 en total · `tests/test_m03.py` tiene 3 | — |
| **RF-005** · **CA-005** | M04: inventariar actores y roles por régimen (`MANUAL-CEDIAL.md:111`) | No | Unit | `tests/test_m04.py:55` `test_empty_inventory_or_actor_without_role_is_pending` (R)<br>`tests/test_m04.py:62` `test_conflicts_take_priority_over_missing_information` (R)<br>`tests/test_m04.py:106` `test_unknown_actor_and_invalid_role_are_rejected` (R) | 3 citadas por R/C; 3 en total · `tests/test_m04.py` tiene 7 | — |
| **RF-006** · **CA-006** | M05: calificar el software dentro del MDR (`MANUAL-CEDIAL.md:112`) | Sí | Unit | `tests/test_m05.py:27` `test_every_rule_exercised` (R)<br>`tests/test_m05.py:37` `test_missing_material_facts_never_default_negative` (R)<br>`tests/test_m05.py:57` `test_declarations_not_verified` (R) | 3 citadas por R/C; 3 en total · `tests/test_m05.py` tiene 22 | — |
| **RF-007** · **CA-007** | M06: clasificar el software MDR (`MANUAL-CEDIAL.md:113`) | Sí | Unit | `tests/test_m06.py:55` `test_missing_clinical_inputs_never_become_low_risk` (R)<br>`tests/test_m06.py:81` `test_forged_or_stale_m05_rejected` (R)<br>`tests/test_m06.py:209` `test_ivdr_payload_is_rejected_not_classified` (R) | 3 citadas por R/C; 3 en total · `tests/test_m06.py` tiene 23 | — |
| **RF-008** · **CA-008** | M07: determinar la vía reguladora (`MANUAL-CEDIAL.md:114`) | Sí | Integración | `tests/test_m07.py:49` `test_real_chain_ordinary_classes` (R)<br>`tests/test_m07.py:108` `test_special_routes_never_imply_exemption` (R)<br>`tests/test_m07.py:143` `test_forged_and_stale_upstream` (R) | 3 citadas por R/C; 3 en total · `tests/test_m07.py` tiene 14 | — |
| **RF-009** · **CA-009** | M08: identificar sistema de IA y modelos (`MANUAL-CEDIAL.md:115`) | Sí | Unit | `tests/test_m08.py:101` `test_boundary_techniques_require_expert_review` (R)<br>`tests/test_m08.py:108` `test_unknown_or_declared_material_facts_never_become_non_ai` (R) | 2 citadas por R/C; 2 en total · `tests/test_m08.py` tiene 11 | — |
| **RF-010** · **CA-010** | M09: determinar el ámbito del AI Act (`MANUAL-CEDIAL.md:116`) | Sí | Unit | `tests/test_m09.py:76` `test_scope_and_no_territorial_connection` (R)<br>`tests/test_m09.py:84` `test_exclusions_are_limited_and_personal_is_partial` (R) | 2 citadas por R/C; 2 en total · `tests/test_m09.py` tiene 6 | — |
| **RF-011** · **CA-011** | M10: cribar prácticas prohibidas (`MANUAL-CEDIAL.md:117`) | Sí | Unit | `tests/test_m10.py:26` `test_all_negative_is_only_no_indicator` (R)<br>`tests/test_m10.py:32` `test_indicators_never_confirm_infringement` (R) | 2 citadas por R/C; 2 en total · `tests/test_m10.py` tiene 5 | — |
| **RF-012** · **CA-012** | M11: examinar alto riesgo por producto (`MANUAL-CEDIAL.md:118`) | Sí | Unit | `tests/test_m11.py:139` `test_accumulates_article_6_1_conditions` (R)<br>`tests/test_m11.py:150` `test_safe_gates_for_unknown_conflict_and_non_applicable_scope` (R)<br>`tests/test_m11.py:169` `test_m07_under_review_or_pending_is_propagated_without_deciding` (C) | 3 citadas por R/C; 3 en total · `tests/test_m11.py` tiene 10 | — |
| **RF-013** · **CA-013** | M12: examinar alto riesgo por caso de uso (`MANUAL-CEDIAL.md:119`) | Sí | Unit | `tests/test_m12.py:64` `test_annex_iii_and_profiling_are_resolved_conservatively` (R)<br>`tests/test_m12.py:73` `test_filter_and_missing_data_do_not_close_the_case` (R)<br>`tests/test_m12.py:92` `test_m09_under_review_or_pending_does_not_close_the_result` (C) | 3 citadas por R/C; 3 en total · `tests/test_m12.py` tiene 11 | — |
| **RF-014** · **CA-014** | M13: identificar transparencia y GPAI (`MANUAL-CEDIAL.md:120`) | No | Unit | `tests/test_m13.py:45` `test_transparency_and_gpai_are_review_triggers` (R) | 1 citadas por R/C; 1 en total · `tests/test_m13.py` tiene 3 | — |
| **RF-015** · **CA-015** | M14: componer obligaciones (`MANUAL-CEDIAL.md:121`) | No | Unit | `tests/test_m14.py:26` `test_m14_bloca_sense_paquet_aprovat` (R)<br>`tests/test_m14.py:32` `test_m14_no_accepta_un_paquet_autodeclarat_aprovat` (R) | 2 citadas por R/C; 2 en total · `tests/test_m14.py` tiene 6 | — |
| **RF-016** · **CA-016** | M15: verificar evidencias (`MANUAL-CEDIAL.md:122`) | No | Unit | `tests/test_m15.py:59` `test_m15_bloqueja_sense_matriu_m14` (R)<br>`tests/test_m15.py:71` `test_m15_rebutja_empremta_m14_alterada` (R) | 2 citadas por R/C; 2 en total · `tests/test_m15.py` tiene 9 | — |
| **RF-017** · **CA-017** | M16: preparar la propuesta (`MANUAL-CEDIAL.md:123`) | No | Unit | `tests/test_m16.py:58` `test_m16_no_accepta_politica_i_plantilla_autodeclarades` (R)<br>`tests/test_m16.py:71` `test_m16_prepara_proposta_sense_decidir` (R) | 2 citadas por R/C; 2 en total · `tests/test_m16.py` tiene 5 | — |
| **RF-018** · **CA-018** | M17: registrar la validación institucional (`MANUAL-CEDIAL.md:124`) | No | Unit | `tests/test_m17.py:25` `test_m17_pendent_fins_decisio` (R)<br>`tests/test_m17.py:28` `test_m17_registra_decisio_adoptada` (R) | 2 citadas por R/C; 2 en total · `tests/test_m17.py` tiene 2 | — |
| **RF-019** · **CA-019** | M18: hacer seguimiento (`MANUAL-CEDIAL.md:125`) | No | Unit | `tests/test_m18.py:18` `test_m18_no_reavaluacio_si_no_hi_ha_canvis` (R)<br>`tests/test_m18.py:24` `test_m18_obre_tasca_per_font_nova` (R) | 2 citadas por R/C; 2 en total · `tests/test_m18.py` tiene 2 | — |
| **RF-020** · **CA-020** | Ejecutar un módulo por línea de órdenes y conservar entrada, resultado e informe | No | Integración | `tests/test_cli.py:74` `test_writes_the_outputs_and_prints_the_result_fingerprint` (R)<br>`tests/test_cli.py:96` `test_refuses_an_existing_output_folder_and_invalid_input` (R) | 2 citadas por R/C; 2 en total | — |
| **RF-021** · **CA-021** | Recoger las declaraciones del solicitante en un formulario (`MANUAL-CEDIAL.md:307-320`) | No | Integración (DOM simulado) | `tests/test_formulari.py:71` `test_no_network_dependency_is_declared` (R)<br>`tests/test_formulari_respostes.py:98` `test_unanswered_questions_are_not_exported` (R)<br>`tests/test_formulari_respostes.py:117` `test_import_replaces_the_form_and_reports_what_it_could_not_apply` (R) | 3 citadas por R/C; 3 en total | H-2 |
| **RF-022** · **CA-022** | Revisar los hechos declarados y exportar entradas ejecutables del motor | No | Integración (DOM simulado) | `tests/test_escapament_html.py:104` `test_revisor_escapa_els_valors_carregats` (R)<br>`tests/test_revisor_actors.py:49` `test_q02_exports_executable_m04_with_multiple_regimes` (R)<br>`tests/test_revisor_exportacions.py:190` `test_m05_exports_are_resolved_by_the_engine` (R)<br>`tests/test_revisor_exportacions.py:217` `test_m06_export_with_pending_facts_is_accepted_by_the_engine` (R) | 4 citadas por R/C; 4 en total | H-2 |
| **RF-023** · **CA-023** | Orientar el siguiente paso de un expediente a partir de un fichero del motor | No | Integración (DOM simulado) | `tests/test_pipeline.py:144` `test_every_engine_entry_and_result_is_recognised` (R)<br>`tests/test_pipeline.py:153` `test_unresolved_results_are_flagged_before_proposing_steps` (R)<br>`tests/test_pipeline.py:160` `test_next_steps_follow_what_the_engine_declares` (R) | 3 citadas por R/C; 3 en total | H-2 |
| **RF-024** · **CA-024** | Construir la aplicación web como un sitio de ficheros estáticos: herramientas, motor para | No | E2E | `tests/test_motor_navegador.py:273` `test_with_the_option_the_site_adds_only_the_page_the_package_and_the_interpreter` (R)<br>`tests/test_motor_navegador.py:310` `test_the_interpreter_is_copied_only_if_it_matches_its_lock` (R)<br>`tests/test_portal.py:106` `test_site_contains_only_the_allowlist_and_the_generated_demo` (R)<br>`tests/test_portal.py:164` `test_every_link_resolves_inside_the_site_and_nothing_is_loaded_from_the_network` (R)<br>`tests/test_portal.py:227` `test_build_is_reproducible_and_embeds_no_machine_paths` (R) | 5 citadas por R/C; 5 en total | — |
| **RF-025** · **CA-025** | Detener el cálculo si el paquete de reglas ha cambiado sin revisión | Sí | Unit | `tests/test_m05.py:194` `test_lock_detects_modified_source` (R)<br>`tests/test_m06.py:238` `test_locked_file_mutation_and_manifest_omission_detected` (R)<br>`tests/test_m11.py:319` `test_changed_package_stops_the_module_and_the_lock_is_not_repaired` (C)<br>`tests/test_m12.py:257` `test_changed_package_stops_the_module_and_the_lock_is_not_repaired` (C) | 4 citadas por R/C; 4 en total | H-1 |
| **RF-026** · **CA-026** | Tramitar un expediente completo en el navegador, sin línea de órdenes y sin que el servido | Sí | Integración (intérprete real, fuera del navegador) | `tests/test_expedient_navegador.py:512` `test_a_saved_file_carries_the_entries_and_no_result_is_taken_from_it` (R)<br>`tests/test_motor_navegador.py:495` `test_every_entry_gives_the_same_bytes_as_the_command_line` (R)<br>`tests/test_motor_navegador.py:533` `test_the_file_chained_in_the_browser_gives_the_results_the_site_publishes` (R) | 3 citadas por R/C; 3 en total | H-2, H-3 |
| **RF-027** · **CA-027** | Guardar y recuperar el expediente en carpetas compartidas del servidor: cada página guarda | Sí | Integración (peticiones HTTP reales y DOM simulado) | `tests/test_desplegament.py:332` `test_there_is_one_folder_for_each_part_of_the_circuit` (R)<br>`tests/test_desplegament.py:352` `test_each_part_stores_its_files_and_any_page_recovers_them` (R)<br>`tests/test_desplegament.py:388` `test_a_file_is_removed_alone_and_the_folders_are_emptied_at_once` (R)<br>`tests/test_desplegament.py:402` `test_nothing_but_the_files_of_the_circuit_can_be_stored` (R)<br>`tests/test_desplegament.py:449` `test_a_file_is_text_of_limited_size` (R)<br>`tests/test_desplegament.py:511` `test_with_a_password_the_folders_are_closed_too` (R)<br>`tests/test_desplegament.py:547` `test_what_is_stored_is_still_there_when_the_server_starts_again` (R)<br>`tests/test_expedient_navegador.py:556` `test_the_server_folders_give_the_state_and_get_every_change_file_by_file` (R)<br>`tests/test_expedient_navegador.py:608` `test_with_the_folders_the_session_is_on_the_server` (R)<br>`tests/test_expedient_navegador.py:1172` `test_with_the_folders_the_form_recovers_what_is_stored_and_waits_for_the_server` (R)<br>`tests/test_expedient_navegador.py:1225` `test_with_the_folders_the_reviewer_stores_each_module_and_the_review` (R)<br>`tests/test_observabilitat.py:213` `test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller` (M)<br>`tests/test_observabilitat.py:256` `test_a_file_that_does_not_arrive_whole_is_not_stored` (M) | 11 citadas por R/C; 13 en total | H-2, H-6 |
| **RF-028** · **CA-028** | Servir la aplicación desplegada: el sitio construido, una ruta de salud `/salut` siempre a | No | Integración (peticiones HTTP reales) | `tests/test_desplegament.py:139` `test_pages_and_engine_files_arrive_whole_and_typed` (R)<br>`tests/test_desplegament.py:156` `test_only_the_built_site_is_served` (R)<br>`tests/test_desplegament.py:173` `test_every_answer_forbids_loading_or_sending_anything_elsewhere` (R)<br>`tests/test_desplegament.py:247` `test_with_a_password_nothing_is_served_without_it` (R)<br>`tests/test_desplegament.py:568` `test_it_does_not_start_if_the_folders_cannot_be_written` (R)<br>`tests/test_desplegament.py:589` `test_one_variable_alone_does_not_leave_the_site_open` (R)<br>`tests/test_desplegament.py:607` `test_it_does_not_start_without_a_built_site` (R)<br>`tests/test_observabilitat.py:300` `test_health_answers_for_the_process_and_the_folders_without_filling_the_log` (D)<br>`tests/test_observabilitat.py:551` `test_health_notices_a_folder_that_exists_but_cannot_be_written` (D) | 7 citadas por R/C; 9 en total | — |
| **RF-029** · **CA-029** | registrar cada petición en un log estructurado JSON con `correlation_id`, clasificar los e | No | Integración | `tests/test_auditoria.py:67` `test_each_sensitive_action_leaves_who_what_when_and_on_what` (M+C-fichero)<br>`tests/test_auditoria.py:128` `test_a_record_changed_removed_or_moved_breaks_the_chain` (M+C-fichero)<br>`tests/test_auditoria.py:169` `test_no_record_holds_what_was_stored_nor_any_credential` (M+C-fichero)<br>`tests/test_metriques.py:69` `test_every_answer_is_counted_by_method_and_status` (M+C-fichero)<br>`tests/test_metriques.py:91` `test_the_time_each_answer_takes_is_a_histogram` (M+C-fichero)<br>`tests/test_metriques.py:105` `test_errors_are_counted_by_their_code` (M+C-fichero)<br>`tests/test_observabilitat.py:97` `test_each_request_leaves_one_json_line_with_the_standard_fields` (M)<br>`tests/test_observabilitat.py:137` `test_the_correlation_id_is_the_callers_or_a_new_one_and_always_comes_back` (M)<br>`tests/test_observabilitat.py:186` `test_every_error_carries_the_same_code_in_the_answer_and_in_the_log` (M)<br>`tests/test_observabilitat.py:279` `test_what_is_stored_and_the_password_never_reach_the_log` (M)<br>`tests/test_motor_navegador.py:607` `test_no_request_to_the_site_leaves_the_password_behind` (C-clase)<br>`tests/test_motor_navegador.py:616` `test_the_engine_thread_asks_for_its_files_with_the_password_of_the_page` (C-clase) | 0 citadas por R/C; 31 en total | H-6 |
| **RF-030** · **CA-030** | copia de seguridad y restauración del expediente: una orden guarda todas las carpetas en u | No | Integración | `tests/test_copia.py:228` `test_the_copy_holds_every_file_and_a_manifest_with_its_fingerprint` (M+C-fichero)<br>`tests/test_copia.py:276` `test_a_restored_copy_is_byte_for_byte_what_was_stored` (M+C-fichero)<br>`tests/test_copia.py:306` `test_an_altered_copy_is_refused_and_nothing_is_written` (M+C-fichero) | 0 citadas por R/C; 25 en total | — |
| **RF-031** · **CA-031** | prueba de humo de un despliegue: una orden que comprueba, contra una dirección, la salud, | No | E2E contra un servidor local | `tests/test_workflows.py:220` `test_the_running_service_is_checked_with_the_smoke_test` (C)<br>`tests/test_workflows.py:140` `test_it_is_started_by_a_person_and_by_nothing_else` (C-clase)<br>`tests/test_workflows.py:144` `test_it_runs_the_smoke_test_against_the_address_it_is_given` (C-clase)<br>`tests/test_workflows.py:151` `test_what_the_person_writes_is_never_part_of_a_command` (C-clase)<br>`tests/test_workflows.py:158` `test_the_password_comes_from_the_secrets_of_the_repository` (C-clase)<br>`tests/test_workflows.py:166` `test_it_deploys_nothing` (C-clase)<br>`tests/test_fum.py:301` `test_a_healthy_service_passes_every_check` (M+C-fichero)<br>`tests/test_fum.py:318` `test_a_service_that_is_not_healthy_fails_and_says_so` (M+C-fichero)<br>`tests/test_fum.py:459` `test_the_write_cycle_leaves_the_folders_as_they_were` (M+C-fichero) | 1 citadas por R/C; 20 en total | — |

Notas de la tabla:

- `RF-025` se enlaza con las pruebas que citan `RF-025` o `CA-025`: `test_m05`, `test_m06` (del resumen) y `test_m11`, `test_m12` (citan en un comentario). Hay además pruebas de alteración en `tests/test_m07.py:201`, `tests/test_m08.py:195` y `tests/test_m09.py:122` que no citan el requisito (H-1).
- `RF-029` · `CA-029`: las pruebas de `test_auditoria.py` y `test_metriques.py` citan `RF-029` en la docstring del fichero; las de `test_observabilitat.py` no citan nada: las asigna el diseño de I01 (`docs/specs/incrementos/I01/diseno_tecnico.md:830`) y la asignación manual M las reparte por lo que dice cada `CA-029` (log, correlación, código de error, métricas, auditoría, sin credenciales).
- Las dos pruebas de `CredencialTests` (`tests/test_motor_navegador.py:607`, `:616`) citan `RF-029` en su clase y tratan de la credencial de las páginas: encajan mejor con `RF-028` (acceso con contraseña) o `RF-026`. La cita parece equivocada; no se corrige (no es de esta tarea).

### 3.1. Detalle de las pruebas por afirmación del `CA` (los que el resumen no pudo enlazar)

| CA | Afirmación del criterio | Prueba | Fuente |
|---|---|---|---|
| CA-029 | línea JSON por petición | `tests/test_observabilitat.py:97` `test_each_request_leaves_one_json_line_with_the_standard_fields` | M |
| CA-029 | correlation_id | `tests/test_observabilitat.py:137` `test_the_correlation_id_is_the_callers_or_a_new_one_and_always_comes_back` | M |
| CA-029 | error_code | `tests/test_observabilitat.py:186` `test_every_error_carries_the_same_code_in_the_answer_and_in_the_log` | M |
| CA-029 | sin credenciales ni contenido en el log | `tests/test_observabilitat.py:279` `test_what_is_stored_and_the_password_never_reach_the_log` | M |
| CA-029 | métricas de tráfico | `tests/test_metriques.py:69` `test_every_answer_is_counted_by_method_and_status` | M |
| CA-029 | métricas de latencia | `tests/test_metriques.py:91` `test_the_time_each_answer_takes_is_a_histogram` | M |
| CA-029 | métricas de errores | `tests/test_metriques.py:105` `test_errors_are_counted_by_their_code` | M |
| CA-029 | entrada de auditoría con actor | `tests/test_auditoria.py:67` `test_each_sensitive_action_leaves_who_what_when_and_on_what` | M |
| CA-029 | alterar una entrada se detecta | `tests/test_auditoria.py:128` `test_a_record_changed_removed_or_moved_breaks_the_chain` | M |
| CA-029 | sin credenciales en la auditoría | `tests/test_auditoria.py:169` `test_no_record_holds_what_was_stored_nor_any_credential` | M |
| CA-030 | manifiesto | `tests/test_copia.py:228` `test_the_copy_holds_every_file_and_a_manifest_with_its_fingerprint` | M |
| CA-030 | restauración idéntica | `tests/test_copia.py:276` `test_a_restored_copy_is_byte_for_byte_what_was_stored` | M |
| CA-030 | copia alterada rechazada | `tests/test_copia.py:306` `test_an_altered_copy_is_refused_and_nothing_is_written` | M |
| CA-031 | código 0 | `tests/test_fum.py:301` `test_a_healthy_service_passes_every_check` | M |
| CA-031 | código distinto de 0 | `tests/test_fum.py:318` `test_a_service_that_is_not_healthy_fails_and_says_so` | M |
| CA-031 | ciclo guardar-leer-quitar | `tests/test_fum.py:459` `test_the_write_cycle_leaves_the_folders_as_they_were` | M |
| CA-027 | 500 por fallo de escritura | `tests/test_observabilitat.py:213` `test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller` | M |
| CA-027 | 400 por fichero que no llega entero | `tests/test_observabilitat.py:256` `test_a_file_that_does_not_arrive_whole_is_not_stored` | M |
| CA-028 | /salut | `tests/test_observabilitat.py:300` `test_health_answers_for_the_process_and_the_folders_without_filling_the_log` | D |
| CA-028 | /salut con 503 | `tests/test_observabilitat.py:551` `test_health_notices_a_folder_that_exists_but_cannot_be_written` | D |

## 4. Integraciones (`INT`)

Una integración tiene «prueba de integración o de contrato» si algún test ejercita el protocolo con la otra parte, no solo si lee su configuración.

| INT | Sistema | Pruebas | Qué prueban de verdad | Veredicto |
|---|---|---|---|---|
| INT-001 | GitHub y Actions | `tests/test_workflows.py`: `PortalWorkflowTests` (7); `DesplegamentWorkflowTests` (5); `QualitatWorkflowTests` (10) | Leen el texto de `.github/workflows/*.yml` y exigen frases literales (huellas, `timeout-minutes`, qué dispara qué). Ninguno ejecuta un flujo | **Contrato de configuración, no de integración.** Nunca se ha ejecutado un flujo (la rama no se ha subido; Q-044). Hueco H-5 |
| INT-002 | Fuentes normativas (consulta manual) | Ninguna | No hay integración en ejecución: el motor no consulta la web (`docs/RESUMEN_PROYECTO.md` §9) | **Sin prueba, y no hace falta:** `N/A` propuesto para la prueba de integración, a aprobar por el responsable |
| INT-003 | Sliplane | `tests/test_desplegament.py:43` `test_the_site_is_built_only_after_the_whole_suite_passes`<br>`tests/test_desplegament.py:57` `test_what_is_served_is_what_was_built`<br>`tests/test_desplegament.py:62` `test_it_is_built_with_the_versions_the_suite_is_run_with`<br>`tests/test_desplegament.py:69` `test_nothing_takes_the_place_of_railpack`<br>`tests/test_desplegament.py:82` `test_every_published_file_is_served_with_its_exact_type`<br>y, contra un servidor local que imita el despliegue, `tests/test_fum.py` (14) y `tests/test_copia.py` (25) | Que `railpack.json` ejecuta la batería antes de construir y sirve lo construido; la prueba de humo y la copia contra un servidor en `127.0.0.1` | **Sin prueba contra el entorno.** El entorno de validación no está desplegado (`T-F09-05`). Hueco H-4 |
| INT-004 | Pyodide (descarga del intérprete) | `tests/test_motor_navegador.py:161` `test_only_the_locked_files_are_extracted_and_a_complete_folder_is_not_downloaded_again`<br>`tests/test_motor_navegador.py:169` `test_an_archive_that_is_not_the_locked_one_is_refused_and_nothing_is_written`<br>`tests/test_motor_navegador.py:180` `test_a_file_that_does_not_match_the_lock_is_refused_and_nothing_is_written`<br>`tests/test_motor_navegador.py:195` `test_only_pyodide_releases_are_downloaded`<br>`tests/test_motor_navegador.py:205` `test_a_local_archive_is_verified_like_a_download`<br>`tests/test_motor_navegador.py:214` `test_a_tampered_folder_is_not_accepted`<br>`tests/test_motor_navegador.py:221` `test_the_lock_of_the_repository_pins_one_release_and_plain_file_names`<br>`tests/test_motor_navegador.py:310` `test_the_interpreter_is_copied_only_if_it_matches_its_lock`<br>`tests/test_desplegament.py:621` `test_an_archive_whose_file_cannot_be_read_is_refused_and_nothing_is_written` | La verificación por tamaño y huella contra `portal/pyodide.lock.json`, con un archivo local (`--arxiu`) y con carpetas alteradas | **Contrato probado sin red** (las pruebas no tocan la red: estrategia §2.5). La descarga real no se prueba en la batería |

## 5. Huecos: lo que no tiene prueba

Dichos sin rodeos. Cada hueco indica qué requisito afecta, la evidencia y la tarea que se propone (no creada: ver §8).

| Hueco | Requisito | Qué falta | Evidencia | Tarea propuesta |
|---|---|---|---|---|
| **H-1** | `RF-025`, `CA-025` (crítico) | No hay prueba de que un paquete alterado detenga el cálculo en **12 de los 19 módulos**: M00, M01, M02, M03, M04, M10, M13, M14, M15, M16, M17 y M18. Sí la hay en M05 (`tests/test_m05.py:194`), M06 (`tests/test_m06.py:238`), M07 (`tests/test_m07.py:201`), M08 (`tests/test_m08.py:195`), M09 (`tests/test_m09.py:122`), M11 (`tests/test_m11.py:319`) y M12 (`tests/test_m12.py:257`). Todos los módulos tienen `load_package` y `paquet-mNN.lock.json` (`motor_cedial/m00.py:13`; `git ls-tree`) | `git grep -i lock` sobre `tests/test_m*.py` @ `5c089f8`: 0 coincidencias en `test_m00`…`test_m04`, `test_m10`, `test_m13`, `test_m15`, `test_m17`, `test_m18`; `tests/test_m14.py:21` y `tests/test_m16.py:35` solo usan o sustituyen `load_package`. El resumen cita dos pruebas para `CA-025` (`docs/RESUMEN_PROYECTO.md` §8) | `T-nueva-1`: una prueba de alteración del paquete por módulo, sin tocar `motor_cedial/` (ADR-004) |
| **H-2** | `RF-021`, `RF-022`, `RF-023`, `RF-026`, `RF-027` (los cuatro últimos críticos o con página) | Ninguna prueba en un navegador real. Las páginas se prueban con un DOM simulado (`tests/dom_minim.js`) bajo `node`, y el motor, con el intérprete real bajo `node`. Lo que hace el navegador de verdad (carga del motor, `fetch` con credenciales, eventos) solo se ha visto a mano una vez: `T-014` | `docs/specs/estrategia_testing.md` §1 («Navegador real: no hay ninguna prueba automática»); `docs/RESUMEN_PROYECTO.md` §8, cierre de la tabla; `docs/logs/T-014_20261215-0023.md` («La prueba de la batería es estática») | `T-nueva-2`: prueba en navegador real (Playwright u otro: decisión del responsable, ADR de dependencia de desarrollo) o sesión manual guiada con evidencia, en `T-F06-05` |
| **H-3** | `RF-026` (crítico) | El JavaScript que implementa `RF-026` (`motor/expedient.js`, `motor/pont.js`, `motor/executor.mjs`, `motor/treballador.mjs`) no se mide con cobertura | `docs/specs/estrategia_testing.md` §5 (fila `RF-026`); ADR-010 | `T-nueva-3` (opcional): cobertura de V8 con `NODE_V8_COVERAGE`, que ya se usó de apoyo en `T-012` |
| **H-4** | `INT-003` | Ninguna prueba contra el entorno desplegado | `T-F09-05` sin ejecutar; `docs/generada/informe_uat.md` | Depende de personas: desplegar y ejecutar `python portal/fum.py <dirección>` (`T-F09-05`) |
| **H-5** | `INT-001` | Ningún flujo se ha ejecutado en GitHub: las pruebas de `test_workflows.py` leen texto | Q-044; `docs/auditorias/T-F04-07.md` H-01 | Depende del responsable: subir la rama (Q-044) |
| **H-6** | `CA-029`, `CA-027` | El rechazo `411` de una escritura no tiene prueba de su registro de auditoría (los `413` y `400` sí). Y la concurrencia de escrituras sin ficheros a medias solo la mide `tests/performance/carrega.py`, que está fuera de la batería | `docs/specs/incrementos/I01/diseno_tecnico.md:464`; `docs/specs/estrategia_testing.md` §3 (fila «Rendimiento…») | `T-nueva-4`: la prueba del `411` (cabe en `T-I01-06`, que verifica los `CA` del incremento) |
| H-7 | `RF-014`, `RF-018`, `RF-019` y otros módulos con 2 o 3 pruebas | No es un hueco de requisito: `test_m00`, `test_m17` y `test_m18` tienen 2 pruebas; `test_m01`, `test_m02`, `test_m03` y `test_m13`, 3. La cobertura de líneas de esos módulos va del 87,4 % al 97,2 %: `m00` 95,2 %, `m01` 95,9 %, `m02` 97,2 %, `m03` 95,5 %, `m13` **87,4 %**, `m17` 96,8 % y `m18` **94,2 %** (`docs/generada/informe_calidad.md:91-94`, `:96`, `:100-101` @ `a7dee0e`; `m13` queda por debajo del 90 % sin incumplir nada porque no es lógica crítica, `docs/generada/informe_calidad.md:109` @ `a7dee0e`). La primera ejecución decía 95 %–97 % (N-3 de `docs/auditorias/T-F06-07.md`). Con tan pocos casos un cambio de regla puede no romper ninguna | `tests/test_m17.py`, `tests/test_m18.py` (2 pruebas); cifras de cobertura en el informe de calidad (columna anterior) | Ninguna: se anota |

### 5.1. Criterios de aceptación de la tarea, uno a uno

| Criterio | Estado propuesto | Evidencia |
|---|---|---|
| Cada `CA` tiene al menos un test identificado por ruta y nombre, del tipo previsto | `PENDING`. Propuesto `PASS` con reservas | Los 31 tienen test (§3). Tipo: `CA-021…023` y `CA-026` se prueban con DOM simulado o con el intérprete real fuera del navegador, que es el tipo que el resumen declara (§8); `CA-029…031` los cubren pruebas con servidor real en un puerto libre |
| Los `RF` críticos tienen E2E; cada `INT` tiene prueba de integración o de contrato | `PENDING`. Propuesto `FAIL` parcial | E2E (intérprete real bajo `node`): `RF-024`, `RF-026`, y los `RF-006…013` solo de forma indirecta (`tests/test_motor_navegador.py:495` `test_every_entry_gives_the_same_bytes_as_the_command_line`, `tests/test_portal.py:214`). `RF-025` y `RF-027`: sin navegador real (H-1, H-2). `INT`: ver §4: `INT-002` `N/A` propuesto; `INT-001` y `INT-003` sin integración real |
| Los huecos se proponen como nuevas tareas en `tareas/pendientes/` | `PENDING` | Propuestas en §8; no se han creado los ficheros de tarea (esta tarea solo escribe esta matriz y su log) |
| Se señalan tests que replican la implementación o abusan de mocks | `PENDING`. Propuesto `PASS` | §7 |

## 6. Comprobación a mano de una muestra

Se han leído a mano los cuerpos de ocho pruebas enlazadas, elegidas para cubrir los cinco tipos de fuente, y se ha comprobado que dicen lo que el `CA` afirma:

| Fila | Prueba | Lo que hace | Veredicto |
|---|---|---|---|
| CA-006 (R) | `tests/test_m05.py:37` `test_missing_material_facts_never_default_negative` | Quita uno a uno los nueve hechos materiales y exige `pendent_informacio`, que la calificación no sea negativa y que el hecho conste en las carencias | Correcta |
| CA-011 (R) | `tests/test_m10.py:32` `test_indicators_never_confirm_infringement` | Activa cada indicio y exige que el estado de cribado no confirme infracción | Correcta |
| CA-020 (R) | `tests/test_cli.py:96` `test_refuses_an_existing_output_folder_and_invalid_input` | Carpeta existente: código 2 y nada escrito; claves JSON duplicadas: código 2, «Clau JSON duplicada» y carpeta sin crear | Correcta |
| CA-024 (R) | `tests/test_portal.py:106` `test_site_contains_only_the_allowlist_and_the_generated_demo` | Compara el conjunto de ficheros del sitio con la lista cerrada más la demostración | Correcta (el sitio sin motor; el del motor lo cubre `tests/test_motor_navegador.py:273`) |
| CA-025 (R) | `tests/test_m05.py:194` `test_lock_detects_modified_source` | Copia el paquete, cambia un fichero fijado por el `lock` y exige `PackageError` | Correcta; sin mocks |
| CA-029 (M) | `tests/test_auditoria.py:128` `test_a_record_changed_removed_or_moved_breaks_the_chain` | Cuatro escrituras; cambia, quita, mueve, recorta o estropea un registro y exige que la verificación diga la línea y salga con 1 | Correcta |
| CA-030 (M) | `tests/test_copia.py:306` `test_an_altered_copy_is_refused_and_nothing_is_written` | Cambia un fichero dentro de la copia; `comprueba` y `restaura` (a carpeta y a servicio) salen con 1, nombran el fichero y el árbol de ficheros no cambia | Correcta |
| CA-031 (M) | `tests/test_fum.py:355` `test_a_missing_security_header_is_named` | Un intermediario quita cada cabecera: código 1 y solo falla la comprobación de seguridad, nombrando la cabecera | Correcta |

Resultado: 8 de 8 correctas. La muestra es pequeña (8 de 106 pruebas enlazadas por R, C o M); no valida las demás. Además, el guion comprobó mecánicamente que las 81 referencias del resumen caen en una prueba de `12c2ff5` y que cada prueba sigue existiendo con ese nombre en `5c089f8` (§1).

## 7. Pruebas débiles: que replican la implementación o abusan de dobles

Medido o leído; lo que es juicio de quien redacta lo dice. Ninguna de estas pruebas se ha cambiado.

| Qué | Evidencia | Por qué es débil | Qué hacer |
|---|---|---|---|
| **Pruebas que leen el texto de la configuración** (`railpack.json`, flujos de CI) y exigen frases literales | `tests/test_workflows.py` (22 pruebas), `ConstruccioTests` (5, `tests/test_desplegament.py:43-82`); p. ej. `tests/test_workflows.py:64` exige `"        env:\n          CEDIAL_EXIGEIX_PYODIDE: '1'\n"` | Replican la implementación: fallan por un cambio de formato y pasan con un flujo que no se ha ejecutado nunca. `T-010` tuvo que cambiar dos porque exigían la etiqueta `@vN` y la firma en Pull Requests, es decir, rechazaban la corrección (`docs/logs/T-010_20261214-2337.md` §7) | Aceptables como guarda de configuración; no cuentan como prueba de `INT-001` (H-5) |
| **Prueba estática de un comportamiento del navegador** | `tests/test_motor_navegador.py:607` y `:616` (`CredencialTests`): leen el código y exigen `same-origin` | `T-014` lo dice: «La prueba de la batería es estática»; el comportamiento real solo se vio a mano (`docs/logs/T-014_20261215-0023.md`). Un defecto igual volvería a pasar la batería si usara otro mecanismo | H-2 |
| **Un intérprete de CSS y un DOM escritos a mano** como referencia | `tests/test_accessibilitat.py:127-573` y `tests/dom_minim.js` (935 líneas) | Si se comportan distinto de un navegador, las 23 pruebas dan por bueno lo que no lo es (`docs/logs/T-012_20261214-2359.md`, «Qué tienes que revisar»). Ocho de las comprobaciones pasaron a la primera, sin rojo | H-2 (una revisión con un navegador y un lector de pantalla, `T-F06-05`) |
| **Pruebas que fijan un comportamiento dudoso del motor** | `tests/test_m11.py:319` y `tests/test_m12.py:257` no; sí las dos de `T-008` sobre un antecedente pendiente (`motor_cedial/m11.py:131-132`, `motor_cedial/m12.py:124-125`) | Si es un defecto (Q-051), las pruebas lo dan por bueno | Q-051 |
| **Pruebas de caracterización sin rojo** (guardas que pasaron a la primera) | `T-009` (4 de 9), `T-006` (7 de 8 comprobaciones), `T-010` (17 de 24 de `test_qualitat.py`), `T-012` (2 de 4) en sus logs, §5.1 | No se vieron fallar por el motivo esperado: no se sabe si fallarían ante el defecto (`T-I01-04` H-08; Q-055) | Q-055 |
| **Dobles (`mock.patch`)** | 77 líneas en 28 ficheros (`git grep -E "mock|patch\("`); las de los 19 `test_m*.py` son todas `patch('socket.socket', side_effect=AssertionError)`: comprueban que el motor no abre la red | Justificados: provocan fallos (disco lleno, `serve_forever`, el reloj) o prohíben la red; ninguno simula el comportamiento que se prueba. `tests/test_qualitat.py` y `tests/test_sbom.py` sustituyen `ruff`, `mypy`, `pylint` y `pip-audit` por respuestas simuladas, a propósito (es la prueba del guion, no de las herramientas) | Ninguna |
| **Pruebas sin aserción visible** | El guion cuenta, por prueba, las llamadas `assert*`, `comprova*`, `fail` y `skipTest`: 8 de 545 no tienen ninguna a la vista | Las 8 afirman a través de una función auxiliar (`cap`, `assert_passa`/`assert_falla`; `tests/test_accessibilitat.py:1042`, `tests/test_qualitat.py:362`): revisadas a mano, no están vacías | Ninguna |
| **Pruebas que exigen frases literales del código fuente** (N-4 de `docs/auditorias/T-F06-07.md`), no señaladas en la primera ejecución | `tests/test_formulari.py:51` «const generatedScreen = id === 'M06-Q12'» (`test_m06_q12_is_generated_internally_not_declared_by_petitioner`); `tests/test_formulari.py:65-66` «const hidden=article.classList.contains('hidden');» y «if(hidden&&!draft)return;» (`test_m06_device_control_details_are_conditional_and_descriptive`); `tests/test_formulari.py:72-75` «self.assertIn('localStorage', HTML)» (`test_no_network_dependency_is_declared`, enlazada a CA-021 por el resumen §8); `tests/test_expedient_navegador.py:205-219` (`test_the_form_hands_over_exactly_what_it_downloads`: siete fragmentos literales de cuatro ficheros, p. ej. `:211` «function loadExpedient(value) { const unmatched=applyData(value); …»); `tests/test_expedient_navegador.py:523` «self.assertEqual(len(re.findall(r'sessio\.anota\(', pagina + text('motor/pont.js'))), 3)» (dentro de la prueba de `:512`, CA-026); `tests/test_expedient_navegador.py:653` «self.assertIn("const DADES = '../dades/';", client)» (dentro de la prueba de `:608`, CA-027) | Pasarían con una página que no funcionase igual y fallarían con una que funcionase igual escrita de otra forma (Estándar §14.7, `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md:1245` @ `423a729`). Son siete: tres en `tests/test_formulari.py` y cuatro partes de dos ficheros más; ninguna se ha cambiado | `Q-186`: la decide el responsable técnico (sustituirlas por pruebas de comportamiento o aceptarlas como guardas); esta matriz no lo decide |
| **CA-021, «la página no declara dependencias de red», frente a la página publicada** | El resumen §8 lo exige (`docs/RESUMEN_PROYECTO.md:290` @ `5c089f8`, columna «Resultado»: «y la página no declara dependencias de red»; prueba enlazada: `tests/test_formulari.py:72-75`, que lee el fichero del repositorio y exige que no contenga `fetch(`, `http://` ni `https://`). El constructor añade a la página publicada el puente (`portal/construeix.py:88` «'formulari/index.html': ('</body>', PONT),»; `portal/construeix.py:77` «'<script src="../motor/pont.js"></script>\n'»), que pide datos al servidor (`motor/pont.js:149` «await window.fetch(SINTETIC, { credentials: 'same-origin' })») | La prueba comprueba el fichero del repositorio, no el que se publica: la afirmación de CA-021 solo vale para el formulario abierto desde el repositorio (así lo dice RF-021 en `docs/RESUMEN_PROYECTO.md:178`: «Abierto desde el repositorio funciona sin red»), no para el desplegado. No hay prueba del formulario publicado que cubra «sin dependencias de red» | `Q-186`: reformular CA-021 (nueva versión del resumen) o aceptarlo; no lo decide esta matriz |

## 8. Tareas propuestas para los huecos

No se han creado los ficheros de tarea en `tareas/pendientes/` (esta tarea solo escribe esta matriz y su log): se proponen y las abre quien coordina si el responsable lo decide (`Q-162`). Para que la matriz se pueda regenerar sin juicio, `Q-163` propone que cada prueba cite en su docstring el `RF` o `CA` que verifica.

| Propuesta | Cierra | Alcance | Tipo |
|---|---|---|---|
| `T-nueva-1` | H-1 (`RF-025`) | Una prueba por módulo (12) que altere un fichero fijado y compruebe que el módulo se detiene sin reparar el `lock`; modelo: `tests/test_m05.py:194`. Solo pruebas, sin tocar `motor_cedial/` | Código (pruebas) |
| `T-nueva-2` | H-2 | Prueba en navegador real de la carga del motor con y sin contraseña y del circuito formulario → revisor → expediente | Código (pruebas); necesita decisión sobre la herramienta |
| `T-nueva-3` | H-3 | Cobertura del JavaScript con `NODE_V8_COVERAGE`, fuera de la puerta | Código (herramienta de desarrollo) |
| `T-nueva-4` | H-6 | Prueba del registro de auditoría de una escritura rechazada con `411` | Código (prueba) |
| Sin tarea | H-4, H-5 | Dependen de personas: desplegar (`T-F09-05`) y subir la rama (Q-044) | — |

## Apéndice A. El guion que lee las pruebas

Se ejecuta desde la raíz del repositorio: `python -I matriz.py <commit> <salida.json>`. Solo usa la biblioteca estándar y `git`. Lee las pruebas con `ast` y los comentarios con `tokenize`, y no ejecuta nada del proyecto.

```python
"""Matriz de trazabilidad RF/CA/INT -> pruebas, leída del commit congelado.

Uso: python matriz.py <commit> <salida.json>     (desde la raíz del repositorio)

Fuentes de la relación (nada se infiere por el nombre de la prueba):
  A. citas explícitas: IDs `RF-nnn`, `CA-nnn`, `INT-00n` en la docstring de una prueba, en los comentarios de su cuerpo
     o en los comentarios justo encima de su `def`; y, con rango más débil, en la docstring de su clase o de su fichero.
  B. citas del resumen: cada CA de la §8 lista `tests/x.py:N`; se resuelve a la prueba que contiene la línea N en el commit.
"""

import ast
import io
import json
import re
import subprocess
import sys
import tokenize

COMMIT, SALIDA = sys.argv[1], sys.argv[2]
ID = re.compile(r'\b(RF-0[0-3]\d|CA-0[0-3]\d|INT-00[1-4])\b')


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, check=True).stdout.decode('utf-8')


def ids_de(text):
    return sorted(set(ID.findall(text)))


# ---- 1. Pruebas del commit
ficheros = [
    f
    for f in git('ls-tree', '-r', '--name-only', COMMIT, 'tests/').split('\n')
    if f.startswith('tests/test_') and f.endswith('.py')
]
pruebas, fich_info = [], {}
for ruta in ficheros:
    fuente = git('show', f'{COMMIT}:{ruta}')
    lineas = fuente.split('\n')
    arbol = ast.parse(fuente)
    comentarios = {}  # línea -> texto
    for tok in tokenize.generate_tokens(io.StringIO(fuente).readline):
        if tok.type == tokenize.COMMENT:
            comentarios[tok.start[0]] = tok.string
    modulo_doc = ast.get_docstring(arbol) or ''
    fich_info[ruta] = {'ids': ids_de(modulo_doc), 'lineas': len(lineas)}
    for clase in [n for n in arbol.body if isinstance(n, ast.ClassDef)]:
        doc_clase = ast.get_docstring(clase) or ''
        for fn in clase.body:
            if isinstance(fn, ast.FunctionDef) and fn.name.startswith('test'):
                texto = ast.get_docstring(fn) or ''
                texto += '\n'.join(c for n, c in comentarios.items() if fn.lineno <= n <= fn.end_lineno)
                # comentarios contiguos justo encima del def
                n = fn.lineno - 1
                while n in comentarios:
                    texto += '\n' + comentarios[n]
                    n -= 1
                pruebas.append(
                    {
                        'fichero': ruta,
                        'clase': clase.name,
                        'nombre': fn.name,
                        'linea': fn.lineno,
                        'fin': fn.end_lineno,
                        'ids_propios': ids_de(texto),
                        'ids_clase': ids_de(doc_clase),
                        'ids_fichero': ids_de(modulo_doc),
                    }
                )

# ---- 2. Resumen §8 (y §4/§9): ID -> lista de referencias fichero:línea
resumen = git('show', f'{COMMIT}:docs/RESUMEN_PROYECTO.md').split('\n')
declaradas = {}  # CA -> [(ruta, ini, fin)]
rf_de_ca, ca_de_rf = {}, {}
for lin in resumen:
    m = re.match(r'\| (CA-\d{3}) \| (RF-\d{3}) \|', lin)
    if m:
        ca, rf = m.groups()
        rf_de_ca[ca] = rf
        refs = []
        for r in re.finditer(r'`(tests/[A-Za-z0-9_./]+\.py):(\d+)(?:-(\d+))?`', lin):
            refs.append((r.group(1), int(r.group(2)), int(r.group(3) or r.group(2))))
        declaradas[ca] = refs
    m = re.match(
        r'\| (RF-\d{3}) \|.*\| (CA-\d{3}) \| \*\*Propuesta \(P-001\):\*\* (\w+) \| \*\*Propuesta \(P-001\):\*\* (Sí|No) \|',
        lin,
    )
    if m:
        ca_de_rf[m.group(1)] = (m.group(2), m.group(3), m.group(4))
descr_rf = {}
for lin in resumen:
    m = re.match(r'\| (RF-\d{3}) \| (.*?) \|', lin)
    if m:
        descr_rf[m.group(1)] = re.sub(r'\*\*Propuesta \(P-001\)[^*]*\*\*:? ?', '', m.group(2))[:90]
tipo_ca = {}
for lin in resumen:
    m = re.match(r'\| (CA-\d{3}) \| .*\| ([^|]+) \|$', lin)
    if m:
        tipo_ca[m.group(1)] = m.group(2).strip()
integ = {}
for lin in resumen:
    m = re.match(r'\| (INT-\d{3}) \| (.*?) \|', lin)
    if m:
        integ[m.group(1)] = m.group(2)[:100]


REF_COMMIT = '12c2ff5'  # las líneas del resumen §8 se tomaron en este commit (81 de 81 caen en un `def test`)
_viejo = {}


def pruebas_viejas(ruta):
    if ruta not in _viejo:
        fuente = git('show', f'{REF_COMMIT}:{ruta}')
        res = []
        for clase in [n for n in ast.parse(fuente).body if isinstance(n, ast.ClassDef)]:
            for fn in clase.body:
                if isinstance(fn, ast.FunctionDef) and fn.name.startswith('test'):
                    res.append((clase.name, fn.name, fn.lineno, fn.end_lineno))
        _viejo[ruta] = res
    return _viejo[ruta]


resueltas = {}
for ca, refs in declaradas.items():
    out = []
    for ruta, ini, fin in refs:
        ps = []
        for clase, nombre, a, b in pruebas_viejas(ruta):
            if a <= fin and b >= ini and (clase, nombre) not in [(x[0], x[1]) for x in ps]:
                actual = [p for p in pruebas if p['fichero'] == ruta and p['nombre'] == nombre and p['clase'] == clase]
                ps.append((clase, nombre, actual[0]['linea'] if actual else None))
        out.append({'ruta': ruta, 'ini': ini, 'fin': fin, 'pruebas': ps, 'exacta': True})
    resueltas[ca] = out

json.dump(
    {
        'commit': COMMIT,
        'ficheros': fich_info,
        'pruebas': pruebas,
        'declaradas': resueltas,
        'rf_de_ca': rf_de_ca,
        'ca_de_rf': ca_de_rf,
        'descr_rf': descr_rf,
        'tipo_ca': tipo_ca,
        'integ': integ,
    },
    open(SALIDA, 'w', encoding='utf-8'),
    ensure_ascii=False,
    indent=1,
)
print(len(ficheros), 'ficheros;', len(pruebas), 'pruebas test*; CA con refs:', len(declaradas))
tot = sum(len(v) for v in resueltas.values())
ex = sum(1 for v in resueltas.values() for r in v if r['exacta'])
sin = [(ca, r['ruta'], r['ini'], p) for ca, v in resueltas.items() for r in v for p in r['pruebas'] if p[2] is None] + [
    (ca, r['ruta'], r['ini'], 'sin prueba') for ca, v in resueltas.items() for r in v if not r['pruebas']
]
print('refs del resumen:', tot, '; pruebas citadas que ya no existen con ese nombre o sin prueba:', len(sin))
for s in sin:
    print('  sin prueba:', s)
```

## Apéndice A.1. Recuento de las pruebas que citan su requisito (N-2)

Mismo `ID` regular y misma lectura (`ast`, `tokenize`) que el apéndice A, sobre `git show 5c089f8:tests/…`. Cada prueba cuenta una sola vez, en el primer nivel en que cita: propio, si no clase, si no fichero. Resultado: 46 ficheros, 545 pruebas; propio 5, clase 7, fichero 64, suma **76**; 4 ficheros con cita en su docstring. Unión con las 81 pruebas de R (referencias del resumen §8 resueltas en `12c2ff5`): 157, intersección 0. Guion (en la carpeta de trabajo, fuera del repositorio): `recuento.py` y `union.py`.

```python
for ruta in ficheros:  # tests/test_*.py @ 5c089f8
    for clase in clases(ruta):
        for prueba in clase.pruebas:  # métodos test*
            propio = docstring(prueba) + comentarios_del_cuerpo(prueba) + comentarios_justo_encima(prueba)
            if ID.search(propio):
                n_propio += 1
            elif ID.search(docstring(clase)):
                n_clase += 1
            elif ID.search(docstring(ruta)):
                n_fichero += 1
```

## Apéndice B. Pruebas por fichero y cuántas están citadas por un requisito

«Citadas» = enlazadas por R, C, C-clase o C-fichero (o D/M para los ficheros de RF-027…RF-029). Las demás se relacionan con el requisito por el nombre del fichero.

| Fichero | Pruebas | Citadas | Sin citar | Requisito al que sirve (cita o juicio) |
|---|---:|---:|---:|---|
| `tests/test_accessibilitat.py` | 23 | 0 | 23 | RNF-006 (cita en el fichero) |
| `tests/test_auditoria.py` | 15 | 15 | 0 | Por componente: ver §3 (no citado) |
| `tests/test_cli.py` | 7 | 2 | 5 | Por componente: ver §3 (no citado) |
| `tests/test_contractes.py` | 3 | 0 | 3 | Ninguno citado; contratos de entrada de los módulos (estrategia §3) |
| `tests/test_copia.py` | 25 | 25 | 0 | Por componente: ver §3 (no citado) |
| `tests/test_desplegament.py` | 28 | 14 | 14 | Por componente: ver §3 (no citado) |
| `tests/test_escapament_html.py` | 4 | 1 | 3 | RF-022 (CA-022 cita una de las 4) |
| `tests/test_exemples.py` | 7 | 0 | 7 | Ninguno citado; regresión de ejemplos (RF-020 por componente) |
| `tests/test_expedient_navegador.py` | 29 | 5 | 24 | Por componente: ver §3 (no citado) |
| `tests/test_formulari.py` | 6 | 1 | 5 | Por componente: ver §3 (no citado) |
| `tests/test_formulari_respostes.py` | 5 | 2 | 3 | Por componente: ver §3 (no citado) |
| `tests/test_formulari_revisor.py` | 9 | 0 | 9 | Por componente: ver §3 (no citado) |
| `tests/test_fum.py` | 14 | 14 | 0 | Por componente: ver §3 (no citado) |
| `tests/test_guia_revisor.py` | 6 | 0 | 6 | Ninguno citado; guía del revisor (RF-022 por componente) |
| `tests/test_limits.py` | 27 | 0 | 27 | RNF-004 y RNF-003 (cita en el fichero); sin CA |
| `tests/test_m00.py` | 2 | 2 | 0 | `RF-001` / `CA-001` por nombre de fichero (no citado) |
| `tests/test_m01.py` | 3 | 2 | 1 | `RF-002` / `CA-002` por nombre de fichero (no citado) |
| `tests/test_m02.py` | 3 | 2 | 1 | `RF-003` / `CA-003` por nombre de fichero (no citado) |
| `tests/test_m03.py` | 3 | 2 | 1 | `RF-004` / `CA-004` por nombre de fichero (no citado) |
| `tests/test_m04.py` | 7 | 3 | 4 | `RF-005` / `CA-005` por nombre de fichero (no citado) |
| `tests/test_m05.py` | 22 | 4 | 18 | `RF-006` / `CA-006` por nombre de fichero (no citado) |
| `tests/test_m06.py` | 23 | 4 | 19 | `RF-007` / `CA-007` por nombre de fichero (no citado) |
| `tests/test_m07.py` | 14 | 3 | 11 | `RF-008` / `CA-008` por nombre de fichero (no citado) |
| `tests/test_m08.py` | 11 | 2 | 9 | `RF-009` / `CA-009` por nombre de fichero (no citado) |
| `tests/test_m09.py` | 6 | 2 | 4 | `RF-010` / `CA-010` por nombre de fichero (no citado) |
| `tests/test_m10.py` | 5 | 2 | 3 | `RF-011` / `CA-011` por nombre de fichero (no citado) |
| `tests/test_m11.py` | 10 | 4 | 6 | `RF-012` / `CA-012` por nombre de fichero (no citado) |
| `tests/test_m12.py` | 11 | 4 | 7 | `RF-013` / `CA-013` por nombre de fichero (no citado) |
| `tests/test_m13.py` | 3 | 1 | 2 | `RF-014` / `CA-014` por nombre de fichero (no citado) |
| `tests/test_m14.py` | 6 | 2 | 4 | `RF-015` / `CA-015` por nombre de fichero (no citado) |
| `tests/test_m15.py` | 9 | 2 | 7 | `RF-016` / `CA-016` por nombre de fichero (no citado) |
| `tests/test_m16.py` | 5 | 2 | 3 | `RF-017` / `CA-017` por nombre de fichero (no citado) |
| `tests/test_m17.py` | 2 | 2 | 0 | `RF-018` / `CA-018` por nombre de fichero (no citado) |
| `tests/test_m18.py` | 2 | 2 | 0 | `RF-019` / `CA-019` por nombre de fichero (no citado) |
| `tests/test_metriques.py` | 10 | 10 | 0 | Por componente: ver §3 (no citado) |
| `tests/test_motor_navegador.py` | 25 | 6 | 19 | Por componente: ver §3 (no citado) |
| `tests/test_observabilitat.py` | 27 | 8 | 19 | RF-029 y RF-028 (diseño I01 §8.1) |
| `tests/test_pipeline.py` | 11 | 3 | 8 | Por componente: ver §3 (no citado) |
| `tests/test_portal.py` | 10 | 3 | 7 | Por componente: ver §3 (no citado) |
| `tests/test_qualitat.py` | 24 | 0 | 24 | RNF-008 (cita en el fichero); sin CA |
| `tests/test_revisor_actors.py` | 6 | 1 | 5 | Por componente: ver §3 (no citado) |
| `tests/test_revisor_antecedents.py` | 18 | 0 | 18 | Por componente: ver §3 (no citado) |
| `tests/test_revisor_exportacions.py` | 12 | 2 | 10 | Por componente: ver §3 (no citado) |
| `tests/test_revisor_objectes_m06.py` | 18 | 0 | 18 | Por componente: ver §3 (no citado) |
| `tests/test_sbom.py` | 7 | 0 | 7 | RNF-008 (diseño I01 §8.1); sin CA |
| `tests/test_workflows.py` | 22 | 6 | 16 | RNF-008 y RF-031 (diseño I01 §8.1; cita parcial); INT-001 |
| **Total** | **545** | **165** | **380** | |
