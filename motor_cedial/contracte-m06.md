# Entrada executable M06 — esquema M06-1.0

Versió inicial 0.1.0. Prototip no aprovat. Aquest document concreta l’especificació de disseny sense modificar les taules normatives.

## Execució

`python3 -m motor_cedial exemples/M06/diagnostic-III.json --modul M06 --sortida sortides/M06/nova-prova`

La sortida ha de ser una carpeta nova. Es conserven entrada, resultat JSON i informe llegible. El resultat incorpora el resultat M05 recalculat i la seva empremta.

## Camps arrel

Obligatoris: `schema_version` = `M06-1.0`, `expedient` (identificador aportat), `data_avaluacio` ISO, `unitat`, `entrada_m05`, `resultat_m05_sha256`, `evidencies`, `fets` i `cribratge`. Opcionals: `dispositiu_controlat`, `classe_previa`. Altres camps es rebutgen.

`unitat` conserva els sis camps M05: `id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`. La coincidència amb M05 ha de ser exacta i el fet `mateixa_unitat` ha d’estar verificat. La data M06 no pot precedir M05.

`entrada_m05` conté l’entrada original completa. El motor la torna a avaluar. `resultat_m05_sha256` és `motor_cedial.m05.digest(resultat_m05)`, sobre el JSON canònic definit per M05. Una empremta inventada o desactualitzada provoca error d’entrada; no s’accepta un resultat M05 editable com a prova autònoma. L’empremta identifica contingut, no autentica documents.

## Fets i evidències

Cada fet és una observació amb `valor`, `estat`, `evidencies`, `revisor`, `data_revisio`, `justificacio`. Estats: `verificat`, `declarat`, `desconegut`, `contradictori`. En desconegut, valor nul. En verificat, valor, almenys una evidència existent i les tres metadades de revisió són obligatoris. La data de revisió no pot ser posterior a l’avaluació. Un fet absent és desconegut; un declarat no es fa servir com a verificat.

Les evidències tenen `id`, `referencia`, `localitzador`, tots obligatoris. No s’envia ni s’obre el document referenciat durant l’avaluació.

Booleans MDR: `decisio_diagnostic_terapia`, `impacte_mort_irreversible`, `impacte_greu_cirurgia`, `monitoratge_fisiologic`, `monitoratge_vital_perill_immediat`, `contracepcio`, `bucle_tancat`.

Booleans IVDR: `ivd_r1_donacions`, `ivd_r1_propagacio`, `ivd_r1_carrega`, `ivd_r2_compatibilitat`, `ivd_r2_marcador_d`, `ivd_r3_a` fins a `ivd_r3_m`, `autodiagnostic`, `prop_pacient`.

Altres fets:

- `mateixa_unitat`: booleà revisat sobre identitat, versió i finalitat.
- `relacio`: `independent`, `nomes_control`, `control_i_finalitat_propia`, `accessori`.
- `excepcio_autodiagnostic`: `cap`, `embaras`, `fertilitat`, `colesterol`, `glucosa_orina`, `eritrocits_orina`, `leucocits_orina`, `bacteris_orina`.
- `ivd_r5`: `descartada` o `allegada`.
- `ivd_controls`: `descartats` o `allegat`.

La pregunta, l’evidència i la font de cada criteri continuen al formulari M06. La classificació no s’infereix de text lliure.

## Cribratge explícit

`cribratge` conté un diccionari `MDR` o `IVDR`. Cada clau de regla conté una observació amb les mateixes metadades dels fets i `valor` igual a `aplicable` o `no_aplicable`. Un pendent s’expressa amb estat desconegut i valor nul; contradiccions amb estat contradictori. Es rebutgen claus no reconegudes; els camps absents bloquegen el tancament.

- MDR: claus `1`–`22`, substituint `11` per `11a`, `11b`, `11c`.
- IVDR: `1.1`, `1.2`, `1.3` (tres guions de Regla 1), `2`, `2D` (excepció), `3a`–`3m`, `4a`, `4b`, `5`, `6`, `7`. Les disposicions d’implementació tenen prefix separat: `IR1.1`–`IR1.10`.

El motor contrasta el cribratge amb els fets detallats de les regles cobertes. Discrepàncies requereixen revisió. Les regles MDR fora de cobertura marcades aplicables també requereixen revisió. Les disposicions IVDR `IR` conserven una revisió documentada d’aplicabilitat; els efectes automàtics només s’implementen dins la cobertura declarada. La funció de calibrador/control i les combinacions complexes no s’autoritzen per marcar una fila `IR` com a revisada.

En la Regla 11, `11c` registra que no s’apliquen les funcions de decisió/monitoratge; la candidata residual I només es tanca si cap altra regla/candidata superior és aplicable i el cribratge és complet. Regla 13 es contrasta com a via residual. En IVDR, `4b` no elimina la possibilitat de residual Regla 6. Software exclusivament de control no rep classe residual pròpia.

## Dispositiu controlat i classificació prèvia

`dispositiu_controlat`: `unitat` (sis camps d’identificació), `regim`, `classe`, `revisio` (observació booleana). La revisió acredita identitat, classe documentada i relació funcional. Registre absent/desconegut bloqueja; règim incompatible o revisió negativa deriva.

`classe_previa`: els mateixos camps més `autor`, `data` i `regles` (llista no buida). La revisió ha d’acreditar la correspondència documental. Només es declara concordança després de completar el càlcul. Discrepància o objecte diferent requereix revisió. Una classe prèvia no omple fets absents.

## Sortides i versions

`estat`: `resolt`, `pendent_informacio`, `revisio_experta` o `no_aplicable`. `classe_proposada` només té valor en resolt. `classes_candidates` conserva conclusions parcials; la traça n’indica fets, font i apartat. `cribratge` conserva els descartaments i pendents. `preguntes_pendents` relaciona mancances amb preguntes.

El paquet de fonts, taules, formulari, contracte i política té un lock propi. El codi es versiona i la seva empremta consta en cada resultat; el lock documental no substitueix la revisió de canvis de codi. No hi ha cap ordre de regeneració automàtica del lock ni cap consulta normativa en temps d’execució.
