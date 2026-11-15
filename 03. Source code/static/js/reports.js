(() => {
 const page=document.querySelector('.reports-page');if(!page)return;
 const failure=text=>{const wrap=page.querySelector('[data-report-network]');wrap.querySelector('strong').textContent=text||'Có lỗi xảy ra!';wrap.hidden=false;};
 document.querySelectorAll('[data-report-select]').forEach(root=>{
  root.classList.add('enhanced');const native=root.querySelector('select'),toggle=root.querySelector('.report-select-toggle'),options=root.querySelector('.report-options');
  const close=()=>{options.hidden=true;toggle.setAttribute('aria-expanded','false');};
  toggle.addEventListener('click',()=>{const open=options.hidden;document.querySelectorAll('[data-report-select]').forEach(other=>{other.querySelector('.report-options').hidden=true;other.querySelector('.report-select-toggle').setAttribute('aria-expanded','false');});options.hidden=!open;toggle.setAttribute('aria-expanded',String(open));});
  options.querySelectorAll('button').forEach(button=>button.addEventListener('click',()=>{native.value=button.dataset.value;toggle.querySelector('span').textContent=button.textContent;options.querySelectorAll('button').forEach(option=>option.classList.toggle('selected',option===button));native.dispatchEvent(new Event('change',{bubbles:true}));close();toggle.focus();}));
  root.addEventListener('keydown',event=>{if(event.key==='Escape'){close();toggle.focus();}if(event.key==='ArrowDown'&&event.target===toggle){event.preventDefault();options.hidden=false;toggle.setAttribute('aria-expanded','true');options.querySelector('button')?.focus();}});
  document.addEventListener('click',event=>{if(!root.contains(event.target))close();});
 });
 const form=document.querySelector('[data-report-filter]');
 if(form){
  const custom=on=>{form.querySelector('[data-period-controls]').hidden=on;form.querySelector('[data-custom-controls]').hidden=!on;form.querySelector(`[name=period][value=${on?'custom':'month'}]`).checked=true;};
  form.querySelector('[data-report-custom]').addEventListener('click',event=>{event.preventDefault();custom(true);form.querySelector('[name=start]').focus();});
  form.querySelector('[data-report-periods]').addEventListener('click',event=>{event.preventDefault();custom(false);});
  form.addEventListener('change',()=>{form.querySelector('.report-hint').hidden=Boolean(form.elements.product.value||form.elements.group.value);});
 }
 const exportButton=page.querySelector('[data-report-export]');
 exportButton?.addEventListener('click',async event=>{
  event.preventDefault();if(exportButton.getAttribute('aria-busy')==='true')return;exportButton.setAttribute('aria-busy','true');page.querySelector('[data-report-success]').hidden=true;page.querySelector('[data-report-network]').hidden=true;
  try{
   const response=await fetch(exportButton.href,{headers:{'X-Requested-With':'XMLHttpRequest'}});
   if(!response.ok){let data;try{data=await response.json();}catch{}throw new Error(data?.error||'Có lỗi xảy ra!');}
   if(!response.headers.get('Content-Type')?.includes('spreadsheetml'))throw new Error('Có lỗi xảy ra!');
   const blob=await response.blob(),url=URL.createObjectURL(blob),link=document.createElement('a');link.href=url;link.download='bao-cao-doanh-thu.xlsx';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);page.querySelector('[data-report-success]').hidden=false;
  }catch(error){failure(['Không có dữ liệu giao dịch trong khoảng thời gian này','Điều kiện báo cáo không hợp lệ!'].includes(error.message)?error.message:'Có lỗi xảy ra!');}finally{exportButton.removeAttribute('aria-busy');}
 });
})();
