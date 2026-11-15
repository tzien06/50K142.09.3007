(() => {
  const form = document.querySelector('.employee-add-form');
  const deleteForm = document.querySelector('[data-employee-delete]');
  document.querySelectorAll('[data-select-employee]').forEach(input => input.addEventListener('change', () => input.form.requestSubmit()));
  const selectionForm = document.querySelector('.employee-list-form');
  if (selectionForm) document.addEventListener('click', event => {
    if (event.defaultPrevented || event.target.closest('a,button,input,select,textarea,label,.appbar,.app-menu,.employee-tabs,.employee-card,.modal-layer')) return;
    if (document.querySelector('.modal-layer:not([hidden])')) return;
    const selected = selectionForm.querySelector('[data-select-employee]:checked');
    if (!selected) return;
    selected.checked = false;
    selectionForm.requestSubmit();
  });
  function show(html, url) {
    if (url) history.replaceState(null, '', url);
    window.NTHttp.renderHTML(html);
  }
  async function submit(event) {
    event.preventDefault();
    const activeForm = event.currentTarget;
    const cancel = event.submitter?.hasAttribute('data-employee-cancel');
    const password = form?.querySelector('[name=password]')?.value || '';
    activeForm.querySelectorAll('button').forEach(button => { button.disabled = true; });
    try {
      await activeForm.flushDraft?.();
      const data = cancel ? new FormData() : new FormData(activeForm);
      if (cancel) data.set('csrfmiddlewaretoken', activeForm.querySelector('[name=csrfmiddlewaretoken]').value);
      const response = await fetch(cancel ? event.submitter.formAction : (activeForm.getAttribute('action') || location.href), {method:'POST',body:data});
      const html = await response.text();
      if (!html.includes('employee-page')) throw new Error('Không tải được trang');
      if (response.redirected && form) {
        form.retireDraft?.(); try { localStorage.removeItem(`nt-draft:${form.dataset.draftUser}:accounts`); } catch {}
      }
      show(html, response.redirected ? response.url : null);
      if (!response.redirected && password && document.querySelector('.employee-add-form')) document.getElementById('id_password').value = password;
    } catch {
      document.querySelector('.employee-network-feedback').hidden = false;
      activeForm.querySelectorAll('button').forEach(button => { button.disabled = false; });
      if (deleteForm) document.querySelector('.modal-layer').hidden = true;
    }
  }
  form?.addEventListener('submit', submit);
  deleteForm?.addEventListener('submit', submit);
  form?.addEventListener('draft-save-error', () => { document.querySelector('.employee-network-feedback').hidden = false; });
})();
