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
// Writes demo data: QA_ORIGIN must target an isolated seed_demo SQLite server.
async function pause(){await new Promise(r=>setTimeout(r,850));await settled();}
async function create(){
 await navigate('/don-hang/tao/');
 await evaluate(`(()=>{const input=document.getElementById('order-customer-query');input.value='Nguyễn Thị Lan';input.dispatchEvent(new Event('input',{bubbles:true}));})()`);await pause();
 await evaluate(`document.querySelector('[data-customer-code]').click()`);await pause();
 await evaluate(`document.querySelector('.order-open-picker').click()`);await pause();
 await evaluate(`(()=>{const row=document.querySelector('[data-product-code=MUC02]'),box=row.querySelector('[type=checkbox]'),input=row.querySelector('.order-product-quantity input');box.checked=true;box.dispatchEvent(new Event('change',{bubbles:true}));input.value='2';input.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('[data-order-picker]').requestSubmit();})()`);await pause();
 if(!await evaluate(`!document.querySelector('[data-order-submit]').disabled&&document.querySelector('[data-order-items]').innerText.includes('Mực')`))throw new Error('Picker did not return selected products');
 await screenshot('flow-before-create');
 await evaluate(`document.querySelector('[data-order-form]').requestSubmit()`);await pause();
 if(!await evaluate(`document.body.innerText.includes('Tạo đơn hàng thành công!')`))throw new Error('Create failed');
 return await evaluate(`location.pathname.split('/')[2]`);
}
const code=await create();
await screenshot('flow-created');
await navigate('/don-hang/'+code+'/sua/');
await evaluate(`document.querySelector('[data-line-edit]').click();document.querySelector('[data-edit-quantity]').value='3';document.querySelector('[data-edit-quantity]').dispatchEvent(new Event('input',{bubbles:true}));`);await pause();
if(!await evaluate(`document.querySelector('[data-edit-quantity]')?.value==='3'`))throw new Error('Price refresh lost editor');
await screenshot('flow-edited-preview');
await evaluate(`document.querySelector('[data-order-form]').requestSubmit()`);await pause();
if(!await evaluate(`document.body.innerText.includes('Cập nhật đơn hàng thành công!')&&document.body.innerText.includes('Số lượng: 3 Kg')`))throw new Error('Update failed');
await navigate('/don-hang/'+code+'/pay/');
await evaluate(`document.querySelector('[data-cancel-dialog]').click()`);await pause();
if(!await evaluate(`document.body.innerText.includes('Đang xử lý')`))throw new Error('Payment cancel mutated status');
await navigate('/don-hang/'+code+'/pay/');
await evaluate(`document.querySelector('[data-order-action]').requestSubmit()`);await pause();
if(!await evaluate(`document.body.innerText.includes('Xác nhận thanh toán thành công!')&&document.body.innerText.includes('Đã hoàn tất')`))throw new Error('Payment failed');
await screenshot('flow-paid');
await navigate('/don-hang/'+code+'/sua/');
if(!await evaluate(`document.body.innerText.includes('Đơn hàng đã hoàn tất, không thể sửa!')`))throw new Error('Completed edit not blocked');
const deletedCode=await create();
await navigate('/don-hang/'+deletedCode+'/delete/');
await evaluate(`document.querySelector('[data-order-action]').requestSubmit()`);await pause();
if(!await evaluate(`document.body.innerText.includes('Xóa đơn hàng thành công!')&&document.body.innerText.includes('Đã xóa')`))throw new Error('Delete failed');
await screenshot('flow-deleted');
console.log(JSON.stringify({createdAndPaid:code,createdAndDeleted:deletedCode,result:'Real create/picker/edit/pay/cancel/delete flow passed on isolated database.'}));
ws.close();
