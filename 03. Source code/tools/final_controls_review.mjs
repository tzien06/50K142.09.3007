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
// QA_ORIGIN must use an isolated seed_demo database, never live business data.
const requests=[];ws.addEventListener('message',event=>{const m=JSON.parse(event.data);if(m.method==='Network.requestWillBeSent')requests.push(m.params.request);});
const pause=async()=>{await new Promise(r=>setTimeout(r,650));await settled();};
const nav=async path=>{await call('Page.navigate',{url:origin+path});await pause();};
const check=async(expression,label)=>{for(let i=0;i<50;i++){try{if(await evaluate(expression)){console.log('PASS '+label);return;}}catch{}await new Promise(r=>setTimeout(r,100));}throw Error(label);};
const click=async selector=>{await evaluate(`document.querySelector(${JSON.stringify(selector)}).scrollIntoView({block:'center'})`);const p=await evaluate(`(()=>{const r=document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);await call('Input.dispatchMouseEvent',{type:'mousePressed',...p,button:'left',clickCount:1});await call('Input.dispatchMouseEvent',{type:'mouseReleased',...p,button:'left',clickCount:1});await pause();};
const shot=async name=>{await check('document.documentElement.scrollWidth<=innerWidth','no overflow '+name);const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile('artifacts/controls-'+name+'.png',Buffer.from(data,'base64'));};
const typeDate=async(selector,digits)=>{await evaluate(`(()=>{const i=document.querySelector(${JSON.stringify(selector)});i.value='';i.focus()})()`);for(const digit of digits)await call('Input.insertText',{text:digit});};
const white=selector=>`getComputedStyle(document.querySelector(${JSON.stringify(selector)})).backgroundColor==='rgb(255, 255, 255)'`;
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});await call('Network.clearBrowserCookies');
await nav('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'0900000001',password:'Demo@12345'})}).then(r=>r.text())`);
for(const width of [393,1280]){
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:width===393});await nav('/don-hang/tao/');
 await evaluate(`localStorage.clear();fetch('/nhap/orders/',{method:'DELETE',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value}})`);await nav('/don-hang/tao/');
 const before=requests.length;await check(`document.querySelector('[data-order-submit]').disabled`,'confirmation stays disabled');await click('[data-order-submit-hit]');
 await check(`!document.querySelector('[data-order-customer-error]').hidden&&!document.querySelector('[data-order-cart-error]').hidden&&document.querySelector('#order-customer-query').classList.contains('invalid')`,'disabled click shows both required errors');
 if(requests.slice(before).some(r=>r.method==='POST'&&r.url.includes('/don-hang/')))throw Error('Disabled confirmation posted order/quote');
 await check(white('.order-bottom'),'order white action bar');await shot('required-'+width);
 await nav('/don-hang/tra-cuu/?status='+encodeURIComponent('Đang xử lý'));const edit=await evaluate(`document.querySelector('.order-row-actions .button-secondary').getAttribute('href')`);await nav(edit);await click('[data-line-edit]');
 await check(`(()=>{const i=document.querySelector('[data-edit-unit]');return i.readOnly&&!i.disabled&&i.maxLength===10})()`,'order unit readonly under latest request');await shot('editable-unit-'+width);
 await nav('/bao-cao/?period=custom');await typeDate('#report-start','10112026');await typeDate('#report-end','12112026');
 await check(`document.querySelector('#report-start').value==='10/11/2026'&&document.querySelector('#report-end').value==='12/11/2026'`,'digits format to report dates');await check(white('.report-bottom'),'report white action bar');await shot('dates-'+width);
 await evaluate(`(()=>{const i=document.querySelector('#report-end');i.setSelectionRange(3,5)})()`);await call('Input.insertText',{text:'12'});await check(`document.querySelector('#report-end').value==='12/12/2026'&&document.querySelector('#report-end').selectionStart===5`,'replace month and preserve caret');
 await check(`new FormData(document.querySelector('[data-report-filter]')||document.querySelector('form')).get('start')==='10/11/2026'`,'date serialization');
 await nav('/don-hang/tra-cuu/');await typeDate('#order-start','10112026');await check(`document.querySelector('#order-start').value==='10/11/2026'`,'order date formatting');
 await nav('/don-hang/tra-cuu/?status='+encodeURIComponent('Đã hoàn tất'));const detail=await evaluate(`document.querySelector('.order-row-actions a').getAttribute('href')`);await nav(detail);
 await check(`(()=>{const b=document.querySelector('.order-bottom>.button'),r=b.getBoundingClientRect(),bar=b.parentElement.getBoundingClientRect();return b.parentElement.children.length===1&&Math.abs(r.x+r.width/2-bar.x-bar.width/2)<1})()`,'single Close button centered');await shot('center-close-'+width);
 for(const path of ['/san-pham/them/','/tai-khoan/them/','/khach-hang/them/','/ton-kho/cap-nhat/MUC02/']){await nav(path);await check(white('.bottom-actions,.account-actions'),'white actions '+path);}
 await nav('/');await check(`document.querySelector('.logout-button path').getAttribute('d')==='M9 3H5v18h4M10 12h10m-4-4 4 4-4 4'`,'logout arrow shape');await shot('logout-'+width);
}
console.log('PASS six requested controls at phone and desktop.');ws.close();
