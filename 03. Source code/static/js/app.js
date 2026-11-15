(() => {
document.addEventListener('click', function (event) {
  const toggle = event.target.closest('.password-toggle');
  if (!toggle) return;
  const input = document.getElementById('id_password');
  const visible = input.type === 'password';
  input.type = visible ? 'text' : 'password';
  toggle.setAttribute('aria-label', visible ? 'Ẩn mật khẩu' : 'Hiện mật khẩu');
  toggle.setAttribute('aria-pressed', String(visible));
});
// Keep the typed password in browser memory on validation errors; the server
// never echoes a password into its HTML response.
document.addEventListener('submit', async event => {
  const form = event.target.closest('.login-form');
  if (!form) return;
  event.preventDefault();
  const password = form.querySelector('[name=password]').value;
  const button = form.querySelector('[type=submit]');
  button.disabled = true;
  try {
    const response = await fetch(form.action || location.href, {method:'POST', body:new FormData(form)});
    if (response.redirected) { location.href = response.url; return; }
    const html = new DOMParser().parseFromString(await response.text(), 'text/html');
    const next = html.querySelector('.login-main');
    if (!next) throw new Error('Không tải được trang');
    document.querySelector('.login-main').replaceWith(next);
    document.getElementById('id_password').value = password;
    document.querySelector('[aria-invalid=true]')?.focus();
  } catch {
    let error = form.querySelector('.network-error');
    if (!error) { error = document.createElement('p'); error.className = 'field-error network-error'; error.setAttribute('role','alert'); form.append(error); }
    error.textContent = 'Có lỗi xảy ra!';
    button.disabled = false;
  }
});
document.querySelector('[data-menu]')?.addEventListener('click', function () {
  const menu = document.getElementById('app-menu');
  menu.hidden = !menu.hidden;
  this.setAttribute('aria-expanded', String(!menu.hidden));
});
const dialog = document.querySelector('[role="dialog"]');
if (dialog) {
  const controls = [...dialog.querySelectorAll('a,button,input:not([type="hidden"])')];
  dialog.tabIndex = -1;
  dialog.focus();
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      const dismiss = dialog.querySelector('[data-inventory-dismiss]');
      if (dismiss) dismiss.click();
      else location.href = dialog.querySelector('[data-cancel-dialog]')?.href || '/';
    }
    if (event.key !== 'Tab') return;
    const first = controls[0], last = controls.at(-1);
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });
}

})();
