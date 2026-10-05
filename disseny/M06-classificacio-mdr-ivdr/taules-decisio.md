# M06 — Taules de decisió, v0.1.0

Proposta per revisar i passar a codi. Les condicions són especificacions en llenguatge natural, no expressions executables. Cada classe és candidata fins al tancament G11. Fonts S01–S05: [registre documental](../../referencies/04_notes/verificacio-m06-2026-09-17/fonts-verificades.json).

| Regla | Branca | Condició | Efecte | Base i naturalesa |
|---|---|---|---|---|
| M06-G01 | comuna | M05 pendent o règim no resolt | pendent_informacio; classe null | S01 · Annex VIII 3.1; S02 Annex VIII 1.1 · politica_operativa |
| M06-G02 | comuna | M05 exclou MDR/IVDR per a la mateixa unitat | no_aplicable; classe null | S01 · Annex VIII 3.1; qualificació prèvia M05 · politica_operativa |
| M06-G03 | comuna | Contradicció, canvi de finalitat/versió, règims combinats o límit de producte ambigu | revisio_experta; classe null; tornar a M05 si canvia qualificació | S03 · Seccions 4.1 i 5.1 · politica_operativa |
| M06-G04 | comuna | Fet necessari absent, desconegut o només declarat | pendent_informacio; conservar candidats, no classe final | S01 · Annex VIII 3.1; S02 Annex VIII 1.1 · politica_operativa |
| M06-G05 | comuna | Accessori o combinació sense relació de control acreditada | Classificació pròpia; no heretar classe només per connexió | S01 · Annex VIII 3.2; S02 Annex VIII 1.2–1.3 · normativa |
| M06-G06 | comuna | Només controla/influeix en dispositiu, relació i classe documentades | Mateixa classe del dispositiu; revisar totes les funcions i altres regles abans de tancar | S01 · Annex VIII 3.3; S02 Annex VIII 1.4; S03 4.1 i 5.1 · normativa |
| M06-G07 | MDR | Finalitat pròpia i també controla/influeix en dispositiu MDR | Calcular classe pròpia amb mínim igual a la del dispositiu | S03 · Secció 4.1 · guia_interpretativa |
| M06-G08 | IVDR | Finalitat pròpia i també controla/influeix en dispositiu IVD | revisio_experta de la combinació; conservar candidats propis i classe del dispositiu | S03 · Secció 5.1 · politica_operativa |
| M06-G09 | comuna | Cribratge complet i diverses classes candidates aplicables | Màxim dins el mateix règim: I < IIa < IIb < III; A < B < C < D | S01 · Annex VIII 3.5; S02 Annex VIII 1.7–1.9 · normativa |
| M06-G10 | comuna | Classe prèvia aportada | Comprovar règim, producte, versió, finalitat, regles i document; comparar amb càlcul. Discrepància: revisio_experta | S01 · Annex VIII 3.1; S02 Annex VIII 1.1 · politica_operativa |
| M06-G11 | comuna | Tancament de classificació | Exigir cribratge complet de totes les regles i justificació de les no aplicables; mai deduir conformitat o alt risc IA | S01 · Annex VIII 3.5; S02 Annex VIII 1.7 · politica_operativa |
| M06-D01 | MDR | decisio_diagnostic_terapia=true | Afegir candidata IIa | S01 · Annex VIII Regla 11, primer paràgraf · normativa |
| M06-D02 | MDR | impacte_mort_irreversible=true i decisio_diagnostic_terapia=true | Afegir candidata III | S01 · Annex VIII Regla 11, primer guió · normativa |
| M06-D03 | MDR | impacte_greu_cirurgia=true i decisio_diagnostic_terapia=true | Afegir candidata IIb | S01 · Annex VIII Regla 11, segon guió · normativa |
| M06-D04 | MDR | monitoratge_fisiologic=true | Afegir candidata IIa | S01 · Annex VIII Regla 11, paràgraf de monitoratge · normativa |
| M06-D05 | MDR | monitoratge_vital_perill_immediat=true i monitoratge_fisiologic=true | Afegir candidata IIb | S01 · Annex VIII Regla 11, excepció de monitoratge · normativa |
| M06-D06 | MDR | contracepcio=true | Afegir candidata IIb | S01 · Annex VIII Regla 15; S03 secció 4.2.4 · normativa |
| M06-D07 | MDR | Dispositiu terapèutic actiu amb diagnòstic integrat que determina significativament la gestió del pacient | Candidata III per al dispositiu; revisar límit del sistema i relació del software abans d’atribuir-la | S01 · Annex VIII Regla 22; S03 4.2.5 · normativa |
| M06-D08 | MDR | Possibles regles 9, 10, 12 o altres fora de les regles detallades | revisio_experta; registrar regles, justificació i classes proposades | S03 · Secció 4.2 · politica_operativa |
| M06-D09 | MDR | No decisió diagnòstica/terapèutica ni monitoratge; resta de regles descartades justificadament; sense mínim heretat superior | Candidata I residual, només després de completar cribratge | S01 · Annex VIII Regla 11 últim paràgraf; Regla 13 · normativa |
| M06-V01 | IVDR | ivd_r1_donacions=true | Afegir candidata D | S02 · Annex VIII Regla 1, primer guió · normativa |
| M06-V02 | IVDR | ivd_r1_propagacio=true | Afegir candidata D | S02 · Annex VIII Regla 1, segon guió · normativa |
| M06-V03 | IVDR | ivd_r1_carrega=true | Afegir candidata D | S02 · Annex VIII Regla 1, tercer guió · normativa |
| M06-V04 | IVDR | ivd_r2_compatibilitat=true | Afegir candidata C | S02 · Annex VIII Regla 2 · normativa |
| M06-V05 | IVDR | ivd_r2_marcador_d=true i ivd_r2_compatibilitat=true | Afegir candidata D | S02 · Annex VIII Regla 2, excepció · normativa |
| M06-V06 | IVDR | ivd_r3_a=true | Afegir candidata C | S02 · Annex VIII Regla 3(a) · normativa |
| M06-V07 | IVDR | ivd_r3_b=true | Afegir candidata C | S02 · Annex VIII Regla 3(b) · normativa |
| M06-V08 | IVDR | ivd_r3_c=true | Afegir candidata C | S02 · Annex VIII Regla 3(c) · normativa |
| M06-V09 | IVDR | ivd_r3_d=true | Afegir candidata C | S02 · Annex VIII Regla 3(d) · normativa |
| M06-V10 | IVDR | ivd_r3_e=true | Afegir candidata C | S02 · Annex VIII Regla 3(e) · normativa |
| M06-V11 | IVDR | ivd_r3_f=true | Afegir candidata C | S02 · Annex VIII Regla 3(f) · normativa |
| M06-V12 | IVDR | ivd_r3_g=true | Afegir candidata C | S02 · Annex VIII Regla 3(g) · normativa |
| M06-V13 | IVDR | ivd_r3_h=true | Afegir candidata C | S02 · Annex VIII Regla 3(h) · normativa |
| M06-V14 | IVDR | ivd_r3_i=true | Afegir candidata C | S02 · Annex VIII Regla 3(i) · normativa |
| M06-V15 | IVDR | ivd_r3_j=true | Afegir candidata C | S02 · Annex VIII Regla 3(j) · normativa |
| M06-V16 | IVDR | ivd_r3_k=true | Afegir candidata C | S02 · Annex VIII Regla 3(k) · normativa |
| M06-V17 | IVDR | ivd_r3_l=true | Afegir candidata C | S02 · Annex VIII Regla 3(l) · normativa |
| M06-V18 | IVDR | ivd_r3_m=true | Afegir candidata C | S02 · Annex VIII Regla 3(m) · normativa |
| M06-V19 | IVDR | Autodiagnòstic, sense excepció de la Regla 4(a) | Afegir candidata C; comprovar altres regles | S02 · Annex VIII Regla 4(a) · normativa |
| M06-V20 | IVDR | Autodiagnòstic per embaràs, fertilitat, colesterol o detecció en orina de glucosa, eritròcits, leucòcits o bacteris | Afegir candidata B; no descartar regles superiors | S02 · Annex VIII Regla 4(a), excepcions · normativa |
| M06-V21 | IVDR | Prova prop del pacient | No assignar classe per l’entorn; aplicar regles segons finalitat | S02 · Annex VIII Regla 4(b) · normativa |
| M06-V22 | IVDR | Al·legació de Regla 5 per a software independent o accessori | revisio_experta de l’encaix; no assumir A per treballar en un laboratori. Regla 5 preveu A per categories delimitades | S02 · Annex VIII Regla 5; S05 pàgines PDF 45–46 · politica_operativa |
| M06-V23 | IVDR | Regles 1–5 descartades justificadament i revisió de totes les disposicions completa | Afegir candidata B residual | S02 · Annex VIII Regla 6 · normativa |
| M06-V24 | IVDR | Al·legació de Regla 7 o funció de calibrador/material de control | revisio_experta d’abast: control sense valor assignat B; calibradors i controls amb valor assignat segueixen 1.5/1.6; no equiparar QA del software a material de control | S02 · Annex VIII 1.5–1.6 i Regla 7; S05 pàgina PDF 50 · politica_operativa |
