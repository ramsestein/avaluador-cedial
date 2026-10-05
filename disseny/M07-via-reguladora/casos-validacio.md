# Validació M07 · casos sintètics

Proves executables: `tests/test_m07.py`. Els antecedents es calculen amb M05/M06 reals, sense substituir-los per resultats simulats. Les evidències i els revisors són ficticis.

| Grup | Resultat que es comprova |
|---|---|
| MDR I, IIa, IIb, III; IVDR A, B, C, D | Necessitat de tercers en via ordinària |
| Estèril, mesura i quirúrgic reutilitzable | Excepcions de classe I/A i manca de resposta |
| In house MDR i IVDR complet | Via sustentada només amb totes les revisions aplicables |
| Cada condició MDR absent, declarada, falsa o contradictòria | Pendent o revisió; cap via alternativa automàtica |
| IVDR 30/12/2030 i 31/12/2030 | Activació temporal exacta de 5(5)(d) |
| IVDR documentació nacional sí/no/desconeguda i classe D | No ometre requisits ni assumir dret nacional |
| IVDR laboratori absent | Pendent |
| Recerca, altres i vies especials | Revisió sense inferir excepció |
| M06 pendent, revisió o no aplicable | Propagació de dependències |
| Unitat/expedient/rol no acreditats | Bloqueig del tancament |
| Empremta M06 falsificada o desactualitzada | Error d’entrada |
| Valors, dates, metadades o evidències invàlides | Error d’entrada |
| Repetició sense xarxa | Resultat idèntic i entrada intacta |
| Taula modificada | Error d’integritat; lock intacte |
| Execució amb carpeta existent | No sobreescriure la sortida |

No equival a validació jurídica, exhaustivitat de vies ni aprovació del CEDIAL. La cobertura funcional es limita a la descrita al contracte i a la decisió P-M07-001.
