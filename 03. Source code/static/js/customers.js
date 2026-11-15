(() => {
  const select = document.querySelector('.customer-group-select select');
  if (select) {
    const toggle = document.querySelector('.group-select-toggle');
    const options = document.querySelector('.group-select-options');
    select.hidden = true; toggle.hidden = false;
    const close = () => { options.hidden = true; toggle.setAttribute('aria-expanded', 'false'); };
    toggle.addEventListener('click', () => { options.hidden = !options.hidden; toggle.setAttribute('aria-expanded', String(!options.hidden)); if (!options.hidden) options.querySelector('[aria-selected=true]').focus(); });
    options.querySelectorAll('[data-group-value]').forEach(option => option.addEventListener('click', () => {
      select.value = option.dataset.groupValue;
      toggle.firstElementChild.textContent = option.textContent;
      options.querySelectorAll('[role=option]').forEach(item => item.setAttribute('aria-selected', String(item === option)));
      close(); toggle.focus();
    }));
    options.addEventListener('keydown', event => {
      const items = [...options.querySelectorAll('button')], index = items.indexOf(document.activeElement);
      if (event.key === 'Escape') { close(); toggle.focus(); }
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') { event.preventDefault(); items[(index+(event.key==='ArrowDown'?1:items.length-1))%items.length].focus(); }
    });
    document.addEventListener('click', event => { if (!event.target.closest('.customer-group-select')) close(); });
  }
  const groupForm = document.querySelector('[data-customer-group]');
  groupForm?.addEventListener('change', () => { groupForm.querySelector('[type=submit]').disabled = groupForm.querySelector('[name=group]:checked')?.value === groupForm.dataset.currentGroup; });
  const form = document.querySelector('[data-customer-form]');
  async function submit(event) {
    event.preventDefault();
    const active = event.currentTarget, cancel = event.submitter?.hasAttribute('data-customer-cancel');
    const privatePhone = form?.dataset.privatePhone ? form.querySelector('[name=phone]').value : null;
    active.querySelectorAll('button').forEach(button => { button.disabled = true; });
    try {
      await active.flushDraft?.();
      const data = new FormData(active);
      const response = await fetch(cancel ? event.submitter.formAction : (active.getAttribute('action') || location.href), {method:'POST', body:data});
      const html = await response.text();
      if (!html.includes('customer-page')) throw new Error('Không tải được trang');
      if (response.redirected) {
        if (form) { form.retireDraft?.(); try { localStorage.removeItem(`nt-draft:${form.dataset.draftUser}:${form.dataset.draftKey}`); } catch {} }
        history.replaceState(null, '', response.url);
      }
      window.NTHttp.renderHTML(html);
      if (!response.redirected && privatePhone !== null && document.querySelector('[data-customer-form]')) document.querySelector('[name=phone]').value = privatePhone;
    } catch {
      if (groupForm) document.querySelector('.customer-group-layer').hidden = true;
      document.querySelector('.customer-network-feedback').hidden = false;
      active.querySelectorAll('button').forEach(button => { button.disabled = false; });
    }
  }
  form?.addEventListener('submit', submit);
  groupForm?.addEventListener('submit', submit);
  form?.addEventListener('draft-save-error', () => { document.querySelector('.customer-network-feedback').hidden = false; });
})();
