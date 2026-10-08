# M05 — Qualificació de software MDR

Versió 0.2.0; especificació estructurada en `m05-*.json`.

| ID | Bloc | Pregunta | Quan es mostra | Evidència | Fets que alimenta |
|---|---|---|---|---|---|
| Q01 | Identificació | Quina solució, versió i funció concreta vols avaluar? | sempre | Fitxa de producte o memòria versionada. | identitat |
| Q02 | Identificació | Qui ha definit la finalitat de la solució i qui la desenvolupa o subministra? | sempre | Fabricant declarat o responsable de disseny; font de la declaració. | autor_finalitat |
| Q03 | Finalitat | Descriu què pretén aconseguir aquesta funció, per a quina població i en quin context. | sempre | Finalitat prevista en manual, memòria, etiqueta o materials comercials. | finalitat_clara, finalitat_medica |
| Q04 | Finalitat | Quina informació rep, què fa amb aquesta informació i quin resultat produeix? | sempre | Exemple fictici d’entrada/sortida i descripció funcional. | es_software, accio_mes_enlla |
| Q05 | Finalitat | Qui utilitza el resultat i quina decisió o actuació canvia? | sempre | Flux d’ús i destinataris del resultat. | benefici_individual, finalitat_medica |
| Q06 | Finalitat | L’ús previst per l’Hospital coincideix amb el descrit als documents de la solució? | sempre | Comparació de finalitats i documents contradictoris, si n’hi ha. | coherencia_finalitat |
| Q07 | Mòduls | Hi ha diverses funcions o mòduls? Indica quins s’activen, com es connecten i quins són necessaris per al funcionament. | sempre | Esquema de mòduls i límits de la unitat avaluada. | unitat_delimitada |
| Q08 | Funcions | Quines operacions fa la funció avaluada? | sempre | Exemple d’ús; no deduir la resposta només del nom comercial. | accio_mes_enlla |
| Q09 | Funcions | Si cerca, resumeix o modifica informació, com contribueix el resultat a l’actuació clínica? | Q08 inclou cerca, comunicació, modificació o altres funcions que cal aclarir | Exemple abans/després. Un resum clínic no és automàticament cerca simple. | accio_mes_enlla, finalitat_medica |
| Q10 | Funcions | El resultat s’utilitza per actuar sobre una persona concreta o només per a informació agregada/general? | sempre | Població destinatària i exemples ficticis. Si ambdues, delimitar funcions. | benefici_individual |
| Q11 | Finalitat | Quina funció prevista descriu millor el que fa? Explica la relació amb una malaltia, lesió o procés concret. | sempre | Declaració de finalitat; la selecció no és una qualificació jurídica. | finalitat_medica |
| Q12 | Relació amb dispositius | La funció opera, ajusta, controla o influeix un equip o dispositiu? Quin i de quina manera? | sempre | Identitat, finalitat i règim documentat de l’equip; interfície de control. | control_dispositiu, regim_dispositiu |
| Q13 | Relació amb dispositius | Està dissenyada específicament per permetre o ajudar directament la funció mèdica d’un dispositiu concret? | sempre | Manual de combinació o declaració del fabricant; no n’hi ha prou amb compatibilitat genèrica. | accessori, regim_dispositiu |
| Q14 | Relació amb dispositius | Forma part d’un producte combinat o inclou altres components regulats? | sempre | Configuració completa i límits de producte. | combinacio_integral, cas_especial |
| Q19 | Fase i ús | És consulta, desenvolupament, recerca, pilot o ús assistencial? Els resultats poden influir decisions sobre persones? | sempre | Protocol, entorn i ús previst; no cal aportar dades identificatives de pacients. | fase, recerca_declarada |
| Q20 | Fase i ús | Es desenvolupa i s’utilitza dins la mateixa entitat jurídica? Es comparteix o es preveu transferir a tercers? | sempre | Entitats implicades; activa revisió posterior de la via in house. | intern_declarat |
| Q21 | Classificació prèvia | Existeix una qualificació MDR anterior? Aporta qui la va emetre, la justificació, la versió i la finalitat cobertes. | sempre | Declaració, informe o dictamen existent. L’absència de CE no resol la qualificació. | qualificacio_previa |
| Q22 | Canvis | Què ha canviat respecte de la versió o finalitat avaluada anteriorment? | Q21 aporta una qualificació prèvia | Registre de canvis, integracions i usos nous. | previ_reutilitzable |
| Q23 | Casos especials | Hi ha dubtes o circumstàncies no descrites: ús exclusiu de recerca, equip sense finalitat mèdica, producte combinat o desacord amb el fabricant? | sempre | Descripció i documentació que permetin al revisor estudiar excepcions i límits. | cas_especial |
| Q24 | Evidències | Quins documents sustenten les respostes i on es troba la informació rellevant? | sempre | ID, títol, versió, data, pàgina/apartat i enllaç local de cada evidència. | evidencies_verificables |
