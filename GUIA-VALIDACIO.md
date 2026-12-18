# Guia per a qui valida l’Avaluador CEDIAL

Aquesta guia és per a qui ha de comprovar que l’Avaluador aplica bé les regles, sense coneixements tècnics. No cal instal·lar res ni escriure cap ordre: l’aplicació s’obre amb un enllaç i es fa servir al navegador.

## Abans de començar

- **Les regles estan pendents d’aprovació.** L’aplicació és completa i funciona, però no emet dictàmens aprovats del CEDIAL: cada resultat és una proposta que el motor marca com a «Prototip no aprovat». Per al software comercial amb IA, M19 prepara l’esborrany d’un dictamen que necessita la firma interna de la persona responsable; aquesta firma no és una firma electrònica qualificada.
- **Tots els casos d’exemple són ficticis.** No hi introdueixis dades que identifiquin pacients.
- **El que hi poses es desa a l’aplicació, i ho veu tothom qui hi entra.** El motor s’executa al teu navegador, però el formulari, la revisió, les entrades i els resultats es desen en carpetes del servidor de l’aplicació. Hi ha un sol expedient, compartit per totes les persones que tenen l’enllaç: fes-hi servir només casos ficticis.
- **Queda constància del que es canvia.** Cada vegada que es desa, es treu o es buida alguna cosa, l’aplicació ho anota en un registre d’auditoria amb l’hora, l’usuari compartit i l’adreça des d’on es connecta, sense el contingut. També hi queda cada intent d’entrar amb una contrasenya equivocada. Aquest registre només el veu qui administra l’aplicació.

## Obrir-lo

Obre al navegador l’enllaç que t’han donat. Serveix qualsevol navegador actual: Chrome, Edge, Firefox o Safari.

- Si demana un usuari i una contrasenya, són els que t’han donat amb l’enllaç.
- La primera vegada que s’avalua un mòdul, el navegador carrega el motor: pot trigar uns segons. Quan està preparat, la pàgina diu «Motor a punt».
- La feina es desa sola. Cada part del circuit desa el que produeix a l’expedient de l’aplicació i hi recull el que li cal: per passar d’una pàgina a la següent no s’ha de descarregar ni carregar cap fitxer, i en tornar-hi un altre dia, o des d’un altre ordinador, hi ha el que s’hi havia deixat. Mentre es valida, l’aplicació no conserva l’expedient quan s’actualitza: cada versió nova comença amb les carpetes buides. L’única excepció és el formulari mentre s’omple: és un esborrany del teu navegador fins que prems «Continua al revisor →».
- L’expedient és compartit. Si dues persones hi treballen alhora, el que desa l’última substitueix el que ha fet l’altra. «Buida les carpetes», a la pàgina de l’expedient, ho esborra tot per a tothom.

## Què s’hi pot comprovar

La pàgina d’entrada mostra el circuit: formulari, revisió, expedient i avaluació, i revisió de les regles. Hi ha tres maneres de veure les regles en acció, de la més ràpida a la més completa, i una pàgina per revisar-les una a una.

### 1. Llegir un expedient ja avaluat

«**Mostra l’expedient d’exemple**» obre un cas fictici recorregut pels 19 mòduls de la cadena, de M00 a M18. Per a cada mòdul hi ha l’informe que ha escrit el motor: l’estat, la conclusió, la regla aplicada i la informació que falta.

### 2. Fer avaluar un mòdul al moment

«**Obre l’expedient**» carrega el motor al navegador. Per recórrer el cas d’exemple sencer:

1. prem «**Posa-hi l’expedient sintètic**»: desa l’entrada dels 19 mòduls de la cadena, de M00 a M18, cadascuna a la carpeta del seu mòdul;
2. prem «**Avalua tots els mòduls que tenen entrada**».

Per a un sol mòdul, a «Avalua un mòdul»: tria’l, prem «**Fes servir l’entrada de l’expedient sintètic**» i després «**Avalua**». A la taula, cada mòdul té també el seu botó per avaluar-lo o tornar-lo a avaluar.

El resultat i l’informe apareixen a sota i queden desats a la carpeta del mòdul. És el motor de veritat, no una còpia del resultat: si es canvia l’entrada, canvia el resultat.

#### Les carpetes de l’expedient

La taula «Expedient» mostra la carpeta de cada mòdul, i cada fitxer s’obre amb el seu enllaç:

| Carpeta | Què hi ha |
|---|---|
| `formulari` | `formulari.json`: les respostes que el formulari ha enviat al revisor; `pendent-de-revisio.txt`, mentre el revisor encara no les ha carregat. |
| `revisio` | `revisio.json`: la revisió en curs. |
| `M00` … `M19` | `entrada.json`, el que rep el motor; `resultat.json` i `informe.md`, el que n’escriu; `resum.txt`, la línia de resum que en mostra la pàgina. |
| `M19`, a més | En lloc de `informe.md`, `dictamen.md` si el resultat és un dictamen favorable o `orientacio.md` si és una orientació; i, quan el dictamen s’ha signat, `dictamen-signat.md` i `signatura.json`. |

