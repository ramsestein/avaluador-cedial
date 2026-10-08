# M06 — Regles i taules de decisió

Versió 0.2.0. Estat: `proposta_MDR_no_aprovada`.

| Regla | Branca | Condició | Efecte | Font | Localitzador | Naturalesa |
|---|---|---|---|---|---|---|
| M06-G01 | comuna | M05 pendent o règim no resolt | pendent_informacio; classe null | S01 | MDR Annex VIII 3.1 | politica_operativa |
| M06-G02 | comuna | M05 exclou MDR per a la mateixa unitat o queda fora de l’abast de l’eina | no_aplicable; classe null | S01 | Annex VIII 3.1; qualificació prèvia M05 | politica_operativa |
| M06-G03 | comuna | Contradicció, canvi de finalitat/versió, règims combinats o límit de producte ambigu | revisio_experta; classe null; tornar a M05 si canvia qualificació | S03 | Seccions 4.1 i 5.1 | politica_operativa |
| M06-G04 | comuna | Fet necessari absent, desconegut o només declarat | pendent_informacio; conservar candidats, no classe final | S01 | MDR Annex VIII 3.1 | politica_operativa |
| M06-G05 | comuna | Accessori o combinació sense relació de control acreditada | Classificació pròpia; no heretar classe només per connexió | S01 | MDR Annex VIII 3.2 | normativa |
| M06-G06 | comuna | Només controla/influeix en dispositiu, relació i classe documentades | Mateixa classe del dispositiu; revisar totes les funcions i altres regles abans de tancar | S01 | MDR Annex VIII 3.3; S03 4.1 i 5.1 | normativa |
| M06-G07 | MDR | Finalitat pròpia i també controla/influeix en dispositiu MDR | Calcular classe pròpia amb mínim igual a la del dispositiu | S03 | Secció 4.1 | guia_interpretativa |
| M06-G09 | comuna | Cribratge complet i diverses classes candidates aplicables | Màxim dins el mateix règim: I < IIa < IIb < III; A < B < C < D | S01 | MDR Annex VIII 3.5 | normativa |
| M06-G10 | comuna | Classe prèvia aportada | Comprovar règim, producte, versió, finalitat, regles i document; comparar amb càlcul. Discrepància: revisio_experta | S01 | MDR Annex VIII 3.1 | politica_operativa |
| M06-G11 | comuna | Tancament de classificació | Exigir cribratge complet amb origen traçable, derivat de l’abast/fets o verificat manualment com a excepció; mai deduir conformitat o alt risc IA | S01 | MDR Annex VIII 3.5 | politica_operativa |
| M06-G12 | MDR | Unitat delimitada com a software MDR; cribratge estàndard de característiques físiques i interaccions amb dispositius | Derivar no aplicable a les regles no pròpies del software; tractar separadament la classe del dispositiu controlat sota Annex VIII 3.3; excepcions a revisió experta | S03 | MDCG 2019-11 rev.1, seccions 4.1–4.2; MDR Annex VIII 3.3 | politica_operativa_proposada |
| M06-D01 | MDR | decisio_diagnostic_terapia=true | Afegir candidata IIa | S01 | Annex VIII Regla 11, primer paràgraf | normativa |
| M06-D02 | MDR | impacte_mort_irreversible=true i decisio_diagnostic_terapia=true | Afegir candidata III | S01 | Annex VIII Regla 11, primer guió | normativa |
| M06-D03 | MDR | impacte_greu_cirurgia=true i decisio_diagnostic_terapia=true | Afegir candidata IIb | S01 | Annex VIII Regla 11, segon guió | normativa |
| M06-D04 | MDR | monitoratge_fisiologic=true | Afegir candidata IIa | S01 | Annex VIII Regla 11, paràgraf de monitoratge | normativa |
| M06-D05 | MDR | monitoratge_vital_perill_immediat=true i monitoratge_fisiologic=true | Afegir candidata IIb | S01 | Annex VIII Regla 11, excepció de monitoratge | normativa |
| M06-D06 | MDR | contracepcio=true | Afegir candidata IIb | S01 | Annex VIII Regla 15; S03 secció 4.2.4 | normativa |
| M06-D07 | MDR | Dispositiu terapèutic actiu amb diagnòstic integrat que determina significativament la gestió del pacient | Candidata III per al dispositiu; revisar límit del sistema i relació del software abans d’atribuir-la | S01 | Annex VIII Regla 22; S03 4.2.5 | normativa |
| M06-D08 | MDR | Possibles regles 9, 10, 12 o altres fora de les regles detallades | revisio_experta; registrar regles, justificació i classes proposades | S03 | Secció 4.2 | politica_operativa |
| M06-D09 | MDR | No decisió diagnòstica/terapèutica ni monitoratge; resta de regles descartades justificadament; sense mínim heretat superior | Candidata I residual, només després de completar cribratge | S01 | Annex VIII Regla 11 últim paràgraf; Regla 13 | normativa |
