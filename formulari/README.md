# Formulari HTML CEDIAL

Obre [el formulari](index.html) en un navegador. És un únic fitxer, no necessita xarxa ni servidor i no envia informació a cap servei.

A l’aplicació construïda (`python portal/construeix.py`), la pàgina rep a més el botó «Continua al revisor →», que desa les respostes a l’expedient i obre el revisor: a la carpeta `formulari` del servidor, si el lloc el serveix `portal/serveix.py`, o a la pestanya del navegador. Vegeu [motor/README.md](../motor/README.md) i [portal/README.md](../portal/README.md#les-carpetes-de-lexpedient).

Recull les preguntes M05–M13 com a declaracions del sol·licitant. Per al software comercialitzat amb IA, la ruta de software comercialitzat recull a més el que el revisor necessita per a la revisió comercial, que és l’entrada de M19 ([contracte](../motor_cedial/contracte-m19.md)). El navegador en desa un esborrany local i permet descarregar/importar un JSON de preparació. Aquest JSON **no** és una entrada executable dels mòduls ni substitueix les revisions, les evidències o el dictamen del CEDIAL.

Un revisor ha de contrastar les declaracions i construir els fets verificats seguint els contractes de [M05](../motor_cedial/contracte-entrada.md), [M06](../motor_cedial/contracte-m06.md), [M07](../motor_cedial/contracte-m07.md), [M08](../motor_cedial/contracte-m08.md), [M09](../motor_cedial/contracte-m09.md), [M10](../motor_cedial/contracte-m10.md), [M11](../motor_cedial/contracte-m11.md), [M12](../motor_cedial/contracte-m12.md) i [M13](../motor_cedial/contracte-m13.md). El formulari no calcula qualificacions, classes, necessitat d’organisme notificat, àmbit, risc ni obligacions de l’AI Act.

Per protegir la confidencialitat, no hi incloguis dades identificatives de pacients. En una futura integració institucional caldrà definir autenticació, expedients, permisos, retenció i circuit de revisió; el formulari local no els implementa.
