# Verificació documental per al mòdul M05

**Data de consulta: 17/09/2026. Verificació documental d’abast delimitat; regles pendents d’aprovació CEDIAL.**

**Registre històric de verificació.** Les entrades i l’anàlisi IVDR d’aquest informe no pertanyen a l’abast actiu; el paquet M05 actual només incorpora les fonts MDR enumerades al seu manifest.

[Mòdul M05](../../../disseny/M05-qualificacio-mdr-ivdr/README.md) · [Catàleg](../../cataleg-mdr-ivdr-ia.md)

## Mètode i límits

S’han descarregat i obert els PDF oficials, comprovat portada i identificador de versió, llegit els apartats de qualificació utilitzats i calculat la seva empremta SHA-256. Les figures 1 i 2 de la guia s’han renderitzat i revisat visualment per comprovar les branques del diagrama. Les pàgines indicades són pàgines PDF (comptades des d’1); a la guia, la pàgina impresa és una menys.

Els textos consolidats de EUR-Lex són instruments documentals: els actes i correccions publicats al Diari Oficial són els textos autèntics. No es presenta aquesta còpia com una certificació jurídica ni com una auditoria de totes les obligacions. La guia MDCG no és vinculant.

L’accés automatitzat directe a EUR-Lex ha retornat una pantalla de verificació o fitxers buits en diverses peticions. S’han obtingut els PDF des dels identificadors i manifestacions oficials Cellar. Es conserven les respostes de metadades. No s’han conservat com a fonts els fitxers buits ni s’han substituït les lleis per webs privades.

La consolidació MDR del 19/07/2026 és posterior a la referència de 2025 enllaçada al repositori MDCG. La consolidació IVDR del 10/01/2025 figura com a versió actual a la pàgina EUR-Lex consultada. Una consulta global addicional de totes les consolidacions ha expirat: aquestes són les versions identificades i llegides, sense afirmar una comprovació exhaustiva de tots els actes posteriors. Abans d’activar regles en producció cal tancar aquesta comprovació de vigència.

## Fonts i apartats comprovats

### S01 · REF-DOC-001 · MDR — text consolidat

- Versió: 02017R0745-20260719 · 007.001.
- [PDF local](../../01_documents/mdr-ivdr/02017R0745-20260719.pdf) · [Origen oficial del fitxer](https://publications.europa.eu/resource/cellar/e56fc708-95ab-11f1-9262-01aa75ed71a1.0004.03/DOC_1).
- Apartats comprovats: Art. 1(1)–(7), art. 2(1), 2(2), 2(12), art. 5(4)–(5).
- Pàgines PDF: 2, 3, 5, 6, 7, 14, 15.
- SHA-256: `a8cca6f45159c678e2562ad5ad9140f4d1caad9b074ed97d78bc2b2347f912d0`.

### S02 · REF-DOC-002 · IVDR — text consolidat

- Versió: 02017R0746-20250110 · 005.001.
- [PDF local](../../01_documents/mdr-ivdr/02017R0746-20250110.pdf) · [Origen oficial del fitxer](https://publications.europa.eu/resource/cellar/bb7d3f94-cd06-11ef-be2a-01aa75ed71a1.0007.03/DOC_1).
- Apartats comprovats: Art. 1(1)–(4), art. 2(2), 2(4), 2(12), art. 5(4)–(5).
- Pàgines PDF: 2, 3, 4, 5, 13, 14.
- SHA-256: `c090a9ca8f2bd477a65a433dfb8a4589f00491462294306ede65b5943c5e0613`.

### S03 · REF-DOC-003 · MDCG 2019-11 rev.1

- Versió: Juny 2025 · rev.1.
- [PDF local](../../01_documents/mdr-ivdr/mdcg_2019_11_rev1_2025-06.pdf) · [Origen oficial del fitxer](https://health.ec.europa.eu/document/download/b45335c5-1679-4c71-a91c-fc7a4d37f12b_en?filename=mdcg_2019_11_en.pdf).
- Apartats comprovats: Seccions 2, 3–3.4, figures 1–2, secció 7.
- Pàgines PDF: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 23, 24.
- SHA-256: `ed60b2084a91648bf483eb6c33641e0635e51bfb9712f889124c279b1885f38d`.

## Evidències de procedència

- [Metadades d’identificació Cellar](identificadors-cellar.json).
- [Manifestacions angleses i fitxers Cellar](manifestacions-cellar.json).
- [Metadades de verificació estructurades](fonts-verificades.json).
- [Extractes de lectura amb pàgines](extractes-lectura.txt): còpia de consulta derivada dels PDF, no substitueix els originals.

Consulta de metadades feta sobre `https://publications.europa.eu/webapi/rdf/sparql`, amb identificadors CELEX exactes `02017R0745-20260719` i `02017R0746-20250110`; selecció de manifestacions angleses `pdfa2a`.

La revisió de la guia s’ha contrastat amb el [repositori oficial MDCG](https://health.ec.europa.eu/medical-devices-sector/new-regulations/guidance-mdcg-endorsed-documents-and-other-guidance_en), que continua llistant MDCG 2019-11 rev.1, juny de 2025.

## Ajustos respecte de l’aportació original

- La guia 2019-11 rev.1 inclou MDAI a l’abast i exemples; el seu annex IV és d’exemples de classificació, no un annex específic titulat MDAI.
- M05 només qualifica. No utilitza Regla 11 ni regles de classe IVDR, que corresponen a M06.
- La ponderació de fonts per separar MDR/IVDR és qualitativa i requereix justificació; no es basa en el nombre de variables ni en un percentatge.
- La manca d’evidència de rendiment o de CE no transforma un producte amb finalitat mèdica en producte no sanitari. La conformitat es revisa després.
- Les vies de control/accessori poden quedar regulades sense finalitat mèdica pròpia del software. Les sortides negatives de la via ordinària no les anul·len.

## Pendents abans d’aprovació del paquet

- Confirmació final de vigència normativa i actes posteriors per part del circuit regulador.
- Validació CEDIAL dels criteris operatius de suficiència d’evidència i reutilització.
- Revisió experta de casos límit i dels resultats esperats dels casos sintètics.
- Desenvolupar fora de M05 les condicions completes d’in house, classes, conformitat i obligacions.
