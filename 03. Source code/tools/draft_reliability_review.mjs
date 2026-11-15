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
async function navigate(path){await call('Page.navigate',{url:origin+path});await settled();}
async function screenshot(name){const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/orders/${name}.png`,Buffer.from(data,'base64'));const metrics=await evaluate(`({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rects:[...document.querySelectorAll('.appbar,.order-search,.order-list-row,.order-product,.order-selected-customer,.order-detail-card,.order-cart-region,.order-total,.order-dialog,.order-feedback')].filter(e=>e.getBoundingClientRect().height).map(e=>({class:e.className||e.id,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);if(metrics.overflow)throw new Error('Overflow '+name);console.log(name,JSON.stringify(metrics));}
async function login(phone){await call('Network.clearBrowserCookies');await navigate('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await login('0900000001');await evaluate('localStorage.clear()');
const results=[];
async function waitNavigation(){await new Promise(r=>setTimeout(r,500));await settled();}
async function reset(key){await evaluate(`fetch('/nhap/${key}/',{method:'DELETE',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value}})`);}
for(const sample of [
 ['0900000001','/san-pham/them/','products','name','Cá nháp nhanh'],
 ['0900000001','/san-pham/CA001/sua/','product-edit-CA001','name','Cá sửa nháp'],
 ['0900000001','/tai-khoan/them/','accounts','full_name','Tên nháp'],
 ['0900000002','/khach-hang/them/','customer-add','name','Khách nháp'],
 ['0900000002','/khach-hang/KH00000001/sua/','customer-edit-KH00000001','name','Khách sửa nháp'],
 ['0900000003','/ton-kho/cap-nhat/MUC02/','inventory-update-MUC02','quantity','10'],
]){
 if(process.env.ORDERS_ONLY)break;
 const [phone,path,key,field,value]=sample;
 await login(phone);await navigate(path);await reset(key);await evaluate('localStorage.clear()');await navigate(path);
 await evaluate(`(()=>{const input=document.querySelector('[name=${field}]');input.value=${JSON.stringify(value)};input.dispatchEvent(new Event('input',{bubbles:true}));const link=document.createElement('a');link.href='/';document.body.append(link);link.click();})()`);
 await waitNavigation();
 const payload=await evaluate(`fetch('/nhap/${key}/').then(r=>r.json())`);
 if(payload.payload[field]!==value)throw Error('Rapid navigation lost '+key);
 await navigate('/dang-xuat/');
 if(!await evaluate(`document.body.innerText.includes('Dữ liệu đang nhập đã được lưu nháp')`))throw Error('Missing I2.1 '+key);
 await evaluate(`document.querySelector('form[method=post]').requestSubmit()`);await waitNavigation();
 await evaluate('localStorage.clear()');await login(phone);await navigate(path);
 if(!await evaluate(`document.querySelector('[name=${field}]').value===${JSON.stringify(value)}`))throw Error('Server restore failed '+key);
 // Offline edits stay local and retry once connectivity returns.
 await evaluate(`window.realFetch=fetch;window.fetch=(url,options)=>String(url).includes('/nhap/')?Promise.reject(new TypeError('offline')):realFetch(url,options);const input=document.querySelector('[name=${field}]');input.value=${JSON.stringify(value+'1')};input.dispatchEvent(new Event('input',{bubbles:true}));`);
 await new Promise(r=>setTimeout(r,450));
 await evaluate(`window.fetch=window.realFetch;window.dispatchEvent(new Event('online'))`);await new Promise(r=>setTimeout(r,300));
 const retry=await evaluate(`fetch('/nhap/${key}/').then(r=>r.json())`);
 if(retry.payload[field]!==value+'1')throw Error('Offline retry lost '+key);
 results.push({key,rapidNavigation:true,logoutServerRestore:true,offlineRetry:true});
 await reset(key);await evaluate('localStorage.clear()');
}
await login('0900000002');await navigate('/don-hang/tao/');await reset('orders');await evaluate('localStorage.clear()');await navigate('/don-hang/tao/');
await evaluate(`const input=document.getElementById('order-customer-query');input.value='Nguyễn';input.dispatchEvent(new Event('input',{bubbles:true}))`);await new Promise(r=>setTimeout(r,500));
await evaluate(`document.querySelector('[data-customer-code]').click()`);await new Promise(r=>setTimeout(r,400));
await evaluate(`document.querySelector('.order-open-picker').click()`);await waitNavigation();
await evaluate(`(()=>{const row=document.querySelector('[data-product-code=MUC02]'),box=row.querySelector('[type=checkbox]'),input=row.querySelector('.order-product-quantity input');box.checked=true;box.dispatchEvent(new Event('change',{bubbles:true}));input.value='2';input.dispatchEvent(new Event('input',{bubbles:true}));const link=document.createElement('a');link.href='/';document.body.append(link);link.click();})()`);await waitNavigation();
const order=await evaluate(`fetch('/nhap/orders/').then(r=>r.json())`);
if(JSON.parse(order.payload.cart).MUC02!=='2')throw Error('Picker rapid navigation lost cart');
await navigate('/dang-xuat/');await evaluate(`document.querySelector('form[method=post]').requestSubmit()`);await waitNavigation();await evaluate('localStorage.clear()');await login('0900000002');await navigate('/don-hang/tao/');
if(!await evaluate(`document.querySelector('[data-order-items]').innerText.includes('Mực')&&JSON.parse(document.querySelector('[name=cart]').value).MUC02==='2'`))throw Error('Order server restore lost cart');
await evaluate(`document.querySelector('.order-open-picker').click()`);await waitNavigation();
await evaluate(`window.realFetch=fetch;window.fetch=(url,options)=>String(url).includes('/nhap/')?Promise.reject(new TypeError('offline')):realFetch(url,options);const input=document.querySelector('[data-product-code=MUC02] .order-product-quantity input');input.value='3';input.dispatchEvent(new Event('input',{bubbles:true}));`);await new Promise(r=>setTimeout(r,450));
// Reload resets the mocked transport but keeps localStorage, as after network recovery.
await navigate('/don-hang/tao/');await new Promise(r=>setTimeout(r,450));
const recovered=await evaluate(`fetch('/nhap/orders/').then(r=>r.json())`);
if(JSON.parse(recovered.payload.cart).MUC02!=='3')throw Error('Order local-only draft did not sync after reload');
results.push({key:'orders',rapidNavigation:true,logoutServerRestore:true,offlineReloadSync:true});await reset('orders');await evaluate('localStorage.clear()');
await fs.mkdir('artifacts/reliability',{recursive:true});await fs.writeFile('artifacts/reliability/browser-results.json',JSON.stringify(results,null,2));console.log(JSON.stringify(results));ws.close();
// Writes drafts: QA_ORIGIN must target an isolated seed_demo SQLite server.
