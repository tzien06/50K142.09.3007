// Node built-ins + local Chrome DevTools Protocol only.
import fs from 'node:fs/promises';
const origin=process.env.QA_ORIGIN||'http://127.0.0.1:8001';
const targets=await(await fetch('http://127.0.0.1:9222/json')).json();
const ws=new WebSocket(targets.find(target=>target.type==='page').webSocketDebuggerUrl);
await new Promise(resolve=>ws.addEventListener('open',resolve,{once:true}));
let id=0;const pending=new Map();
ws.addEventListener('message',event=>{const data=JSON.parse(event.data),task=pending.get(data.id);if(task){pending.delete(data.id);data.error?task.reject(new Error(JSON.stringify(data.error))):task.resolve(data.result);}});
function call(method,params={}){return new Promise((resolve,reject)=>{const messageId=++id;pending.set(messageId,{resolve,reject});ws.send(JSON.stringify({id:messageId,method,params}));});}
async function evaluate(expression){const result=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(result.exceptionDetails)throw new Error(JSON.stringify(result.exceptionDetails));return result.result.value;}
async function settled(){for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,80));if(await evaluate('document.readyState === "complete"'))break;}await evaluate('document.fonts.ready.then(()=>true)');await new Promise(r=>setTimeout(r,100));}
// QA_ORIGIN must target an isolated seed_demo server; writes order drafts.
const quotes=[];
ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.method==='Network.responseReceived'&&message.params.response.url.includes('/tinh-tien/'))quotes.push(message.params.response.status);});
const pause=async()=>{await new Promise(r=>setTimeout(r,650));await settled();};
const nav=async path=>{await call('Page.navigate',{url:origin+path});await pause();};
const check=async(expression,label)=>{if(!await evaluate(expression))throw Error(label);console.log('PASS '+label);};
const click=async selector=>{await evaluate(`document.querySelector(${JSON.stringify(selector)}).scrollIntoView({block:'center'})`);const p=await evaluate(`(()=>{const r=document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);await call('Input.dispatchMouseEvent',{type:'mousePressed',...p,button:'left',clickCount:1});await call('Input.dispatchMouseEvent',{type:'mouseReleased',...p,button:'left',clickCount:1});await pause();};
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});await call('Network.clearBrowserCookies');
await nav('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'0900000001',password:'Demo@12345'})}).then(r=>r.text())`);
for(const width of [393,1280]){
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:width===393});
 await nav('/don-hang/tao/');await evaluate(`localStorage.clear();fetch('/nhap/orders/',{method:'DELETE',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value}})`);await nav('/don-hang/tao/');
 const before=quotes.length;
 await evaluate(`(()=>{const i=document.querySelector('#order-customer-query');i.value='a';i.dispatchEvent(new Event('input',{bubbles:true}))})()`);await pause();
 const customers=await evaluate(`[...document.querySelectorAll('[data-customer-code]')].map(b=>b.dataset.customerCode)`);
 for(const code of customers){
  await click(`[data-customer-code="${code}"]`);
  await check(`document.querySelector('[name=customer_code]').value===${JSON.stringify(code)}&&!document.querySelector('.order-selected-customer').hidden`,'physical customer selection '+code+' / '+width);
  await click('.order-change-customer');
 }
 await evaluate(`document.querySelector('[name=cart]').value='{"MUC02":"0"}'`);await click('[data-customer-code]');
 await check(`!document.querySelector('.order-selected-customer').hidden&&document.querySelector('[data-order-total]').textContent==='0 đ'&&document.querySelector('[data-order-submit]').disabled`,'invalid cart still allows customer selection');
 if(quotes.length!==before)throw Error('Empty/invalid cart requested pricing');
 // A local-only draft newer than the server must show the matching customer.
 await evaluate(`(async()=>{const form=document.querySelector('[data-order-form]'),payload=Object.fromEntries(['cart','customer_code','submission_key','version'].map(key=>[key,form.elements[key].value]));payload.cart='{}';payload.customer_code='KH00000001';await fetch('/nhap/orders/',{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':form.elements.csrfmiddlewaretoken.value},body:JSON.stringify(payload)});payload.customer_code='KH00000002';localStorage.setItem('nt-order:0900000001:orders',JSON.stringify(payload));})()`);
 await nav('/don-hang/tao/');await pause();
 await check(`document.querySelector('[name=customer_code]').value==='KH00000002'&&document.querySelector('[data-customer-name]').textContent==='Trần Văn Nam'`,'local-only customer draft resolves correct name');
 await click('.order-open-picker');
 await evaluate(`(()=>{const row=document.querySelector('[data-product-code=MUC02]'),box=row.querySelector('[type=checkbox]'),i=row.querySelector('.order-product-quantity input');box.checked=true;box.dispatchEvent(new Event('change',{bubbles:true}));i.value='2';i.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('[data-order-picker]').requestSubmit()})()`);await pause();
 await check(`!document.querySelector('[data-order-submit]').disabled&&document.querySelector('[data-order-total]').textContent!=='0 đ'`,'picker returns valid priced order');
 const idle=quotes.length;await pause();if(quotes.length!==idle)throw Error('Repeated idle pricing requests');
}
if(quotes.some(status=>status>=400))throw Error('Quote errors: '+quotes);
console.log('PASS customer/quote regressions at mobile and desktop; statuses '+JSON.stringify(quotes));ws.close();
