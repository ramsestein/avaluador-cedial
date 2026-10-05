# M05 — Formulari de qualificació MDR/IVDR

[Inici](README.md) · [Taules](taules-decisio.md)

## Instruccions

Omplir una vegada per funció o mòdul avaluat. Es pot respondre «desconegut» i aportar aclariments. No incloure dades identificatives de pacients: utilitzar exemples ficticis. Les preguntes condicionals s’oculten només si la branca està descartada; si és desconeguda es mantenen com a pendents.

El JSON conserva tipus, opcions, visibilitat, evidències i fets. El [formulari HTML local](../../formulari/README.md) permet recollir les respostes com a declaracions; no converteix text lliure en fets verificats ni substitueix el contracte M05.

## Q01 · Identificació

**Quina solució, versió i funció concreta vols avaluar?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Fitxa de producte o memòria versionada.
- Alimenta: identitat.

Resposta: ____________________

## Q02 · Identificació

**Qui ha definit la finalitat de la solució i qui la desenvolupa o subministra?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Fabricant declarat o responsable de disseny; font de la declaració.
- Alimenta: autor_finalitat.

Resposta: ____________________

## Q03 · Finalitat

**Descriu què pretén aconseguir aquesta funció, per a quina població i en quin context.**

- Tipus: text.
- Quan es mostra: sempre.
- Evidència: Finalitat prevista en manual, memòria, etiqueta o materials comercials.
- Alimenta: finalitat_clara, finalitat_medica.

Resposta: ____________________

## Q04 · Finalitat

**Quina informació rep, què fa amb aquesta informació i quin resultat produeix?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Exemple fictici d’entrada/sortida i descripció funcional.
- Alimenta: es_software, accio_mes_enlla.

Resposta: ____________________

## Q05 · Finalitat

**Qui utilitza el resultat i quina decisió o actuació canvia?**

- Tipus: text.
- Quan es mostra: sempre.
- Evidència: Flux d’ús i destinataris del resultat.
- Alimenta: benefici_individual, finalitat_medica.

Resposta: ____________________

## Q06 · Finalitat

**L’ús previst per l’Hospital coincideix amb el descrit als documents de la solució?**

- Tipus: seleccio.
- Quan es mostra: sempre.
- Evidència: Comparació de finalitats i documents contradictoris, si n’hi ha.
- Alimenta: coherencia_finalitat.
- Opcions: si, no, desconegut.

Resposta: ____________________

## Q07 · Mòduls

**Hi ha diverses funcions o mòduls? Indica quins s’activen, com es connecten i quins són necessaris per al funcionament.**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Esquema de mòduls i límits de la unitat avaluada.
- Alimenta: unitat_delimitada.

Resposta: ____________________

## Q08 · Funcions

**Quines operacions fa la funció avaluada?**

- Tipus: multiseleccio.
- Quan es mostra: sempre.
- Evidència: Exemple d’ús; no deduir la resposta només del nom comercial.
- Alimenta: accio_mes_enlla.
- Opcions: emmagatzema, arxiva, comunica, cerca_simple, compressio_sense_perdua, calcula, interpreta, prediu, recomana, modifica_representacio, administra_terapia, controla_dispositiu, altres, desconegut.

Resposta: ____________________

## Q09 · Funcions

**Si cerca, resumeix o modifica informació, com contribueix el resultat a l’actuació clínica?**

- Tipus: text.
- Quan es mostra: Q08 inclou cerca, comunicació, modificació o altres funcions que cal aclarir.
- Evidència: Exemple abans/després. Un resum clínic no és automàticament cerca simple.
- Alimenta: accio_mes_enlla, finalitat_medica.

Resposta: ____________________

## Q10 · Funcions

**El resultat s’utilitza per actuar sobre una persona concreta o només per a informació agregada/general?**

- Tipus: seleccio.
- Quan es mostra: sempre.
- Evidència: Població destinatària i exemples ficticis. Si ambdues, delimitar funcions.
- Alimenta: benefici_individual.
- Opcions: individual, nomes_agregada_general, ambdues, desconegut.

Resposta: ____________________

## Q11 · Finalitat

**Quina funció prevista descriu millor el que fa? Explica la relació amb una malaltia, lesió o procés concret.**

- Tipus: multiseleccio.
- Quan es mostra: sempre.
- Evidència: Declaració de finalitat; la selecció no és una qualificació jurídica.
- Alimenta: finalitat_medica.
- Opcions: diagnostic, prevencio, monitoratge, prediccio_pronostic, tractament_alleujament, lesio_discapacitat, anatomia_proces_fisiologic_patologic, informacio_in_vitro, control_suport_concepcio, neteja_desinfeccio_esterilitzacio_dispositiu, gestio_administrativa, benestar_general, altres, desconegut.

Resposta: ____________________

## Q12 · Relació amb dispositius

**La funció opera, ajusta, controla o influeix un equip o dispositiu? Quin i de quina manera?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Identitat, finalitat i règim documentat de l’equip; interfície de control.
- Alimenta: control_dispositiu, regim_dispositiu.

Resposta: ____________________

## Q13 · Relació amb dispositius

**Està dissenyada específicament per permetre o ajudar directament la funció mèdica d’un dispositiu concret?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Manual de combinació o declaració del fabricant; no n’hi ha prou amb compatibilitat genèrica.
- Alimenta: accessori, regim_dispositiu.

