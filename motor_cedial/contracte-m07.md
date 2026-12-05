# Entrada M07 — M07-2.0

Versió 0.2.0, prototip MDR no aprovat. Funció purament determinista sobre fets revisats i fonts locals fixades.

Camps obligatoris, sense altres camps arrel: `schema_version` = `M07-2.0`, `expedient`, `data_avaluacio`, `unitat`, `entrada_m06`, `resultat_m06_sha256`, `evidencies`, `fets`.

M07 recalcula M06, que recalcula M05. L’empremta és `m05.digest(m06.evaluate(entrada_m06))`. La unitat i l’expedient han de coincidir amb M06. La data no pot precedir M06. Les entrades històriques anteriors a 26/05/2024 es deriven perquè el paquet no implementa totes les fases temporals anteriors.

Cada fet segueix el contracte M06: `valor`, `estat`, `evidencies`, `revisor`, `data_revisio`, `justificacio`. Estats: verificat/declarat/desconegut/contradictori. Verificat exigeix valor, evidència existent i metadades no buides; desconegut exigeix null. Els booleans han de ser booleans JSON, no 0/1. Un fet absent o declarat és pendent. Totes les observacions aportades es validen estructuralment; només les aplicables s’utilitzen per decidir.

Evidències: llista de `{id, referencia, localitzador}` amb textos no buits i IDs únics. No s’obren ni autentiquen els documents. Els camps de `unitat` són els sis camps M05/M06.

El formulari JSON fixa els camps reconeguts. `via_solicitada` és `ordinaria`, `in_house`, `recerca` o `altra`. La resta són booleans. `rol_revisat` acredita una revisió amb identificació dels actors, fabricant i responsabilitats; no implementa ni substitueix M04.

Precedència: conflicte/revisió experta, informació pendent, no aplicable, resolt. Un fals en una condició in house no genera una via ordinària automàtica: cal decidir i documentar com continuar. Les sortides `via_producte` i `avaluacio_tercers_requerida` només es tanquen en resolt. Null és desconegut/no aplicable, mai false.

El punt 5(5)(h) es revisa sempre amb l’abast aplicable, incloent-hi justificació quan no s’exigeix (g). `marc_nacional` exigeix informe expert amb fonts i jurisdicció, perquè aquest paquet no codifica legislació nacional.

La sortida inclou resultat M06 íntegre, empremtes, fets utilitzats, traça, condicions i preguntes pendents. `condicions_via` és una llista limitada a l’excepció 5(5), no la matriu completa d’obligacions M14. La determinació de tercers és només MDR; no estableix una categoria AI Act.

El lock M07 es crea una vegada en publicar aquest prototip. No hi ha regeneració automàtica ni consultes de xarxa. Qualsevol canvi exigeix revisió, versions i proves; l’aprovació institucional continua pendent. El codi té empremta en la sortida i versió pròpia, com M05/M06.

Nota de correcció (06/12/2026): el títol i la llista de camps deien `M07-1.0`. El validador exigeix `M07-2.0` des de la versió 0.2.0 del mòdul, i és el valor dels exemples i de les proves. És una correcció editorial: no canvia cap regla ni cap conclusió, i la versió del mòdul es manté. El lock del paquet s’ha regenerat i, amb ell, canvia l’empremta `paquet_sha256` dels resultats.
