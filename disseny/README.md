# Disseny del motor CEDIAL

- [Mapa general del motor — v0.2.0](mapa-general-motor-cedial.md): diagrama, mòduls, circuits, sortides i decisions obertes.
- [Manifest de mòduls](mapa-motor.json): dependències, entrades, sortides i fonts per al futur desenvolupament. No executable.
- [Base documental](../referencies/README.md): fonts i estat de verificació.

Estat: proposta de disseny pendent de validació; no hi ha regles jurídiques aprovades; el motor executa els mòduls M00–M18 per a proves, amb M17 institucionalment no automatitzable.

## Mòduls desenvolupats

- [M01 — admissió](M01-admissio/README.md): prototip executable per delimitar expedients; l’acceptació institucional continua separada.
- [M02 — fets revisats](M02-fets/README.md): prototip executable de validació genèrica; [M03 — conclusions prèvies](M03-classificacions-previes/README.md) continua sent disseny de revisió.
- [M00 — context reproduïble](M00-context/README.md): prototip executable que fixa els paquets de l’avaluació.
- [M04 — actors i rols](M04-actors-rols/README.md): prototip executable d’inventari de rols declarats i revisats.
- [M05 — qualificació de software MDR](M05-qualificacio-mdr-ivdr/README.md): 16 regles, 20 preguntes i 14 casos sintètics; prototip pendent d’aprovació.

- [Motor executable M05](../motor_cedial/README.md): ús, contracte d’entrada, proves i exemples.
- [M06 — classificació de software MDR](M06-classificacio-mdr-ivdr/README.md): prototip executable, 20 decisions, 14 preguntes i 20 casos sintètics.
- [M06-Q12 — cribratge derivat](decisions/P-M06-003-cribratge-derivat.md): proposta per generar les 22 regles MDR a partir dels fets revisats i registrar excepcions.
- [M07 — via reguladora MDR](M07-via-reguladora/README.md): prototip executable de la via ordinària i les condicions in house.
- [Límit d’abast software/MDR](decisions/P-SCOPE-001-software-mdr-only.md): defineix l’exclusió dels fluxos IVDR.
- [M08 — sistema d’IA i models](M08-sistema-ia/README.md): prototip executable, 14 decisions, 13 preguntes i casos de frontera; fonts verificades parcialment.
- [M09 — àmbit AI Act](M09-ambit-ai-act/README.md): prototip executable, 11 decisions i 16 preguntes sobre territori i exclusions; fonts verificades parcialment.
- [M10 — pràctiques prohibides](M10-prohibicions-ai-act/README.md): prototip executable de cribratge; els indicis bloquegen i es deriven a revisió.
- [M11 — alt risc per producte](M11-alt-risc-producte/README.md): prototip executable de la via de l’article 6(1), amb M07, M09 i M10 fixats.
- [M12 — alt risc per cas d’ús](M12-alt-risc-cas-us/README.md): prototip executable de l’annex III; el filtre de l’article 6(3) exigeix revisió experta.
- [M13 — transparència i GPAI](M13-transparencia-gpai/README.md): prototip executable de disparadors de revisió; no identifica rols ni obligacions.
- [M14 — obligacions i dates](M14-obligacions/README.md): prototip executable amb porta de paquet normatiu aprovat.
- [M15 — evidències i derivacions](M15-evidencies/README.md): prototip executable de verificació documental.
- [M16 — proposta de dictamen](M16-proposta-dictamen/README.md): prototip executable de proposta sense decisió institucional.
- [M17 — validació institucional](M17-validacio/README.md): registre de la decisió CEDIAL, no automatitzable.
- [M18 — seguiment](M18-seguiment/README.md): prototip executable de tasques de reavaluació sense recalcul automàtic.
- [M19 — revisió de software comercial amb IA](M19-revisio-comercial-ia/README.md): paquet executable en revisió que unifica Annex I, Annex III i baix risc.
