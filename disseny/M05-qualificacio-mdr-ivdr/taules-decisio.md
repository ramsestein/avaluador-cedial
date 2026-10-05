# M05 — Taules de decisió

**Versió 0.1.0 · Especificació revisable, no executable ni aprovada pel CEDIAL.**

[Inici](README.md) · [Fonts i localitzadors](../../referencies/04_notes/verificacio-m05-2026-09-17/README.md) · [Formulari](formulari.md)

## Semàntica d’aplicació

Aplicar les fases en ordre sobre fets revisats. Les polítiques de bloqueig s’apliquen abans de qualsevol conclusió que en depengui. No triar la primera fila coincident a tota la taula: R08, R10, R19 i R20 són instruccions de continuació o anotació. Les qualificacions negatives R09–R12 només poden tancar-se després de descartar vies especials. R14–R18 només operen sobre MDSW propi ja qualificat. Un conflicte entre sortides incompatibles genera revisió experta.

El revisor interpreta la documentació i confirma fets jurídicament rellevants. Les preguntes del sol·licitant no són, per si soles, aquests fets. Si un fet necessari és desconegut, la conclusió dependent queda pendent; les altres poden avançar.

## M05-R01 · 0. Admissió

| Element | Especificació |
|---|---|
| Condició | La funció, versió, finalitat o evidència decisiva no estan delimitades, o hi ha contradicció material. |
| Resultat / següent pas | PENDENT_INFORMACIO o REVISIO_EXPERTA; conservar resultats parcials, sense conclusió dependent. |
| Preguntes | Q01, Q02, Q03, Q06, Q07, Q24 |
| Font exacta | S03 §3, §7; PDF 8, 23–24 |
| Naturalesa | politica_operativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R02 · 0. Admissió

| Element | Especificació |
|---|---|
| Condició | Hi ha qualificació prèvia: el revisor confirma mateixa unitat, finalitat, versió/context rellevants i fonament compatible amb les fonts fixades. |
| Resultat / següent pas | REUTILITZAR qualificació validada amb traça; si no, executar M05. No reutilitzar automàticament classe, via ni conformitat. |
| Preguntes | Q21, Q22, Q24 |
| Font exacta | S03 §3, §7; PDF 8, 23–24 |
| Naturalesa | politica_operativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R03 · 1. Software

| Element | Especificació |
|---|---|
| Condició | El producte no és un conjunt d’instruccions que processa entrades i genera sortides. |
| Resultat / següent pas | FORA_COBERTURA_M05: derivar a qualificació del producte no software. No concloure fora de MDR/IVDR. |
| Preguntes | Q04 |
| Font exacta | S03 §2, §3.3 pas 1; PDF 7, 13 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R04 · 2. Límits

| Element | Especificació |
|---|---|
| Condició | Software relacionat amb Annex XVI, exclusió d’àmbit o combinació integral complexa; el revisor identifica necessitat d’anàlisi especial. |
| Resultat / següent pas | REVISIO_EXPERTA. Combinació integral MDR/IVDR no es resol amb ponderació de dades. |
| Preguntes | Q11, Q12, Q14, Q23 |
| Font exacta | S01 art.1(2)–(7); PDF 2–3; S02 art.1(3)–(4); PDF 2; S03 §3.3 pas 2; PDF 13 |
| Naturalesa | normativa_i_guia |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R05 · 2. Límits

| Element | Especificació |
|---|---|
| Condició | Es declara RUO/laboratori general però la finalitat diagnòstica in vitro específica és dubtosa o contradictòria. |
| Resultat / següent pas | REVISIO_EXPERTA; no aplicar exclusió només per etiqueta RUO. Si es valida exclusió art.1(3)(a), registrar EXCLOS_IVDR i comprovar altres vies abans de tancar M05. |
| Preguntes | Q03, Q06, Q15, Q19, Q23 |
| Font exacta | S02 art.1(3)(a); PDF 2 |
| Naturalesa | normativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R06 · 3. Vies especials