Cada pàgina hi desa el que produeix i hi recull el que li cal: el revisor troba el formulari, l’expedient troba el que s’ha avaluat al revisor, i cada mòdul rep el resultat dels anteriors.

#### Provar una entrada pròpia

Per veure què fa una regla amb uns altres fets, tria el mòdul i fes servir «**Puja una entrada (JSON)**» amb el fitxer de l’entrada. Es desa a la carpeta del mòdul en lloc de la que hi havia; el resultat anterior s’esborra, perquè era d’una altra entrada, i els mòduls que en depenien queden marcats com a desfasats fins que es tornen a avaluar. La manera més fàcil de preparar-ne una és obrir l’`entrada.json` d’un mòdul, desar-la i canviar-hi un fet.

### 3. Tramitar un cas de principi a fi

1. «**Obre el formulari**» i respon les preguntes. Per no escriure-ho tot, prem «**Carrega el formulari sintètic**»: l’omple amb un cas fictici.
2. «**Continua al revisor →**» desa el formulari a l’expedient i obre el revisor, que el carrega tot sol. El revisor mostra cada declaració: s’hi indica el valor, si està verificat, amb quina evidència i per què. La revisió es desa a mesura que es fa, i «**Desa supervisió**» la desa en aquell moment.
3. «**Avalua M05**» qualifica el software. «**Munta l’entrada M06 amb aquest M05**» i «**Avalua M06**» el classifiquen. Cada avaluació queda a la carpeta del seu mòdul.
4. «**Continua a l’expedient: mòduls següents →**» per a la resta de mòduls: hi trobaràs ja avaluats els del revisor.

#### Software comercial amb IA (M19)

M19 és una ruta pròpia per al software comercialitzat amb IA: contrasta la via que declara la persona sol·licitant (annex I, annex III o baix risc) amb la documentació revisada i en prepara un dictamen o una orientació.

1. Al formulari, tria la ruta de software comercialitzat i respon-ne les preguntes. Al revisor, contrasta la documentació del proveïdor i l’adequació a l’ús hospitalari, i desa la revisió.
2. A l’expedient, «**Avalua M19**» la porta al motor. Per provar-ho sense omplir res: a «Avalua un mòdul», tria M19, prem «**Fes servir l’entrada de l’expedient sintètic**» (una revisió comercial d’un proveïdor fictici) i després «**Avalua**».
3. El resultat mostra l’estat, les regles que s’hi han aplicat, les condicions que cita el dictamen, el que queda pendent i el que demana revisió manual. Si és un dictamen favorable, la persona responsable n’escriu el nom, el càrrec, la data de firma i una confirmació interna, i prem «**Signa el dictamen**».

La firma interna queda a la carpeta `M19`, al costat del dictamen, i no és una firma electrònica qualificada: el nom l’escriu la mateixa persona i l’aplicació no té comptes. Tampoc no és una decisió aprovada del CEDIAL. Si es torna a avaluar M19 amb una altra entrada, la firma es perd.

### 4. Revisar les regles una a una

«**Obre les regles**», el quart pas de la pàgina d’entrada, obre la «Revisió de les regles». Cada regla del motor hi té un desplegable que l’explica sense termes tècnics: què diu, d’on surten les dades que fa servir (la pregunta del formulari i l’evidència que demana, o el mòdul anterior), què ha de revisar la persona revisora, què en fa el motor i què passa després. Al final hi ha la redacció de la taula de decisió, que és el que s’aprova.

Les regles de M19 (software comercial amb IA) tenen la fitxa de la pàgina de revisió de M19 que va preparar l’equip: l’objectiu de la regla, «**Com s’aplica**» (les dades d’entrada amb el camp de l’entrada que les porta, què contrasta, què activa i a quina branca de risc s’aplica), el «**Límit explícit**», la branca i la naturalesa. El que és comú a totes (d’on surten les dades, què es revisa i què passa després) és a dalt de M19, una sola vegada, amb les fonts i els límits de la revisió. Després de les regles de M19 hi ha les «**Condicions prospectives a contrastar**»: les deu obligacions que el dictamen imposa a l’hospital (articles 4, 26, 27 i 49 del Reglament d’IA i la condició interna de l’inventari), cadascuna amb la classificació que l’activa, quan s’incorpora i la font.

