# M05 — Qualificació de software MDR/IVDR

**Versió 0.1.0 · 17/09/2026 · Mòdul funcional amb prototip executable de prova; pendent d’aprovació CEDIAL.**

## Resultat del treball

- Tres fonts oficials conservades localment: MDR consolidat 19/07/2026, IVDR consolidat 10/01/2025 i MDCG 2019-11 rev.1 de juny de 2025.
- Apartats de qualificació comprovats amb localitzadors i empremtes; no s’ha validat íntegrament cada reglament.
- 20 regles de decisió, 24 preguntes de formulari i 22 casos sintètics de validació.
- Separació de norma, guia interpretativa i política operativa proposada.
- Sortides específiques per a MDSW propi, accessori, control de dispositiu, casos especials i informació pendent.

## Obrir els lliurables

| Peça | Lectura | Dades estructurades |
|---|---|---|
| Fonts verificades i límits de revisió | [Informe de verificació](../../referencies/04_notes/verificacio-m05-2026-09-17/README.md) | [Fonts i SHA-256](../../referencies/04_notes/verificacio-m05-2026-09-17/fonts-verificades.json) |
| Taules de decisió | [Regles i fonts exactes](taules-decisio.md) | [Especificació de regles](taules-decisio.json) |
| Formulari | [Preguntes i camps de revisió](formulari.md) | [Especificació de preguntes](formulari.json) |
| Validació del flux | [Casos proposats](casos-validacio.md) | [Casos estructurats](casos-validacio.json) |

## Abast

M05 respon per funció i versió: **és MDSW propi, està regulat per una altra via, o no queda qualificat per la via ordinària? Quin règim correspon o què falta per determinar-lo?**

No assigna classe I/IIa/IIb/III o A/B/C/D, no aplica Regla 11, no avalua conformitat ni concedeix exempcions in house. Aquestes tasques corresponen a M06, M07 i els mòduls d’obligacions i evidències. Tampoc determina si és IA ni el seu risc.

## Recorregut de decisió

```mermaid
flowchart TD
    A["Delimitar funció, finalitat i evidències"] --> B["Revisar qualificació prèvia"]
    B --> C["És software?"]
    C -- No --> X["Fora de cobertura M05: derivar"]
    C -- Sí --> D["Cribrar àmbit, combinacions i Annex XVI"]
    D -- "Cas especial" --> Y["Revisió experta"]
    D -- "Via ordinària o control/accessori" --> E["Finalitat pròpia i relació amb dispositiu"]
    E -- "Accessori o control sense finalitat pròpia" --> F["Via regulada i règim del dispositiu"]
    E -- "Avaluar finalitat pròpia" --> G["Acció, benefici individual i finalitat mèdica"]
    G -- "Criteri negatiu i vies especials descartades" --> N["No MDSW per aquest ús"]
    G -- "Criteris validats" --> H["MDSW propi"]
    H --> I["Finalitat IVD i origen de dades"]
    I --> J["MDR / IVDR / règim pendent"]
    F --> K["Sortida amb traça i derivacions"]
    J --> K
    N --> K
```

En qualsevol node, un desconegut essencial genera pendent; una contradicció o un cas no cobert genera revisió. Les taules, i no el resum visual, defineixen el tractament detallat. El control amb finalitat mèdica pròpia continua com a MDSW i conserva la relació amb el dispositiu.

## Entrades i qualitat de dades

El sol·licitant omple Q01–Q24 segons les branques pertinents. Un revisor confirma els fets derivats, amb justificació documental. Aquest pas és necessari per expressar conceptes com «finalitat mèdica», «benefici individual» o «predomini qualitatiu» com a entrades reproduïbles.

Cap resposta sí/no ni cap nom comercial constitueix per si sol prova de qualificació. No es demana un marcatge CE com a requisit per poder qualificar un desenvolupament. La manca de proves de rendiment afecta la conformitat posterior, sense esborrar la finalitat declarada.

La reutilització M03/R02 és una política operativa proposada: mateix abast i justificació revisada, sense contradiccions ni canvis rellevants. La qualificació prèvia no substitueix la revisió dels altres mòduls.

## Contracte de sortida proposat

Cada resultat conté:

- Identitat de solució/funció/versió, finalitat i context avaluats.
- Estat: `resolt`, `pendent_informacio`, `revisio_experta` o `fora_cobertura`.
- Qualificació: `mdsw_propi`, `accessori`, `software_control`, `no_mdsw_via_ordinaria` o `pendent`.
- Règim: `MDR`, `IVDR`, `no_aplicable_via_avaluada` o `pendent`.
- Relacions amb equips, funcions, interfícies i límits de la conclusió.
- Regles aplicades, fonts/versionat, fets verificats, evidències i responsables de revisió.
- Mancances i preguntes pendents; derivacions a M06/M07/M08 quan pertoqui.

No codificar totes les dimensions en una única etiqueta: un software de control pot estar identificat amb règim pendent. Una qualificació MDSW pot estar resolta sense poder distingir encara MDR/IVDR. `NO_MDSW_VIA_ORDINARIA` només es converteix en tancament quan les vies especials han estat descartades documentalment.

## Polítiques pendents de validació

1. Qui pot confirmar cada fet derivat i quina evidència és suficient (DR-001).
2. Quan es pot reutilitzar una qualificació existent (DR-002).
3. Com es delimiten funcions i interdependències (DR-003).
4. Acceptació de les taules i dels casos, en particular els supòsits mixtos i els límits d’automatització (DR-004).

La comprovació documental feta permet revisar les taules amb fonts locals. Abans d’activar-les en producció cal tancar la verificació final de vigència, aprovar aquests criteris i transformar les condicions textuals del JSON en predicats executables amb proves. Aquest lliurable no presenta el JSON com a motor ja implementat.

## Prototip executable disponible

El [motor M05 v0.1.0](../../motor_cedial/README.md) executa les decisions sobre fets revisats, conserva la traça i genera un informe de prova. La taula JSON continua sent l’especificació textual; la implementació està en Python i fixada a aquest paquet documental.

- [Decisions tècniques i límits](../decisions/P-M05-001-prototip.md).
- [Verificació tècnica](verificacio-tecnica.md).
- [Exemple resolt](../../sortides/M05/demo-diagnostic-v0.1.0/informe.md).
- [Exemple amb règim pendent](../../sortides/M05/demo-mixtes-v0.1.0/informe.md).
- [Exemple de revisió experta](../../sortides/M05/demo-recerca-v0.1.0/informe.md).

Els casos de disseny s’han convertit en proves tècniques. Els resultats esperats continuen pendents de validació jurídica i institucional. El prototip no habilita dictàmens aprovats.
