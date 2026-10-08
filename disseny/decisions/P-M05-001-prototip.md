# P-M05-001 — Traducció executable del mòdul M05

Estat: **decisió tècnica de prototip; pendent de validació reguladora/institucional**. Versió 0.2.0, 08/10/2026. Abast vigent: [P-SCOPE-001](P-SCOPE-001-software-mdr-only.md).

## Objecte

Executar de manera reproduïble la qualificació de software dins l'àmbit MDR sense atribuir aprovació CEDIAL. Les taules són especificacions traçables; el motor conté la lògica executable. La xarxa, el rellotge i els models generatius no intervenen en l'avaluació.

## Decisions adoptades

1. Els resultats indiquen `prototip_no_aprovat` i `habilitat_per_dictamens=false`.
2. Els fets utilitzats requereixen estat verificat i metadades d'evidència, revisor, data i justificació. El programa no autentica persones ni documents.
3. Un fet absent, desconegut o només declarat deixa pendent la conclusió dependent; un fet contradictori requereix revisió experta. No hi ha valors negatius per defecte.
4. Una qualificació prèvia no evita recalcular ni revisar l'entrada actual.
5. Els casos especials, exclusions i combinacions complexes es deriven a revisió experta.
6. Una finalitat mèdica no confirmada dins MDR retorna `fora_abast`. No s'infereix cap règim alternatiu i M06 no pot assignar classe a aquest resultat.
7. El control, l'accessori, la finalitat pròpia i la relació amb el dispositiu es mantenen com a dimensions separades.
8. Cada funció s'avalua com una unitat delimitada; no s'estén automàticament la qualificació a tota una plataforma.
9. Les fonts, taules, contractes i decisions del paquet es fixen per empremta. Qualsevol canvi exigeix revisar i versionar el paquet.

## Proves i límits

Els casos sintètics cobreixen les regles actives i els resultats fora d'abast. Les proves tècniques confirmen només el comportament implementat, no la correcció jurídica dels criteris ni l'aprovació del CEDIAL. La vigència de les fonts MDR s'ha de revisar cada sis mesos.
