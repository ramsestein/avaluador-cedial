# Entrada executable M06 — esquema M06-2.0

Versió 0.2.0. Prototip no aprovat. Aquest contracte cobreix exclusivament la classificació MDR de software.

## Execució

`python3 -m motor_cedial exemples/M06/diagnostic-III.json --modul M06 --sortida sortides/M06/nova-prova`

La sortida ha de ser una carpeta nova. Es conserven entrada, resultat JSON i informe llegible. El resultat incorpora el resultat M05 recalculat i la seva empremta.

## Camps arrel

Obligatoris: `schema_version` = `M06-2.0`, `expedient` (identificador aportat), `data_avaluacio` ISO, `unitat`, `entrada_m05`, `resultat_m05_sha256`, `evidencies`, `fets` i `cribratge`. Opcionals: `dispositiu_controlat`, `classe_previa`. Altres camps es rebutgen.

`unitat` conserva els sis camps M05: `id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`. La coincidència amb M05 ha de ser exacta i el fet `mateixa_unitat` ha d’estar verificat. La data M06 no pot precedir M05.

`entrada_m05` conté l’entrada original completa. El motor la torna a avaluar. `resultat_m05_sha256` és `motor_cedial.m05.digest(resultat_m05)`, sobre el JSON canònic definit per M05. Una empremta inventada o desactualitzada provoca error d’entrada; no s’accepta un resultat M05 editable com a prova autònoma. L’empremta identifica contingut, no autentica documents.

## Fets i evidències

Cada fet és una observació amb `valor`, `estat`, `evidencies`, `revisor`, `data_revisio`, `justificacio`. Estats: `verificat`, `declarat`, `desconegut`, `contradictori`. En desconegut, valor nul. En verificat, valor, almenys una evidència existent i les tres metadades de revisió són obligatoris. La data de revisió no pot ser posterior a l’avaluació. Un fet absent és desconegut; un declarat no es fa servir com a verificat.

Les evidències tenen `id`, `referencia`, `localitzador`, tots obligatoris. No s’envia ni s’obre el document referenciat durant l’avaluació.

Booleans MDR: `decisio_diagnostic_terapia`, `impacte_mort_irreversible`, `impacte_greu_cirurgia`, `monitoratge_fisiologic`, `monitoratge_vital_perill_immediat`, `contracepcio`, `bucle_tancat`.

Altres fets:

- `mateixa_unitat`: booleà revisat sobre identitat, versió i finalitat.
- `relacio`: `independent`, `nomes_control`, `control_i_finalitat_propia`, `accessori`.
La pregunta, l’evidència i la font de cada criteri continuen al formulari M06. La classificació no s’infereix de text lliure.

## Cribratge explícit

`cribratge` conté únicament la matriu `MDR`. Cada clau de regla conté una observació amb `valor` igual a `aplicable` o `no_aplicable`. Les observacions derivades porten `estat=derivat`, `origen`, `derivacio` i justificació; no poden portar evidència ni metadades de verificació humana. Les excepcions revisades manualment utilitzen les metadades de verificació habituals. Un pendent s’expressa amb estat desconegut i valor nul; contradiccions amb estat contradictori. Es rebutgen claus no reconegudes; els camps absents bloquegen el tancament.

- MDR: claus `1`–`22`, substituint `11` per `11a`, `11b`, `11c`.

Q12 és una traça interna del revisor/motor, no una declaració del peticionari. Es mostra en 22 grups; internament el motor valida 24 claus perquè la Regla 11 conserva tres branques. L’aplicació deriva les exclusions d’abast i les regles 11a/b/c, 13, 15 i 22. Una excepció manual conserva valor, estat, evidència i justificació; l’exportació les trasllada a `cribratge.MDR`. L’exportació parteix d’una entrada M06 que ja conté `entrada_m05` i `resultat_m05_sha256`; el motor recalcula M05 i valida l’empremta. La política i els seus límits consten a [P-M06-003](../disseny/decisions/P-M06-003-cribratge-derivat.md).

El motor contrasta el cribratge amb els fets detallats de les regles cobertes. Discrepàncies requereixen revisió. Les regles MDR fora de cobertura marcades aplicables també requereixen revisió.

En la Regla 11, `11c` registra que no s’apliquen les funcions de decisió/monitoratge; la candidata residual I només es tanca si cap altra regla/candidata superior és aplicable i el cribratge és complet. Regla 13 es contrasta com a via residual. Software exclusivament de control no rep classe residual pròpia.

## Dispositiu controlat i classificació prèvia

`dispositiu_controlat`: `unitat` (sis camps d’identificació), `regim`, `classe`, `revisio` (observació booleana). La revisió acredita identitat, classe documentada i relació funcional. Registre absent/desconegut bloqueja; règim incompatible o revisió negativa deriva.

`classe_previa`: els mateixos camps més `autor`, `data` i `regles` (llista no buida). La revisió ha d’acreditar la correspondència documental. Només es declara concordança després de completar el càlcul. Discrepància o objecte diferent requereix revisió. Una classe prèvia no omple fets absents.

## Sortides i versions

`estat`: `resolt`, `pendent_informacio`, `revisio_experta` o `no_aplicable`. `classe_proposada` només té valor en resolt. `classes_candidates` conserva conclusions parcials; la traça n’indica fets, font i apartat. `cribratge` conserva els descartaments i pendents. `preguntes_pendents` relaciona mancances amb preguntes.

El paquet de fonts, taules, formulari, contracte i política té un lock propi. El codi es versiona i la seva empremta consta en cada resultat; el lock documental no substitueix la revisió de canvis de codi. No hi ha cap ordre de regeneració automàtica del lock ni cap consulta normativa en temps d’execució.
