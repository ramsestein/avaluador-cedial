# Verificació tècnica M07 — 0.2.0

Data: 08/10/2026 · prototip MDR no aprovat.

`python3 -m unittest discover -s tests -v` ha completat **140 proves correctes** a tota la suite; **14** són de M07. S'exercita la cadena M05→M06→M07 per a les quatre classes MDR, la via ordinària, condicions in house, dades absents/contradictòries, dates, identitat i empremtes. També es verifica que les entrades amb règim IVDR antic es rebutgen.

Cinc exemples executables de `sortides/M07/` conserven entrada, resultat i informe: via ordinària IIa, in house completa i pendent, recerca i transferència externa.

Les proves són tècniques i sintètiques; no validen jurídicament la via, la legislació nacional, les evidències ni els revisors. Les vies especials i els supòsits no coberts continuen requerint revisió humana.
