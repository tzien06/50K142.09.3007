/* Order/picker drafts keep their own state and existing local key contract. */
(() => {
 window.NTOrderDraft = function ({form, picker, csrf, showError}) {
 const draftForm = form || picker;
 let storageKey,endpoint,state={},saving=Promise.resolve(),timer,dirty=false,retired=false;
 const read=()=>form?Object.fromEntries(['cart','customer_code','version','submission_key','units'].map(key=>[key,form.elements[key].value])):state;
 const save=()=>{if(retired||!dirty)return saving;state=read();const body=JSON.stringify(state);try{localStorage.setItem(storageKey,JSON.stringify(state));}catch{};saving=saving.catch(()=>{}).then(()=>window.NTHttp.saveDraft(endpoint,csrf(),body).then(response=>{if(!response.ok)throw Error('draft');if(JSON.stringify(read())===body)dirty=false;}));return saving;};
 const queue=()=>{dirty=true;state=read();try{localStorage.setItem(storageKey,JSON.stringify(state));}catch{}clearTimeout(timer);timer=setTimeout(()=>save().catch(()=>{}),350);};
 const clearDraft=async()=>{retired=true;dirty=false;clearTimeout(timer);await saving.catch(()=>{});localStorage.removeItem(storageKey);await fetch(endpoint,{method:'DELETE',headers:{'X-CSRFToken':csrf()}}).catch(()=>{});};
 if(draftForm){storageKey=`nt-order:${draftForm.dataset.orderUser}:${draftForm.dataset.orderKey}`;endpoint=`/nhap/${draftForm.dataset.orderKey}/`;try{state=JSON.parse(localStorage.getItem(storageKey)||'null')||{};}catch{};dirty=Object.keys(state).length>0;}
 if(draftForm){
  document.addEventListener('click',async event=>{const link=event.target.closest('a[href]');if(!draftForm.isConnected||retired||event.defaultPrevented||!link||link.target||link.hasAttribute('download')||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;const url=new URL(link.href,location.href);if(url.origin!==location.origin||link.getAttribute('href').startsWith('#'))return;event.preventDefault();clearTimeout(timer);try{await save();location.href=link.href;}catch{showError();}});
  window.addEventListener('online',()=>{if(draftForm.isConnected&&dirty&&!retired)save().catch(()=>{});});
  window.addEventListener('pagehide',()=>{if(!draftForm.isConnected||!dirty||retired)return;state=read();try{localStorage.setItem(storageKey,JSON.stringify(state));}catch{}window.NTHttp.saveDraft(endpoint,csrf(),JSON.stringify(state),true).catch(()=>{});});
 }
 return {save, queue, clearDraft, stopTimer:()=>clearTimeout(timer),
   get state(){return state;}, set state(value){state=value;},
   get saving(){return saving;}, get dirty(){return dirty;}};
 };
})();
