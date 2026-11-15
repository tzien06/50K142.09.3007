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
// Local manual-test demo database only. Submits deliberately invalid product forms.
const pause=async()=>{await new Promise(r=>setTimeout(r,750));await settled();};
const nav=async path=>{await call('Page.navigate',{url:'http://127.0.0.1:8000'+path});await pause();};
const check=async(expression,label)=>{for(let i=0;i<60;i++){try{if(await evaluate(expression)){console.log('PASS '+label);return;}}catch{}await new Promise(r=>setTimeout(r,100));}throw Error(label);};
const login=async phone=>{await call('Network.clearBrowserCookies');await nav('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);await nav('/');await evaluate('localStorage.clear()');};
const set=async(name,value)=>evaluate(`(()=>{const i=document.querySelector('[name=${name}]');i.value=${JSON.stringify(value)};i.dispatchEvent(new Event('input',{bubbles:true}));})()`);
const shot=async name=>{await check('document.documentElement.scrollWidth<=innerWidth','no overflow '+name);const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/feedback-${name}.png`,Buffer.from(data,'base64'));};
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
for(const width of [393,1280]){
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:width===393});
 await login('0900000002');
 await check(`document.querySelectorAll('.feature-card').length===6&&document.querySelector('.feature-card:last-child').textContent.includes('Quản lý sản phẩm')`,'sales has products last '+width);await shot('sales-home-'+width);
 await nav('/san-pham/');await check(`!document.querySelector('.product-actions .button-secondary')&&!document.querySelector('.product-actions .button-danger')`,'sales products remain read-only');
 await login('0900000001');await nav('/ton-kho/cap-nhat/MUC02/');
 await check(`getComputedStyle(document.querySelector('.inventory-bottom')).backgroundColor==='rgb(255, 255, 255)'&&getComputedStyle(document.querySelector('.inventory-bottom')).borderTopWidth==='0px'`,'inventory white action bar '+width);await shot('inventory-bottom-'+width);
 await nav('/san-pham/them/');await evaluate(`fetch('/nhap/products/',{method:'DELETE',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value}});localStorage.clear()`);await nav('/san-pham/them/');
 await set('name','Bún kiểm tra nhập tiền '+width);await set('wholesale_threshold','20');await set('cost_price','150000');await set('retail_price','200000');await set('wholesale_price','180000');
 await set('loyal_retail_price','');await set('loyal_wholesale_price','');
 await evaluate(`document.querySelector('[data-product-form]').requestSubmit()`);
 await check(`document.querySelector('[name=loyal_retail_price]').closest('.product-field').querySelector('.field-error')&&document.querySelector('[name=retail_price]').value==='200.000'`,'error response preserves grouped values');
 for(const [name,value,display]of [['loyal_retail_price','190000','190.000'],['loyal_wholesale_price','170000','170.000']]){
  await evaluate(`document.querySelector('[name=${name}]').focus()`);for(const digit of value)await call('Input.insertText',{text:digit});
  await check(`document.querySelector('[name=${name}]').value==='${display}'&&!document.querySelector('[name=${name}]').closest('.product-field').querySelector('.field-error')&&!document.querySelector('[name=${name}]').closest('.product-input').classList.contains('invalid')`,'required error clears and price formats '+name);
 }
 await check(`(()=>{const d=new FormData(document.querySelector('[data-product-form]'));return d.get('retail_price')==='200000'&&d.get('loyal_retail_price')==='190000'&&d.get('loyal_wholesale_price')==='170000'})()`,'raw money serialization');
 await evaluate(`(()=>{const i=document.querySelector('[name=loyal_retail_price]');i.value='190000';i.dispatchEvent(new Event('change',{bubbles:true}))})()`);await check(`document.querySelector('[name=loyal_retail_price]').value==='190.000'`,'autofill/change formatting');
 await evaluate(`(()=>{const i=document.querySelector('[name=loyal_wholesale_price]');i.value='170000';i.dispatchEvent(new CompositionEvent('compositionend',{bubbles:true}))})()`);await check(`document.querySelector('[name=loyal_wholesale_price]').value==='170.000'`,'composition-end formatting');
 await shot('corrected-money-'+width);
}
console.log('PASS latest feedback on phone and desktop.');ws.close();
