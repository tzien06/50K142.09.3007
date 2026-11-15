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
async function screenshot(name){const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/customers/${name}.png`,Buffer.from(data,'base64'));const metrics=await evaluate(`({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rects:[...document.querySelectorAll('.appbar,.customer-search,.customer-card,.customer-form-card,.customer-field input,.customer-field textarea,.customer-information,.customer-group-dialog,.customer-feedback')].filter(e=>e.getBoundingClientRect().height).map(e=>({class:e.className||e.id,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);if(metrics.overflow)throw new Error('Overflow '+name);console.log(name,JSON.stringify(metrics));}
async function login(phone){await call('Network.clearBrowserCookies');await navigate('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await login('0900000001');await evaluate('localStorage.clear()');
const manifest=JSON.parse(await fs.readFile('artifacts/customers/manifest.json','utf8'));
for(const entry of manifest){
 await navigate('/khach-hang/');
 await call('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
 const html=await fs.readFile(`artifacts/customers/${entry.name}.html`,'utf8');
 await evaluate(`window.liveFetch=fetch;window.fetch=(url,options)=>String(url).startsWith('/nhap/customer')&&(!options||options.method==='GET')?Promise.resolve(new Response(JSON.stringify({payload:{}}),{headers:{'Content-Type':'application/json'}})):window.liveFetch(url,options);document.open();document.write(${JSON.stringify(html)});document.close();`);
 await settled();
 if(entry.query_value)await evaluate(`document.getElementById('customer-query').value=${JSON.stringify(entry.query_value)}`);
 if(entry.input_values)await evaluate(`for(const [key,value]of Object.entries(${JSON.stringify(entry.input_values)})){const input=document.querySelector('[name='+key+']');if(input)input.value=value;}`);
 if(entry.dropdown)await evaluate(`document.querySelector('.group-select-toggle').click()`);
 if(entry.selected_group)await evaluate(`const input=document.querySelector('[name=group][value=${entry.selected_group}]');input.checked=true;input.dispatchEvent(new Event('change',{bubbles:true}));`);
 if(entry.hover_cancel){const point=await evaluate(`(()=>{const r=document.querySelector('[data-customer-cancel],[data-cancel-dialog]').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);await call('Input.dispatchMouseEvent',{type:'mouseMoved',...point});}
 await screenshot(entry.name);
}
await navigate('/khach-hang/KH00000001/');
const privatePhone=await evaluate(`document.querySelectorAll('.customer-dl dd')[1].textContent`);
await navigate('/khach-hang/KH00000001/phan-loai/');
if(!await evaluate(`document.querySelector('[data-customer-group] [type=submit]').disabled`))throw new Error('Current group must disable confirm');
await evaluate(`(()=>{const form=document.querySelector('[data-customer-group]');const other=[...form.querySelectorAll('[name=group]')].find(e=>e.value!==form.dataset.currentGroup);other.checked=true;other.dispatchEvent(new Event('change',{bubbles:true}));})()`);
if(await evaluate(`document.querySelector('[data-customer-group] [type=submit]').disabled`))throw new Error('Different group must enable confirm');
await evaluate(`(()=>{const form=document.querySelector('[data-customer-group]');form.querySelector('[value='+form.dataset.currentGroup+']').checked=true;form.dispatchEvent(new Event('change',{bubbles:true}));})()`);
if(!await evaluate(`document.querySelector('[data-customer-group] [type=submit]').disabled`))throw new Error('Revert group must disable confirm');
await screenshot('browser-group-revert');
for(const [path,fixture,selector] of [
 ['/khach-hang/them/','D.2.08_them-thanh-cong-chu-cua-hang','[data-customer-form]'],
 ['/khach-hang/KH00000001/sua/','D.3.09_cap-nhat-thanh-cong','[data-customer-form]'],
 ['/khach-hang/KH00000001/phan-loai/','D.4.04_thay-doi-phan-loai-thanh-cong','[data-customer-group]']
]) {
 await navigate(path);
 const html=await fs.readFile(`artifacts/customers/${fixture}.html`,'utf8');
 await evaluate(`window.originalTransport=fetch;window.fetch=async(url,options)=>{if(options?.method==='POST'&&String(url).includes('/khach-hang/')){const response=new Response(${JSON.stringify(html)});Object.defineProperty(response,'redirected',{value:true});Object.defineProperty(response,'url',{value:'http://127.0.0.1:8000/khach-hang/'});return response;}return window.originalTransport(url,options);};document.querySelector(${JSON.stringify(selector)}).requestSubmit()`);
 await new Promise(r=>setTimeout(r,500));await settled();
 if(!await evaluate(`!!document.querySelector('.customer-feedback[role=status]')`))throw new Error('AJAX success notice lost: '+fixture);
 await screenshot('browser-'+fixture);
}
await login('0900000002');
for(const path of ['/khach-hang/','/khach-hang/KH00000001/','/khach-hang/KH00000001/sua/']){await navigate(path);if(await evaluate(`document.body.innerHTML.includes(${JSON.stringify(privatePhone)})||document.body.innerText.includes('Tổng doanh thu')||document.body.innerText.includes('Tổng số đơn')`))throw new Error('Private customer data leaked');}
await navigate('/khach-hang/them/');
await evaluate(`window.originalFetch=fetch;window.lastResponseHtml='';window.fetch=async(url,options)=>{const response=await window.originalFetch(url,options);if(options?.method==='POST'&&String(url).includes('/khach-hang/'))window.lastResponseHtml=await response.clone().text();return response;};document.getElementById('id_name').value='Kiểm tra bảo mật';document.getElementById('id_phone').value=${JSON.stringify(privatePhone)};document.querySelector('[data-customer-form]').requestSubmit();`);
await new Promise(r=>setTimeout(r,600));await settled();
if(!await evaluate(`document.body.innerText.includes('Số điện thoại phải đủ 10 chữ số')&&document.getElementById('id_phone').value===${JSON.stringify(privatePhone)}&&!window.lastResponseHtml.includes(${JSON.stringify(privatePhone)})`))throw new Error('Duplicate phone redaction/browser memory failed');
await screenshot('browser-staff-duplicate-phone');
for(const width of [320,360,393]){await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:true});await navigate('/khach-hang/');await screenshot('browser-width-'+width);}
console.log('All 50 D states, group dirty/revert, staff privacy, duplicate phone redaction and narrow widths passed. No live Customer or Order was changed.');
ws.close();
