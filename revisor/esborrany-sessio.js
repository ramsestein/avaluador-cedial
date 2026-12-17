// Conserva l'expedient i la revisió mentre aquesta pestanya continua oberta.
(() => {
  const contract = window.CEDIAL_REVISOR_CONTRACT;
  if (!contract) return;
  let storage;
  try { storage = window.sessionStorage; } catch (_) { return; }
  if (!storage) return;

  const key = 'cedial-revisor-esborrany-1.0';
  const originalLoad = contract.load;
  let loaded = false, original = null, timer;
  const copy = value => JSON.parse(JSON.stringify(value));
  const status = message => { document.getElementById('status').textContent = message; };

  function saveDraft() {
    if (!loaded) return;
    clearTimeout(timer);
    try {
      storage.setItem(key, JSON.stringify({
        tipus:'esborrany-sessio-revisor-1.0',
        font:original,
        entrada_revisada:contract.build()
      }));
    } catch (_) {
      status('No s’ha pogut conservar l’esborrany en aquesta pestanya. Utilitza «Desa supervisió» abans de recarregar.');
    }
  }
  function scheduleSave() {
    if (!loaded) return;
    clearTimeout(timer);
    timer = setTimeout(saveDraft, 200);
  }

  contract.load = value => {
    const result = originalLoad(value);
    original = copy(value.font || value.entrada_revisada || value);
    loaded = true;
    saveDraft();
    return result;
  };
  document.addEventListener('input', scheduleSave);
  document.addEventListener('change', scheduleSave);
  document.addEventListener('click', event => {
    if (event.target.closest?.('button')) scheduleSave();
  });
  window.addEventListener('beforeunload', saveDraft);
  window.addEventListener('pagehide', saveDraft);

  try {
    const raw = storage.getItem(key);
    if (!raw) return;
    const saved = JSON.parse(raw);
    if (saved.tipus !== 'esborrany-sessio-revisor-1.0' || !saved.entrada_revisada || typeof saved.entrada_revisada !== 'object' || Array.isArray(saved.entrada_revisada)) {
      throw Error('Esborrany no reconegut.');
    }
    contract.load(saved);
    status('S’ha recuperat l’expedient i la revisió d’aquesta pestanya.');
  } catch (_) {
    status('No s’ha pogut recuperar l’esborrany d’aquesta pestanya. Carrega el JSON desat.');
  }
})();
