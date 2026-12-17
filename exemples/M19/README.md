# M19 — casos sintètics

Els fitxers d’aquesta carpeta són expedients ficticis per comprovar el motor M19. Els noms, identificadors, documents i URLs no corresponen a productes reals ni acrediten cap conformitat.

| Cas | Via | Resultat esperat |
|---|---|---|
| [`annex-i-mdr-iia-alt-risc.json`](annex-i-mdr-iia-alt-risc.json) | Annex I, MDR IIa | `dictamen_favorable_condicionado` amb proveïdor, desplegador hospitalari i condicions de l’article 26 |
| [`annex-iii-alt-risc.json`](annex-iii-alt-risc.json) | Annex III | `dictamen_favorable_condicionado` amb proveïdor, desplegador hospitalari i articles 26, 27 i 49(3) |
| [`baix-risc.json`](baix-risc.json) | Baix risc: el revisor confirma que no encaixa a l’Annex III | `dictamen_favorable` |

Executa des de l’arrel del projecte, amb una carpeta de sortida nova:

```sh
python -m motor_cedial exemples/M19/annex-i-mdr-iia-alt-risc.json --modul M19 --sortida sortides/local/M19-annex-i
```

Si el resultat és favorable, la sortida inclou `dictamen.md`; en una consulta inicial favorable seria `orientacio.md`. El pas de firma interna es fa després, sense modificar el borrador:

Els dos casos d’alt risc inclouen l’entrada M19 vigent `actors_ia` (versió `2.2`): un proveïdor i el desplegador `Consorci Hospital Clínic de Barcelona` (`Q0802070C`). També poden incloure els altres rols declarats de la Llei d’IA. El motor valida els quatre camps de cada actor i només mostra al dictamen el nom, l’identificador i el rol.

```sh
python -m motor_cedial --signar-m19 sortides/local/M19-annex-i --nom-signant "Nom" --carrec-signant "Càrrec" --data-firma 2028-09-02 --firma "CONFIRMACIO-001"
```

La signatura de prova genera `dictamen-signat.md` i `signatura.json`; no és una signatura electrònica qualificada.
