# Motor CEDIAL — M00–M19

**Prototip local per revisar les regles. No emet dictàmens aprovats.**

El motor rep fets revisats en JSON, aplica les decisions de qualificació MDR per a software i retorna resultat, preguntes pendents i traça amb fonts. Funciona amb Python 3.9 o posterior i només la biblioteca estàndard; no necessita xarxa, compte ni model d’IA.

## Context M00

M00 crea un instantani de l’expedient i de les empremtes dels paquets M05–M13. Serveix per conservar amb quines versions es va fer una avaluació; no interpreta normativa.

```sh
python3 -m motor_cedial exemples/M00/context-sintetic.json --modul M00 --sortida sortides/M00/nova-prova
```

- [Contracte M00](contracte-m00.md), [paquet M00](paquet-m00.lock.json) i [disseny M00](../disseny/M00-context/README.md).

## Preparació M01

M01 comprova que l’expedient té una unitat, fase, sol·licitant, responsables, declaració de conflictes i derivacions inicials. El resultat és una preparació tècnica; l’admissió institucional continua al circuit CEDIAL.

- [Contracte M01](contracte-m01.md), [paquet M01](paquet-m01.lock.json) i [disseny M01](../disseny/M01-admissio/README.md).

## Validació M02

M02 valida una entrada genèrica de fets i evidències abans de passar-la als mòduls reguladors. Informa de fets verificats, mancances i contradiccions, sense interpretar-ne el significat jurídic.

- [Contracte M02](contracte-m02.md), [paquet M02](paquet-m02.lock.json) i [disseny M02](../disseny/M02-fets/README.md).

## Revisió M03

M03 compara una classificació prèvia amb la unitat actual i només marca com a potencialment reutilitzables les dimensions amb identitat, context, règim, emissor i canvis materials revisats.

- [Contracte M03](contracte-m03.md), [paquet M03](paquet-m03.lock.json) i [disseny M03](../disseny/M03-classificacions-previes/README.md).

## Inventari M04

M04 registra actors, activitats i rols declarats per MDR o AI Act. Només marca un rol com a revisat quan l’actor i la relació tenen evidències i revisió completes; no atribueix rols jurídics ni obligacions.

- [Contracte M04](contracte-m04.md), [paquet M04](paquet-m04.lock.json) i [disseny M04](../disseny/M04-actors-rols/README.md).

## Provar un exemple

Des de l’arrel del projecte:

```sh
python3 -m motor_cedial exemples/M05/diagnostic-sintetic.json --sortida sortides/M05/nova-prova
```

La carpeta de sortida ha de ser nova. S’hi guarden `entrada.json`, `resultat.json` i `informe.md`. Si ja existeix, el programa s’atura sense sobreescriure-la. Cap ordre activa aprovació o ús en producció.

Exemples disponibles:

- [Diagnòstic sintètic](../exemples/M05/diagnostic-sintetic.json): MDSW amb règim MDR segons les hipòtesis de prova.
- [Recerca contradictòria](../exemples/M05/recerca-contradictoria.json): requereix revisió experta.
- [Plantilla sense fets validats](../exemples/M05/plantilla-pendent.json): retorna pendent; no està emplenada ni aprovada.

## Entrades i sortides

- [Contracte d’entrada](contracte-entrada.md): camps, tipus, evidències i correspondència amb el formulari.
- El [formulari HTML local](../formulari/README.md) recull les preguntes M05–M13 com a declaracions. Un revisor les ha de traduir a fets verificats; el programa no infereix criteris jurídics del text lliure.
- La sortida separa estat, qualificació i règim, amb la traça activada i els fets consultats. Les regles no activades no es presenten com si haguessin estat descartades jurídicament.
- Les signatures SHA-256 identifiquen contingut, no signen ni autentiquen un dictamen.

## Proves

```sh
python3 -m unittest discover -s tests -v
```

