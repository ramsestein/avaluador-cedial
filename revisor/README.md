# Revisor CEDIAL

## Revisor de regles M19

`regles.html` és una pantalla local i independent per a la revisió jurídica o institucional del paquet M19. Mostra la traçabilitat de les deu regles, les condicions prospectives i la separació entre criteri intern i normativa de contrast. El registre de revisió es conserva al navegador i es pot exportar o importar com a JSON; no modifica el motor ni aprova les regles.

`regles-m00-m18.html` permet seleccionar els mòduls M00–M18. Carrega les taules de decisió o els criteris versionats que existeixen a `disseny/`; per als mòduls sense taula JSON de regles, ho indica explícitament i enllaça el seu README. Cada registre es desa localment i s'exporta per mòdul, sense modificar el motor.

Totes dues són eines locals de la branca de l’equip: s’obren des del repositori i el lloc no les publica (`portal/construeix.py`). La revisió de les regles publicada és `regles/`.

## Recuperació en recarregar

Després de carregar un JSON, el revisor conserva automàticament l’expedient i els canvis de revisió a `sessionStorage`. En refrescar la mateixa pestanya, recupera les dades, les evidències, el revisor, la data i les notes. Carregar un altre expedient substitueix l’esborrany d’aquesta pestanya. «Desa supervisió» continua permetent descarregar una còpia per reprendre la feina en una altra sessió.

Al lloc, a més, el pont desa la revisió en curs a la carpeta `revisio` de l’expedient (també la revisió comercial, que no té files de fets) i la recupera en tornar-hi.

## Documents com a evidències

Els fitxers declarats a `documents`, `annex_iii.documents` i `mes_informacio_software.documents` creen automàticament evidències amb IDs `E01`, `E02`, etc., sense col·lisions amb les ja existents. La referència és el títol del camp del formulari; per a `altres_documents` és el nom indicat pel sol·licitant. El localitzador inicial és el nom del fitxer i es pot precisar amb una pàgina o un apartat. Els IDs es conserven en reprendre la revisió i els eliminats no es reutilitzen.

Les evidències importades es mostren en targetes compactes de consulta: ID, referència i localitzador no editables, sense controls per adjuntar, substituir o eliminar documents. Si el JSON només inclou metadades, la targeta ho indica; si inclou el fitxer, es pot descarregar.

«Afegeix un document» permet al revisor crear evidències pròpies, editar-ne el títol i localitzador, adjuntar o substituir fitxers i eliminar aquestes evidències. Aquest origen es conserva en reprendre la revisió. El JSON complet desa els adjunts a `documents_evidencies`, indexats per ID, amb origen, camp declarat quan correspon i `fitxer.contingut_base64`.

Les entrades executables M04/M05/M06 mantenen `evidencies` amb els tres camps del contracte (`id`, `referencia`, `localitzador`); els adjunts es conserven al registre complet de supervisió.

## Ruta de software comercialitzat o codi obert

La càrrega del JSON de preparació activa aquesta ruta quan `identitat.tipus_software` és `software_comercialitzat_codi_obert`, la resposta «Software comercialitzat o codi obert» a «Quin tipus de software es vol avaluar?». També reconeix els valors anteriors `software_ja_comercialitzat` i `solucio_comercialitzada`, inclòs el camp antic `tipus_solucio`.

El revisor mostra les dades declarades, els contactes del fabricant, els agents econòmics i les metadades dels documents. Conserva també `annex_iii`, `mes_informacio_software` i qualsevol altre camp del JSON original en desar, exportar i reprendre la supervisió. Els documents del formulari són metadades dels fitxers; no contenen els PDF ni altres adjunts.

L’exportació identifica la ruta i reserva un espai propi per als nous inputs:

