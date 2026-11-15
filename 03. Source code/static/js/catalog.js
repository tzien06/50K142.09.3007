(() => {
// Save remains disabled until a business field differs from the original form.
const productForm = document.querySelector('[data-product-form]');
function showProductResponse(html) {
  window.NTHttp.renderHTML(html);
}
if (productForm) {
  const unitInput = productForm.querySelector('[name=unit]');
  const displayUnit = () => { if (unitInput.value.toLowerCase() === 'kg') unitInput.value = 'Kg'; };
  displayUnit();
  unitInput.addEventListener('change', displayUnit);
  unitInput.addEventListener('blur', displayUnit);
  const inputs = [...productForm.querySelectorAll('[data-product-field]')];
  const initial = JSON.parse(document.getElementById('product-original').textContent);
  const original = new Map(inputs.map(input => [input.name, String(initial[input.name] ?? '')]));
  function normalized(input, value) {
    if (input.hasAttribute('data-money')) return window.NTMoney.canonical(value) ?? value;
    if (input.name === 'unit' && value.toLowerCase() === 'kg') return 'kg';
    return value;
  }
  function dirty() {
    if (!productForm.dataset.editing) return;
    productForm.querySelector('[type=submit]').disabled = inputs.every(input => normalized(input, input.value) === normalized(input, original.get(input.name)));
  }
  productForm.addEventListener('input', dirty);
  productForm.addEventListener('draft-restored', () => { displayUnit(); dirty(); });
  const nameInput = productForm.querySelector('[name=name]');
  let codeRequest = Promise.resolve();
  async function updateCode() {
    if (productForm.dataset.editing) return;
    const name = nameInput.value;
    const response = await fetch('/san-pham/cap-ma/', {method:'POST', headers:{'Content-Type':'application/json','X-CSRFToken':productForm.querySelector('[name=csrfmiddlewaretoken]').value}, body:JSON.stringify({name,code_token:productForm.querySelector('[name=code_token]').value})});
    if (!response.ok) throw new Error('Không cấp được mã');
    const data = await response.json();
    productForm.querySelector('[name=code]').value = data.code;
    productForm.querySelector('[name=code_token]').value = data.code_token;
  }
  function queueCode() {
    codeRequest = codeRequest.catch(() => {}).then(updateCode);
    return codeRequest;
  }
  nameInput.addEventListener('blur', () => queueCode().catch(() => { productForm.querySelector('.catalog-network-feedback').hidden = false; }));
  productForm.addEventListener('draft-restored', () => { if (nameInput.value) queueCode().catch(() => {}); });
  // Catch real network failures without discarding the values the user typed.
  productForm.addEventListener('submit', async event => {
    event.preventDefault();
    const button = productForm.querySelector('[type=submit]');
    button.disabled = true;
    try {
      await productForm.flushDraft?.();
      await queueCode();
      const response = await fetch(location.href, {method: 'POST', body: new FormData(productForm)});
      if (response.redirected) {
        productForm.retireDraft?.(); try { localStorage.removeItem(`nt-draft:${productForm.dataset.draftUser}:${productForm.dataset.draftKey}`); } catch {}
        const html = await response.text();
        history.replaceState(null, '', response.url);
        showProductResponse(html);
        return;
      }
      const html = await response.text();
      if (!html.includes('data-product-form')) throw new Error('Không tải được trang');
      showProductResponse(html);
    } catch {
      productForm.querySelector('.catalog-network-feedback').hidden = false;
      button.disabled = false;
    }
  });
  productForm.addEventListener('draft-save-error', () => { productForm.querySelector('.catalog-network-feedback').hidden = false; });
}
document.querySelector('[data-product-delete]')?.addEventListener('submit', async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = new FormData(form);
  data.set('action', 'confirm');
  form.querySelector('button').disabled = true;
  try {
    const response = await fetch(location.href, {method:'POST', body:data});
    if (response.redirected) {
      const html = await response.text();
      history.replaceState(null, '', response.url);
      showProductResponse(html);
      return;
    }
    const html = await response.text();
    if (!html.includes('catalog-list')) throw new Error('Không tải được trang');
    showProductResponse(html);
  } catch {
    document.querySelector('.product-modal-layer').hidden = true;
    document.querySelector('.catalog-network-feedback').hidden = false;
  }
});

})();
