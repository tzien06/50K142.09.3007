(() => {
  const picker = document.querySelector('.inventory-status-select');
  if (picker) {
    picker.classList.add('enhanced');
    const button = picker.querySelector('.inventory-select-button'), options = picker.querySelector('.inventory-status-options'), select = picker.querySelector('select');
    const close = () => { options.hidden = true; button.setAttribute('aria-expanded', 'false'); };
    button.addEventListener('click', () => { options.hidden = !options.hidden; button.setAttribute('aria-expanded', String(!options.hidden)); });
    button.classList.toggle('has-value', Boolean(select.value));
    options.querySelectorAll('button').forEach(option => option.addEventListener('click', () => { select.value = select.value === option.dataset.status ? '' : option.dataset.status; button.firstChild.textContent = select.value || 'Chọn trạng thái'; button.classList.toggle('has-value', Boolean(select.value)); close(); button.focus(); }));
    document.addEventListener('click', event => { if (!picker.contains(event.target)) close(); });
    document.addEventListener('keydown', event => { if (event.key === 'Escape') { close(); button.focus(); } });
  }
  const form = document.querySelector('[data-inventory-update]');
  const search = document.querySelector('[data-inventory-search]');
  const active = form || search;
  if (!active) return;
  const showError = () => { document.querySelector('.inventory-confirm-overlay')?.remove(); document.querySelector('.inventory-network-feedback').hidden = false; };
  form?.addEventListener('draft-save-error', showError);
  active.addEventListener('submit', async event => {
    event.preventDefault();
    if (active.dataset.saving) return;
    active.dataset.saving = 'true';
    try {
      if (form?.flushDraft) await form.flushDraft();
      const body = new FormData(active, event.submitter);
      let url = active.getAttribute('action') || location.pathname;
      const options = {headers: {'X-Requested-With': 'XMLHttpRequest'}};
      if (form) { options.method = 'POST'; options.body = body; }
      else url += '?' + new URLSearchParams(body);
      const response = await fetch(url, options);
      if (!response.ok && response.status !== 503) throw new Error('network');
      const html = await response.text();
      if (form && response.redirected) form.retireDraft?.();
      if (form && response.redirected) localStorage.removeItem(`nt-draft:${form.dataset.draftUser}:${form.dataset.draftKey}`);
      history.replaceState(null, '', response.url);
      window.NTHttp.renderHTML(html);
    } catch { showError(); delete active.dataset.saving; }
  });
  document.querySelector('[data-inventory-dismiss]')?.addEventListener('click', () => document.querySelector('.inventory-confirm-overlay').remove());
  document.addEventListener('keydown', event => { if (event.key === 'Escape') document.querySelector('.inventory-confirm-overlay')?.remove(); });
  document.querySelector('.inventory-confirm [name="confirm"]')?.focus();
  if (search?.querySelector('.inventory-picker')) {
    let timer;
    search.querySelector('[name=q]').addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => search.requestSubmit(), 600); });
  }
  document.querySelector('[data-inventory-cancel]')?.addEventListener('click', async event => {
    event.preventDefault();
    const href = event.currentTarget.href;
    if (form.flushDraft) await form.flushDraft();
    localStorage.removeItem(`nt-draft:${form.dataset.draftUser}:${form.dataset.draftKey}`);
    try { await fetch(`/nhap/${form.dataset.draftKey}/`, {method:'DELETE', headers:{'X-CSRFToken':form.querySelector('[name=csrfmiddlewaretoken]').value}}); } catch {}
    location.href = href;
  });
})();