Resposta: ____________________

## Q14 · Relació amb dispositius

**Forma part d’un producte combinat? Inclou alhora components mèdics i de diagnòstic in vitro, o altres components regulats?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Configuració completa i límits de producte.
- Alimenta: combinacio_integral, cas_especial.

Resposta: ____________________

## Q15 · Dades in vitro

**Utilitza dades d’anàlisi de mostres humanes? Identifica mostres, proves i dispositius d’origen.**

- Tipus: llista_objectes.
- Quan es mostra: sempre.
- Evidència: Mapa de dades; distingir dades d’entrenament de les entrades que generen el resultat en ús.
- Alimenta: origen_ivd, fonts_dades.

Resposta: ____________________

## Q16 · Dades in vitro

**Per a què serveix la informació obtinguda d’aquestes dades?**

- Tipus: multiseleccio.
- Quan es mostra: Q15 indica dades in vitro o el revisor identifica possible finalitat IVD.
- Evidència: Finalitat declarada i exemple de sortida.
- Alimenta: finalitat_ivd.
- Opcions: estat_fisiologic_patologic, alteracio_congenita, predisposicio_malaltia, seguretat_compatibilitat_receptor, resposta_reaccio_tractament, definicio_monitoratge_terapia, cap, desconegut.

Resposta: ____________________

## Q17 · Dades in vitro

**El resultat es basa només en dades obtingudes de dispositius IVD o també en altres fonts? Detalla-les.**

- Tipus: seleccio_i_text.
- Quan es mostra: Q15 indica dades in vitro o hi ha possible finalitat IVD.
- Evidència: Llista exhaustiva d’entrades en ús; identificar dades administratives auxiliars.
- Alimenta: composicio_fonts.
- Opcions: nomes_ivd, mixtes, sense_ivd, origen_pendent.

Resposta: ____________________

## Q18 · Dades in vitro

**Si combina fonts, quina aportació fa cadascuna per assolir la finalitat? Què passaria si no s’utilitzés?**

- Tipus: taula.
- Quan es mostra: Q17 = mixtes.
- Evidència: Justificació qualitativa del fabricant/responsable. No calcular percentatges de columnes ni llindars.
- Alimenta: predomini_qualitatiu.

Resposta: ____________________

## Q19 · Fase i ús

**És consulta, desenvolupament, recerca, pilot o ús assistencial? Els resultats poden influir decisions sobre persones?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Protocol, entorn i ús previst; no cal aportar dades identificatives de pacients.
- Alimenta: fase, recerca_declarada.

Resposta: ____________________

## Q20 · Fase i ús

**Es desenvolupa i s’utilitza dins la mateixa entitat jurídica? Es comparteix o es preveu transferir a tercers?**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Entitats implicades; activa revisió posterior de la via in house.
- Alimenta: intern_declarat.

Resposta: ____________________

## Q21 · Classificació prèvia

**Existeix una qualificació MDR/IVDR anterior? Aporta qui la va emetre, la justificació, la versió i la finalitat cobertes.**

- Tipus: objecte.
- Quan es mostra: sempre.
- Evidència: Declaració, informe o dictamen existent. L’absència de CE no resol la qualificació.
- Alimenta: qualificacio_previa.

Resposta: ____________________

## Q22 · Canvis

**Què ha canviat respecte de la versió o finalitat avaluada anteriorment?**

- Tipus: text.
- Quan es mostra: Q21 aporta una qualificació prèvia.
- Evidència: Registre de canvis, integracions i usos nous.
- Alimenta: previ_reutilitzable.

Resposta: ____________________

## Q23 · Casos especials

**Hi ha dubtes o circumstàncies no descrites: ús exclusiu de recerca, equip sense finalitat mèdica, producte combinat o desacord amb el fabricant?**

- Tipus: text.
- Quan es mostra: sempre.
- Evidència: Descripció i documentació que permetin al revisor estudiar excepcions i límits.
- Alimenta: cas_especial, exclusio_ivdr.

Resposta: ____________________

## Q24 · Evidències

**Quins documents sustenten les respostes i on es troba la informació rellevant?**

- Tipus: llista_objectes.
- Quan es mostra: sempre.
- Evidència: ID, títol, versió, data, pàgina/apartat i enllaç local de cada evidència.
- Alimenta: evidencies_verificables.

Resposta: ____________________

## Camps reservats al revisor

| Fet derivat | Validació necessària |
|---|---|
| Finalitat mèdica pròpia | Encaix motivat amb definició i document de finalitat |
| Acció més enllà de gestió elemental | Operació real, exemple i contribució clínica; no inferir de la tecnologia |
| Benefici individual | Destinatari de l’acció, no simplement presència de dades individuals |
| Accessori / control / component | Vincle específic amb dispositiu i identitat/règim d’aquest |
| Finalitat IVD i origen de dades | Encaix amb art.2(2) i procedència de les entrades en ús |
| Predomini qualitatiu | Contribució a la finalitat; justificació explícita, sense llindar numèric |
| Casos especials i exclusions | Revisió d’àmbit; si no cobert, derivació |
| Reutilització prèvia | Correspondència d’abast, finalitat, versió i fonament |

Per a cada fet: valor, estat (`declarat`, `verificat`, `contradictori`, `desconegut`), evidència i localitzador, justificació, revisor i data. El motor no tracta un `declarat` com un `verificat`.