La bateria executa els casos sintètics MDR i les salvaguardes addicionals. També executa tots els exemples de `exemples/` i comprova que `sortides/` coincideix amb el motor actual. Les empremtes dels resultats inclouen l’empremta del codi del motor; si un canvi les altera, `python tests/actualitza_exemples.py` les recalcula i regenera les sortides. Una diferència fora de les empremtes és un canvi de resultat: l’script diu en quins camps és, no escriu res i acaba amb error. Per acceptar-lo cal repetir l’ordre amb `--accepta-canvis`, i revisar el diff abans de confirmar-lo. La integració contínua ([`.github/workflows/tests.yml`](../.github/workflows/tests.yml)) executa aquesta bateria a Linux i Windows amb Python 3.9 i 3.12 a cada pull request i a cada canvi de `main`. Vegeu el [registre de verificació tècnica](../disseny/M05-qualificacio-mdr-ivdr/verificacio-tecnica.md).

## Disseny i manteniment

- [M05 documental](../disseny/M05-qualificacio-mdr-ivdr/README.md).
- [P-M05-001: decisions de la implementació](../disseny/decisions/P-M05-001-prototip.md).
- [Paquet de versions fixades](paquet-m05.lock.json).

El lock és una empremta dels documents i les regles que utilitza aquesta versió. Si un fitxer canvia, el motor s’atura perquè el paquet ja no coincideix amb el que s’havia fixat. Cal revisar què ha canviat i si afecta els resultats, adaptar les regles i les proves quan correspongui i crear una nova versió documentada. Canviar només l’empremta faria desaparèixer l’avís sense haver comprovat el canvi. L’aprovació institucional de la versió és un pas separat; l’empremta no l’acredita. El motor no busca ni incorpora normativa nova automàticament.

La primera versió recalcula els casos amb qualificació prèvia; el camí curt de reutilització queda pendent. Els casos especials, exclusions i combinacions complexes s’encaminen a revisió experta. M14–M18 aporten les portes de governança i seguiment, però continuen sense aprovació institucional.

## Classificació M06

La [classificació M06](../disseny/M06-classificacio-mdr-ivdr/README.md) ja és executable. Recalcula la qualificació M05, comprova identitat i empremta, aplica la classificació MDR i contrasta la classe prèvia si s’aporta. Una entrada incompleta conserva les candidates i deixa la classe proposada pendent.

```sh
python3 -m motor_cedial exemples/M06/diagnostic-III.json --modul M06 --sortida sortides/M06/prova-nova
```

- [Contracte d’entrada M06](contracte-m06.md).
- [Exemples sintètics](../exemples/M06/README.md).
- [Verificació tècnica](../disseny/M06-classificacio-mdr-ivdr/verificacio-tecnica.md): casos M06 MDR i comprovacions addicionals.
- [Paquet documental M06](paquet-m06.lock.json), independent del lock M05.

Les funcions Python `motor_cedial.m05.evaluate` i `motor_cedial.m06.evaluate` retornen resultats reproduïbles sense escriure fitxers. L’ordre de terminal conserva els artefactes en una carpeta nova.
## Via reguladora M07

M07 encadena la qualificació i classificació amb la determinació de via i necessitat d’organisme notificat. [Contracte](contracte-m07.md), [disseny](../disseny/M07-via-reguladora/README.md) i [exemples](../exemples/M07/README.md).

`python3 -m motor_cedial exemples/M07/ordinaria-IIa.json --modul M07 --sortida sortides/M07/nova-prova`

El paquet M07 és independent i fixa l’antecedent M06. Prototip no aprovat; no determina encara totes les obligacions ni risc AI Act.

## Sistema d’IA i models M08

M08 qualifica si una unitat concreta és un sistema d’IA i deixa traça dels models que hi intervenen. Funciona sense dependre de M05–M07, perquè la qualificació de producte sanitari i la definició de sistema d’IA són qüestions separades. No decideix encara l’àmbit de l’AI Act, el nivell de risc, GPAI, transparència o obligacions.

```sh
python3 -m motor_cedial exemples/M08/sistema-ia-ml.json --modul M08 --sortida sortides/M08/prova-nova
```

