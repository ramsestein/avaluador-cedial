# Prova sintètica d’actors i rols

Cap dada o evidència és real; les revisions verificades són hipòtesis de prova.

- `formulari-revisat-actors.json`: carrega’l al revisor per veure Q02 amb text original, dos actors i quatre rols revisats. Es poden editar i exportar com a entrada M04.
- `entrada-actors-rols.json`: entrada M04-1.0 generada pel constructor del revisor i acceptada pel motor 0.2.0; es pot carregar al pipeline.

Execució des de l’arrel del projecte, amb una carpeta de sortida nova:

```sh
python3 -m motor_cedial exemples/M04/entrada-actors-rols.json --modul M04 --sortida sortides/M04/prova-actors-001
```

Resultat esperat: inventari `resolt`, quatre rols revisats, fonts per rol i traspassos parcials M07/M09/M13/M14. No acredita classificació de producte, risc d’IA, in house ni obligacions. Per provar pendents o contradiccions, canvia l’estat d’una fila al revisor i exporta una nova entrada.