| Element | Especificació |
|---|---|
| Condició | Sense finalitat mèdica pròpia, compleix definició d’accessori documentada; règim del dispositiu identificat. |
| Resultat / següent pas | ACCESSORI_MDR o ACCESSORI_IVDR; cobert pel règim encara que no sigui MDSW propi. |
| Preguntes | Q03, Q12, Q13, Q24 |
| Font exacta | S01 art.2(2); PDF 6; S02 art.2(4); PDF 4; S03 §3.1, §3.3; PDF 9, 13 |
| Naturalesa | normativa_i_guia |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R07 · 3. Vies especials

| Element | Especificació |
|---|---|
| Condició | Sense finalitat mèdica pròpia, controla/influeix un dispositiu; relació component/accessori i règim documentats. |
| Resultat / següent pas | SOFTWARE_CONTROL_REGULAT; conservar règim i relació. Si no se sap component/accessori, deixar aquesta dimensió pendent, no declarar no regulat. |
| Preguntes | Q03, Q12, Q13, Q14 |
| Font exacta | S03 §2, §3.3–3.4; PDF 8, 13, 15 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R08 · 3. Vies especials

| Element | Especificació |
|---|---|
| Condició | Té finalitat mèdica pròpia i també controla/influeix un dispositiu. |
| Resultat / següent pas | Continuar qualificació MDSW propi i conservar relació amb dispositiu; no degradar-lo a accessori. Si el règim combinat no és clar, revisió experta. |
| Preguntes | Q03, Q11, Q12, Q14 |
| Font exacta | S03 §3.2 nota 2; PDF 11 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R09 · 4. Via ordinària

| Element | Especificació |
|---|---|
| Condició | Software; vies especials descartades; només gestió elemental de dades, sense transformació amb finalitat mèdica. |
| Resultat / següent pas | NO_MDSW_VIA_ORDINARIA. Requereix descartar accessori/control i Annex XVI abans de tancar. |
| Preguntes | Q08, Q09, Q12, Q13, Q23 |
| Font exacta | S03 §3.1, §3.3 pas 3 i fig.1; PDF 9–10, 13–14 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R10 · 4. Via ordinària

| Element | Especificació |
|---|---|
| Condició | La cerca/modificació contribueix a una finalitat mèdica i supera la recuperació simple, o hi ha càlcul, anàlisi, interpretació o teràpia. |
| Resultat / següent pas | Continuar; no activar R09 per l’etiqueta cerca, resum, visualització o comunicació. |
| Preguntes | Q04, Q08, Q09, Q11 |
| Font exacta | S03 §3.1–3.2; PDF 9–12 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R11 · 4. Via ordinària

| Element | Especificació |
|---|---|
| Condició | Acció més enllà de gestió elemental; benefici només agregat/general, sense benefici per pacient individual; vies especials descartades. |
| Resultat / següent pas | NO_MDSW_VIA_ORDINARIA per aquest ús. Si hi ha funcions individuals, avaluar-les separadament. |
| Preguntes | Q05, Q07, Q10 |
| Font exacta | S03 §3.3 pas 4; PDF 13–14; §7; PDF 23–24 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R12 · 4. Via ordinària

| Element | Especificació |
|---|---|
| Condició | Acció i benefici individual, però no hi ha finalitat mèdica pròpia segons definicions; vies especials descartades. |
| Resultat / següent pas | NO_MDSW_VIA_ORDINARIA per aquest ús. Benestar declarat amb claims mèdics contradictoris activa R01. |
| Preguntes | Q03, Q05, Q10, Q11, Q24 |
| Font exacta | S01 art.2(1); PDF 5–6; S02 art.2(2); PDF 3–4; S03 §3.1, §3.3 pas 5; PDF 9–10, 14 |
| Naturalesa | normativa_i_guia |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R13 · 4. Via ordinària

