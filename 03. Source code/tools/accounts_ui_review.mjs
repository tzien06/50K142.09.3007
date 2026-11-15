// Chrome DevTools Protocol using Node built-ins; no added dependencies.
import fs from 'node:fs/promises';
const targets = await (await fetch('http://127.0.0.1:9222/json')).json();
const ws = new WebSocket(targets.find(target=>target.type==='page').webSocketDebuggerUrl);
await new Promise(resolve=>ws.addEventListener('open',resolve,{once:true}));
let id=0;
const pending=new Map();
ws.addEventListener('message',event=>{const data=JSON.parse(event.data),task=pending.get(data.id);if(task){pending.delete(data.id);data.error?task.reject(new Error(JSON.stringify(data.error))):task.resolve(data.result);}});
function call(method,params={}){return new Promise((resolve,reject)=>{const messageId=++id;pending.set(messageId,{resolve,reject});ws.send(JSON.stringify({id:messageId,method,params}));});}
async function evaluate(expression){const result=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(result.exceptionDetails)throw new Error(JSON.stringify(result.exceptionDetails));return result.result.value;}
async function settled(){for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,100));if(await evaluate('document.readyState === "complete"'))break;}await evaluate('document.fonts.ready.then(()=>true)');await new Promise(r=>setTimeout(r,150));}
async function navigate(path){await call('Page.navigate',{url:'http://127.0.0.1:8000'+path});await settled();}
async function screenshot(name){const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/accounts/${name}.png`,Buffer.from(data,'base64'));const metrics=await evaluate(`({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rects:[...document.querySelectorAll('.appbar,.employee-tabs,.employee-card,.employee-form-card,.employee-input,.employee-role,.account-actions,.account-feedback,.employee-delete-dialog')].filter(e=>e.getBoundingClientRect().height).map(e=>({class:e.className,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);if(metrics.overflow)throw new Error('Horizontal overflow '+name);console.log(name,JSON.stringify(metrics));}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await call('Network.clearBrowserCookies');await navigate('/dang-nhap/');
await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'0900000001',password:'Demo@12345'})}).then(r=>r.text())`);
await evaluate('localStorage.clear()');
const manifest=JSON.parse(await fs.readFile('artifacts/accounts/manifest.json','utf8'));
for(const entry of manifest){
 await navigate('/tai-khoan/');
 const html=await fs.readFile(`artifacts/accounts/${entry.name}.html`,'utf8');
 await evaluate(`document.open();document.write(${JSON.stringify(html)});document.close();`);await settled();
 if(entry.password_typed)await evaluate(`document.getElementById('id_password').value='1234567'`);
 await screenshot(entry.name);
}
// Real browser validation, role drafts and navigation; never create/delete a live user.
await navigate('/tai-khoan/');
const employeePhone=await evaluate(`document.querySelector('[data-select-employee]').value`);
await evaluate(`document.querySelector('[data-select-employee]').click()`);await settled();
if(!await evaluate(`document.querySelector('.employee-card.is-selected') && document.querySelector('.employee-tabs button:disabled')`))throw new Error('Radio selection failed');
await evaluate(`document.querySelector('button[name=action]').click()`);await settled();
if(!await evaluate(`document.querySelector('[role=dialog]')?.textContent.includes(${JSON.stringify(employeePhone)})`))throw new Error('Confirmation missing phone');
await evaluate(`document.querySelector('[data-cancel-dialog]').click()`);await settled();
if(await evaluate(`!!document.querySelector('.employee-card.is-selected')`))throw new Error('Cancel did not reset selection');
await navigate('/tai-khoan/them/');
await evaluate(`document.querySelector('.employee-add-form').requestSubmit()`);await new Promise(r=>setTimeout(r,600));await settled();
if(await evaluate(`document.querySelectorAll('.employee-field-error').length`)!==4)throw new Error('Missing required field errors');
await evaluate(`document.getElementById('id_phone').value=${JSON.stringify(employeePhone)};document.getElementById('id_password').value='BrowserSecret@123';document.getElementById('id_full_name').value='Kiểm tra trình duyệt';document.querySelector('[name=role][value=BH]').checked=true;document.querySelector('.employee-add-form').requestSubmit()`);
await new Promise(r=>setTimeout(r,600));await settled();
if(!await evaluate(`document.body.textContent.includes('Tên đăng nhập đã tồn tại') && document.getElementById('id_password').value==='BrowserSecret@123'`))throw new Error('Duplicate/password preservation failed');
await evaluate(`document.querySelector('.password-toggle').click()`);
if(await evaluate(`document.getElementById('id_password').type`)!=='text')throw new Error('Password toggle failed');
await screenshot('browser-duplicate-account');
await navigate('/tai-khoan/them/');
await evaluate(`document.getElementById('id_phone').value='0934567890';document.getElementById('id_full_name').value='Nháp kiểm tra';document.getElementById('id_password').value='NeverStoreThis';document.querySelector('[name=role][value=BH]').checked=true;document.querySelector('[name=role][value=BH]').dispatchEvent(new Event('input',{bubbles:true}))`);
await new Promise(r=>setTimeout(r,600));
if(!await evaluate(`(()=>{const data=JSON.parse(localStorage.getItem('nt-draft:0900000001:accounts'));return data?.role==='BH'&&!JSON.stringify(data).includes('NeverStoreThis')})()`))throw new Error('Draft radio/password isolation failed');
await navigate('/tai-khoan/them/');
if(!await evaluate(`document.querySelector('[name=role][value=BH]').checked && !document.getElementById('id_password').value`))throw new Error('Draft restoration failed');
await evaluate(`document.querySelector('[data-employee-cancel]').click()`);await settled();
for(const [path,fixture,selector] of [
 ['/tai-khoan/them/','B1.6_them-thanh-cong','.employee-add-form'],
 ['/tai-khoan/?selected='+employeePhone+'&action=delete','B1.9_xoa-thanh-cong','[data-employee-delete]']
]) {
 await navigate(path);
 const html=await fs.readFile(`artifacts/accounts/${fixture}.html`,'utf8');
 await evaluate(`window.originalFetch=fetch;window.fetch=async(url,options)=>{if(options?.method==='POST'&&String(url).includes('/tai-khoan/')){const response=new Response(${JSON.stringify(html)});Object.defineProperty(response,'redirected',{value:true});Object.defineProperty(response,'url',{value:'http://127.0.0.1:8000/tai-khoan/'});return response;}return window.originalFetch(url,options);};document.querySelector(${JSON.stringify(selector)}).requestSubmit()`);
 await new Promise(r=>setTimeout(r,600));await settled();
 if(!await evaluate(`document.querySelector('[role=status]')?.textContent.includes('Cập nhật thành công!')`))throw new Error('AJAX success notice was lost');
 await screenshot('browser-'+fixture);
}
for(const width of [320,360,393]){await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:true});await navigate('/tai-khoan/');await screenshot('browser-width-'+width);}
console.log('10 B1 states, required/duplicate errors, password memory, radio selection/cancel, safe drafts and narrow widths passed. No live user was created/deleted.');
ws.close();
