(() => {
// Future business forms opt in with data-draft-key. Never attach this to login.
// Local storage survives a connection loss; server drafts survive logout.
document.querySelectorAll('form[data-draft-key]').forEach(form => {
  const key = form.dataset.draftKey;
  const storageKey = `nt-draft:${form.dataset.draftUser}:${key}`;
  const endpoint = `/nhap/${encodeURIComponent(key)}/`;
  const token = form.querySelector('[name="csrfmiddlewaretoken"]').value;
  const fields = [...form.querySelectorAll('[data-draft-field]')];
  let touched = false, dirty = false, retired = false, pending = null;
  let ready = Promise.resolve();
  let saving = Promise.resolve();
  function readFields() { return Object.fromEntries(fields.filter(field => field.type !== 'radio' || field.checked).map(field => [field.name, field.hasAttribute('data-money') ? window.NTMoney.raw(field) : field.value])); }
  function saveLocal(payload) {
    try { localStorage.setItem(storageKey, JSON.stringify(payload)); } catch {}
  }
  function queueSave() {
    if (retired || !form.isConnected) return Promise.resolve();
    const payload = readFields(), body = JSON.stringify(payload);
    saveLocal(payload);
    saving = saving.catch(() => {}).then(async () => {
      if (retired) return;
      const response = await window.NTHttp.saveDraft(endpoint, token, body);
      if (!response.ok) throw new Error('Không lưu được bản nháp');
      if (JSON.stringify(readFields()) === body) dirty = false;
    });
    return saving;
  }
  form.flushDraft = async () => { clearTimeout(pending); await ready; if (!retired && dirty) await queueSave(); else await saving; };
  form.retireDraft = () => { retired = true; dirty = false; clearTimeout(pending); };
  function changed() {
    touched = true; dirty = true;
    clearTimeout(pending);
    saveLocal(readFields());
    pending = setTimeout(() => queueSave().catch(() => {}), 350);
  }
  form.addEventListener('input', changed);
  form.addEventListener('change', changed);
  document.addEventListener('click', async event => {
    const link = event.target.closest('a[href]');
    if (!form.isConnected || retired || event.defaultPrevented || !link || link.target || link.hasAttribute('download') || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || link.getAttribute('href').startsWith('#')) return;
    event.preventDefault();
    try { await form.flushDraft(); location.href = link.href; }
    catch { form.dispatchEvent(new CustomEvent('draft-save-error')); }
  });
  window.addEventListener('online', () => { if (form.isConnected && dirty && !retired) queueSave().catch(() => {}); });
  window.addEventListener('pagehide', () => {
    if (!form.isConnected || !dirty || retired) return;
    const payload = readFields(); saveLocal(payload);
    window.NTHttp.saveDraft(endpoint, token, JSON.stringify(payload), true).catch(() => {});
  });
  ready = (async () => {
    let payload = {};
    try { payload = (await (await fetch(endpoint)).json()).payload || {}; } catch {}
    let localPending = false;
    try {
      const local = JSON.parse(localStorage.getItem(storageKey));
      if (local) { localPending = JSON.stringify(local) !== JSON.stringify(payload); payload = local; }
    } catch {}
    if (!form.isConnected) return;
    if (!touched && form.dataset.bound !== 'true') fields.forEach(field => {
      if (payload[field.name] !== undefined) {
        if (field.type === 'radio') field.checked = field.value === payload[field.name];
        else field.value = payload[field.name];
      }
    });
    form.dispatchEvent(new Event('draft-restored'));
    if (touched || localPending) { dirty = true; queueSave().catch(() => {}); }
  })();
});


})();
