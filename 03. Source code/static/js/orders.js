(() => {
 const page=document.querySelector('.orders-page');if(!page)return;
 const csrf=()=>document.querySelector('[name=csrfmiddlewaretoken]')?.value;
 const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const quantity=value=>Number.isFinite(Number(value))?String(Number(value)):String(value);
 const unitLabel=value=>/^kg$/i.test(value||'kg')?'Kg':value;
 const money=value=>Number(value||0).toLocaleString('vi-VN',{maximumFractionDigits:0});
 const showError=()=>{document.querySelector('.order-modal-layer')?.remove();const node=document.querySelector('.order-network');if(node)node.hidden=false;};
 const showBlocked=target=>{const wrap=document.querySelector('[data-order-blocked-feedback]');if(!wrap)return;document.querySelectorAll('.order-feedback.blocked').forEach(node=>{node.hidden=true;});const feedback=wrap.querySelector('.order-feedback');feedback.hidden=false;feedback.querySelector('strong').textContent=target.dataset.orderBlocked;wrap.hidden=false;};
 page.addEventListener('click',event=>{const target=event.target.closest('[data-order-blocked]');if(target)showBlocked(target);});
 page.addEventListener('keydown',event=>{const target=event.target.closest('[data-order-blocked]');if(target&&['Enter',' '].includes(event.key)){event.preventDefault();showBlocked(target);}});
 const form=document.querySelector('[data-order-form]'), picker=document.querySelector('[data-order-picker]'), draftForm=form||picker;
 const draft=window.NTOrderDraft({form,picker,csrf,showError});
 const {save,queue,clearDraft}=draft;
 const replace=window.NTHttp.replacePage;
 const select=document.querySelector('.order-select');if(select){select.classList.add('enhanced');const toggle=select.querySelector('button'),options=select.querySelector('#order-status-options'),native=select.querySelector('select');const close=()=>{options.hidden=true;toggle.setAttribute('aria-expanded','false');};toggle.onclick=()=>{options.hidden=!options.hidden;toggle.setAttribute('aria-expanded',String(!options.hidden));};options.querySelectorAll('button').forEach(button=>button.onclick=()=>{native.value=native.value===button.dataset.orderStatus?'':button.dataset.orderStatus;toggle.firstChild.textContent=native.value||'Tất cả';close();toggle.focus();});document.addEventListener('click',event=>{if(!select.contains(event.target))close();});document.addEventListener('keydown',event=>{if(event.key==='Escape')close();});}
 if(form){
  if(form.dataset.orderBound!=='true')for(const [key,value]of Object.entries(draft.state)){if(form.elements[key])form.elements[key].value=value;}
  let currentItems=[],previewGeneration=0,previewController,lastPreviewKey=null;
  const editing=page.classList.contains('order-edit-page');
  const selectCustomer=customer=>{if(editing||!customer)return;form.querySelector('.order-customer-search').hidden=true;form.querySelector('.order-selected-customer').hidden=false;form.querySelector('[data-customer-name]').textContent=customer.name;form.querySelector('[data-customer-group]').textContent=customer.group__name;};
  const resetTotal=()=>{form.querySelector('[data-order-total]').textContent='0 \u0111';form.querySelector('.order-total p').hidden=true;form.querySelector('[data-order-submit]').disabled=true;};
  const validCart=value=>value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).length>0&&Object.keys(value).length<=100&&Object.values(value).every(q=>(typeof q==='string'||Number.isSafeInteger(q))&&/^[0-9]+(\.[0-9]{1,2})?$/.test(String(q))&&Number(q)>0&&Number(q)<=9999999.99);
  const validation=form.querySelector('[data-order-validation]');
  const showValidation=text=>{if(validation){validation.textContent=text||'';validation.hidden=!text;}};
  const originalCart = form.elements.cart.value, originalUnits='{}';
  const originalLineUnits=Object.fromEntries(JSON.parse(document.getElementById('order-original-lines')?.textContent||'[]').map(item=>[item.product_id,item.unit]));
  const units=()=>{try{return JSON.parse(form.elements.units.value)||{};}catch{return {};}};
  const cart=()=>{try{return JSON.parse(form.elements.cart.value)||{};}catch{return {};}};
  const updateCart=value=>{form.elements.cart.value=JSON.stringify(value);queue();};
  form.addEventListener('input',event=>{
   if(!event.target.matches('[data-edit-unit]')||event.target.readOnly)return;
   const input=event.target,code=input.closest('[data-line-code]').dataset.lineCode,value=input.value.trim(),valid=value.length>0&&value.length<=10;
   input.classList.toggle('invalid',!valid);
   let error=input.parentElement.querySelector('[data-unit-error]');
   if(!error){error=document.createElement('p');error.className='field-error';error.dataset.unitError='';error.textContent='Đơn vị tính không hợp lệ!';input.after(error);}
   error.hidden=valid;++previewGeneration;lastPreviewKey=null;clearTimeout(searchTimer);
   form.querySelector('[data-order-submit]').disabled=!valid||Boolean(form.querySelector('[data-edit-quantity].invalid'));
   if(!valid)return;
   const next=units();if(value===originalLineUnits[code])delete next[code];else next[code]=value;form.elements.units.value=JSON.stringify(next);queue();
   searchTimer=setTimeout(()=>refresh(),700);
  });
  const showRequired=()=>{
   if(editing||!form.querySelector('[data-order-submit]').disabled)return;
   const missingCustomer=!form.elements.customer_code.value,missingCart=!Object.keys(cart()).length;
   const input=form.querySelector('#order-customer-query'),customerError=form.querySelector('[data-order-customer-error]');
   input.classList.toggle('invalid',missingCustomer);input.setAttribute('aria-invalid',String(missingCustomer));
   customerError.hidden=!missingCustomer;
   const empty=form.querySelector('.order-empty-cart');
   if(empty){let error=empty.querySelector('[data-order-cart-error]');if(!error){error=document.createElement('strong');error.className='field-error';error.dataset.orderCartError='';error.textContent='Không được để trống!';empty.append(error);}error.hidden=!missingCart;}
   if(!missingCart&&!validCart(cart()))showValidation('Số lượng không hợp lệ!');
  };
  form.addEventListener('click',event=>{if(event.target.closest('[data-order-submit-hit]'))showRequired();});
  form.addEventListener('keydown',event=>{if(event.target.matches('[data-order-submit-hit]')&&['Enter',' '].includes(event.key)){event.preventDefault();if(form.querySelector('[data-order-submit]').disabled)showRequired();else form.requestSubmit();}});
  form.querySelector('#order-customer-query')?.addEventListener('input',()=>{form.querySelector('[data-order-customer-error]').hidden=true;});
  const renderItems=items=>{
   currentItems=items;
   const container=form.querySelector('[data-order-items]');
   container.innerHTML=items.length?items.map(item=>`<article class="card order-item" data-line-code="${esc(item.product_id)}"><h3>${esc(item.product__name)}</h3><p>Số lượng: ${esc(quantity(item.quantity))} ${esc(unitLabel(item.unit))} Giá bán: ${money(item.sale_price)} đ/${esc(unitLabel(item.unit))}</p><strong>Thành tiền: ${money(item.subtotal)} đ</strong>${page.classList.contains('order-edit-page')?`<div class="order-line-actions"><button type="button" data-line-edit aria-label="Sửa ${esc(item.product__name)}"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><g transform="rotate(75 12 12)" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="m3 17 12-12a2 2 0 0 1 3 0l1 1a2 2 0 0 1 0 3L7 21l-5 1 1-5zM13 7l4 4M4 17l4 4M6 17 16 7M8 19 18 9M3 17l1 4 3 0"/></g></svg></button><button type="button" data-line-remove aria-label="Bỏ ${esc(item.product__name)}">×</button></div>`:''}</article>`).join(''):'<div class="order-empty-cart"><p>Chưa có sản phẩm nào</p></div>';
   form.querySelector('[data-items-heading]').textContent=items.length||page.classList.contains('order-edit-page')?'Sản phẩm trong đơn':'Sản phẩm';
   if(!page.classList.contains('order-edit-page'))form.querySelector('.order-cart-region').classList.toggle('card',Boolean(items.length));
  };
  const refresh=async()=>{
   if(form.querySelector('[data-edit-unit].invalid')){++previewGeneration;previewController?.abort();form.querySelector('[data-order-submit]').disabled=true;return;}
   let value;try{value=JSON.parse(form.elements.cart.value);}catch{value=null;}
   if(value&&typeof value==='object'&&!Array.isArray(value)&&!Object.keys(value).length){++previewGeneration;previewController?.abort();if(currentItems.length)renderItems([]);resetTotal();showValidation('');lastPreviewKey=null;return;}
   if((!editing&&!form.elements.customer_code.value)||!validCart(value)){++previewGeneration;previewController?.abort();resetTotal();lastPreviewKey=null;return;}
   const key=JSON.stringify([form.elements.customer_code.value,value,form.elements.version.value,form.elements.units.value]);
   if(key===lastPreviewKey)return;
   const generation=++previewGeneration;previewController?.abort();lastPreviewKey=key;previewController=new AbortController();form.querySelector('[data-order-submit]').disabled=true;
   try{const body=new FormData(form);const response=await fetch(form.dataset.orderPreview,{method:'POST',body,signal:previewController.signal});const result=await response.json();if(generation!==previewGeneration)return;if(!response.ok){if(response.status===503){lastPreviewKey=null;showError();}else showValidation(result.error||'C\u00f3 l\u1ed7i x\u1ea3y ra!');form.querySelector('[data-order-submit]').disabled=true;return;}showValidation('');const opened=[...form.querySelectorAll('[data-line-code].expanded')].map(node=>node.dataset.lineCode);const activeEditor=document.activeElement?.matches('[data-edit-quantity],[data-edit-unit]')?document.activeElement:null;const focused=activeEditor?.closest('[data-line-code]').dataset.lineCode,focusedSelector=activeEditor?.matches('[data-edit-unit]')?'[data-edit-unit]':'[data-edit-quantity]',selection=[activeEditor?.selectionStart,activeEditor?.selectionEnd];renderItems(result.items);for(const code of opened){const row=form.querySelector('[data-line-code="'+CSS.escape(code)+'"]');row?.querySelector('[data-line-edit]')?.click();if(code===focused){const input=row?.querySelector(focusedSelector);input?.focus();if(input)input.setSelectionRange(Math.min(selection[0]??input.value.length,input.value.length),Math.min(selection[1]??input.value.length,input.value.length));}}form.querySelector('[data-order-total]').textContent=money(result.total)+' đ';form.querySelector('.order-total p').hidden=!result.items.length;form.querySelector('[data-order-submit]').disabled=!result.items.length||(opened.length>0&&(form.elements.cart.value===originalCart&&form.elements.units.value===originalUnits));selectCustomer(result.customer);}catch(error){if(error.name!=='AbortError'&&generation===previewGeneration){lastPreviewKey=null;showError();}}};
  const initialPreview=JSON.parse(document.getElementById('order-preview-initial')?.textContent||'null');if(initialPreview?.items)renderItems(initialPreview.items);
  const initialCustomer=JSON.parse(document.getElementById('order-customer-initial')?.textContent||'null');if(initialCustomer?.code===form.elements.customer_code.value)selectCustomer(initialCustomer);
  const restoreCode=!editing&&form.elements.customer_code.value&&initialCustomer?.code!==form.elements.customer_code.value?form.elements.customer_code.value:null;
  if(restoreCode){form.querySelector('.order-selected-customer').hidden=true;form.querySelector('.order-customer-search').hidden=false;}
  refresh();
  // A local-only draft can contain a newer customer than the server's draft.
  // Resolve that customer's display once, even if its unfinished cart is invalid.
  if(restoreCode&&!validCart(cart())){
   const generation=previewGeneration,body=new FormData(form);body.set('cart','{}');
   fetch(form.dataset.orderPreview,{method:'POST',body}).then(async response=>{
    const result=await response.json();if(generation!==previewGeneration||form.elements.customer_code.value!==restoreCode)return;
    if(response.ok)selectCustomer(result.customer);
    else if(response.status===400){form.elements.customer_code.value='';showValidation(result.error);}
    else showError();
   }).catch(()=>{if(generation===previewGeneration)showError();});
  }
  const search=form.querySelector('#order-customer-query');let searchTimer,generation=0,customerResults=[];
  search?.addEventListener('input',()=>{form.elements.customer_code.value='';queue();refresh();clearTimeout(searchTimer);const current=++generation;searchTimer=setTimeout(async()=>{try{const response=await fetch('/don-hang/khach-hang/?q='+encodeURIComponent(search.value));if(!response.ok)throw Error('search');const data=await response.json();if(current!==generation)return;customerResults=data.rows;const results=form.querySelector('#order-customer-results');results.innerHTML=data.rows.length?data.rows.map(row=>`<div class="order-customer-result"><div><h3>${esc(row.name)}</h3><p>${esc(row.group__name)}</p></div><button type="button" class="button button-outline" data-customer-code="${esc(row.code)}">Chọn</button></div>`).join(''):(search.value.trim()?'<div class="order-customer-missing"><strong>Không tìm thấy khách hàng!</strong><a class="button" href="/khach-hang/them/">+ Thêm khách hàng</a></div>':'');}catch{showError();}},200);});
  form.addEventListener('click',async event=>{const choose=event.target.closest('[data-customer-code]');if(choose){const customer=customerResults.find(row=>row.code===choose.dataset.customerCode);if(!customer)return;++generation;clearTimeout(searchTimer);form.elements.customer_code.value=customer.code;selectCustomer(customer);queue();await refresh();}const remove=event.target.closest('[data-line-remove]');if(remove){const value=cart(),code=remove.closest('[data-line-code]').dataset.lineCode,unitValues=units();delete value[code];delete unitValues[code];form.elements.units.value=JSON.stringify(unitValues);updateCart(value);refresh();}const edit=event.target.closest('[data-line-edit]');if(edit){const article=edit.closest('[data-line-code]'),code=article.dataset.lineCode,item=currentItems.find(item=>item.product_id===code);article.classList.add('expanded');if((form.elements.cart.value===originalCart&&form.elements.units.value===originalUnits))form.querySelector('[data-order-submit]').disabled=true;article.querySelector('.order-line-actions').remove();article.insertAdjacentHTML('beforeend',`<button type="button" class="order-line-collapse" data-line-collapse aria-label="Thu gọn chỉnh sửa">−</button><div class="order-line-editor"><label>Sản phẩm</label><select aria-label="Sản phẩm" data-edit-product>${(JSON.parse(document.getElementById('order-edit-products')?.textContent||'[]')).map(p=>`<option value="${esc(p.code)}" ${p.code===code?'selected':''}>${esc(p.name)}</option>`).join('')}</select><label>Đơn vị tính</label><input data-edit-unit readonly maxlength="10" value="${esc(unitLabel(units()[code]??item.unit??'kg'))}" aria-label="Đơn vị tính"><label>Số lượng *</label><input data-edit-quantity inputmode="decimal" value="${esc(quantity(item.quantity))}" aria-label="Số lượng"><span>Đơn giá</span><input readonly value="${money(item.sale_price)} đ/${esc(unitLabel(item.unit))}"><span>Thành tiền</span><input readonly value="${money(item.subtotal)} đ"></div>`);article.querySelector('p').hidden=true;article.querySelector('strong').hidden=true;}});
  form.addEventListener('input',event=>{if(!event.target.matches('[data-edit-quantity]'))return;const input=event.target,article=input.closest('[data-line-code]'),value=cart();const valid=Number(input.value)>0&&/^\d+(\.\d{1,2})?$/.test(input.value);input.classList.toggle('invalid',!valid);let feedback=article.querySelector('.order-line-editor .field-error');if(!feedback){feedback=document.createElement('p');feedback.className='field-error';feedback.textContent='Số lượng không hợp lệ!';input.after(feedback);}feedback.hidden=valid;++previewGeneration;lastPreviewKey=null;form.querySelector('[data-order-submit]').disabled=!valid||Boolean(form.querySelector('[data-edit-unit].invalid'));if(!valid)return;value[article.dataset.lineCode]=input.value;updateCart(value);clearTimeout(searchTimer);searchTimer=setTimeout(()=>refresh(),700);});
  form.addEventListener('change',event=>{if(!event.target.matches('[data-edit-product]'))return;const article=event.target.closest('[data-line-code]'),value=cart(),quantity=article.querySelector('[data-edit-quantity]').value;const unitValues=units();delete unitValues[article.dataset.lineCode];form.elements.units.value=JSON.stringify(unitValues);delete value[article.dataset.lineCode];value[event.target.value]=String(Number(value[event.target.value]||0)+Number(quantity||0));updateCart(value);refresh();});
  form.addEventListener('click',async event=>{const collapse=event.target.closest('[data-line-collapse]');if(!collapse)return;clearTimeout(searchTimer);collapse.closest('[data-line-code]').classList.remove('expanded');lastPreviewKey=null;await refresh();});
  form.querySelector('.order-change-customer')?.addEventListener('click',()=>{form.elements.customer_code.value='';form.querySelector('.order-selected-customer').hidden=true;form.querySelector('.order-customer-search').hidden=false;form.querySelector('[data-order-submit]').disabled=true;queue();refresh();search.focus();});
  form.querySelector('.order-open-picker')?.addEventListener('click',async event=>{event.preventDefault();const href=event.currentTarget.href;draft.stopTimer();await save().catch(()=>{});location.href=href;});
  form.querySelector('[data-order-cancel]').addEventListener('click',async event=>{event.preventDefault();const href=event.currentTarget.href;await clearDraft();location.href=href;});
 }
 const validatePickerRow=row=>{
  const checked=row.querySelector('[type=checkbox]').checked,input=row.querySelector('.order-product-quantity input'),feedback=row.querySelector('.field-error');
  const invalid=checked&&(!/^\d+(\.\d{1,2})?$/.test(input.value)||Number(input.value)<=0);
  const overstock=checked&&!invalid&&Number(input.value)>Number(row.dataset.available);
  const error=invalid?'Số lượng không hợp lệ!':overstock?'Số lượng vượt quá tồn kho!':'';
  input.classList.toggle('invalid',Boolean(error));input.setAttribute('aria-invalid',String(Boolean(error)));feedback.textContent=error;feedback.hidden=!error;
  return Boolean(error);
 };
 if(picker){
  const initial=JSON.parse(document.getElementById('order-picker-initial').textContent);draft.state={...initial,...draft.state};let selected;try{selected=JSON.parse(draft.state.cart||'{}');}catch{selected={};}
  picker.querySelectorAll('[data-product-code]').forEach(row=>{const box=row.querySelector('[type=checkbox]'),quantity=row.querySelector('.order-product-quantity input'),code=row.dataset.productCode;if(Object.hasOwn(selected,code)){box.checked=true;quantity.value=selected[code];}else{box.checked=false;quantity.value='';}const change=()=>{if(box.checked)selected[code]=quantity.value;else delete selected[code];draft.state.cart=JSON.stringify(selected);picker.elements.cart.value=draft.state.cart;queue();validatePickerRow(row);};box.addEventListener('change',change);quantity.addEventListener('input',change);});
  const query=document.querySelector('#order-product-query');const filter=()=>{const key=query.value.normalize('NFC').toLocaleLowerCase('vi');let count=0;picker.querySelectorAll('[data-product-code]').forEach(row=>{row.hidden=!row.dataset.productName.normalize('NFC').toLocaleLowerCase('vi').includes(key);if(!row.hidden)count++;});picker.querySelector('.order-no-products').hidden=Boolean(count);};query.addEventListener('input',filter);filter();picker.elements.cart.value=JSON.stringify(selected);
 }
 const submit=document.querySelector('[data-order-form],[data-order-picker],[data-order-action],[data-order-search]');
 submit?.addEventListener('submit',async event=>{event.preventDefault();if(submit.dataset.saving)return;if(form&&form.querySelector('[data-edit-unit].invalid'))return;
  if(picker){let invalid=false;picker.querySelectorAll('[data-product-code]').forEach(row=>{if(validatePickerRow(row))invalid=true;});if(invalid){const feedback=picker.querySelector(':scope > p.field-error');if(feedback)feedback.hidden=true;return;}}
  submit.dataset.saving='true';draft.stopTimer();await draft.saving.catch(()=>{});
  try{const body=new FormData(submit);let url=submit.getAttribute('action')||location.href;const options={};if(submit.method.toLowerCase()==='get')url=location.pathname+'?'+new URLSearchParams(body);else{options.method='POST';options.body=body;}const response=await fetch(url,options);if(!response.ok&&![400,409,503].includes(response.status))throw Error('response');if(form&&response.redirected)await clearDraft();await replace(response);}catch{showError();delete submit.dataset.saving;}
 });
 if(draftForm&&draft.dirty)save().catch(()=>{});
})();
