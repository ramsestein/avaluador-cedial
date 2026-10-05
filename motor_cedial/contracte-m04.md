# Entrada M04 — M04-1.0

L’entrada té exactament `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `actors`, `evidencies` i `rols`. Cada actor té `id`, `nom`, `entitat_juridica`, `pais`, `activitats` i `revisio`. Cada rol té `actor_id`, `regim`, `rol`, `activitat_sustentadora`, `evidencies` i `revisio`.

M04 valida el registre i retorna rols declarats/revisats, mancances i conflictes. No determina per si sol el rol jurídic ni les obligacions.

Motor 0.2.0: les combinacions règim/rol es fixen a `disseny/M04-actors-rols/criteris-rols.json`. AI_ACT: proveidor, desplegador, fabricant de producte, importador, distribuidor i representant_autoritzat. MDR/IVDR: fabricant, importador, distribuidor, representant_autoritzat, institucio_sanitaria i usuari. COMU: integrador, investigador i altre (activitats internes, no rols regulats).

Un rol duplicat es rebutja. Un rol verificat necessita evidència sustentadora a `evidencies` i revisió completa. Inventari buit o actor sense rol: pendent. Contradicció d’un actor o rol: revisió experta amb prioritat davant de mancances. Es poden registrar múltiples rols d’un actor en files separades.

La sortida conserva `actors`, `rols_revisats`, índexs de rols pendents/contradictoris, actors sense rol i fonts per rol. `traspassos` organitza dades revisades per a M07/M09/M13/M14 i explicita els punts pendents. No són entrades executables d’aquests mòduls: cal completar-ne antecedents i fets. `resolt` només valida l’inventari aportat, no certifica exhaustivitat, aplicabilitat ni aprovació institucional.