- [Contracte d’entrada M08](contracte-m08.md).
- [Disseny i casos de frontera](../disseny/M08-sistema-ia/README.md).
- [Exemple sintètic M08](../exemples/M08/README.md).
- [Paquet documental M08](paquet-m08.lock.json), que fixa les taules, contracte, decisió, fonts verificades i guia local utilitzada.

La funció `motor_cedial.m08.evaluate` retorna un resultat reproduïble sense escriure fitxers. Les tècniques de frontera i les contradiccions es deriven a revisió experta; una manca d’informació no es converteix en una conclusió de no-IA.

## Àmbit de l’AI Act M09

M09 recalcula M08 i avalua si la unitat té connexió amb la Unió o si una exclusió concreta de l’article 2 està acreditada. Una exclusió de recerca, finalitat militar/defensa/seguretat, cooperació internacional o ús personal sempre es limita a l’activitat o actor verificat. Les proves en condicions reals i els usos mixtos es deriven a revisió experta.

- [Contracte d’entrada M09](contracte-m09.md).
- [Disseny M09](../disseny/M09-ambit-ai-act/README.md).
- [Paquet documental M09](paquet-m09.lock.json), independent i amb l’antecedent M08 fixat.

M09 no decideix prohibicions, alt risc, GPAI, rols ni obligacions; aquests resultats corresponen a M10–M14.

## Prohibicions i alt risc M10–M12

M10 criba indicis de les pràctiques prohibides de l’article 5 i només els deriva a revisió: no confirma infraccions. M11 resol la via estreta de producte de l’article 6(1) quan M07, M09 i M10 formen una cadena coherent. M12 resol un cas de l’annex III o deriva la possible exclusió de l’article 6(3) a revisió experta; no la tanca automàticament.

- [Contracte M10](contracte-m10.md), [paquet M10](paquet-m10.lock.json) i [disseny M10](../disseny/M10-prohibicions-ai-act/README.md).
- [Contracte M11](contracte-m11.md), [paquet M11](paquet-m11.lock.json) i [disseny M11](../disseny/M11-alt-risc-producte/README.md).
- [Contracte M12](contracte-m12.md), [paquet M12](paquet-m12.lock.json) i [disseny M12](../disseny/M12-alt-risc-cas-us/README.md).

La seva execució també és local, sense xarxa. Tots tres continuen sent prototips no aprovats i no determinen obligacions ni emeten dictàmens CEDIAL.

## Transparència i GPAI M13

M13 fixa M08, M09 i M10 i retorna disparadors de revisió per a l’article 50 i possibles models GPAI. No identifica per si sol el proveïdor, el desplegador, les excepcions, les obligacions o el risc sistèmic.

- [Contracte M13](contracte-m13.md), [paquet M13](paquet-m13.lock.json) i [disseny M13](../disseny/M13-transparencia-gpai/README.md).

## Obligacions M14

M14 és una porta segura per compondre obligacions a partir d’un paquet normatiu identificat i aprovat. Un paquet només compta com a aprovat si figura al registre `paquets_aprovats` del paquet M14 bloquejat; declarar-lo aprovat a l’entrada no basta. En aquesta versió (0.2.0) no hi ha regles ni paquets aprovats: retorna sempre `pendent_informacio` i no interpreta una matriu buida com absència d’obligacions.

- [Contracte M14](contracte-m14.md), [paquet M14](paquet-m14.lock.json) i [disseny M14](../disseny/M14-obligacions/README.md).

## Evidències, proposta i validació M15–M17

M15 recalcula M14 amb la seva empremta i comprova la cobertura documental de cada obligació de la matriu M14; no accepta obligacions escrites a l’entrada. M16 recalcula M15 de la mateixa manera i pot preparar una proposta només quan M15 és conforme i la política i la plantilla figuren com a aprovades al paquet M16 bloquejat; la seva conclusió continua sent `valoracio_pendent`. M17 només registra una decisió que ja ha adoptat el CEDIAL i no la pot generar.

