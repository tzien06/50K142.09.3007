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
await login('0900000001');
await evaluate('localStorage.clear()');
for(const width of [320,360,384,393]) {
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:true});
 await navigate('/san-pham/');
 const layout=await evaluate(`(()=>{const a=document.querySelector('.product-list-heading h2').getBoundingClientRect(),b=document.querySelector('.compact-button').getBoundingClientRect();return {inline:a.right<=b.left&&Math.abs((a.top+a.bottom)-(b.top+b.bottom))<2,overflow:document.documentElement.scrollWidth>innerWidth}})()`);
 if(!layout.inline||layout.overflow)throw new Error('Heading wraps at '+width+JSON.stringify(layout));
 await screenshot('regression-heading-'+width);
}
await navigate('/san-pham/them/');
if(await evaluate(`document.getElementById('id_code').value`)!=='')throw new Error('Code allocated before name');
for(const [name,prefix] of [['Cá mập','CA'],['Mực khô','MU'],['Tôm khô','TO']]){
 await evaluate(`document.getElementById('id_name').value=${JSON.stringify(name)};document.getElementById('id_name').dispatchEvent(new Event('blur'))`);
 await new Promise(r=>setTimeout(r,500));
 if(!(await evaluate(`document.getElementById('id_code').value`)).startsWith(prefix))throw new Error('Wrong prefix '+name);
}
await screenshot('regression-code-from-name');
for(const [kind,path,fixture,text] of [
 ['update','/san-pham/CA001/sua/','A3.5_cap-nhat-thanh-cong','Cập nhật thông tin thành công!'],
 ['delete','/san-pham/CA001/xoa/','A3.2_xoa-thanh-cong','Xóa sản phẩm thành công!']
]) {
 await navigate(path);
 const html=await fs.readFile('artifacts/catalog/'+fixture+'.html','utf8');
 await evaluate(`window.realFetch=fetch;window.fetch=async(url,options)=>{if(options?.method==='POST'&&String(url).includes('/san-pham/')&&!String(url).includes('cap-ma')){const response=new Response(${JSON.stringify(html)});Object.defineProperty(response,'redirected',{value:true});Object.defineProperty(response,'url',{value:'http://127.0.0.1:8000/san-pham/'});return response;}return window.realFetch(url,options);};`);
 if(kind==='update')await evaluate(`document.getElementById('id_retail_price').value='999.000';document.getElementById('id_retail_price').dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('product-form').requestSubmit()`);
 else await evaluate(`document.querySelector('[data-product-delete]').requestSubmit()`);
 await new Promise(r=>setTimeout(r,700));
 await settled();
 if(!await evaluate(`document.querySelector('[role=status]')?.textContent.includes(${JSON.stringify(text)})`))throw new Error(kind+' toast lost');
 await screenshot('regression-'+kind+'-success');
 await evaluate(`window.fetch=window.realFetch || window.fetch`);
}
await navigate('/san-pham/CA001/sua/');
await evaluate(`localStorage.clear();fetch('/nhap/product-edit-CA001/',{method:'DELETE',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value}}).then(r=>r.json())`);
console.log('Samsung widths 320/360/384/393, name-based codes, and AJAX update/delete success notices passed. Product mutations mocked in browser; real mutations covered by Django tests.');
ws.close();
