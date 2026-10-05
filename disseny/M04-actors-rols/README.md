# M04 — Actors i rols

Q02 del formulari es mostra al revisor amb un inventari estructurat per actor i règim. Els rols disposen de desplegable, criteri legal, estat, evidència i justificació. S’exporta amb el botó «Exporta actors i rols per a M04». La mateixa entitat pot tenir més d’un rol, registrat en files separades.

- [Criteris per rol i règim](criteris-rols.json).
- [Decisió de disseny](../decisions/P-M04-001-rols.md).
- [Verificació parcial de fonts](../../referencies/04_notes/verificacio-m04-2026-10-04.md).
- [Contracte del motor](../../motor_cedial/contracte-m04.md).

Motor 0.2.0: no resol inventaris buits, actors sense rol o revisions pendents; les contradiccions tenen prioritat. El resultat inclou fonts i traspassos parcials per a M07/M09/M13/M14. Aquests traspassos requereixen els antecedents i fets específics dels mòduls; no són entrades executables universals ni acrediten obligacions.

M04 és l’inventari traçable d’actors, activitats i rols declarats per a una unitat concreta. El motor no dedueix que una entitat és fabricant, proveïdor, desplegador, importador, distribuïdor o representant autoritzat només pel seu nom, un contracte o la ubicació.

Cada relació actor–rol haurà de mantenir la base documental, activitat concreta, règim que es vol estudiar, revisor, data i justificació. Les incompatibilitats o absències resten com a pendents de revisió. El resultat desbloquejarà l’aplicació futura d’una taula d’obligacions a M14, però no adjudicarà obligacions ni responsabilitats.

Estat: prototip executable no aprovat. El vocabulari de rols és operatiu per a l’inventari, però no substitueix la validació jurídica del rol en cada règim.
