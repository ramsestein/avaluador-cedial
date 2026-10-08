# M05 — Regles i taules de decisió

Versió 0.2.0. Estat: `especificacio_MDR_no_executable_pendent_aprovacio`.

Fases ordenades; regles acumulables de salvaguarda. No first-match global. Desconegut no equival a fals.

## M05-R01 · 0. Admissió

| Camp | Contingut |
|---|---|
| Condició | La funció, versió, finalitat o evidència decisiva no estan delimitades, o hi ha contradicció material. |
| Resultat | PENDENT_INFORMACIO o REVISIO_EXPERTA; conservar resultats parcials, sense conclusió dependent. |
| Preguntes | Q01, Q02, Q03, Q06, Q07, Q24 |
| Fonts | S03 §3, §7; PDF 8, 23–24 |
| Tipus | politica_operativa |
| Estat | proposta_pendent_aprovacio |

## M05-R02 · 0. Admissió

| Camp | Contingut |
|---|---|
| Condició | Hi ha qualificació prèvia: el revisor confirma mateixa unitat, finalitat, versió/context rellevants i fonament compatible amb les fonts fixades. |
| Resultat | REUTILITZAR qualificació validada amb traça; si no, executar M05. No reutilitzar automàticament classe, via ni conformitat. |
| Preguntes | Q21, Q22, Q24 |
| Fonts | S03 §3, §7; PDF 8, 23–24 |
| Tipus | politica_operativa |
| Estat | proposta_pendent_aprovacio |

## M05-R03 · 1. Software

| Camp | Contingut |
|---|---|
| Condició | El producte no és un conjunt d’instruccions que processa entrades i genera sortides. |
| Resultat | FORA_COBERTURA_M05: derivar a qualificació del producte no software. No concloure fora de MDR. |
| Preguntes | Q04 |
| Fonts | S03 §2, §3.3 pas 1; PDF 7, 13 |
| Tipus | guia_interpretativa |
| Estat | proposta_pendent_aprovacio |

## M05-R04 · 2. Límits

| Camp | Contingut |
|---|---|
| Condició | Software relacionat amb Annex XVI, exclusió d’àmbit o combinació regulada complexa; el revisor identifica necessitat d’anàlisi especial. |
| Resultat | REVISIO_EXPERTA. Les combinacions regulades complexes no es resolen automàticament. |
| Preguntes | Q11, Q12, Q14, Q23 |
| Fonts | S01 art.1(2)–(7); PDF 2–3, S03 §3.3 pas 2; PDF 13 |
| Tipus | normativa_i_guia |
| Estat | proposta_pendent_aprovacio |

## M05-R06 · 3. Vies especials

| Camp | Contingut |
|---|---|
| Condició | Sense finalitat mèdica pròpia, compleix definició d’accessori documentada; règim MDR del dispositiu identificat. |
| Resultat | ACCESSORI_MDR; cobert pel règim encara que no sigui MDSW propi. |
| Preguntes | Q03, Q12, Q13, Q24 |
| Fonts | S01 art.2(2); PDF 6, S03 §3.1, §3.3; PDF 9, 13 |
| Tipus | normativa_i_guia |
| Estat | proposta_pendent_aprovacio |

## M05-R07 · 3. Vies especials

| Camp | Contingut |
|---|---|
| Condició | Sense finalitat mèdica pròpia, controla/influeix un dispositiu MDR; relació component/accessori documentada. |
| Resultat | SOFTWARE_CONTROL_REGULAT sota MDR; conservar la relació. Si no se sap si és component o accessori, deixar-ho pendent. |
| Preguntes | Q03, Q12, Q13, Q14 |
| Fonts | S03 §2, §3.3–3.4; PDF 8, 13, 15 |
| Tipus | guia_interpretativa |
| Estat | proposta_pendent_aprovacio |

## M05-R08 · 3. Vies especials

| Camp | Contingut |
|---|---|
| Condició | Té finalitat mèdica pròpia i també controla/influeix un dispositiu. |
| Resultat | Continuar qualificació MDSW propi i conservar relació amb dispositiu; no degradar-lo a accessori. Si el règim combinat no és clar, revisió experta. |
| Preguntes | Q03, Q11, Q12, Q14 |
| Fonts | S03 §3.2 nota 2; PDF 11 |
| Tipus | guia_interpretativa |
| Estat | proposta_pendent_aprovacio |

## M05-R09 · 4. Via ordinària

| Camp | Contingut |
|---|---|
| Condició | Software; vies especials descartades; només gestió elemental de dades, sense transformació amb finalitat mèdica. |
| Resultat | NO_MDSW_VIA_ORDINARIA. Requereix descartar accessori/control i Annex XVI abans de tancar. |
| Preguntes | Q08, Q09, Q12, Q13, Q23 |
| Fonts | S03 §3.1, §3.3 pas 3 i fig.1; PDF 9–10, 13–14 |
| Tipus | guia_interpretativa |
| Estat | proposta_pendent_aprovacio |