```json
{
  "ruta_revisio": {
    "id": "software_comercialitzat_codi_obert",
    "versio": "1.0"
  },
  "revisio_comercial": {
    "versio": "1.0",
    "cas": "annex_i",
    "entrades": {
      "validacio_declaracio_conformitat": {
        "versio": "1.1",
        "evidencia_id": "E01",
        "document_correspon_producte": "si",
        "criteris_contrast": [
          "producte",
          "fabricant",
          "classificacio_risc",
          "codi_emdn",
          "eudamed"
        ]
      },
      "validacio_certificat_ce_organisme_notificat": {
        "versio": "1.0",
        "evidencia_id": "E03",
        "document_correspon_producte": "si",
        "criteris_contrast": ["producte", "fabricant", "classe_risc"]
      },
      "validacio_instruccions_us": {
        "versio": "1.0",
        "evidencia_id": "E02",
        "document_correspon_producte": "si",
        "criteris_contrast": [
          "etiqueta_producte",
          "udi_di",
          "versio",
          "fabricant"
        ]
      },
      "informacio_eudamed_producte": {
        "versio": "1.0",
        "udi_di": "08437024838005",
        "font_url": "https://ec.europa.eu/tools/eudamed/…",
        "legislacio_aplicable": "mdr",
        "classe_risc": "",
        "codi_emdn": "Z120402",
        "estat": "pendent"
      }
    }
  }
}
```

La primera entrada definida és `validacio_declaracio_conformitat`. El revisor consulta la declaració i EUDAMED per contrastar el producte, el fabricant, la classificació de risc i el codi EMDN, però no ha de transcriure cadascun d’aquests valors. Només registra si el document carregat correspon al producte avaluat (`si`, `no` o `no_es_pot_determinar`). L’entrada conserva l’evidència, el revisor, la data, els criteris consultats i una còpia del context del producte contrastat. Si encara no s’ha informat la comprovació, l’entrada no es crea i la revisió continua `pendent`.

Al formulari de l’Annex I, `documents.declaracio_conformitat` correspon a la declaració UE de conformitat obligatòria. `documents.certificat_ce_organisme_notificat` és un fitxer separat en el formulari general. Quan s’aporta, el revisor el registra com a evidència independent i pot informar `validacio_certificat_ce_organisme_notificat`. M19 exigeix aquest certificat per a les classes MDR IIa, IIb i III, i IVDR B, C i D. Per a MDR I o IVDR A, el revisor ha de registrar a `validacio_avaluacio_conformitat_tercer_annex_i` si el procediment de conformitat requereix intervenció d’un tercer: si la resposta és `si`, el certificat és exigible; si és `no`, un certificat aportat es revisa igualment com qualsevol altra evidència. L’absència del certificat, per si sola, no acredita que no intervingui cap tercer.

`validacio_instruccions_us` aplica el mateix patró a les instruccions d’ús. El revisor localitza l’etiqueta del producte i comprova l’UDI-DI, la versió i el fabricant, sense transcriure’ls. Només registra si les instruccions carregades corresponen al producte avaluat i conserva la vinculació amb l’evidència corresponent.

`validacio_adequacio_us_hospitalari` és una comprovació independent. Registra si la finalitat prevista i el context d’ús declarat per a l’hospital estan alineats amb l’ús previst, l’entorn d’ús i la indicació mèdica descrits a les instruccions d’ús. Conserva el context hospitalari revisat i l’evidència de les instruccions utilitzada per contrastar-lo.

`validacio_classificacio_sense_organisme_notificat` apareix si la informació d’EUDAMED indica MDR classe I o IVDR classe A. El revisor comprova si la documentació del fabricant permet corroborar la classe que aquest declara; no assigna una classe nova. En MDR contrasta la regla 11 de l’annex VIII; en IVDR, l’annex VIII. L’entrada conserva la legislació, la classe i el resultat de la comprovació. Aquesta comprovació no substitueix la determinació independent sobre si el procediment exigeix intervenció de tercer.

`informacio_eudamed_producte` transcriu informació declarada pel fabricant al registre associat a l’UDI-DI: legislació (`mdr` o `ivdr`), classe de risc, Basic UDI-DI i el codi EMDN amb el seu descriptor. La classe de risc és categòrica i depèn de la legislació registrada: MDR ofereix I, IIa, IIb i III; IVDR ofereix A, B, C i D. El registre només és `complet` quan s’han informat els quatre valors.

La resta de preguntes i criteris d’aquesta ruta es definiran progressivament. Les entrades prèvies desconegudes es conserven. No es genera el cribratge M06 ni s’ofereixen les exportacions M04/M05/M06 dins d’aquesta ruta. Encara no és un contracte executable d’un nou motor determinista.

