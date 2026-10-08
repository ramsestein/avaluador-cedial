# Exemples executables M06

Tots són sintètics: els revisors i les evidències són ficticis. Serveixen per provar el motor, no per justificar cap producte real.

| Entrada | Resultat esperat |
|---|---|
| [diagnostic-III.json](diagnostic-III.json) | MDR III, sota les hipòtesis d’impacte revisades; [informe](../../sortides/M06/demo-diagnostic-III-v0.2.0/informe.md) |
| [impacte-pendent.json](impacte-pendent.json) | Pendent; conserva candidata IIa, sense classe proposada; [informe](../../sortides/M06/demo-impacte-pendent-v0.2.0/informe.md) |
| [classe-previa-discrepant.json](classe-previa-discrepant.json) | Revisió experta; classe aportada diferent del càlcul; [informe](../../sortides/M06/demo-classe-previa-discrepant-v0.2.0/informe.md) |
| [plantilla-pendent.json](plantilla-pendent.json) | Plantilla sense verificacions; pendent de M05 i d’identitat |

Exemple d’ús des de l’arrel del projecte:

```sh
python3 -m motor_cedial exemples/M06/diagnostic-III.json --modul M06 --sortida sortides/M06/prova-nova
```

La carpeta de sortida ha de ser nova. El [contracte d’entrada](../../motor_cedial/contracte-m06.md) explica els camps i la preparació de l’empremta M05. Si es modifica l’entrada M05, s’ha de tornar a executar la qualificació i registrar el resultat real; aquesta empremta d’un cas és diferent del lock del paquet normatiu.
