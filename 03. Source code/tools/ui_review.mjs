// Chrome DevTools Protocol; uses Node built-ins, no project dependencies.
// Start Chrome headless with --remote-debugging-port=9222, and runserver first.
import fs from 'node:fs/promises';
const targets = await (await fetch('http://127.0.0.1:9222/json')).json();
const page = targets.find(target => target.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(resolve => ws.addEventListener('open', resolve, {once: true}));
let id = 0;
const pending = new Map();
ws.addEventListener('message', event => {
  const data = JSON.parse(event.data);
  if (pending.has(data.id)) {
    const {resolve, reject} = pending.get(data.id);
    pending.delete(data.id);
    data.error ? reject(new Error(JSON.stringify(data.error))) : resolve(data.result);
  }
});
function call(method, params = {}) {
  return new Promise((resolve, reject) => {
    const messageId = ++id;
    pending.set(messageId, {resolve, reject});
    ws.send(JSON.stringify({id: messageId, method, params}));
  });
}
async function evaluate(expression) {
  const result = await call('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
  if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
  return result.result.value;
}
async function navigate(path) {
  await call('Page.navigate', {url: 'http://127.0.0.1:8000' + path});
  for (let i = 0; i < 100; i++) {
    await new Promise(resolve => setTimeout(resolve, 100));
    if (await evaluate('document.readyState === "complete"')) break;
  }
  await evaluate('document.fonts.ready.then(() => true)');
}
async function screenshot(name) {
  const {data} = await call('Page.captureScreenshot', {format: 'png'});
  await fs.writeFile(`artifacts/${name}.png`, Buffer.from(data, 'base64'));
  console.log(name, await evaluate(`JSON.stringify({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,font:document.fonts.check('15px Inter'),rects:[...document.querySelectorAll('h1,.login-input,.login-submit,.home-header,.feature-card,.logout-button,.dialog')].map(e=>({tag:e.className||e.tagName,y:Math.round(e.getBoundingClientRect().y),height:Math.round(e.getBoundingClientRect().height)}))})`));
}
await call('Page.enable');
await call('Network.enable');
await call('Network.setCacheDisabled', {cacheDisabled: true});
await call('Emulation.setDeviceMetricsOverride', {width:393,height:873,deviceScaleFactor:1,mobile:true});
await call('Network.clearBrowserCookies');
await navigate('/dang-nhap/');
await screenshot('H1.1');
await evaluate(`(async()=>{const old=document.querySelector('.login-main');document.querySelector('.login-form').requestSubmit();for(let i=0;i<100&&old.isConnected;i++)await new Promise(r=>setTimeout(r,100));})()`);
await screenshot('H1.2');
await evaluate(`(async()=>{document.getElementById('id_phone').value='0912345678';document.getElementById('id_password').value='badpassword';const old=document.querySelector('.login-main');document.querySelector('.login-form').requestSubmit();for(let i=0;i<100&&old.isConnected;i++)await new Promise(r=>setTimeout(r,100));})()`);
await screenshot('H1.3');
if (!(await evaluate('document.getElementById("id_password").value === "badpassword"'))) throw new Error('Password not retained in browser memory');
await evaluate('document.querySelector(".password-toggle").click()');
if (!(await evaluate('document.getElementById("id_password").type === "text"'))) throw new Error('Password toggle failed');
for (const [phone, name] of [['0900000001','H1.4'], ['0900000003','H1.5'], ['0900000002','H1.6']]) {
  await call('Network.clearBrowserCookies');
  await navigate('/dang-nhap/');
  await evaluate(`fetch('/dang-nhap/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,phone:'${phone}',password:'Demo@12345'})}).then(r=>r.text())`);
  await navigate('/');
  await screenshot(name);
  if (!(await evaluate(`[...document.querySelectorAll('.feature-card>span:nth-child(2)')].every(e=>e.getBoundingClientRect().height<=21)`))) throw new Error('Feature label wrapped at 393px');
  await navigate('/dang-xuat/');
  await screenshot({'H1.4':'I1.1','H1.5':'I1.2','H1.6':'I1.3'}[name]);
  await navigate('/');
  if (phone === '0900000001') {
    await screenshot('I2.4');
    await evaluate(`fetch('/nhap/orders/',{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':document.cookie.split('; ').find(s=>s.startsWith('csrftoken=')).split('=')[1]},body:JSON.stringify({quantity:'2'})}).then(r=>r.json())`);
    await navigate('/dang-xuat/');
    await screenshot('I2.1');
    await evaluate(`fetch('/nhap/orders/',{method:'DELETE',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value}}).then(r=>r.json())`);
    await evaluate(`fetch('/dang-xuat/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({csrfmiddlewaretoken:document.querySelector('[name=csrfmiddlewaretoken]').value,action:'confirm'})}).then(r=>r.text())`);
    await navigate('/dang-nhap/');
    await screenshot('I2.3');
  }
}
const errorHtml = await fs.readFile('artifacts/logout-error.html', 'utf8');
await evaluate(`document.open();document.write(${JSON.stringify(errorHtml)});document.close();`);
await evaluate('document.fonts.ready.then(() => true)');
await screenshot('I2.2');
await call('Emulation.setDeviceMetricsOverride', {width:1280,height:900,deviceScaleFactor:1,mobile:false});
await navigate('/dang-nhap/');
if (await evaluate('document.querySelector(".app-shell").getBoundingClientRect().width') !== 480) throw new Error('Desktop column must be 480px');
console.log('Desktop column: 480px; browser interactions passed.');
ws.close();
