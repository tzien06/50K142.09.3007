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
async function screenshot(name){const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/inventory/${name}.png`,Buffer.from(data,'base64'));const metrics=await evaluate(`({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rects:[...document.querySelectorAll('.appbar,.inventory-search,.inventory-row,.inventory-pick-row,.inventory-update-card,.inventory-confirm,.inventory-feedback')].filter(e=>e.getBoundingClientRect().height).map(e=>({class:e.className||e.id,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);if(metrics.overflow)throw new Error('Overflow '+name);console.log(name,JSON.stringify(metrics));}
async function login(phone){await call('Network.clearBrowserCookies');await navigate('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await login('0900000001');await evaluate('localStorage.clear()');
const manifest=JSON.parse(await fs.readFile('artifacts/inventory/manifest.json','utf8'));
for (const entry of manifest) {
 await navigate('/ton-kho/tra-cuu/');
 const html = await fs.readFile(`artifacts/inventory/${entry.name}.html`, 'utf8');
 await evaluate(`window.liveFetch=fetch;window.fetch=(url,options)=>String(url).startsWith('/nhap/inventory')&&(!options||options.method==='GET')?Promise.resolve(new Response(JSON.stringify({payload:{}}),{headers:{'Content-Type':'application/json'}})):window.liveFetch(url,options);document.open();document.write(${JSON.stringify(html)});document.close();`);
 await settled();
 if (entry.dropdown) await evaluate(`document.querySelector('.inventory-select-button').click()`);
 if (entry.input_values) await evaluate(`for(const [key,value] of Object.entries(${JSON.stringify(entry.input_values)}))document.querySelector('[name='+key+']').value=value;`);
 await screenshot(entry.name);
}
for (const width of [320,360,393]) {
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:true});
 await navigate('/ton-kho/tra-cuu/'); await screenshot('browser-width-'+width);
}
await navigate('/ton-kho/cap-nhat/MUC02/');
await evaluate(`document.querySelector('[name=quantity]').value='-5';document.querySelector('[data-inventory-update]').requestSubmit()`);
await new Promise(r=>setTimeout(r,500));await settled();
if (!await evaluate(`document.body.innerText.includes('Số lượng không hợp lệ')`)) throw new Error('AJAX validation missing');
await navigate('/ton-kho/cap-nhat/MUC02/');
await evaluate(`document.querySelector('[name=quantity]').value='10';document.querySelector('[data-inventory-update]').requestSubmit()`);
await new Promise(r=>setTimeout(r,500));await settled();
if (!await evaluate(`!!document.querySelector('[role=dialog]')`)) throw new Error('Confirmation missing');
await screenshot('browser-confirm');
await evaluate(`document.querySelector('[data-inventory-dismiss]').click()`);
if (await evaluate(`!!document.querySelector('[role=dialog]')`)) throw new Error('Cancel failed');
await navigate('/ton-kho/cap-nhat/MUC02/');
await evaluate(`window.fetch=()=>Promise.reject(new Error('offline'));document.querySelector('[data-inventory-update]').requestSubmit()`);
await new Promise(r=>setTimeout(r,200));
if (!await evaluate(`!document.querySelector('.inventory-network-feedback').hidden`)) throw new Error('Offline feedback missing');
await screenshot('browser-offline');
await navigate('/ton-kho/cap-nhat/MUC02/');
const successHtml=await fs.readFile('artifacts/inventory/G2.6_cap-nhat-thanh-cong.html','utf8');
await evaluate(`window.originalTransport=fetch;window.fetch=async(url,options)=>{if(options?.method==='POST'&&String(url).includes('/ton-kho/')){const response=new Response(${JSON.stringify(successHtml)});Object.defineProperty(response,'redirected',{value:true});Object.defineProperty(response,'url',{value:'http://127.0.0.1:8000/ton-kho/cap-nhat/'});return response;}return window.originalTransport(url,options);};document.querySelector('[data-inventory-update]').requestSubmit()`);
await new Promise(r=>setTimeout(r,500));await settled();
if(!await evaluate(`!!document.querySelector('.inventory-feedback[role=status]')`))throw new Error('AJAX success toast lost');
await screenshot('browser-success-toast');
console.log('29 reference states and browser validation, confirmation, cancel, offline and narrow widths passed. No live stock changed.');
ws.close();
