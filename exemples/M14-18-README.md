# Proves ràpides M14–M18

Des de l’arrel del projecte, executa cada exemple amb una carpeta de sortida nova:

```sh
python3 -m motor_cedial exemples/M14/obligacions-pendent.json --modul M14 --sortida sortides/prova-M14
python3 -m motor_cedial exemples/M15/evidencies-pendent.json --modul M15 --sortida sortides/prova-M15
python3 -m motor_cedial exemples/M16/proposta-pendent.json --modul M16 --sortida sortides/prova-M16
python3 -m motor_cedial exemples/M17/validacio-pendent.json --modul M17 --sortida sortides/prova-M17
python3 -m motor_cedial exemples/M18/seguiment-sense-canvis.json --modul M18 --sortida sortides/prova-M18
```

Cada execució crea `entrada.json`, `resultat.json` i `informe.md`. Els primers quatre exemples han de quedar pendents; M18 ha de retornar `seguiment_actiu`. Això és intencionat: els exemples no contenen un paquet normatiu aprovat ni una decisió institucional real.
