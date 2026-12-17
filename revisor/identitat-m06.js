// Keep Q01's declaration while making M06-Q01 the visible identity check.
// The executable boolean remains unitat_delimitada.
(() => {
  const contract = window.CEDIAL_REVISOR_CONTRACT;
  if (!contract || !contract.load) return;
  const originalLoad = contract.load;
  contract.load = value => {
    // Anything that is not a JSON object is rejected by the reviewer itself, before it touches the session.
    if (!value || typeof value !== 'object' || Array.isArray(value)) return originalLoad(value);
    // Commercial software has its own review: the in-house identity mapping does not apply.
    if (contract.isCommercial(value)) return originalLoad(value);
    const input = JSON.parse(JSON.stringify(value));
    const answers = input.respostes || {};
    const q01 = answers.Q01;
    if (q01) {
      const m06 = answers['M06-Q01'] || { declaracio: '' };
      const q01Text = typeof q01.declaracio === 'string' ? q01.declaracio : JSON.stringify(q01.declaracio || '');
      const m06Text = typeof m06.declaracio === 'string' ? m06.declaracio : JSON.stringify(m06.declaracio || '');
      answers['M06-Q01'] = { ...m06, declaracio: [
        q01Text ? `Q01 · Declaració d’identitat: ${q01Text}` : '',
        m06Text ? `Declaració de M06-Q01 (unitat a classificar): ${m06Text}` : ''
      ].filter(Boolean).join('\n') };
      delete answers.Q01;
      input.respostes = answers;
    }
    // These M05 facts are derived from several narrative answers. Create an
    // explicit review row instead of silently losing them during mapping.
    input.fets = { ...(input.fets || {}) };
    const textOf = ids => ids.map(id => answers[id]?.declaracio).filter(Boolean).map(v => typeof v === 'string' ? v : JSON.stringify(v)).join('\n');
    const derived = {
      ruo_conflictiu: { pregunta_id: 'Q23', declaracio: textOf(['Q03','Q06','Q19','Q23']), valor: null },
      control_dispositiu: { pregunta_id: 'Q12', declaracio: textOf(['Q12','Q13','Q14']), valor: null },
      regim_dispositiu: { pregunta_id: 'Q12', declaracio: textOf(['Q12','Q13']), valor: null }
    };
    for (const [key, fact] of Object.entries(derived)) {
      if (fact.declaracio && !input.fets[key]) input.fets[key] = { ...fact, estat: 'declarat', evidencies: [], justificacio: 'Derivat de la declaració del peticionari; pendent de revisió.' };
    }
    originalLoad(input);
  };
  const file = document.getElementById('file');
  if (file) file.onchange = event => {
    const selected = event.target.files[0];
    if (!selected) return;
    const reader = new FileReader();
    reader.onload = () => {
      try { contract.load(JSON.parse(reader.result)); }
      catch (error) { document.getElementById('status').textContent = `Error llegint ${selected.name}: ${error.message}`; }
    };
    reader.onerror = () => { document.getElementById('status').textContent = `No s’ha pogut llegir ${selected.name}`; };
    reader.readAsText(selected);
    // Allow choosing the same file again, for example after editing it.
    event.target.value = '';
  };
})();
