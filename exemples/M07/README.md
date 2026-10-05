# Exemples M07

Tots els fets i evidències són sintètics. No reutilitzar les respostes de prova en un expedient real.

| Entrada | Resultat esperat | Informe |
|---|---|---|
| `ordinaria-IIa.json` | Via ordinària, organisme notificat requerit | [Llegir](../../sortides/M07/demo-ordinaria-IIa-v0.1.0/informe.md) |
| `in-house-mdr.json` | Via 5(5) sustentada pels fets de prova | [Llegir](../../sortides/M07/demo-in-house-mdr-v0.1.0/informe.md) |
| `in-house-pendent.json` | Informe nacional pendent, via sense tancar | [Llegir](../../sortides/M07/demo-in-house-pendent-v0.1.0/informe.md) |
| `transferencia-externa.json` | Condició de no transferència incomplerta, revisió | [Llegir](../../sortides/M07/demo-transferencia-externa-v0.1.0/informe.md) |
| `ivdr-calendari.json` | Condició d’equivalència futura segons paquet fixat | [Llegir](../../sortides/M07/demo-ivdr-calendari-v0.1.0/informe.md) |
| `recerca.json` | Revisió de la via de recerca | [Llegir](../../sortides/M07/demo-recerca-v0.1.0/informe.md) |

Execució: `python3 -m motor_cedial exemples/M07/ordinaria-IIa.json --modul M07 --sortida sortides/M07/nova-prova`.

La carpeta de sortida ha de ser nova. Es conserven entrada, resultat complet i informe. No hi ha encara una interfície web del formulari.
