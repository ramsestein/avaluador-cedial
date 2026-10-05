# Contracte d’entrada M05 · schema_version 1.0

[Guia del motor](README.md)

## Camps comuns

- `schema_version`: text `1.0`.
- `data_avaluacio`: data explícita `AAAA-MM-DD`.
- `unitat`: textos no buits `id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`.
- `evidencies`: llista d’objectes amb `id`, `referencia`, `localitzador`. IDs únics.
- `fets`: objecte amb els camps de la taula següent. Es poden ometre: es tractaran com desconeguts si el recorregut els necessita.
- `context`: fase, ús intern, modularitat, interfícies, notes i declaracions de CE/rendiment. Cap camp de context acredita conformitat.
- `qualificacio_previa`: opcional, amb `qualificacio`, `regim`, `evidencia` existent.

Les claus desconegudes, duplicades o els tipus erronis es rebutgen. La data de revisió no pot ser posterior a l’avaluació. Per cada observació verificada són obligatoris `valor`, `estat`, `evidencies`, `revisor`, `data_revisio` i `justificacio`. Els valors desconeguts són `null`; els booleans només accepten `true`/`false`, no 0/1 ni textos.

## Exemple d’observació verificada

```json
{
  "valor": true,
  "estat": "verificat",
  "evidencies": [
    "E01"
  ],
  "revisor": "Identificador del revisor real",
  "data_revisio": "2026-09-17",
  "justificacio": "Motiu documentat i localitzador de la font."
}
```

Els estats admesos són `verificat`, `declarat`, `desconegut` i `contradictori`. El motor només utilitza valors verificats. El fet de posar aquest estat al JSON no autentica el revisor: abans d’un ús institucional cal integrar control d’accés i validació documental.

| Fet derivat | Tipus/valors | Preguntes |
|---|---|---|
| `unitat_delimitada` | booleà | Q01, Q03, Q07 |
| `finalitat_coherent` | booleà | Q03, Q06, Q24 |
| `es_software` | booleà | Q04 |
| `cas_especial` | booleà | Q11, Q14, Q23 |
| `ruo_conflictiu` | booleà | Q03, Q06, Q19, Q23 |
| `finalitat_medica_propia` | booleà | Q03, Q11 |
| `accessori` | booleà | Q12, Q13 |
| `control_dispositiu` | booleà | Q12 |
| `regim_dispositiu` | MDR, IVDR | Q12, Q13 |
| `relacio_dispositiu` | component, accessori | Q12, Q13, Q14 |
| `regim_combinacio_clar` | booleà | Q12, Q14 |
| `accio_mes_enlla` | booleà | Q04, Q08, Q09 |
| `benefici_individual` | booleà | Q05, Q10 |
| `finalitat_ivd` | booleà | Q15, Q16 |
| `finalitat_mdr` | booleà | Q03, Q11 |
| `fonts_en_us` | nomes_ivd, mixtes, no_ivd, altres | Q15, Q17 |
| `predomini_qualitatiu` | ivd, no_ivd, indeterminat | Q18 |
| `previ_comparable` | booleà | Q21, Q22, Q24 |

## Particularitats del prototip

- `cas_especial` és el cribratge expert d’Annex XVI, exclusions o combinacions que el prototip no resol. `false` necessita justificació del revisor.
- `ruo_conflictiu` comprova el conflicte RUO/finalitat; no és una exempció.
- `regim_combinacio_clar` confirma que el control afegit no deixa un dubte de règim pendent; si no és clar, conserva MDSW i deriva.
- `fonts_en_us` descriu dades que generen la sortida en ús, no l’entrenament.
- `predomini_qualitatiu` és el judici documentat del revisor, no un càlcul de percentatges.
- `previ_comparable` només habilita el contrast amb la qualificació anterior; el motor sempre recalcula.
- Una qualificació MDR/IVDR no acredita classe, conformitat, exempció ni aprovació de desplegament.
