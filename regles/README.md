# Revisió de les regles

[index.html](index.html) és el quart pas del circuit de la portada. Explica a una persona jurista, sense termes tècnics, cada regla de les taules de decisió del motor (`disseny/M*/taules-decisio.json`), mòdul a mòdul i agrupades com al mapa del motor.

Cada regla és un desplegable amb:

- **què diu**, en una explicació escrita per a juristes, i d’on ve (norma, guia, orientació o criteri intern de l’eina);
- **el recorregut de les dades**: on s’introdueixen (l’apartat del formulari i les preguntes, amb l’evidència que demana cadascuna i qui la respon, o els mòduls anteriors dels quals fa servir el resultat), què ha de revisar la persona revisora, què en fa el motor i què passa després;
- **les fonts**, amb el títol de cada document i l’apartat;
- **la redacció a la taula de decisió**, plegada: la condició i el resultat tal com són a la taula, amb la seva versió. És el que s’aprova; l’explicació només ajuda a llegir-la.

Els mòduls que encara no tenen regles (M00–M04, sense taula, i M14–M18, amb la taula buida) també hi són, amb el que fan i el recorregut de les seves dades.

## Fitxers

| Fitxer | Què és |
|---|---|
| [index.html](index.html) | La pàgina. |
| [pagina.js](pagina.js) | La pinta a partir del catàleg. Tot el text del catàleg s’hi escriu com a text, mai com a HTML. |
| [explicacions.json](explicacions.json) | Els textos escrits a mà: el títol i l’explicació de cada regla, el que fa cada mòdul (la funció i el control principal són els de la taula que hi havia a la portada) i el recorregut de les seves dades. Per a les regles de M07 a M13, també quines preguntes l’alimenten (`dades`) i de quins mòduls anteriors fa servir el resultat (`antecedents`). |
| [genera-cataleg.py](genera-cataleg.py) | Uneix les taules, les preguntes (`disseny/M*/formulari.json`), el mapa del motor, els apartats del formulari, els títols de les fonts (`referencies/`) i les explicacions. No canvia res de les taules. |
| [cataleg-regles.js](cataleg-regles.js) | El que genera `genera-cataleg.py` i carrega la pàgina. Es publica tal com és al repositori. |

## Canviar una explicació o actualitzar-la després de canviar una taula

1. Edita [explicacions.json](explicacions.json).
2. Torna a generar el catàleg:

   ```sh
   python regles/genera-cataleg.py --escriu
   ```

   Sense `--escriu`, l’escriu a la sortida i no toca res. Si una regla no té explicació, una explicació no té regla, una pregunta o un antecedent no són del mòdul o una font no es reconeix, s’atura amb codi 1 i diu quina.
3. `tests/test_regles.py` comprova que el catàleg publicat és el que es genera ara, que cada regla té explicació i que la pàgina mostra, per a cada regla, l’explicació, el recorregut, les fonts i la redacció de la taula.

Canviar una taula de decisió no és cosa d’aquesta pàgina: les taules són part del motor i de les empremtes dels seus resultats (ADR-004).
