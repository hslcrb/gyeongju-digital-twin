/* Local, deterministic actual WebGL fixture; not a claim about hardware FPS. */
import assert from 'node:assert/strict';
import { createServer } from 'vite';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { spawn } from 'node:child_process';

const dir=await mkdtemp(join(tmpdir(),'static-batch-proof-'));
const local=await createServer({configFile:false,publicDir:false,server:{host:'127.0.0.1',port:0,fs:{allow:[resolve('.'),...process.env.STATIC_BATCH_FS?[process.env.STATIC_BATCH_FS]:[]]}}});
await local.listen();
const port=local.httpServer.address().port;
const p=spawn(process.env.CHROMIUM??'chromium',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let ws;
try {
 let dev;
 for(let i=0;i<60&&!dev;i++){try{dev=+((await readFile(join(dir,'DevToolsActivePort'),'utf8')).split('\n')[0]);}catch{await sleep(100);}}
 assert.ok(dev);
 const [tab]=await (await fetch('http://127.0.0.1:'+dev+'/json/list')).json();
 ws=new WebSocket(tab.webSocketDebuggerUrl);
 await new Promise((ok,no)=>{ws.addEventListener('open',ok,{once:true});ws.addEventListener('error',no,{once:true});});
 let seq=0;const pending=new Map();
 ws.addEventListener('message',e=>{
   const m=JSON.parse(e.data);const cb=pending.get(m.id);if(!cb)return;
   pending.delete(m.id);clearTimeout(cb.timer);m.error?cb.no(new Error(m.error.message)):cb.ok(m.result);
 });
 function call(method,params={}){
   const id=++seq;
   return new Promise((ok,no)=>{
     const timer=setTimeout(()=>{pending.delete(id);no(new Error('Timeout '+method));},120000);
     pending.set(id,{ok,no,timer});ws.send(JSON.stringify({id,method,params}));
   });
 }
 await call('Page.enable');await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/tests/browser-fixtures/static-world-batches.html'});
 let ready=false;
 for(let i=0;i<100&&!ready;i++){
   ready=(await call('Runtime.evaluate',{expression:'typeof window.proof === "function"',returnByValue:true})).result.value;
   if(!ready)await sleep(100);
 }
 assert.ok(ready,'fixture module initialised');
 const r=await call('Runtime.evaluate',{expression:'window.proof()',returnByValue:true,awaitPromise:true});
 assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));
 const data=r.result.value;
 for(const s of data.samples){
   assert.ok(s.batched.calls<s.plain.calls,JSON.stringify(s));
   assert.equal(s.batched.triangles,s.plain.triangles);
   assert.ok(s.diff.meaningful<=s.diff.pixels*.001,JSON.stringify(s.diff));
 }
 console.log(JSON.stringify(data,null,2));
} finally {
 ws?.close();p.kill();await local.close();
 try{await rm(dir,{recursive:true,force:true});}catch(e){if(e.code!=='ENOTEMPTY')throw e;}
}
