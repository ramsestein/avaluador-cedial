# M06 — Classificació de software MDR

Versió 0.2.0; especificació estructurada en `m06-*.json`.

| ID | Camp | Pregunta | Quan es mostra | Evidència | Regles |
|---|---|---|---|---|---|
| M06-Q01 | unitat | Quin producte, versió, mòdul i finalitat exacta s’avaluen? | sempre | Identificació, finalitat prevista i resultat M05 | M06-G01, M06-G02, M06-G03 |
| M06-Q02 | relacio | És independent, només controla/influeix en un dispositiu, combina control amb finalitat pròpia, o és accessori? | sempre | Arquitectura, interfícies i instruccions d’ús | M06-G05, M06-G06, M06-G07, M06-G08 |
| M06-Q03 | dispositiu_controlat | Quin dispositiu MDR controla, amb quina classe i quina justificació? | Relació no resolta o inclou control/influència | Identificació, versió, document de classificació i relació funcional acreditada | M06-G06, M06-G07, M06-G08 |
| M06-Q39 | control_dispositiu_detall | Si el software controla o influeix en un dispositiu, què fa exactament sobre el seu funcionament? | Relació no resolta o inclou control/influència | Funció afectada, dades/ordres/paràmetres enviats o modificats, transmissió versus canvi de funcionament, control humà, conseqüències d’error i documentació tècnica | M06-G06, M06-G07, M06-G08, M06-D08 |
| M06-Q04 | decisions_context | Quina informació produeix, qui la utilitza, quines decisions modifica i quina població afecta? | sempre | Finalitat, flux clínic i anàlisi de riscos amb escenaris causals | M06-D01, M06-D02, M06-D03, M06-G11 |
| M06-Q05 | decisio_diagnostic_terapia | Informació utilitzada en decisions de diagnòstic o tractament? | MDR | Finalitat i justificació clínica revisada; incloure la cadena informació → decisió → conseqüència | M06-D01 |
| M06-Q06 | impacte_mort_irreversible | Les decisions basades en informació incorrecta poden causar mort o deteriorament irreversible? | MDR | Finalitat i justificació clínica revisada; incloure la cadena informació → decisió → conseqüència | M06-D02 |
| M06-Q07 | impacte_greu_cirurgia | Les decisions basades en informació incorrecta poden causar deteriorament greu o intervenció quirúrgica? | MDR | Finalitat i justificació clínica revisada; incloure la cadena informació → decisió → conseqüència | M06-D03 |
| M06-Q08 | monitoratge_fisiologic | Finalitat de monitoratge de processos fisiològics? | MDR | Finalitat i justificació clínica revisada; incloure la cadena informació → decisió → conseqüència | M06-D04 |
| M06-Q09 | monitoratge_vital_perill_immediat | Monitoratge de paràmetres vitals les variacions dels quals poden comportar perill immediat? | MDR | Finalitat i justificació clínica revisada; incloure la cadena informació → decisió → conseqüència | M06-D05 |
| M06-Q10 | contracepcio | Software amb finalitat anticonceptiva, sense component implantable/invasiu? | MDR | Finalitat i justificació clínica revisada; incloure la cadena informació → decisió → conseqüència | M06-D06 |
| M06-Q11 | bucle_tancat | Hi ha tractament actiu amb diagnòstic integrat que determina significativament la gestió del pacient? | MDR | Diagrama de control i descripció del sistema complet | M06-D07 |
| M06-Q12 | cribratge_mdr | Cribratge de les regles MDR generat a partir dels fets revisats; documenta qualsevol excepció o regla addicional que requereixi valoració experta. | Només revisor/motor | No és una pregunta al peticionari. El sistema deriva les exclusions d’abast i les regles 11a/b/c, 13, 15 i 22 dels fets revisats. Cada fila conserva origen i derivació; una excepció manual requereix valor, evidència i justificació. | M06-D08, M06-D09, M06-G09, M06-G11, M06-G12 |
| M06-Q37 | classe_previa | Hi ha classe declarada o avaluació anterior? Coincideixen producte, versió, finalitat i règim? | sempre | Classe, autor, data, document i regles aplicades; incloure canvis des de l’avaluació | M06-G10 |
| M06-Q38 | revisio | Qui revisa els fets i amb quines evidències i justificacions? | sempre | Per fet: estat, evidències, revisor, data, justificació; l’aportació no equival a verificació | M06-G03, M06-G04, M06-G11 |
