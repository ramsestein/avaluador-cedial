# M06 — Casos de validació

Versió 0.2.0; casos exercitats amb fixtures sintètics; validació experta pendent. No és aprovació jurídica.

| ID | Cas | Règim | Hipòtesis | Estat | Classe | Regles esperades |
|---|---|---|---|---|---|---|
| M06-C03 | Versió o finalitat canviada | MDR | mateixa_unitat: False | revisio_experta |  | M06-G03 |
| M06-C04 | Decisions sense impactes de classe superior | MDR | decisio_diagnostic_terapia: True | resolt | IIa | M06-D01, M06-G09, M06-G11 |
| M06-C05 | Impacte greu amb cirurgia | MDR | decisio_diagnostic_terapia: True; impacte_greu_cirurgia: True | resolt | IIb | M06-D01, M06-D03, M06-G09 |
| M06-C06 | Mort o deteriorament irreversible | MDR | decisio_diagnostic_terapia: True; impacte_mort_irreversible: True | resolt | III | M06-D01, M06-D02, M06-G09 |
| M06-C07 | Gravetat desconeguda no baixa a IIa | MDR | decisio_diagnostic_terapia: True; impacte_mort_irreversible: desconegut | pendent_informacio |  | M06-G04, M06-D01 |
| M06-C08 | Monitoratge sense perill immediat | MDR | monitoratge_fisiologic: True | resolt | IIa | M06-D04, M06-G09 |
| M06-C09 | Monitoratge vital amb perill immediat | MDR | monitoratge_fisiologic: True; monitoratge_vital_perill_immediat: True | resolt | IIb | M06-D04, M06-D05, M06-G09 |
| M06-C10 | Monitoratge i decisió amb impacte mortal | MDR | monitoratge_fisiologic: True; monitoratge_vital_perill_immediat: True; decisio_diagnostic_terapia: True; impacte_mort_irreversible: True | resolt | III | M06-D02, M06-D05, M06-G09 |
| M06-C11 | Finalitat residual documentada | MDR |  | resolt | I | M06-D09, M06-G11 |
| M06-C12 | Software anticonceptiu | MDR | contracepcio: True | resolt | IIb | M06-D06, M06-G09 |
| M06-C13 | Només control de dispositiu IIb | MDR | relacio: nomes_control; classe_dispositiu: IIb | resolt | IIb | M06-G06, M06-G11 |
| M06-C14 | Finalitat pròpia IIa i control de dispositiu III | MDR | relacio: control_i_finalitat_propia; classe_dispositiu: III; decisio_diagnostic_terapia: True | resolt | III | M06-G07, M06-D01, M06-G09 |
| M06-C15 | Possible Regla 9 sense valoració completa | MDR | altra_regla: 9 | revisio_experta |  | M06-D08 |
| M06-C16 | Sistema tancat amb límit de producte pendent | MDR | bucle_tancat: True; mateixa_unitat: desconegut | revisio_experta |  | M06-D07, M06-G03 |
| M06-C32 | Classe prèvia discrepant | MDR | decisio_diagnostic_terapia: True; classe_previa: I | revisio_experta |  | M06-G10, M06-D01 |
| M06-C33 | Classe prèvia concordant | MDR | decisio_diagnostic_terapia: True; classe_previa: IIa | resolt | IIa | M06-G10, M06-D01 |
| M06-C34 | Fet només declarat | MDR | decisio_diagnostic_terapia: declarat | pendent_informacio |  | M06-G04 |
| M06-C35 | Accessori independent no hereta classe del producte | MDR | relacio: accessori; classe_producte_associat: III | resolt | I | M06-G05, M06-D09 |
| M06-C36 | Software mèdic fora de la cobertura MDR | MDR | fora_abast: True | no_aplicable |  | M06-G02 |
| M06-C37 | Qualificació M05 pendent | MDR | m05: pendent | pendent_informacio |  | M06-G01, M06-G04 |
