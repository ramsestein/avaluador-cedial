# Revisió de les regles

[index.html](index.html) és el quart pas del circuit de la portada. Explica a una persona jurista, sense termes tècnics, cada regla de les taules de decisió del motor (`disseny/M*/taules-decisio.json`), mòdul a mòdul i agrupades com al mapa del motor.

Cada regla és un desplegable amb:

- **què diu**, en una explicació escrita per a juristes, i d’on ve (norma, guia, orientació o criteri intern de l’eina);
- **el recorregut de les dades**: on s’introdueixen (l’apartat del formulari i les preguntes, amb l’evidència que demana cadascuna i qui la respon, o els mòduls anteriors dels quals fa servir el resultat), què ha de revisar la persona revisora, què en fa el motor i què passa després;
- **les fonts**, amb el títol de cada document i l’apartat;
- **la redacció a la taula de decisió**, plegada: la condició i el resultat tal com són a la taula, amb la seva versió. És el que s’aprova; l’explicació només ajuda a llegir-la.

Els mòduls que encara no tenen regles (M00–M04, sense taula, i M14–M18, amb la taula buida) també hi són, amb el que fan i el recorregut de les seves dades.

### M19: la fitxa de cada regla i les condicions

Les regles de M19 (software comercial amb IA) no tenen preguntes del formulari associades, i el recorregut les faria dir totes el mateix. Per això hi tenen, en lloc del recorregut, la fitxa de la pàgina de revisió de M19 de la branca de l’equip (`revisor/regles.html`, commit `d424dba`; P-007):

- **l’objectiu de la regla**;
- **Com s’aplica**: les dades d’entrada (què són i el camp de l’entrada que les porta), què contrasta, què activa i la branca de risc;
- **el Límit explícit**, la branca i la naturalesa;
- les fonts i la redacció a la taula de decisió, com les altres.

El que és comú a les onze (què decideix M19, d’on surten les dades, què es revisa i què passa després) és a dalt del mòdul, una sola vegada, amb **les fonts i els límits de la revisió**.

Després de les regles, **Condicions prospectives a contrastar** recull les deu condicions de la taula de M19: les obligacions que el dictamen imposa a l’hospital com a desplegador (articles 4, 26, 27 i 49 del Reglament d’IA) i la condició interna de l’inventari. Cadascuna diu la classificació que l’activa, quan s’incorpora al dictamen i la font, i s’aprova amb el tic («Aprovo aquesta condició tal com és a la taula de decisió») i es comenta com una regla. La correcció en md o pdf les dona en un apartat propi. Aprovar-ne una és la revisió de la seva redacció: no comprova si l’hospital ja l’ha complerta en cap expedient.

## La revisió

La persona revisora escriu el seu nom a dalt de la pàgina (el navegador el recorda) i, al final de cada regla:

- **l’aprova amb el tic** («Aprovo aquesta regla tal com és a la taula de decisió»), o li treu l’aprovació desmarcant-lo. L’aprovació queda lligada a la versió de la taula: si la taula canvia, la regla diu «Cal tornar-la a revisar»;
- **hi deixa comentaris**, que s’hi mostren amb el nom i la data.

Sense nom no es desa res. Cada acció és un **canvi**: un fitxer md (`canvi-0001.md`, `canvi-0002.md`…) que diu qui l’ha fet, quan i què ha fet, en text, i porta al final, en un comentari, l’operació que el torna a aplicar. La correcció és el que queda d’aplicar els canvis en ordre; res no s’esborra.

- **On es desa.** Al servidor de l’aplicació (`portal/serveix.py`, carpeta `regles/`), si és ell qui serveix la pàgina; si no, a la pestanya del navegador, i es perd en tancar-la. La pàgina diu quin dels dos és. Al servidor desplegat tampoc no dura: es perd a cada desplegament.
- **Si dues persones desen alhora**, la segona recull el canvi de la primera i desa el seu amb el número següent. Si el que volia fer ja és fet (aprovar una regla que l’altra persona acaba d’aprovar), no desa res.
- **L’historial** mostra cada canvi: s’obre, es descarrega, s’hi pot descarregar la correcció tal com era en aquell punt (md o pdf) i s’hi pot **recuperar aquell punt**, que és un canvi més: l’historial no perd res.
- **Descarregar la correcció.** «Descarrega la correcció» dona l’estat d’ara en md o pdf: el resum, cada regla amb la seva aprovació i els seus comentaris, i l’historial. El md porta al final l’estat de la correcció, i «Carrega una correcció descarregada» el torna a posar com un canvi més. Així es conserva d’un desplegament a l’altre.
- Un canvi de la sèrie que la pàgina no sap llegir, o que no es pot aplicar on és, no s’aplica, i la pàgina ho avisa.

