# Ajuda per a la revisió

La pregunta del formulari recull una declaració del peticionari. La pregunta de
revisió identifica una condició concreta del motor: respondre «Sí» no significa
que el text sigui correcte, sinó que aquesta condició es compleix.

Cada punt mostra què extreure, com escollir el valor, on s’utilitza i la traça
disponible a les taules locals. Es mantenen la pregunta original i la declaració.
Si diverses preguntes alimenten el mateix fet, es mostren les instruccions de
totes les declaracions carregades. Si no es coneix el mòdul d’un camp compartit,
es mostren les interpretacions candidates, sense escollir-ne una silenciosament.

«No» exigeix un descart justificat; absència d’informació significa desconegut.
Una declaració no es verifica automàticament. Identitat, models, dispositius,
classificacions prèvies i notes poden requerir textos o objectes: les condicions
de decisió corresponents es revisen separadament. L’exportació general del revisor
no substitueix l’adaptació al contracte particular de cada mòdul.

Les matrius M06 conserven el detall i les declaracions per regla, amb valor,
evidència i justificació individuals. Una fila descartada no descarta les altres
regles. La revisió d’actors Q02 conserva els rols discrets per actor i règim.

## Cobertura i límits

La guia cobreix les 150 preguntes presents als formularis de disseny, més els
fets derivats M05 `control_dispositiu` i `regim_dispositiu`; l’ajuda del fet
derivat `ruo_conflictiu` és la de la pregunta Q23, de la qual es deriva.
Això no afegeix preguntes al formulari del peticionari ni converteix els mòduls
documentals en decisions executables. Un fet importat desconegut mostra un avís
de criteri absent, en lloc d’inventar una explicació.

Els enllaços pregunta–regla explícits es distingeixen de les referències globals
a una taula de mòdul. Quan el disseny encara no té aquell enllaç, s’indica.
Els mòduls finals sense paquet aprovat no es presenten com a conclusions
automàtiques. L’ajuda és operativa: no modifica regles, fonts ni paquets del motor,
i no implica aprovació jurídica. Fonts i pendents: `referencies/README.md` i
`referencies/04_notes/pendents-verificacio.md`.

`genera-guia.py` construeix la guia a partir dels formularis i taules versionats,
amb instruccions específiques d’extracció per als casos amb risc d’ambigüitat.
`guia-extraccio.js` és la còpia local que consumeix el navegador sense xarxa.
El test de sincronització compara aquesta còpia amb el generador; els altres
tests comproven cobertura, selecció contextual i preservació de declaracions.
