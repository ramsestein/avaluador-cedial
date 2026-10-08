# M06 — Contracte i ordre de càlcul proposats

Versió 0.2.0. Aquest disseny s'ha concretat al [contracte executable](../../motor_cedial/contracte-m06.md) i a P-M06-002. La cobertura activa és exclusivament MDR. Els JSON de taules i formulari descriuen decisions i preguntes; no són per si sols un llenguatge executable.

## Entrada

Cada avaluació ha de conservar identificador d’expedient, data explícita, unitat/producte, versió, finalitat prevista i empremta del resultat M05 utilitzat. El resultat M05 ha d’incloure qualificació, règim i estat. No acceptar un règim introduït manualment com si fos una conclusió verificada de M05.

Per a cada fet: `valor`, `estat` (`declarat`, `verificat`, `desconegut`, `contradictori`), `evidencies`, `revisor`, `data_revisio` i `justificacio`. Els estats de coneixement es mantenen separats del valor booleà. Les identitats i els documents no queden autenticats només per introduir-los en un JSON. El cribratge Q12 és derivat: cada fila porta `estat=derivat`, `origen` i `derivacio`; no equival a revisió humana. Les excepcions manuals requereixen la traçabilitat ordinària de revisió.

Els camps de classificació figuren al [formulari estructurat](formulari.json). Les respostes «sí/no» passen a booleans únicament després de revisió. Les explicacions no es converteixen automàticament en fets jurídics. La matriu de cribratge conserva un registre per regla/subregla, inclosos els descartats amb justificació i evidència.

Una classe prèvia conté règim, classe, regles, autor, data, document i correspondència amb la unitat avaluada. «Marcatge CE», «té supervisió humana» o «és un pilot» no són valors de classe.

## Seqüència

1. Validar estructura, enums, dates, referències documentals i versió del paquet. Els errors de format són errors d’entrada, no classificacions.
2. Comprovar continuïtat amb M05. Un canvi d’objecte torna a qualificació; un resultat no resolt impedeix tancar M06; fora de l’abast MDR dona `no_aplicable`.
3. Delimitar relació amb dispositius. Diferenciar connexió, accessori i control/influència. No deduir control del fet de compartir dades.
4. Avaluar totes les condicions pertinents, sense aturar-se a la primera coincidència. Conservar classes candidates, regles activades, fets i evidències.
5. Recollir desconeguts i contradiccions; comprovar dependències: impactes D02/D03 requereixen D01 i D05 requereix D04. Una resposta positiva incompatible amb la premissa provoca revisió, no s’ignora.
6. Generar el cribratge Q12: derivar les exclusions definides per l’abast de software, així com les regles 11a/b/c, 13, 15 i 22 a partir dels fets revisats. Les excepcions fora de cobertura deriven a revisió experta; les omissions documentals queden pendents. Un revisor que proposa una classe per una regla no implementada no es converteix en una sortida automàtica aprovada. Vegeu [P-M06-003](../decisions/P-M06-003-cribratge-derivat.md).
7. Agregar el màxim de candidates MDR, aplicant també el mínim per control quan correspon. La Regla 11 residual I només s’avalua després de descartaments explícits; una llista buida mai activa el residual per si sola.
8. Comparar amb la classe prèvia del mateix objecte. En aquesta versió es recalcula encara que coincideixi. Si difereix, conservar les dues classes i obrir revisió; no sobreescriure la declaració del fabricant.
9. Emetre proposta amb estat, traça i preguntes pendents. Una classificació candidata màxima no resol per si sola contradiccions, cobertura ni evidència insuficient.

## Precedència d’estats

Un error de dades impedeix executar. Dins d’una entrada vàlida, les contradiccions o qüestions interpretatives materials prevalen com a `revisio_experta`; després, la manca de fets necessaris com a `pendent_informacio`. `no_aplicable` exigeix exclusió resolta per M05. `resolt` exigeix classe, cobertura completa i evidències revisades. Una contradicció sobre la qualificació d’origen torna a M05, fins i tot si una altra dada diu «no aplicable».

`classe_proposada` és nul·la en pendent o revisió. `classes_candidates` pot conservar conclusions parcials; mai es presenta com una classe definitiva. Les mancances no materials a la branca avaluada no bloquegen el resultat; el futur codi n’ha d’explicitar les dependències.

## Sortida

| Camp | Contingut |
|---|---|
| `modul`, `versio`, `mode` | M06, versió del paquet i `prototip_no_aprovat` |
| `habilitat_per_dictamens` | Sempre `false` en el prototip |
| `unitat`, `regim`, `resultat_m05_sha256` | Objecte i procedència de qualificació |
| `estat`, `classe_proposada` | Estat i classe o nul |
| `classes_candidates` | Classe, regla, fet i font de cada candidata |
| `classe_previa`, `comparacio_previa` | Declaració aportada i concordança/discrepància |
| `regles_aplicades`, `regles_descartades`, `regles_pendents` | Traça del cribratge complet |
| `fets_utilitzats`, `evidencies`, `preguntes_pendents` | Explicació reconstruïble |
| `versions_i_empremtes` | Entrada, motor, regles i fonts utilitzades |
| `limits`, `seguent_modul` | Abast real i traspàs a M07/M14, amb pendents |

## Exemple de lectura

Un software que aporta informació per decidir tractament activa IIa. Si les decisions poden causar deteriorament irreversible, afegeix III. Amb totes les altres regles revisades, el màxim és III. Si l’impacte és desconegut, es conserva la candidata IIa però la classe proposada queda pendent. Aquest exemple descriu les hipòtesis d’una prova, no classifica cap producte real.
