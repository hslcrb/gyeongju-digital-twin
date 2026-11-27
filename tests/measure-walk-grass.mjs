/* Fixed-camera local WebGL regression fixture for the seeded Blender grass stock. */
import assert from 'node:assert/strict';
import { createServer } from 'vite';
import { mkdtemp, readFile, rm, writeFile, mkdir } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { spawn } from 'node:child_process';

const dir=await mkdtemp(join(tmpdir(),'walk-grass-proof-'));
const local=await createServer({configFile:false,publicDir:false,server:{host:'127.0.0.1',port:0,fs:{allow:[resolve('.')]}}});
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
 await call('Page.enable');
 await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/tests/browser-fixtures/walk-grass.html'});
 let ready=false;
 for(let i=0;i<100&&!ready;i++){
   const res=await call('Runtime.evaluate',{expression:'typeof window.runGrass === "function"',returnByValue:true});
   ready=res.result.value;if(!ready)await sleep(100);
 }
 assert.ok(ready);
 const res=await call('Runtime.evaluate',{expression:'window.runGrass()',returnByValue:true,awaitPromise:true});
 assert.ok(!res.exceptionDetails,JSON.stringify(res.exceptionDetails));
 const {touching,relaxing,done,samples,...stages}=res.result.value;
 assert.ok(touching&&relaxing&&!done&&samples>0);
 const {before,onRoad,press,relax,after}=stages;
 assert.equal(before.img,onRoad.img);assert.equal(before.img,after.img);
 assert.notEqual(press.img,relax.img);assert.notEqual(press.img,before.img);
 assert.equal(press.draws,before.draws+1);
 assert.ok(press.count>=12&&press.count<=56);assert.equal(press.asphalt,0);assert.equal(press.batchCount,1);
 for(const [k,v] of Object.entries(stages)){
  if(k==='press'||k==='before'||k==='relax')await writeFile('docs/renders/walk-grass-'+k+'.png',Buffer.from(v.img,'base64'));
  delete v.img;
 }
 console.log(JSON.stringify({samples,stages},null,2));
} finally {
 ws?.close();p.kill();await local.close();
 try{await rm(dir,{recursive:true,force:true});}catch(e){if(e.code!=='ENOTEMPTY')throw e;}
}