El pas «4. Fets revisats», després d’«Evidències», incorpora la validació dels documents presentats per a la ruta comercial. En les altres rutes, el mateix pas mostra la llista habitual de fets. El cas comercial segueix les respostes declarades a `identitat`: `annex_i` si `annex_i_ai_act` és `true`; `annex_iii` si l’Annex I no està declarat i `annex_iii_ai_act` és `true`; `altre` si l’Annex I i l’Annex III són `false`; `pendent` si encara falta determinar el cas. És una selecció del recorregut del formulari a partir de declaracions, no un resultat de classificació reguladora.

`revisio_comercial.cas` i les entrades documentals es conserven en el registre revisat i en la recuperació de sessió. Cada comprovació documental es vincula a l’evidència importada corresponent.

Al final de «4. Fets revisats», la ruta comercial inclou l’entrada obligatòria M19 `revisio_comercial.actors_ia` versió `2.2`. El revisor pot afegir i eliminar actors i seleccionar els rols de la Llei d’IA: `proveidor`, `desplegador`, `representant_autoritzat`, `importador`, `distribuidor` i `fabricant`. Per a alt risc, M19 conserva exactament un `proveidor` i el desplegador `Consorci Hospital Clínic de Barcelona`, amb l’identificador temporal `Q0802070C`, l’enllaç temporal `https://www.clinicbarcelona.org/` i els quatre camps complets: identificador, enllaç URL, nom i rol. En Annex I incorpora el fabricant com a `proveidor` a partir de `agents_economics` i traspassa la resta d’agents econòmics amb el rol AI Act corresponent; en Annex III incorpora tots els agents de `annex_iii.agents_economics`, els del bloc general i els que el revisor completa a la declaració comercial. En completar un agent en aquest darrer bloc, s’afegeix immediatament a M19 amb identificador, enllaç i rol; la clau composta d’aquests tres camps evita crear-ne un duplicat. Els noms dels agents importats queden buits i els ha d’emplenar el revisor a partir del registre oficial. Si el revisor elimina els rols obligatoris, deixa més d’un proveïdor o desplegador, o selecciona un rol no admès en un cas d’alt risc, M19 el deriva a subsanació o revisió manual segons el cas. Aquest identificador i enllaç s’han de substituir per les dades oficials quan s’implementi i estigui disponible el registre corresponent de la Llei d’IA. Aquesta entrada no forma part de l’inventari M04, però M19 la valida per a alt risc i n’incorpora nom, identificador i rol al dictamen favorable.

La targeta independent «Classificació reguladora d’IA» conserva el fet revisat a `revisio_comercial.entrades.classificacio_via_reguladora_ia`. Registra una conclusió final a `classificacio`: alt risc Annex I, alt risc Annex III, baix risc per exclusió del proveïdor a Annex III, baix risc MDR/IVDR classe I/A o baix risc general. Per a MDR I o IVDR A, només admet «alt risc Annex I» si `validacio_avaluacio_conformitat_tercer_annex_i` confirma la intervenció de tercer, i només admet «baix risc MDR/IVDR classe I/A» si la descarta. `via` i `via_declarada` conserven la branca del recorregut declarat per deixar-ne la traça. Una conclusió incompatible amb els fets revisats deriva M19 a revisió manual; no substitueix `revisio_comercial.cas`, que continua reflectint el recorregut declarat al formulari.

Quan l’encaix formal a l’Annex III és `si`, el revisor pregunta si el proveïdor comercialitza el sistema com a d’alt risc i desa el resultat directament a `validacio_exclusio_annex_iii.proveidor_comercialitza_alt_risc`. Només `no` permet la classificació de baix risc per exclusió del proveïdor. El revisor i el motor accepten només aquest esquema vigent.

Quan el sol·licitant declara que el programari queda fora del MDR i de l’IVDR, el revisor demana que se’n contrasti la justificació documental, tant per a Annex III com per a baix risc. M19 necessita una resposta favorable a `validacio_exclusio_mdr_ivdr.exclusio_justificada`.

Comprovació de càrrega, guardat, exportació, represa i canvi de ruta: `node tests/test_revisor_comercial.cjs`, que la bateria executa des de `tests/test_revisor_comercial.py` sense canviar-la (en comprova l’empremta).

