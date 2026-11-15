// Integer VND amounts: group for display, never round through Number.
(() => {
  const canonical = value => {
    const text = String(value ?? '').trim();
    if (!text) return '';
    if (!/^(?:[0-9]+|[1-9][0-9]{0,2}(?:\.[0-9]{3})+)$/.test(text)) return null;
    return text.replaceAll('.', '').replace(/^0+(?=\d)/, '');
  };
  const group = digits => digits.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  function clearRequired(input) {
    if (!canonical(input.value)) return;
    const field = input.closest('.product-field');
    if (!field) return;
    const errors = [...field.querySelectorAll('.field-error')];
    errors.forEach(error => { if (error.textContent.trim().replace(/!$/, '') === 'Không được để trống') error.remove(); });
    if (errors.length && !field.querySelector('.field-error')) {
      field.querySelector('.product-input')?.classList.remove('invalid');
      input.removeAttribute('aria-invalid');input.removeAttribute('aria-describedby');
    }
  }
  const format = input => {
    const value = canonical(input.value);
    if (value !== null && input.value !== group(value)) input.value = group(value);
    clearRequired(input);
  };
  const raw = input => canonical(input.value) ?? input.value;
  const pasted = new WeakMap();
  window.NTMoney = {canonical, format, raw};
  document.querySelectorAll('input[data-money]').forEach(format);
  for (const name of ['change', 'focusout', 'compositionend']) document.addEventListener(name, event => {
    if (event.target.matches('input[data-money]')) format(event.target);
  }, true);
  window.addEventListener('pageshow', () => document.querySelectorAll('input[data-money]').forEach(format));
  document.addEventListener('draft-restored', event => event.target.querySelectorAll('input[data-money]').forEach(format), true);
  document.addEventListener('paste', event => {
    if (event.target.matches('input[data-money]')) pasted.set(event.target, event.clipboardData?.getData('text/plain') ?? '');
  }, true);
  document.addEventListener('beforeinput', event => {
    const input = event.target;
    if (!input.matches('input[data-money]') || canonical(input.value) === null || input.selectionStart !== input.selectionEnd) return;
    const position = input.selectionStart;
    if (event.inputType === 'deleteContentBackward' && input.value[position - 1] === '.') input.setSelectionRange(position - 2, position);
    else if (event.inputType === 'deleteContentForward' && input.value[position] === '.') input.setSelectionRange(position, position + 2);
  }, true);
  document.addEventListener('input', event => {
    const input = event.target;
    if (!input.matches('input[data-money]') || event.isComposing) return;
    const value = input.value, clipboard = pasted.get(input) ?? event.data ?? value;
    pasted.delete(input);
    if (!/^[0-9.]*$/.test(value) || (event.inputType === 'insertFromPaste' && canonical(clipboard) === null)) return;
    const start = input.selectionStart ?? value.length, end = input.selectionEnd ?? start;
    const count = position => value.slice(0, position).replace(/\D/g, '').length;
    const first = count(start), last = count(end), digits = value.replaceAll('.', '');
    const normalized = digits.replace(/^0+(?=\d)/, ''), leading = digits.length - normalized.length;
    input.value = group(normalized);
    const position = count => {
      count = Math.max(0, count - leading);
      if (!count) return 0;
      let seen = 0;
      for (let index = 0; index < input.value.length; index++) if (/\d/.test(input.value[index]) && ++seen === count) return index + 1;
      return input.value.length;
    };
    input.setSelectionRange(position(first), position(last));
    clearRequired(input);
  }, true);
  document.addEventListener('formdata', event => {
    event.target.querySelectorAll('input[data-money][name]:not(:disabled)').forEach(input => event.formData.set(input.name, raw(input)));
  });
})();