1. Escriu el teu nom a dalt de tot: queda escrit a cada canvi que desis. Sense nom no es desa res.
2. A cada regla, marca el tic «**Aprovo aquesta regla tal com és a la taula de decisió**» o deixa-hi un comentari amb «**Afegeix el comentari**». Les condicions de M19 es revisen igual, amb «**Aprovo aquesta condició tal com és a la taula de decisió**». Si una regla o una condició aprovada canvia de taula, la pàgina diu «Cal tornar-la a revisar».
3. Per proposar una regla que no hi és, «**Proposa una regla nova**», al final de la pàgina: tria el mòdul, escriu-la en text lliure, crea les variables d’entrada que necessita (o parteix d’una pregunta del formulari) i dibuixa’n el marc lògic amb grups de condicions que es compleixen totes o alguna. Mentre l’escrius, la pàgina la llegeix en paraules. Les regles noves s’editen, es retiren, es comenten i s’aproven com les altres.
4. L’«**Historial de canvis**» mostra cada canvi amb qui l’ha fet i quan: s’obre, es descarrega i s’hi pot recuperar un punt anterior, que es desa com un canvi més.
5. «**Descarrega la correcció**» en md o pdf, ara o des de qualsevol punt de l’historial. El md es torna a carregar amb «**Carrega una correcció descarregada (md)**».

La correcció és compartida, com l’expedient: la veu tothom qui té l’enllaç. Aprovar una regla aquí és la teva revisió, no la canvia al motor. **La correcció es perd a cada desplegament:** descarrega-la en md quan acabis i torna-la a carregar si cal.

## Què convé mirar

- **La regla citada.** Cada resultat diu quina regla s’ha aplicat, amb quins fets i amb quina font: l’article o l’apartat, i la pàgina del document.
- **El que no se sap.** Un fet desconegut o només declarat no es converteix mai en un «no»: el mòdul queda en «pendent d’informació».
- **El que la regla no cobreix.** Quan els fets es contradiuen o la regla no arriba, el motor no conclou: deriva a «revisió experta».
- **L’encadenament.** Cada mòdul torna a calcular els anteriors i en comprova l’empremta. Si es torna a avaluar un mòdul, els que en depenien queden marcats com a desfasats.

Els estats possibles són: resolt, pendent d’informació, revisió experta, no aplicable, fora d’abast i fora de cobertura.

### On són les regles i les fonts

El motor només aplica les regles i les fonts que porta l’aplicació, i totes es poden obrir afegint la ruta a l’adreça que t’han donat:

- les taules de regles de cada mòdul, tal com les executa el motor: per exemple, `motor/paquet/disseny/M05-qualificacio-mdr-ivdr/taules-decisio.json`;
- les decisions de disseny que les justifiquen: per exemple, `motor/paquet/disseny/decisions/P-M05-001-prototip.md`;
- els documents normatius, en PDF: per exemple, `motor/paquet/referencies/01_documents/mdr-ivdr/02017R0745-20260719.pdf`.

La llista completa, amb l’empremta de cada fitxer, és a `motor/paquet.json`. Les taules de decisió redactades per llegir-les (`taules-decisio.md`) i els casos amb què s’han provat (`casos-validacio.md`) són al repositori del projecte, a la carpeta `disseny/`: demana’ls a qui t’ha donat l’enllaç.

## Si alguna cosa no va

| Què passa | Què cal fer |
|---|---|
| La pàgina no s’obre | Comprova la connexió a internet i que l’adreça és sencera. Si continua igual, avisa qui te l’ha donat. |
| No accepta l’usuari i la contrasenya | Escriu-los tal com te’ls han donat, amb les mateixes majúscules. Si continua igual, demana’ls de nou. |
| «Obre l’expedient» no arriba a dir «Motor a punt» | Torna a carregar la pàgina. Si continua igual, envia el missatge que surt en pantalla a qui t’ha donat l’enllaç. |
| Surt l’avís «No s’ha pogut desar…» | El servidor no ha desat l’últim canvi. Torna a carregar la pàgina per veure què hi ha desat i repeteix l’últim pas. Si continua igual, avisa qui t’ha donat l’enllaç. |
| L’avís diu «Massa peticions seguides» | S’han desat molts canvis seguits des de la mateixa adreça de xarxa (que pot ser la de tota una oficina) i el servidor n’ha aturat l’últim. Espera un minut, torna a carregar la pàgina i repeteix l’últim pas. Si passa sovint, avisa qui t’ha donat l’enllaç. |
| Hi ha dades que no hi has posat, o en falten | L’expedient és compartit: hi ha treballat algú altre, o l’han buidat. També es pot haver buidat en actualitzar l’aplicació. «Posa-hi l’expedient sintètic» torna a deixar-hi el cas d’exemple. |
| A la revisió de les regles surt «Escriu el teu nom abans de desar cap canvi» | Escriu el teu nom a dalt de la pàgina i torna a marcar el tic o a afegir el comentari. |
| A la revisió de les regles surt «El canvi … no s’ha aplicat» | Un canvi de l’historial no es pot llegir o no és on li toca. La resta de canvis sí que s’apliquen; avisa qui t’ha donat l’enllaç. |
| Un resultat sembla incorrecte | Obre `entrada.json` i `resultat.json` de la carpeta del mòdul, o prem «Desa l’expedient en un fitxer», i envia’ls: porten l’entrada, la regla aplicada i l’empremta del motor, que diuen exactament què s’ha avaluat i amb quina versió. |

Per a qui desplega l’aplicació, els detalls tècnics són a [portal/README.md](portal/README.md#desplegar-la-a-sliplane).