## Entrades del motor

«Exporta entrada del motor M05» exporta l’entrada encara que hi hagi fets pendents: els fets verificats sense tota la traçabilitat passen a «declarat», el motor conserva els pendents i la pàgina n’enumera la llista. La llista segueix la ruta que llegeix el motor: els fets del dispositiu només hi són quan la unitat en té. «Avalua M05» del lloc avalua aquesta mateixa entrada (`exportableM05` del contracte); el que el revisor no exporta, com una evidència inexistent, el lloc no ho avalua.

La unitat revisada porta també el tipus de software i el títol del projecte, que són de l’expedient: les entrades M04, M05 i M06 només en porten els sis camps que admet el motor (`id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`). La data d’avaluació de M05 és la de la revisió o, en una entrada M05 carregada, la seva, i mai precedeix una revisió verificada.

## Referències i enllaços

El lloc és autocontingut: les cites al Reglament (UE) 2024/1689, a l’AI Act Service Desk i a l’AEMPS porten a «6. Referències normatives citades», al final de la pàgina, i el text s’ha de consultar a la font oficial. Les adreces que declara el sol·licitant (EUDAMED, plataforma de registre, web del producte) es mostren com a text, per copiar-les i contrastar-les.

## Actors i rols a partir de Q02

Q02 conserva el text del peticionari i ofereix un editor per identificar actors (ID, nom, entitat jurídica, país i activitats) i assignar rols per règim amb desplegables. Cada actor i cada rol tenen estat, evidències i justificació propis. Les metadades globals de revisor/data s’apliquen a les files editades. Si no s’informa una nova revisió global, les metadades de les files importades es conserven.

Utilitza «Exporta actors i rols per a M04» per obtenir `M04-1.0` executable. L’exportació completa conserva Q02 i totes les declaracions; l’exportació M05 només inclou els fets que reconeix el seu contracte. Un inventari incomplet pot quedar pendent i es pot guardar com a supervisió. Els rols verificats exigeixen evidència existent i justificació; no s’atribueixen automàticament a partir del text.

El catàleg legal és `disseny/M04-actors-rols/criteris-rols.json`; `criteris-rols.js` és la còpia per obrir el revisor sense servidor. Les proves comproven que coincideixen. Consulta [criteris i traspassos M04](../disseny/M04-actors-rols/README.md) i [registre de fonts](../referencies/04_notes/verificacio-m04-2026-10-04.md).

Eina de supervisió humana universal. Sola, s’obre amb `index.html` directament al navegador; no necessita servidor ni xarxa.

A l’aplicació construïda (`python portal/construeix.py`), la pàgina rep a més un tauler «Avaluació en aquest navegador»: avalua les entrades de M04, M05 i M06 sense exportar-les i munta M06 amb el M05 acabat d’avaluar. Les construeix amb les mateixes funcions i comprovacions que els botons d’exportació descrits aquí; vegeu [motor/README.md](../motor/README.md).

## Flux

1. Carrega el JSON exportat per `formulari/index.html`.
2. Revisa les declaracions davant dels documents de l'expedient.
3. Registra les evidències, l'estat de cada fet i la justificació.
4. Desa el `registre-supervisio.json` per conservar la traça amb «Desa supervisió». A l’aplicació servida amb les carpetes de l’expedient, «Desa supervisió» desa la revisió a la carpeta `revisio/` del servidor, i el fitxer es baixa amb «Exporta el registre de supervisió».
5. Exporta tots els fets revisats a `*-entrada-revisada.json`. L’exportació conserva les declaracions originals i comprova tipus, estats, referències d’evidència i metadades dels fets verificats, incloses les files del cribratge.
6. Per a M05, utilitza el botó separat «Exporta entrada del motor M05» i executa-la amb el motor.
7. Per a M06, a «Entrada M06 a partir de M05» tria l’entrada M05 que has executat i el `resultat.json` que el motor n’ha escrit, indica l’expedient i prem «Munta l’entrada M06». Revisa els fets de M06 —i, si escau, omple els camps del dispositiu controlat (M06-Q03) i de la classificació anterior (M06-Q37)— i utilitza «Exporta entrada del motor M06».