## M05-R10 · 4. Via ordinària

| Camp | Contingut |
|---|---|
| Condició | La cerca/modificació contribueix a una finalitat mèdica i supera la recuperació simple, o hi ha càlcul, anàlisi, interpretació o teràpia. |
| Resultat | Continuar; no activar R09 per l’etiqueta cerca, resum, visualització o comunicació. |
| Preguntes | Q04, Q08, Q09, Q11 |
| Fonts | S03 §3.1–3.2; PDF 9–12 |
| Tipus | guia_interpretativa |
| Estat | proposta_pendent_aprovacio |

## M05-R11 · 4. Via ordinària

| Camp | Contingut |
|---|---|
| Condició | Acció més enllà de gestió elemental; benefici només agregat/general, sense benefici per pacient individual; vies especials descartades. |
| Resultat | NO_MDSW_VIA_ORDINARIA per aquest ús. Si hi ha funcions individuals, avaluar-les separadament. |
| Preguntes | Q05, Q07, Q10 |
| Fonts | S03 §3.3 pas 4; PDF 13–14; §7; PDF 23–24 |
| Tipus | guia_interpretativa |
| Estat | proposta_pendent_aprovacio |

## M05-R12 · 4. Via ordinària

| Camp | Contingut |
|---|---|
| Condició | Acció i benefici individual, però no hi ha finalitat mèdica pròpia segons definicions; vies especials descartades. |
| Resultat | NO_MDSW_VIA_ORDINARIA per aquest ús. Benestar declarat amb claims mèdics contradictoris activa R01. |
| Preguntes | Q03, Q05, Q10, Q11, Q24 |
| Fonts | S01 art.2(1); PDF 5–6, S03 §3.1, §3.3 pas 5; PDF 9–10, 14 |
| Tipus | normativa_i_guia |
| Estat | proposta_pendent_aprovacio |

## M05-R13 · 4. Via ordinària

| Camp | Contingut |
|---|---|
| Condició | Software, acció pertinent, benefici individual i finalitat mèdica pròpia validats, sense exclusió o cas especial impedit. |
| Resultat | MDSW_CONFIRMAT_PER_AL_MODUL; procedir a règim. No pressuposa rendiment clínic ni conformitat. |
| Preguntes | Q03, Q04, Q05, Q08, Q10, Q11 |
| Fonts | S01 art.2(1); PDF 5–6, S03 fig.1; PDF 14 |
| Tipus | normativa_i_guia |
| Estat | proposta_pendent_aprovacio |

## M05-R14 · 5. Règim

| Camp | Contingut |
|---|---|
| Condició | MDSW propi validat i finalitat MDR confirmada. |
| Resultat | MDSW_MDR. |
| Preguntes | Q03, Q11 |
| Fonts | S01 art.2(1); PDF 5–6, S03 §3.4 pas 1 i fig.2; PDF 15–16 |
| Tipus | normativa_i_guia |
| Estat | proposta_pendent_aprovacio |

## M05-R19 · 6. Sortida

| Camp | Contingut |
|---|---|
| Condició | Qualificació resolta; es declara fabricació/ús intern o recerca/pilot. |
| Resultat | Conservar qualificació i transferir fase/context a M07; no concedir exempció in house en M05. |
| Preguntes | Q19, Q20 |
| Fonts | S01 art.1(1), art.5(4)–(5); PDF 2,14–15 |
| Tipus | normativa_i_guia |
| Estat | proposta_pendent_aprovacio |

## M05-R20 · 6. Sortida

| Camp | Contingut |
|---|---|
| Condició | Qualificació resolta en una funció d’una solució modular. |
| Resultat | Retornar resultat per funció, dependències i límits; valorar interfícies necessàries. No estendre automàticament l’etiqueta a tots els mòduls. |
| Preguntes | Q01, Q07 |
| Fonts | S03 §7; PDF 23–24 |
| Tipus | guia_interpretativa |
| Estat | proposta_pendent_aprovacio |

## M05-R21 · 5. Abast MDR

| Camp | Contingut |
|---|---|
| Condició | MDSW propi o software relacionat amb finalitat sanitària, però la funció no queda confirmada sota MDR. |
| Resultat | FORA_ABAST_MDR; no assignar classe MDR i derivar a revisió reguladora externa. |
| Preguntes | Q03, Q11, Q12, Q13 |
| Fonts | S01 art.2(1); MDCG 2019-11 §3.4 |
| Tipus | politica_operativa |
| Estat | proposta_pendent_aprovacio |
