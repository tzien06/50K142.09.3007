// Display-only dd/mm/yyyy mask. Django remains responsible for calendar validation.
(() => {
  const display = value => {
    const text = String(value ?? '');
    if (/^\d{4}-\d{2}-\d{2}$/.test(text)) return text.slice(8) + '/' + text.slice(5,7) + '/' + text.slice(0,4);
    if (!/^[0-9/]*$/.test(text)) return text;
    const digits = text.replaceAll('/', '');
    if (digits.length > 8) return text;
    return digits.slice(0,2) + (digits.length > 2 ? '/' + digits.slice(2,4) : '') + (digits.length > 4 ? '/' + digits.slice(4) : '');
  };
  const format = input => { const value = display(input.value); if (value !== input.value) input.value = value; };
  document.querySelectorAll('input[data-date]').forEach(format);
  document.addEventListener('beforeinput', event => {
    const input = event.target;
    if (!input.matches('input[data-date]') || input.selectionStart !== input.selectionEnd) return;
    const position = input.selectionStart;
    if (event.inputType === 'deleteContentBackward' && input.value[position - 1] === '/') input.setSelectionRange(position - 2, position);
    else if (event.inputType === 'deleteContentForward' && input.value[position] === '/') input.setSelectionRange(position, position + 2);
  }, true);
  document.addEventListener('input', event => {
    const input = event.target;
    if (!input.matches('input[data-date]') || event.isComposing) return;
    const old = input.value, start = input.selectionStart ?? old.length, end = input.selectionEnd ?? start;
    const count = position => old.slice(0,position).replace(/\D/g,'').length;
    const first=count(start), last=count(end), value=display(old);
    if (old === value) return;
    input.value=value;
    const position = count => { if (!count) return 0; let seen=0; for(let i=0;i<value.length;i++)if(/\d/.test(value[i])&&++seen===count)return i+1;return value.length; };
    if (/^\d{4}-/.test(old)) input.setSelectionRange(value.length,value.length);
    else input.setSelectionRange(position(first),position(last));
  }, true);
  for(const name of ['change','focusout','compositionend'])document.addEventListener(name,event=>{if(event.target.matches('input[data-date]'))format(event.target);},true);
  window.addEventListener('pageshow',()=>document.querySelectorAll('input[data-date]').forEach(format));
  document.addEventListener('formdata',event=>event.target.querySelectorAll('input[data-date][name]:not(:disabled)').forEach(input=>event.formData.set(input.name,display(input.value))));
})();