## Antecedents: de M05 a M06

L’entrada de M06 incorpora l’entrada M05 (`entrada_m05`) i l’empremta del seu resultat (`resultat_m05_sha256`). El revisor no les demana escrites: les obté dels dos fitxers de l’execució. Abans de muntar l’entrada comprova que el resultat és de M05 i que correspon a l’entrada carregada (`reproduccio.entrada_sha256`); si no, el rebutja amb un missatge i la sessió no canvia. Els dos fitxers es poden triar en qualsevol ordre, i com a entrada serveix tant el fitxer exportat com la còpia `entrada.json` de la carpeta de sortida.

`antecedents.js` calcula l’empremta com `motor_cedial.m05.digest`: SHA-256 del JSON canònic (claus ordenades, sense espais, text no ASCII sense escapar, nombres escrits com ho fa Python). Les proves el comparen amb Python sobre tots els exemples i sortides. No executa el motor: quan M06 s’executa, el motor torna a calcular M05 i rebutja una empremta que no sigui la seva. La taula d’antecedents i les funcions de comprovació serveixen per a tots els mòduls que n’incorporen (M07, M09–M13, M15 i M16), però la pàgina només munta l’entrada de M06.

Si la sessió carregada és de la mateixa unitat, se’n conserven les declaracions i les revisions; si no, se substitueix per una sessió amb els fets de M06. La comparació d’identitat de M06-Q01 («coincident» o «discrepància») s’exporta com el fet `mateixa_unitat`; sense aquesta fila —per exemple, en carregar directament una entrada `M06-2.0`— es fa servir el fet `mateixa_unitat` tal com consta al fitxer. L’entrada M05 incorporada és la que es va executar: un canvi posterior als fets de M05 exigeix tornar a exportar M05, executar-la i muntar M06 de nou.

## Objectes opcionals de M06

`objectes-m06.js` dibuixa amb camps els dos objectes opcionals de l’entrada M06, que abans s’havien d’escriure com a JSON: `dispositiu_controlat` (M06-Q03) i `classe_previa` (M06-Q37). Els camps són els de `motor_cedial/contracte-m06.md`: la identitat de la unitat (`id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`), el règim (`MDR`), la classe (`I`, `IIa`, `IIb`, `III`) i, per a la classificació anterior, `autor`, `data` i `regles` (una per línia). La fila es revisa com qualsevol altre fet: el seu estat, les evidències i la justificació s’exporten com l’observació `revisio` de l’objecte, amb la resposta (Sí o No) a la pregunta de si la documentació l’acredita; el revisor i la data són els de la capçalera.

- Amb tots els camps buits, l’objecte no s’exporta. «Buida tots els camps» també torna la fila a `desconegut`.
- Un objecte a mig omplir es conserva al registre encara que la fila sigui `desconegut`, però «Exporta entrada del motor M06» el rebutja i diu què hi falta: el motor no admet objectes incomplets.
- La identitat de `classe_previa` ha de coincidir exactament amb la de la unitat avaluada, o el motor la tracta com a no comparable; «Copia la identitat de la unitat avaluada» la transcriu.
- En carregar una entrada `M06-2.0` o un registre que ja porta aquests objectes, es mostren en els camps i l’observació que portaven passa a ser la revisió de la fila. Sense tocar-los, es tornen a exportar iguals.
- Res no es descarta en silenci: un valor fora de les llistes es mostra marcat com a no admès, els camps que el contracte no defineix es conserven amb un avís fins que es marca «Treu-los», i un valor antic sense estructura queda visible fins que s’omplen o es buiden els camps.

La interfície detecta `fets`, `respostes` i `preguntes_pendents`. El registre complet és una base de fets revisats, no una entrada executable universal: les dependències dels mòduls posteriors a M06 s’han de completar segons el contracte corresponent. Els valors declarats poden quedar pendents; només els verificats acrediten una revisió completa. Els textos de context i les justificacions són descriptius; els altres objectes i inventaris requereixen JSON del tipus corresponent, tret dels actors i rols de Q02 i d’aquests dos objectes de M06, que tenen camps propis. La validació del revisor comprova el tipus general; la forma interna exacta dels objectes la valida cada motor.
