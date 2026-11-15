// Node built-ins only. Exercise shared transport and order draft lifecycle.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import vm from 'node:vm';

const requests=[], events={}, stored=new Map(), rendered=[];
const context={
  window:{addEventListener:(name, handler)=>{events[name]=handler;}},
  document:{addEventListener:()=>{}, open:()=>rendered.push('open'),
    write:html=>rendered.push(html), close:()=>rendered.push('close')},
  history:{replaceState:(_a,_b,url)=>rendered.push(url)},
  location:{href:'http://test/orders',origin:'http://test'},
  localStorage:{getItem:key=>stored.get(key)||null,setItem:(key,value)=>stored.set(key,value),
    removeItem:key=>stored.delete(key)},
  setTimeout:()=>1,clearTimeout:()=>{},
  fetch:async(url, options={})=>{requests.push({url,options});return {ok:true};},
};
vm.createContext(context);
for(const file of ['http.js','order-drafts.js'])
  vm.runInContext(await fs.readFile('static/js/'+file,'utf8'),context,{filename:file});
const http=context.window.NTHttp;
await http.replacePage({text:async()=>'<html>error form</html>',url:'http://test/new'});
assert.deepEqual(rendered,['http://test/new','open','<html>error form</html>','close']);
await http.saveDraft('/draft','csrf','{"cart":"{}"}',true);
assert.equal(requests[0].options.keepalive,true);
assert.equal(requests[0].options.headers['X-CSRFToken'],'csrf');
assert.equal(requests[0].options.body,'{"cart":"{}"}');

const form={isConnected:true,dataset:{orderUser:'user',orderKey:'orders'},
  elements:Object.fromEntries(['cart','customer_code','version','submission_key','units']
    .map(key=>[key,{value:key==='cart'?'{}':''}]))};
const draft=context.window.NTOrderDraft({form,csrf:()=> 'csrf',showError:()=>{throw Error('network');}});
await draft.save();
assert.equal(requests.length,1,'untouched empty form sends no request');
form.elements.customer_code.value='KH00000001';
form.elements.cart.value='{"MUC02":"2"}';
draft.queue();
assert.equal(JSON.parse(stored.get('nt-order:user:orders')).customer_code,'KH00000001');
await draft.save();
assert.equal(draft.dirty,false);
assert.equal(JSON.parse(requests.at(-1).options.body).cart,'{"MUC02":"2"}');
draft.queue();
events.pagehide();
assert.equal(requests.at(-1).options.keepalive,true);
await draft.clearDraft();
assert.equal(requests.at(-1).options.method,'DELETE');
assert.equal(stored.has('nt-order:user:orders'),false);
const count=requests.length;
await draft.save();
assert.equal(requests.length,count,'retired draft cannot recreate server draft');

const picker={isConnected:true,dataset:{orderUser:'user',orderKey:'orders'}};
const pickerDraft=context.window.NTOrderDraft({picker,csrf:()=> 'csrf',showError:()=>{}});
pickerDraft.state={cart:'{}',customer_code:'KH00000001'};
pickerDraft.state.cart='{"CA001":"3"}';
pickerDraft.queue();
await pickerDraft.save();
assert.equal(JSON.parse(requests.at(-1).options.body).cart,'{"CA001":"3"}');
console.log('PASS shared HTML/CSRF/keepalive transport, empty/dirty/save/retire/picker draft contracts');
