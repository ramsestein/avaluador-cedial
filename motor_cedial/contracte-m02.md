# Entrada M02 — M02-1.0

L’entrada té exactament `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `evidencies` i `fets`. Cada fet té `valor`, `estat`, `evidencies` i, quan correspongui, `revisor`, `data_revisio` i `justificacio`.

Els estats admesos són `verificat`, `declarat`, `desconegut` i `contradictori`. Un fet `desconegut` té `valor: null`; un fet verificat exigeix valor, evidència existent i metadades de revisió completes. M02 no interpreta el significat jurídic dels valors.