## Regles noves

«Proposa una regla nova», al final de la pàgina, obre l’editor:

- **el mòdul, el títol i el text lliure** de la regla;
- **les variables d’entrada**: cada una amb un nom curt, la pregunta que l’omple, el tipus de resposta (sí o no, una de diverses opcions, un nombre o un text), qui la respon i què s’hi ha de revisar. Una variable pot partir d’una pregunta del formulari del mòdul;
- **el marc lògic**, en blocs: grups de condicions sobre les variables que es compleixen totes o alguna, com a molt en tres nivells. Cada condició només ofereix el que té sentit per al tipus de la variable («és», «no és», «és més gran que», «conté», «no se sap»…);
- **què passa** quan es compleix, quan no i quan falta una dada, i les fonts.

Mentre s’escriu, la regla es llegeix en paraules a «Com es llegeix». En desar-la rep l’identificador `NOVA-001`, `NOVA-002`… Es pot editar (si estava aprovada, l’aprovació es treu, perquè era de la redacció d’abans) i retirar. Les regles noves es comenten i s’aproven amb el tic com les altres, i cada proposta, edició o retirada és un canvi md amb la regla sencera.

Una regla nova és una proposta per a la taula de decisió. El motor no l’aplica: per fer-ho caldria una versió nova del motor i del seu paquet de regles (ADR-004).

Aprovar una regla aquí és la revisió jurídica de la seva redacció: no canvia el motor ni la taula, que continuen pendents d’aprovació.

## Fitxers

| Fitxer | Què és |
|---|---|
| [index.html](index.html) | La pàgina. |
| [pagina.js](pagina.js) | La pinta a partir del catàleg. Tot el text del catàleg s’hi escriu com a text, mai com a HTML. |
| [correccio.js](correccio.js) | El model de la correcció, sense pàgina: les operacions, el md de cada canvi, la reconstrucció de la sèrie, on es desa (servidor o pestanya), el md de la correcció i com es torna a carregar. |
| [pdf.js](pdf.js) | Escriu la correcció en un pdf, sense cap biblioteca, amb les lletres estàndard Helvetica. |
| [revisio.js](revisio.js) | El que hi fa la persona revisora: el nom, el tic i els comentaris de cada regla, l’historial, les descàrregues i la càrrega d’un md. |
| [noves.js](noves.js) | El model de les regles noves: què ha de tenir una regla, les variables i el marc lògic, la lectura en paraules i les operacions per proposar-la, editar-la i retirar-la. |
| [editor.js](editor.js) | L’editor de regles noves de la pàgina i la llista de les que s’han proposat. |
| [explicacions.json](explicacions.json) | Els textos escrits a mà: el títol i l’explicació de cada regla, el que fa cada mòdul (la funció i el control principal són els de la taula que hi havia a la portada) i el recorregut de les seves dades. Per a les regles de M07 a M13, també quines preguntes l’alimenten (`dades`) i de quins mòduls anteriors fa servir el resultat (`antecedents`). Per a les de M19, la fitxa de la pàgina de l’equip (`limit`, `branca` i `com_s_aplica`), i per a M19, les fonts i els límits de la revisió (`fonts_i_limits`). |
| [genera-cataleg.py](genera-cataleg.py) | Uneix les taules, les preguntes (`disseny/M*/formulari.json`), el mapa del motor, els apartats del formulari, els títols de les fonts (`referencies/`) i les explicacions, i treu de la taula de M19 les condicions prospectives, amb la classificació que les activa i quan s’incorporen (els de la pàgina de l’equip). No canvia res de les taules. |
| [cataleg-regles.js](cataleg-regles.js) | El que genera `genera-cataleg.py` i carrega la pàgina. Es publica tal com és al repositori. |

## Canviar una explicació o actualitzar-la després de canviar una taula

1. Edita [explicacions.json](explicacions.json).
2. Torna a generar el catàleg:

   ```sh
   python regles/genera-cataleg.py --escriu
   ```

   Sense `--escriu`, l’escriu a la sortida i no toca res. Si una regla no té explicació, una explicació no té regla, una pregunta o un antecedent no són del mòdul o una font no es reconeix, s’atura amb codi 1 i diu quina.
3. `tests/test_regles.py` comprova que el catàleg publicat és el que es genera ara, que cada regla té explicació i que la pàgina mostra, per a cada regla, l’explicació, el recorregut, les fonts i la redacció de la taula.

`tests/test_regles_correccio.py` prova la revisió: el model i el pdf amb Node, la pàgina amb el DOM mínim i dues persones que desen alhora al servidor.

Canviar una taula de decisió no és cosa d’aquesta pàgina: les taules són part del motor i de les empremtes dels seus resultats (ADR-004).
