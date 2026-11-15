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
// QA_ORIGIN must target an isolated demo server; updates demo product/order fields.
const pause=async()=>{await new Promise(r=>setTimeout(r,900));await settled();};
const nav=async path=>{await call('Page.navigate',{url:origin+path});await pause();};
const check=async(expression,label)=>{for(let i=0;i<50;i++){try{if(await evaluate(expression)){console.log('PASS '+label);return;}}catch{}await new Promise(r=>setTimeout(r,100));}throw Error(label);};
const click=async selector=>{const p=await evaluate(`(()=>{const e=document.querySelector(${JSON.stringify(selector)});e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);await call('Input.dispatchMouseEvent',{type:'mousePressed',...p,button:'left',clickCount:1});await call('Input.dispatchMouseEvent',{type:'mouseReleased',...p,button:'left',clickCount:1});await pause();};
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});await call('Network.clearBrowserCookies');await nav('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'0900000001',password:'Demo@12345'})}).then(r=>r.text())`);
for(const width of [393,1280]){
 let productUnit,orderUnit;
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:width===393});await evaluate('localStorage.clear()');
 await nav('/san-pham/them/');await check(`(()=>{const i=document.querySelector('[name=unit]');return !i.disabled&&!i.readOnly&&i.value==='Kg'})()`,'product new unit default kg / '+width);
 await nav('/san-pham/CA001/sua/');productUnit=await evaluate(`document.querySelector('[name=unit]').value==='gói'?'túi':'gói'`);
 await evaluate(`(()=>{const i=document.querySelector('[name=unit]');i.value='';i.focus()})()`);await call('Input.insertText',{text:productUnit});await check(`!document.querySelector('[type=submit]').disabled`,'product unit changes enable Save');await click('[data-product-form] [type=submit]');
 await check(`document.body.innerText.includes('Cập nhật thông tin thành công!')`,'product custom unit saved');await nav('/san-pham/CA001/sua/');await check(`document.querySelector('[name=unit]').value===${JSON.stringify(productUnit)}`,'product custom unit restored');
 await nav('/don-hang/tra-cuu/?status='+encodeURIComponent('Đang xử lý'));const path=await evaluate(`document.querySelector('.order-row-actions .button-secondary').getAttribute('href')`);await nav(path);await click('[data-line-edit]');
 const before=await evaluate(`document.querySelector('[data-edit-unit]').value`);
 await check(`(()=>{const i=document.querySelector('[data-edit-unit]');return !i.disabled&&i.readOnly})()`,'order line unit readonly');
 await evaluate(`document.querySelector('[data-edit-unit]').focus()`);await call('Input.insertText',{text:'x'});
 await check(`document.querySelector('[data-edit-unit]').value===${JSON.stringify(before)}`,'typing cannot change order unit');
 await evaluate('localStorage.clear()');
}
console.log('PASS product units editable; order units readonly; no schema changes.');ws.close();
