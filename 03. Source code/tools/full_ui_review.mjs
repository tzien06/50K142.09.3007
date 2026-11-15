// Node built-ins + local Chrome DevTools Protocol only.
import fs from 'node:fs/promises';
// Use an isolated demo server; fixture and screenshot roots can compare revisions.
const origin=process.env.QA_ORIGIN||'http://127.0.0.1:8001';
const fixturesRoot=process.env.QA_FIXTURE_ROOT||'artifacts';
const outputRoot=process.env.QA_OUTPUT_ROOT||'artifacts/full-review';
const targets=await(await fetch('http://127.0.0.1:9222/json')).json();
const ws=new WebSocket(targets.find(target=>target.type==='page').webSocketDebuggerUrl);
await new Promise(resolve=>ws.addEventListener('open',resolve,{once:true}));
let id=0;const pending=new Map();
ws.addEventListener('message',event=>{const data=JSON.parse(event.data),task=pending.get(data.id);if(task){pending.delete(data.id);data.error?task.reject(new Error(JSON.stringify(data.error))):task.resolve(data.result);}});
function call(method,params={}){return new Promise((resolve,reject)=>{const messageId=++id;pending.set(messageId,{resolve,reject});ws.send(JSON.stringify({id:messageId,method,params}));});}
async function evaluate(expression){const result=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(result.exceptionDetails)throw new Error(JSON.stringify(result.exceptionDetails));return result.result.value;}
async function settled(){for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,80));if(await evaluate('document.readyState === "complete"'))break;}await evaluate('document.fonts.ready.then(()=>true)');await new Promise(r=>setTimeout(r,100));}
async function navigate(path){await call('Page.navigate',{url:origin+path});await settled();}
async function screenshot(name){const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`${outputRoot}/${name}.png`,Buffer.from(data,'base64'));const metrics=await evaluate(`({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rects:[...document.querySelectorAll('.appbar,.order-search,.order-list-row,.order-product,.order-selected-customer,.order-detail-card,.order-cart-region,.order-total,.order-dialog,.order-feedback')].filter(e=>e.getBoundingClientRect().height).map(e=>({class:e.className||e.id,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);if(metrics.overflow)throw new Error('Overflow '+name);console.log(name,JSON.stringify(metrics));}
async function login(phone){await call('Network.clearBrowserCookies');await navigate('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await login('0900000001');await evaluate('localStorage.clear()');
await fs.mkdir(`${outputRoot}/downloads`,{recursive:true});
await call('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:(await import('node:path')).resolve(`${outputRoot}/downloads`)});
const index=await fs.readFile('docs/SCREENS_INDEX.md','utf8');
const names=[...index.matchAll(/`([^`]+\.png)`/g)].map(match=>match[1].slice(0,-4));
const fixtures=new Map();
for(const group of ['foundation','catalog','accounts','customers','inventory','orders','reports']){
 const manifest=JSON.parse(await fs.readFile(`${fixturesRoot}/${group}/manifest.json`,'utf8'));
 for(const entry of manifest)fixtures.set(entry.name,{...entry,group});
}
const workbook=(await fs.readFile(`${fixturesRoot}/reports/reference.xlsx`)).toString('base64');
const records=[];
for(const [number,name] of names.entries()){
 const entry=fixtures.get(name);if(!entry)throw new Error('Missing state '+name);
 await navigate('/');await evaluate('localStorage.clear()');
 await call('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
 const html=await fs.readFile(`${fixturesRoot}/${entry.group}/${name}.html`,'utf8');
 await evaluate(`window.visualTransport=fetch;window.fetch=async(url,options)=>{
  if(String(url).includes('/nhap/'))return new Response(JSON.stringify({payload:{},ok:true}),{headers:{'Content-Type':'application/json'}});
  if(String(url).includes('/san-pham/cap-ma/'))return new Response(JSON.stringify({code:document.querySelector('[name=code]')?.value||'',code_token:'visual-fixture'}),{headers:{'Content-Type':'application/json'}});
  if(String(url).includes('/tinh-tien/')){const data=JSON.parse(document.getElementById('order-preview-initial')?.textContent||'null');return new Response(JSON.stringify(data||{error:'Không được để trống!'}),{status:data?200:400,headers:{'Content-Type':'application/json'}});}
  if(String(url).includes('/don-hang/khach-hang/'))return new Response(JSON.stringify({rows:decodeURIComponent(String(url)).includes('Nguyễn')?[{code:'KH00000001',name:'Nguyễn Văn Hải',group__name:'Khách sỉ thân thiết'}]:[]}));
  if(String(url).includes('/bao-cao/excel/'))return new Response(Uint8Array.from(atob(${JSON.stringify(workbook)}),c=>c.charCodeAt(0)),{headers:{'Content-Type':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}});
  throw new Error('Unexpected fixture request: '+String(url));
 };document.open();document.write(${JSON.stringify(html)});document.close();`);
 await settled();
 if(entry.password_typed)await evaluate(`document.querySelector('[name=password]').value='1234567'`);
 if(entry.query_value)await evaluate(`document.getElementById('customer-query').value=${JSON.stringify(entry.query_value)}`);
 if(entry.input_values)await evaluate(`for(const [key,value] of Object.entries(${JSON.stringify(entry.input_values)})){const input=document.querySelector('[name='+key+']');if(input)input.value=value;}`);
 if(entry.selected_group)await evaluate(`(()=>{const input=document.querySelector('[name=group][value=${entry.selected_group}]');input.checked=true;input.dispatchEvent(new Event('change',{bubbles:true}));})()`);
 if(entry.dropdown){
  const selector=entry.group==='customers'?'.group-select-toggle':entry.group==='inventory'?'.inventory-select-button':entry.group==='orders'?'.order-status-toggle':`#report-${entry.dropdown} + .report-select-toggle`;
  await evaluate(`document.querySelector(${JSON.stringify(selector)}).click()`);
 }
 if(entry.customer_search){await evaluate(`(()=>{const input=document.getElementById('order-customer-query');input.value=${JSON.stringify(entry.customer_search)};input.dispatchEvent(new Event('input',{bubbles:true}));})()`);await new Promise(r=>setTimeout(r,300));}
 if(entry.product_query)await evaluate(`(()=>{const input=document.getElementById('order-product-query');input.value=${JSON.stringify(entry.product_query)};input.dispatchEvent(new Event('input',{bubbles:true}));})()`);
 if(entry.invalid_picker)await evaluate(`document.querySelector('[data-order-picker]').requestSubmit()`);
 if(entry.edit_line){await evaluate(`document.querySelector('[data-line-edit]').click()`);if(entry.edit_quantity)await evaluate(`(()=>{const input=document.querySelector('[data-edit-quantity]');input.value=${JSON.stringify(entry.edit_quantity)};input.dispatchEvent(new Event('input',{bubbles:true}));})()`);}
 if(entry.hover_cancel){const point=await evaluate(`(()=>{const node=document.querySelector('[data-customer-cancel],[data-cancel-dialog]');const r=node.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()`);await call('Input.dispatchMouseEvent',{type:'mouseMoved',...point});}
 if(entry.export){await evaluate(`document.querySelector('[data-report-export]').click()`);await new Promise(r=>setTimeout(r,250));}
 const metrics=await evaluate(`({width:innerWidth,height:innerHeight,overflow:document.documentElement.scrollWidth>innerWidth,text:document.body.innerText,visibleErrors:[...document.querySelectorAll('.catalog-network-feedback,.employee-network-feedback,.customer-network-feedback,.inventory-network-feedback,.order-network,[data-report-network]')].filter(node=>!node.hidden).length})`);
 if(metrics.overflow||metrics.visibleErrors)throw new Error('Unexpected overflow/network error '+name+' '+JSON.stringify(metrics));
 const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`${outputRoot}/${name}.png`,Buffer.from(data,'base64'));
 records.push({name,group:entry.group,...metrics});
 await fs.writeFile(`${outputRoot}/manifest.json`,JSON.stringify(records,null,2));
 console.log(`${number+1}/${names.length} ${name}`);
}
console.log(`Rendered all ${records.length} indexed states at 393 x 873. No live business data changed.`);
ws.close();
