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
// QA_ORIGIN (default port 8001) must use an isolated seed_demo DB; this writes data.
const origin=process.env.QA_ORIGIN||'http://127.0.0.1:8001',run=String(Date.now()).slice(-7),results=[];
const pause=async()=>{await new Promise(resolve=>setTimeout(resolve,650));await settled();};
const nav=async path=>{await call('Page.navigate',{url:origin+path});await pause();};
const check=async(expression,label)=>{for(let i=0;i<60;i++){try{if(await evaluate(expression)){results.push(label);console.log('PASS '+label);return;}}catch{}await new Promise(r=>setTimeout(r,100));}throw Error(label);};
const set=async(selector,value)=>evaluate(`(()=>{const input=document.querySelector(${JSON.stringify(selector)});input.value=${JSON.stringify(value)};input.dispatchEvent(new Event('input',{bubbles:true}));})()`);
const click=async selector=>{await evaluate(`document.querySelector(${JSON.stringify(selector)}).scrollIntoView({block:'center'})`);const p=await evaluate(`(()=>{const r=document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);await call('Input.dispatchMouseEvent',{type:'mousePressed',...p,button:'left',clickCount:1});await call('Input.dispatchMouseEvent',{type:'mouseReleased',...p,button:'left',clickCount:1});await pause();};
const login=async phone=>{await call('Network.clearBrowserCookies');await nav('/dang-nhap/');await set('[name=phone]',phone);await set('[name=password]','Demo@12345');await click('.login-form [type=submit]');await check(`location.pathname==='/'`,'login '+phone);await evaluate('localStorage.clear()');};
const shot=async name=>{await check('document.documentElement.scrollWidth<=innerWidth','no overflow '+name);const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/qa-review/${name}.png`,Buffer.from(data,'base64'));};
async function moneyChecks(){
 const selector='[name=cost_price]';await set(selector,'');await evaluate(`document.querySelector('[name=cost_price]').focus()`);
 for(const digit of '1500000')await call('Input.insertText',{text:digit});
 await check(`document.querySelector('[name=cost_price]').value==='1.500.000'&&document.querySelector('[name=cost_price]').selectionStart===9`,'money typing/caret');
 await evaluate(`document.querySelector('[name=cost_price]').setSelectionRange(2,5)`);await call('Input.insertText',{text:'999'});
 await check(`document.querySelector('[name=cost_price]').value==='1.999.000'&&document.querySelector('[name=cost_price]').selectionStart===5`,'money middle replacement');
 await set(selector,'1234');await evaluate(`document.querySelector('[name=cost_price]').setSelectionRange(1,1)`);
 await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Delete',code:'Delete',windowsVirtualKeyCode:46});await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Delete',code:'Delete',windowsVirtualKeyCode:46});
 await check(`document.querySelector('[name=cost_price]').value==='134'`,'money Delete crosses separator');
 await set(selector,'1234');await evaluate(`document.querySelector('[name=cost_price]').setSelectionRange(2,2)`);
 await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Backspace',code:'Backspace',windowsVirtualKeyCode:8});await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Backspace',code:'Backspace',windowsVirtualKeyCode:8});
 await check(`document.querySelector('[name=cost_price]').value==='234'`,'money Backspace crosses separator');
 for(const [value,expected] of [['',''],['0','0'],['1000','1.000'],['25000000','25.000.000'],['12345678901234567890','12.345.678.901.234.567.890'],['abc','abc'],['-10','-10']]){await set(selector,value);await check(`document.querySelector('[name=cost_price]').value===${JSON.stringify(expected)}`,'money '+JSON.stringify(value));}
 await evaluate(`(()=>{const i=document.querySelector('[name=cost_price]');i.value='1.234.567';i.setRangeText('9999',2,5,'end');i.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'insertFromPaste',data:'9999'}))})()`);
 await check(`document.querySelector('[name=cost_price]').value==='19.999.567'&&document.querySelector('[name=cost_price]').selectionStart===6`,'money paste in middle/caret');
}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});await fs.mkdir('artifacts/qa-review',{recursive:true});
for(const width of [393,1280]){
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:width===393});
 await login('0900000001');await shot('home-owner-'+width);
 await nav('/san-pham/them/');
 await moneyChecks();
 await set('[name=name]',`Cá rà soát ${run}-${width}`);
 await evaluate(`document.querySelector('[name=name]').dispatchEvent(new Event('blur'))`);await pause();
 const product=await evaluate(`document.querySelector('[name=code]').value`);
 if(!/^CA[0-9]{3}$/.test(product))throw Error('product code '+product);
 await set('[name=wholesale_threshold]','10');
 for(const name of ['cost_price','retail_price','wholesale_price','loyal_retail_price','loyal_wholesale_price'])await set(`[name=${name}]`,'230000');
 await check(`document.querySelector('[name=cost_price]').value==='230.000'&&new FormData(document.querySelector('[data-product-form]')).get('cost_price')==='230000'`,'money display/raw '+width);
 await shot('product-create-'+width);await click('[data-product-form] [type=submit]');
 await check(`document.body.innerText.includes('Thêm sản phẩm thành công!')`,'create product '+width);
 await nav(`/san-pham/${product}/sua/`);await check(`document.querySelector('[type=submit]').disabled`,'unchanged product Save disabled');await set('[name=cost_price]','240000');await click('[data-product-form] [type=submit]');await check(`document.body.innerText.includes('Cập nhật thông tin thành công!')`,'edit product '+width);
 await nav(`/ton-kho/cap-nhat/${product}/`);await set('[name=quantity]','10');await click('[data-inventory-update] .bottom-actions button');
 await check(`document.querySelector('.inventory-confirm').innerText.includes('10 Kg')`,'receipt confirmation '+width);await click('[data-inventory-dismiss]');await check(`!document.querySelector('.inventory-confirm')`,'cancel receipt confirmation');
 await click('[data-inventory-update] .bottom-actions button');await click('.inventory-confirm [name=confirm]');await check(`document.body.innerText.includes('Cập nhật tồn kho thành công!')`,'receive stock '+width);
 await nav(`/san-pham/${product}/xoa/`);await click('[data-product-delete] button');await check(`document.body.innerText.includes('Xóa sản phẩm thành công!')`,'soft-delete product '+width);
 const employee='096'+String(Number(run)+width).padStart(7,'0').slice(-7);
 await nav('/tai-khoan/them/');await set('[name=phone]',employee);await set('[name=password]','Demo@12345');await set('[name=full_name]','Nhân viên rà soát '+width);await click('[name=role][value=KHO]');await click('.employee-add-form [type=submit]:not([data-employee-cancel])');await check(`document.body.innerText.includes(${JSON.stringify(employee)})`,'create employee '+width);
 await nav(`/tai-khoan/?selected=${employee}&action=delete`);await check(`document.querySelector('[role=dialog]').innerText.includes(${JSON.stringify(employee)})`,'employee deletion identifies correct phone');await click('[data-employee-delete] [type=submit]');await check(`!document.querySelector('.employee-cards').innerText.includes(${JSON.stringify(employee)})`,'soft-delete employee '+width);
 const phone='097'+String(Number(run)+width).padStart(7,'0').slice(-7),name='Khách rà soát '+run+'-'+width;
 await nav('/khach-hang/them/');await set('[name=name]',name);await set('[name=phone]',phone);await set('[name=address]','Đà Nẵng');await click('[data-customer-form] button:not([data-customer-cancel])');await check(`document.body.innerText.includes('Thêm khách hàng thành công')`,'create customer '+width);
 const code=await evaluate(`fetch('/don-hang/khach-hang/?q='+encodeURIComponent(${JSON.stringify(name)})).then(r=>r.json()).then(data=>data.rows[0].code)`);
 await nav(`/khach-hang/${code}/phan-loai/`);await click('[name=group][value=SI]');await click('[data-customer-group] [type=submit]');await check(`document.body.innerText.includes('Thay đổi phân loại khách hàng thành công')`,'change customer group '+width);
 await login('0900000002');await shot('home-sales-'+width);await nav(`/khach-hang/${code}/sua/`);await check(`!document.documentElement.outerHTML.includes(${JSON.stringify(phone)})&&document.querySelector('#masked-phone').disabled`,'staff customer phone absent '+width);await set('[name=address]','Địa chỉ rà soát');await click('[data-customer-form] button:not([data-customer-cancel])');await check(`document.body.innerText.includes('Cập nhật thông tin khách hàng thành công')`,'staff updates permitted customer fields '+width);
 await check(`Promise.all(['/tai-khoan/','/bao-cao/','/ton-kho/'].map(path=>fetch(path).then(r=>r.status))).then(statuses=>statuses.every(s=>s===403))`,'sales server permission boundaries');
 await login('0900000003');await shot('home-warehouse-'+width);await nav('/ton-kho/');await check(`document.body.innerText.includes('Quản lý tồn kho')`,'warehouse overview');await check(`Promise.all(['/don-hang/','/san-pham/','/khach-hang/','/bao-cao/','/tai-khoan/'].map(path=>fetch(path).then(r=>r.status))).then(statuses=>statuses.every(s=>s===403))`,'warehouse server permission boundaries');
 await login('0900000001');await nav('/bao-cao/ket-qua/?period=month');await shot('report-'+width);await check(`fetch('/bao-cao/excel/?period=month').then(async r=>{const b=new Uint8Array(await r.arrayBuffer());return r.ok&&b[0]===80&&b[1]===75&&b.length>1000})`,'real Excel export '+width);
 await nav('/dang-xuat/');await click('[data-cancel-dialog]');await check(`location.pathname==='/'`,'cancel logout retains session');await nav('/dang-xuat/');await click('[name=action][value=confirm]');await check(`location.pathname==='/dang-nhap/'`,'confirm logout clears session');
}
await fs.writeFile('artifacts/qa-review/end-to-end.json',JSON.stringify(results,null,2));console.log('PASS all modules at phone/desktop on isolated database.');ws.close();
