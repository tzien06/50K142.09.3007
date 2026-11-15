// Uses Node built-ins and the locally running Chrome DevTools endpoint.
import fs from 'node:fs/promises';
const targets = await (await fetch('http://127.0.0.1:9222/json')).json();
const ws = new WebSocket(targets.find(target => target.type === 'page').webSocketDebuggerUrl);
await new Promise(resolve => ws.addEventListener('open', resolve, {once:true}));
let id = 0;
const pending = new Map();
ws.addEventListener('message', event => {
  const data = JSON.parse(event.data);
  const task = pending.get(data.id);
  if (task) { pending.delete(data.id); data.error ? task.reject(new Error(JSON.stringify(data.error))) : task.resolve(data.result); }
});
function call(method, params={}) {
  return new Promise((resolve,reject) => { const messageId=++id; pending.set(messageId,{resolve,reject}); ws.send(JSON.stringify({id:messageId,method,params})); });
}
async function evaluate(expression) {
  const result = await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
  return result.result.value;
}
async function settled() {
  for (let i=0;i<100;i++) { await new Promise(resolve=>setTimeout(resolve,100)); if(await evaluate('document.readyState === "complete"')) break; }
  await evaluate('document.fonts.ready.then(()=>true)');
  await new Promise(resolve=>setTimeout(resolve,150));
}
async function navigate(path) { await call('Page.navigate',{url:'http://127.0.0.1:8000'+path}); await settled(); }
async function screenshot(name) {
  const {data} = await call('Page.captureScreenshot',{format:'png'});
  await fs.writeFile(`artifacts/catalog/${name}.png`,Buffer.from(data,'base64'));
  const metrics = await evaluate(`({overflow:document.documentElement.scrollWidth>innerWidth,width:innerWidth,rects:[...document.querySelectorAll('.appbar,.product-search,.search-submit,.product-card,.product-information,.product-input,.product-bottom-actions,.product-feedback,.product-delete-dialog')].map(e=>({class:e.className,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);
  if(metrics.overflow) throw new Error(`Horizontal overflow: ${name}`);
  console.log(name,JSON.stringify(metrics));
}
async function login(phone) {
  await call('Network.clearBrowserCookies');
  await navigate('/dang-nhap/');
  await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);
}
await call('Page.enable');
await call('Network.enable');
await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await login('0900000001');
await evaluate('localStorage.clear()');
const manifest = JSON.parse(await fs.readFile('artifacts/catalog/manifest.json','utf8'));
for(const entry of manifest) {
  await navigate('/san-pham/');
  const html = await fs.readFile(`artifacts/catalog/${entry.name}.html`,'utf8');
  await evaluate(`document.open();document.write(${JSON.stringify(html)});document.close();`);
  await settled();
  await screenshot(entry.name);
}
await navigate('/san-pham/CA001/sua/');
if(!await evaluate(`document.querySelector('[type=submit]').disabled`)) throw new Error('Save should start disabled');
await evaluate(`window.originalPrice=document.getElementById('id_retail_price').value;document.getElementById('id_retail_price').value='900.000';document.getElementById('id_retail_price').dispatchEvent(new Event('input',{bubbles:true}))`);
if(await evaluate(`document.querySelector('[type=submit]').disabled`)) throw new Error('Save did not enable');
await evaluate(`document.getElementById('id_retail_price').value=window.originalPrice;document.getElementById('id_retail_price').dispatchEvent(new Event('input',{bubbles:true}))`);
if(!await evaluate(`document.querySelector('[type=submit]').disabled`)) throw new Error('Save did not disable after reverting');
await evaluate(`window.realFetch=fetch;window.fetch=(url,options)=>options?.method==='POST'&&String(url).includes('/san-pham/')?Promise.reject(new TypeError('offline')):window.realFetch(url,options);document.getElementById('id_retail_price').value='900.000';document.getElementById('id_retail_price').dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('product-form').requestSubmit()`);
await new Promise(resolve=>setTimeout(resolve,500));
if(!await evaluate(`!document.querySelector('.catalog-network-feedback').hidden && document.getElementById('id_retail_price').value==='900.000'`)) throw new Error('Network failure lost form values');
await screenshot('browser-network-error');
await evaluate(`window.fetch=window.realFetch;localStorage.clear();fetch('/nhap/product-edit-CA001/',{method:'DELETE',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value}}).then(r=>r.json())`);
await login('0900000002');
await navigate('/san-pham/CA001/');
if(await evaluate(`document.body.textContent.includes('Giá nhập')`)) throw new Error('Cost leaked to sales');
await navigate('/san-pham/');
if(await evaluate(`document.querySelectorAll('.product-actions a').length!==document.querySelectorAll('.product-card').length`)) throw new Error('Sales has write actions');
await screenshot('browser-sales-list');
await call('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});
if(await evaluate(`document.querySelector('.app-shell').getBoundingClientRect().width`)!==480) throw new Error('Desktop column is not 480px');
console.log('20 design states, network failure, Save dirty/revert, sales privacy and desktop width passed.');
ws.close();
