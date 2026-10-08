/* Descripcions de referència per a les files generades de M06-Q12.
 * Síntesis orientatives de l'Annex VIII; no substitueixen el text legal,
 * la guia aplicable ni una classificació formal. */
(() => {
  const mdr = {
    '1':['Dispositiu no invasiu','Aplica si el producte no entra al cos; justifica si cap altra regla més específica és aplicable.'],
    '2':['Canalització o emmagatzematge de fluids, cèl·lules o teixits','Indica si canalitza o conserva sang, fluids, cèl·lules, teixits o gasos per a una infusió, administració o introducció posterior.'],
    '3':['Modificació biològica o química de sang, fluids o teixits','Indica si modifica la composició biològica o química de materials destinats a reintroduir-se al cos.'],
    '4':['Dispositiu invasiu no quirúrgic','Indica si s’introdueix parcialment o totalment al cos per una via no quirúrgica.'],
    '5':['Dispositiu invasiu per un orifici corporal','Indica si s’utilitza en un orifici corporal, excloent els invasius quirúrgics.'],
    '6':['Dispositiu invasiu quirúrgic d’ús transitori','Indica si s’introdueix durant una intervenció quirúrgica i la durada prevista.'],
    '7':['Dispositiu invasiu quirúrgic de curta durada','Indica si és invasiu quirúrgic i previst per a un ús continuat de curta durada.'],
    '8':['Dispositiu implantable o invasiu quirúrgic de llarga durada','Indica si és implantable o invasiu quirúrgic de llarga durada.'],
    '9':['Dispositiu terapèutic actiu','Indica si administra o intercanvia energia per tractar o alleujar, i el risc associat.'],
    '10':['Dispositiu actiu de diagnòstic o monitoratge','Indica si aporta energia, fa diagnòstic/monitoratge o influeix en radiologia diagnòstica o intervencionista.'],
    '11a':['Software per a decisions diagnòstiques o terapèutiques','Indica si la informació del software s’usa en decisions diagnòstiques o terapèutiques i l’impacte possible d’un error.'],
    '11b':['Software de monitoratge fisiològic','Indica si monitoritza processos fisiològics i si vigila paràmetres vitals amb perill immediat.'],
    '11c':['Altres softwares','Indica per què no s’apliquen les branques 11a o 11b ni una regla de risc superior.'],
    '12':['Dispositiu actiu que administra o retira substàncies','Indica si administra o retira medicaments, fluids corporals o substàncies, i si la manera d’actuar pot ser perillosa.'],
    '13':['Altres dispositius actius','Indica si és un dispositiu actiu no cobert per les regles específiques anteriors.'],
    '14':['Dispositiu amb substància medicinal accessòria','Indica si incorpora integralment una substància que seria medicinal per separat i que té acció accessòria.'],
    '15':['Anticoncepció o prevenció d’ITS','Indica si la finalitat és anticoncepció o prevenció d’infeccions de transmissió sexual; especifica si és implantable o invasiu de llarga durada.'],
    '16':['Desinfecció, neteja o esterilització','Indica si té aquesta finalitat respecte de lents de contacte o de dispositius mèdics.'],
    '17':['Registre d’imatges diagnòstiques de raigs X','Indica si registra específicament imatges generades per radiació de raigs X.'],
    '18':['Teixits o cèl·lules d’origen humà o animal','Indica si el producte incorpora o està fabricat amb teixits/cèl·lules o derivats, i la seva condició.'],
    '19':['Nanomaterials','Indica si incorpora o consisteix en nanomaterials i el potencial d’exposició interna.'],
    '20':['Administració de medicaments per inhalació','Indica si administra medicaments per inhalació i la rellevància per a eficàcia, seguretat o condició vital.'],
    '21':['Substàncies absorbides o dispersades al cos','Indica si introdueix substàncies per un orifici o la pell amb absorció o dispersió local al cos.'],
    '22':['Teràpia activa amb diagnòstic integrat','Indica si un diagnòstic integrat determina significativament la gestió del pacient, per exemple en un sistema de bucle tancat.']
  };
  const groups = Array.from({length:22},(_,i)=>{
    const rule=String(i+1);
    return {regla:rule,titol:rule==='11'?'Software':mdr[rule][0],criteris:rule==='11'?['11a','11b','11c']:[rule]};
  });
  window.CEDIAL_M06_SCREEN_CONTEXT = {cribratge_mdr:mdr};
  window.CEDIAL_M06_SCREEN_GROUPS = {cribratge_mdr:groups};
})();
