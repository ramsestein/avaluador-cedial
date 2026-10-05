# Verificació tècnica M06 — 0.1.0

17/09/2026 · prototip no aprovat.

## Execució

`python3 -m unittest discover -s tests -v`

Resultat: **43 proves correctes**, de les quals 23 corresponen a M05 i 20 a M06. La prova de casos M06 executa els **46 escenaris** de disseny, comprova estat, classe i regles esperades. Les **44 regles** apareixen en almenys una traça. Les proves de matriu ometen individualment totes les files MDR i IVDR i comproven que el tancament queda pendent.

## Cobertura addicional

- Mateixa entrada, mateix resultat; sense mutació de l’entrada ni xarxa durant l’avaluació.
- M05 es recalcula: empremtes inventades o desactualitzades es rebutgen.
- Canvis de producte, versió, finalitat o context i relacions incompatibles amb M05 requereixen revisió.
- Absència, declaració sense verificació i contradicció es distingeixen. La classe candidata màxima no permet ignorar mancances materials.
- Contradiccions entre premissa i subcondició o entre fet i matriu es detecten.
- Classe prèvia no omple informació absent; discrepàncies es conserven per revisar.
- Control sense dispositiu documentat o amb règim incompatible no tanca classificació.
- Una al·legació de calibrador/material de control a les files IVDR IR1.5/IR1.6 també deriva a revisió, encara que contradigui el fet detallat.
- Tipus incorrectes, evidències inexistents, dates futures, metadades absents i camps desconeguts es rebutgen.
- Alterar una taula fixada o ometre una dependència del manifest provoca error de paquet.
- L’ordre M06 genera informe, entrada i resultat; rebutja claus JSON duplicades i carpetes de sortida existents.

Els valors per defecte del constructor de casos són exclusius de fixtures sintètiques i no formen part del motor. El motor no converteix camps absents en falsos.

## Límits

Cobertura de regles no significa cobertura exhaustiva de totes les combinacions. No s’han validat casos reals ni autenticat evidències, revisors o actes institucionals. Les regles fora de cobertura detallada continuen derivant a revisió. La comprovació jurídica final de vigència i les interpretacions institucionals segueixen pendents.

El paquet M05 i les taules/font M06 existents no s’han modificat. El nou lock documental M06 és un paquet inicial independent. Cada resultat també registra l’empremta del codi efectivament executat.