- [Contracte M15](contracte-m15.md), [paquet M15](paquet-m15.lock.json) i [disseny M15](../disseny/M15-evidencies/README.md).
- [Contracte M16](contracte-m16.md), [paquet M16](paquet-m16.lock.json) i [disseny M16](../disseny/M16-proposta-dictamen/README.md).
- [Contracte M17](contracte-m17.md), [paquet M17](paquet-m17.lock.json) i [disseny M17](../disseny/M17-validacio/README.md).

## Seguiment M18

M18 obre tasques quan hi ha condicions obertes, incidents, canvis o fonts noves. No recalcula classificacions ni actualitza normativa: qualsevol canvi requereix revisió, adaptació, nou versionat i aprovació del paquet corresponent.

- [Contracte M18](contracte-m18.md), [paquet M18](paquet-m18.lock.json) i [disseny M18](../disseny/M18-seguiment/README.md).

## M19 — software comercial amb IA

M19 1.0.13 és la via comercial amb IA que confirma fets revisats per a Annex I, Annex III o baix risc. No torna a executar M08 i tracta l’hospital com a responsable del desplegament. Conserva la via declarada per traçabilitat, però registra una classificació final explícita: alt risc Annex I, alt risc Annex III, baix risc per exclusió del proveïdor a Annex III, baix risc MDR/IVDR classe I/A o baix risc general. Per a Annex III i baix risc, quan el sol·licitant declara que el programari queda fora de l’àmbit del MDR i de l’IVDR, cal contrastar-ne la justificació a `validacio_exclusio_mdr_ivdr`. Per a alt risc exigeix l’esquema M19 vigent d’actors de la Llei d’IA: exactament un proveïdor i el Consorci Hospital Clínic de Barcelona com a desplegador organisme públic, i admet també representant autoritzat, importador, distribuïdor i fabricant, amb nom, identificador, URL i rol complets. El nom dels agents importats l’ha de confirmar el revisor al registre oficial. El resultat favorable prepara directament `dictamen.md` o, per a una consulta inicial, `orientacio.md`; la firma interna és un pas posterior propi de M19, independent de M16/M17.

```sh
python -m motor_cedial exemples/M19/annex-i-mdr-iia-alt-risc.json --modul M19 --sortida sortides/local/M19-annex-i
```

En Annex I contrasta documentació, EUDAMED, legislació, classe i, quan correspongui, el certificat de l’organisme notificat. Per a MDR I o IVDR A, el revisor també confirma si el procediment de conformitat requereix intervenció de tercer: amb intervenció és alt risc Annex I; sense intervenció corroborada és baix risc de classe I/A. Annex III registra alt risc Annex III. Baix risc exigeix justificar l’exclusió de MDR/IVDR i confirmar que no encaixa formalment a l’Annex III o, si hi encaixa, que `proveidor_comercialitza_alt_risc` és `no`; aquest segon supòsit registra baix risc d’Annex III exclòs pel proveïdor.

Els estats són `dictamen_favorable`, `dictamen_favorable_condicionado`, `orientacion_favorable`, `pendiente_subsanacion`, `revision_manual` i `fuera_de_ambito`. Un resultat indeterminat preval sobre qualsevol subsanació automàtica. [Contracte M19](contracte-m19.md), [paquet M19](paquet-m19.lock.json), [disseny M19](../disseny/M19-revisio-comercial-ia/README.md) i [casos sintètics](../exemples/M19/README.md).

Per firmar un dictamen favorable sense modificar el borrador, executa la carpeta de sortida en una consola. El programa demana el nom, el càrrec, la data de firma i la confirmació interna:

```sh
python -m motor_cedial --signar-m19 sortides/local/M19-annex-i
```

També es poden passar `--nom-signant`, `--carrec-signant`, `--data-firma` i `--firma` per evitar les preguntes en una execució automatitzada. La firma inicial és una confirmació interna; genera `dictamen-signat.md` i `signatura.json` amb empremtes SHA-256, i no és una signatura electrònica qualificada.
