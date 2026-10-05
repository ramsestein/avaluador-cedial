# M08 — Identificar sistema d’IA i models

Prototip executable 0.1.0, no aprovat. Avalua una unitat delimitada sense dependre de M05–M07: la qualificació com a producte sanitari i com a sistema d’IA són decisions independents.

- [Taules de decisió](taules-decisio.json): 14 regles amb fonts i localitzadors.
- [Formulari estructurat](formulari.json): 13 preguntes per al sol·licitant i revisor.
- [Contracte executable](../../motor_cedial/contracte-m08.md).
- [Política de disseny](../decisions/P-M08-001-sistema-ia.md).
- [Verificació documental](../../referencies/04_notes/verificacio-m08-2026-09-17/README.md).
- [Casos de validació](casos-validacio.md).

M08 només retorna `sistema_ia`, `no_sistema_ia`, `pendent_informacio` o `revisio_experta`. No determina l’àmbit territorial o material de l’AI Act, les pràctiques prohibides, el risc, GPAI, rols o obligacions: això correspon a M09–M14.

L’adaptabilitat després del desplegament és un perfil, no un requisit necessari. La inferència és imprescindible. Els sistemes de processament bàsic, les regles explícites definides només per persones i la manca d’autonomia poden portar a `no_sistema_ia` si tots els fets necessaris estan revisats. Optimització, predicció simple, tècnica mixta o una arquitectura ambigua requereixen revisió experta.
