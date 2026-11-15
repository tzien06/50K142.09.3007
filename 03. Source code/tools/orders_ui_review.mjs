// Node built-ins + local Chrome DevTools Protocol only.
import fs from 'node:fs/promises';
const targets=await(await fetch('http://127.0.0.1:9222/json')).json();
const ws=new WebSocket(targets.find(target=>target.type==='page').webSocketDebuggerUrl);
await new Promise(resolve=>ws.addEventListener('open',resolve,{once:true}));
let id=0;const pending=new Map();
ws.addEventListener('message',event=>{const data=JSON.parse(event.data),task=pending.get(data.id);if(task){pending.delete(data.id);data.error?task.reject(new Error(JSON.stringify(data.error))):task.resolve(data.result);}});
function call(method,params={}){return new Promise((resolve,reject)=>{const messageId=++id;pending.set(messageId,{resolve,reject});ws.send(JSON.stringify({id:messageId,method,params}));});}
async function evaluate(expression){const result=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(result.exceptionDetails)throw new Error(JSON.stringify(result.exceptionDetails));return result.result.value;}
async function settled(){for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,80));if(await evaluate('document.readyState === "complete"'))break;}await evaluate('document.fonts.ready.then(()=>true)');await new Promise(r=>setTimeout(r,100));}
async function navigate(path){await call('Page.navigate',{url:'http://127.0.0.1:8000'+path});await settled();}
async function screenshot(name){const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/orders/${name}.png`,Buffer.from(data,'base64'));const metrics=await evaluate(`({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rects:[...document.querySelectorAll('.appbar,.order-search,.order-list-row,.order-product,.order-selected-customer,.order-detail-card,.order-cart-region,.order-total,.order-dialog,.order-feedback')].filter(e=>e.getBoundingClientRect().height).map(e=>({class:e.className||e.id,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);if(metrics.overflow)throw new Error('Overflow '+name);console.log(name,JSON.stringify(metrics));}
async function login(phone){await call('Network.clearBrowserCookies');await navigate('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await login('0900000001');await evaluate('localStorage.clear()');
const manifest=JSON.parse(await fs.readFile('artifacts/orders/manifest.json','utf8'));
for(const entry of manifest){
 await navigate('/don-hang/');
 await evaluate('localStorage.clear()');
 const html=await fs.readFile(`artifacts/orders/${entry.name}.html`,'utf8');
 await evaluate(`window.liveFetch=fetch;window.fetch=async(url,options)=>{if(String(url).startsWith('/nhap/'))return new Response(JSON.stringify({payload:{}}),{headers:{'Content-Type':'application/json'}});if(String(url).includes('/tinh-tien/')){const data=JSON.parse(document.getElementById('order-preview-initial')?.textContent||'null');return new Response(JSON.stringify(data||{error:'Không được để trống!'}),{status:data?200:400,headers:{'Content-Type':'application/json'}});}if(String(url).includes('/don-hang/khach-hang/'))return new Response(JSON.stringify({rows:decodeURIComponent(String(url)).includes('Nguyễn')?[{code:'KH00000001',name:'Nguyễn Văn Hải',group__name:'Khách sỉ thân thiết'}]:[]}));return window.liveFetch(url,options);};document.open();document.write(${JSON.stringify(html)});document.close();`);
 await settled();
 if(entry.customer_search){await evaluate(`(()=>{const input=document.getElementById('order-customer-query');input.value=${JSON.stringify(entry.customer_search)};input.dispatchEvent(new Event('input',{bubbles:true}));})()`);await new Promise(r=>setTimeout(r,350));}
 if(entry.product_query)await evaluate(`(()=>{const input=document.getElementById('order-product-query');input.value=${JSON.stringify(entry.product_query)};input.dispatchEvent(new Event('input',{bubbles:true}));})()`);
 if(entry.invalid_picker){await evaluate(`document.querySelector('[data-order-picker]').requestSubmit()`);if(!await evaluate(`(()=>{const error=[...document.querySelectorAll('.order-product .field-error')].find(e=>!e.hidden);return error&&error.getBoundingClientRect().height<=parseFloat(getComputedStyle(error).lineHeight)+1;})()`))throw new Error('Quantity error wrapped');}
 if(entry.dropdown)await evaluate(`document.querySelector('.order-status-toggle').click()`);
 if(entry.edit_line){await evaluate(`document.querySelector('[data-line-edit]').click()`);if(entry.edit_quantity)await evaluate(`(()=>{const input=document.querySelector('[data-edit-quantity]');input.value=${JSON.stringify(entry.edit_quantity)};input.dispatchEvent(new Event('input',{bubbles:true}));})()`);}
 await screenshot(entry.name);
}
for(const width of [360,393]){
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:true});
 await navigate('/don-hang/chon-san-pham/');
 await evaluate(`(()=>{const row=document.querySelector('[data-product-code=CA002]');if(Number(row.dataset.available)!==40)throw new Error('Expected 40 Kg fixture');const box=row.querySelector('[type=checkbox]'),input=row.querySelector('.order-product-quantity input');box.checked=true;box.dispatchEvent(new Event('change',{bubbles:true}));input.value='50';input.dispatchEvent(new Event('input',{bubbles:true}));})()`);
 if(!await evaluate(`(()=>{const row=document.querySelector('[data-product-code=CA002]'),error=row.querySelector('.field-error');return !error.hidden&&error.textContent==='Số lượng vượt quá tồn kho!'&&error.getBoundingClientRect().height<=parseFloat(getComputedStyle(error).lineHeight)+1;})()`))throw new Error('Overstock feedback missing or wrapped');
 await screenshot('browser-overstock-'+width);
}
for(const width of [320,360,393]){await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:true});await navigate('/don-hang/');await screenshot('browser-home-'+width);await navigate('/don-hang/chon-san-pham/');await screenshot('browser-picker-'+width);}
await navigate('/don-hang/tao/');
await evaluate(`window.fetch=()=>Promise.reject(new Error('offline'));document.querySelector('#order-customer-query').value='Lan';document.querySelector('#order-customer-query').dispatchEvent(new Event('input',{bubbles:true}))`);
await new Promise(r=>setTimeout(r,350));
if(!await evaluate(`!document.querySelector('.order-network').hidden`))throw new Error('Network notice missing');
await screenshot('browser-offline');
console.log('32 F screens and 320/360/393 layouts captured; no live order or stock changed.');
ws.close();
