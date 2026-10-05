# Verificació tècnica M07 · 17/09/2026

Resultat: **58 proves correctes** amb `python3 -m unittest discover -s tests -v`: 23 M05, 20 M06 i 15 M07. Inclouen múltiples subcasos; el nombre de proves no representa el nombre de regles jurídiques validades.

S’ha exercitat la cadena real M05 → M06 → M07 per a les vuit classes. IVDR A s’ha provat amb software de control i classe del dispositiu revisada; no s’ha forçat una classe A independent fora de la cobertura M06. S’han provat condicions in house, dates, mancances, contradiccions, identitats, integritat, absència de xarxa i conservació de sortides.

Sis exemples s’han executat mitjançant l’entrada pública del programa i s’han llegit els informes ordinari i pendent. Cada exemple conserva entrada, resultat i informe a `sortides/M07/`.

El primer lock M07 fixa nou documents: taules, formulari, manifest de fonts, contracte, política, lock M06 i tres PDF. Els locks M05 i M06 es conserven sense regeneració. Les proves d’integritat acrediten que una modificació de taula produeix error i no repara el lock.

Límits: validació tècnica amb dades sintètiques, sense casos reals ni autenticació documental. No és una aprovació jurídica o institucional. Legislació nacional, rols M04 i vies especials continuen requerint revisió humana; la matriu global d’obligacions i el risc IA encara no estan implementats.