| Element | Especificació |
|---|---|
| Condició | Software, acció pertinent, benefici individual i finalitat mèdica pròpia validats, sense exclusió o cas especial impedit. |
| Resultat / següent pas | MDSW_CONFIRMAT_PER_AL_MODUL; procedir a règim. No pressuposa rendiment clínic ni conformitat. |
| Preguntes | Q03, Q04, Q05, Q08, Q10, Q11 |
| Font exacta | S01 art.2(1); PDF 5–6; S02 art.2(2); PDF 3–4; S03 fig.1; PDF 14 |
| Naturalesa | normativa_i_guia |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R14 · 5. Règim

| Element | Especificació |
|---|---|
| Condició | MDSW propi validat; no proporciona informació amb finalitat IVD dins l’abast de la definició; compleix finalitat MDR. |
| Resultat / següent pas | MDSW_MDR. |
| Preguntes | Q03, Q11, Q15, Q16 |
| Font exacta | S01 art.2(1); PDF 5–6; S02 art.2(2); PDF 3–4; S03 §3.4 pas 1 i fig.2; PDF 15–16 |
| Naturalesa | normativa_i_guia |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R15 · 5. Règim

| Element | Especificació |
|---|---|
| Condició | MDSW amb finalitat IVD validada; informació basada exclusivament en dades obtingudes de dispositius IVD. |
| Resultat / següent pas | MDSW_IVDR. El fet de treballar en un laboratori o haver entrenat amb analítiques no satisfà aquesta condició. |
| Preguntes | Q15, Q16, Q17 |
| Font exacta | S02 art.2(2); PDF 3–4; S03 §3.4 pas 2; PDF 15 |
| Naturalesa | normativa_i_guia |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R16 · 5. Règim

| Element | Especificació |
|---|---|
| Condició | MDSW amb fonts mixtes i encaix mèdic/IVD; predomini qualitatiu IVD justificat i validat. |
| Resultat / següent pas | MDSW_IVDR; registrar la justificació de la contribució de les fonts a la finalitat. |
| Preguntes | Q15, Q16, Q17, Q18 |
| Font exacta | S03 §3.4 pas 3 i nota 26; PDF 16 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R17 · 5. Règim

| Element | Especificació |
|---|---|
| Condició | MDSW amb fonts mixtes; predomini qualitatiu de dades de dispositius mèdics no IVD justificat i validat; finalitat MDR confirmada. |
| Resultat / següent pas | MDSW_MDR; registrar la justificació. |
| Preguntes | Q15, Q16, Q17, Q18 |
| Font exacta | S03 §3.4 pas 3 i nota 26; PDF 16 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R18 · 5. Règim

| Element | Especificació |
|---|---|
| Condició | Fonts mixtes sense predomini justificable, origen desconegut, dades d’altres tipus no cobertes clarament, o dubte entre règims. |
| Resultat / següent pas | MDSW amb REGIM_PENDENT i REVISIO_EXPERTA; no aplicar MDR per defecte. |
| Preguntes | Q15, Q16, Q17, Q18 |
| Font exacta | S03 §3.4; PDF 15–16 |
| Naturalesa | politica_operativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R19 · 6. Sortida

| Element | Especificació |
|---|---|
| Condició | Qualificació resolta; es declara fabricació/ús intern o recerca/pilot. |
| Resultat / següent pas | Conservar qualificació i transferir fase/context a M07; no concedir exempció in house en M05. |
| Preguntes | Q19, Q20 |
| Font exacta | S01 art.1(1), art.5(4)–(5); PDF 2,14–15; S02 art.1(1), art.5(4)–(5); PDF 2,13–14 |
| Naturalesa | normativa_i_guia |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |

## M05-R20 · 6. Sortida

| Element | Especificació |
|---|---|
| Condició | Qualificació resolta en una funció d’una solució modular. |
| Resultat / següent pas | Retornar resultat per funció, dependències i límits; valorar interfícies necessàries. No estendre automàticament l’etiqueta a tots els mòduls. |
| Preguntes | Q01, Q07 |
| Font exacta | S03 §7; PDF 23–24 |
| Naturalesa | guia_interpretativa |
| Si falta informació | Pendent dels fets necessaris; demanar evidència. No prendre la branca negativa. |
