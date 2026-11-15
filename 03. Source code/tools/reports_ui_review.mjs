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
async function screenshot(name){const {data}=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(`artifacts/reports/${name}.png`,Buffer.from(data,'base64'));const metrics=await evaluate(`({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,rects:[...document.querySelectorAll('.appbar,.report-filter,.report-summary,.report-totals,.report-detail,.report-table,.report-export,.report-feedback')].filter(e=>e.getBoundingClientRect().height).map(e=>({class:e.className||e.id,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`);if(metrics.overflow)throw new Error('Overflow '+name);console.log(name,JSON.stringify(metrics));}
async function login(phone){await call('Network.clearBrowserCookies');await navigate('/dang-nhap/');await evaluate(`fetch('/dang-nhap/',{method:'POST',body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);}
await call('Page.enable');await call('Network.enable');await call('Network.setCacheDisabled',{cacheDisabled:true});
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await login('0900000001');await evaluate('localStorage.clear()');
await fs.mkdir('artifacts/reports/downloads',{recursive:true});
await call('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:(await import('node:path')).resolve('artifacts/reports/downloads')});
const manifest=JSON.parse(await fs.readFile('artifacts/reports/manifest.json','utf8'));
const workbook=(await fs.readFile('artifacts/reports/reference.xlsx')).toString('base64');
for(const entry of manifest){
 await navigate('/bao-cao/');
 const html=await fs.readFile(`artifacts/reports/${entry.name}.html`,'utf8');
 await evaluate(`window.liveFetch=fetch;window.fetch=(url,options)=>String(url).includes('/bao-cao/excel/')?Promise.resolve(new Response(Uint8Array.from(atob(${JSON.stringify(workbook)}),c=>c.charCodeAt(0)),{headers:{'Content-Type':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}})):window.liveFetch(url,options);document.open();document.write(${JSON.stringify(html)});document.close();`);
 await settled();
 if(entry.dropdown)await evaluate(`document.querySelector('#report-${entry.dropdown}').parentElement.querySelector('.report-select-toggle').click()`);
 if(entry.export){await evaluate(`document.querySelector('[data-report-export]').click()`);await new Promise(r=>setTimeout(r,350));if(!await evaluate(`!document.querySelector('[data-report-success]').hidden`))throw new Error('Excel success notice missing');}
 await screenshot(entry.name);
 if(entry.name.startsWith('C.08')){
  await call('Emulation.setEmulatedMedia',{media:'print'});
  if(!await evaluate(`getComputedStyle(document.querySelector('.appbar')).display==='none'&&getComputedStyle(document.querySelector('[data-report-export]')).display==='none'&&getComputedStyle(document.querySelector('.report-table thead')).display==='table-header-group'`))throw new Error('Print controls or header repeat failed');
  const pdf=await call('Page.printToPDF',{printBackground:true,preferCSSPageSize:true});await fs.writeFile('artifacts/reports/print-review.pdf',Buffer.from(pdf.data,'base64'));
  await call('Emulation.setEmulatedMedia',{media:''});
 }
}
await navigate('/bao-cao/');
await evaluate(`document.querySelector('[data-report-custom]').click();document.getElementById('report-start').value='31/10/2026';document.getElementById('report-end').value='01/10/2026';document.querySelector('[data-report-filter]').requestSubmit()`);await settled();
if(!await evaluate(`document.body.innerText.includes('Điều kiện báo cáo không hợp lệ!')`))throw new Error('Invalid range missing');
await screenshot('browser-invalid-range');
await navigate('/bao-cao/');
await evaluate(`document.querySelector('[data-report-custom]').click();document.querySelector('[data-report-periods]').click()`);
if(!await evaluate(`document.querySelector('[name=period]:checked').value==='month'&&!document.querySelector('[data-period-controls]').hidden`))throw new Error('Period toggle failed');
await evaluate(`document.querySelector('[data-report-cancel]').requestSubmit()`);await settled();
if(!await evaluate(`document.body.innerText.includes('Hủy thành công')`))throw new Error('Cancel confirmation missing');
for(const width of [320,360,393]){
 await call('Emulation.setDeviceMetricsOverride',{width,height:873,deviceScaleFactor:1,mobile:true});
 await navigate('/bao-cao/');await screenshot('browser-filter-'+width);
 const html=await fs.readFile('artifacts/reports/C.08_ket-qua-bao-cao.html','utf8');await evaluate(`document.open();document.write(${JSON.stringify(html)});document.close()`);await settled();await screenshot('browser-result-'+width);
}
await call('Emulation.setDeviceMetricsOverride',{width:393,height:873,deviceScaleFactor:1,mobile:true});
await evaluate(`window.fetch=()=>Promise.reject(new Error('offline'));document.querySelector('[data-report-export]').click()`);await new Promise(r=>setTimeout(r,150));
if(!await evaluate(`!document.querySelector('[data-report-network]').hidden&&document.querySelector('[data-report-network]').innerText.includes('Có lỗi xảy ra!')`))throw new Error('Vietnamese network error missing');
await screenshot('browser-export-offline');
await login('0900000002');
if(await evaluate(`fetch('/bao-cao/excel/').then(r=>r.status)`)!==403)throw new Error('Staff export not forbidden');
console.log('11 C states, real filter/cancel/error paths, download notice, print CSS/PDF and 320/360/393 widths checked.');
ws.close();
