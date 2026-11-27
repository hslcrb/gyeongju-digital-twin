type ProofResult=Awaited<ReturnType<typeof import('./browser-fixtures/static-world-batches.ts').proof>>;
import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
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
const port=tcpPort(local.httpServer);
const p=spawn(process.env.CHROMIUM??'chromium',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'});
const sleep=(ms:number)=>new Promise(r=>setTimeout(r,ms));let ws:WebSocket|undefined;
try {
 let dev;
 for(let i=0;i<60&&!dev;i++){try{dev=+((await readFile(join(dir,'DevToolsActivePort'),'utf8')).split('\n')[0]);}catch{await sleep(100);}}
 assert.ok(dev);
  const cdp=await connectDevTools(dev,{timeoutMs:120_000});
  ws=cdp.socket;
  const call=cdp.call;
 await call('Page.enable');await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/tests/browser-fixtures/static-world-batches.html'});
 let ready=false;
 for(let i=0;i<100&&!ready;i++){
   ready=(await call<boolean>('Runtime.evaluate',{expression:'typeof window.proof === "function"',returnByValue:true})).result.value;
   if(!ready)await sleep(100);
 }
 assert.ok(ready,'fixture module initialised');
 const r=await call<ProofResult>('Runtime.evaluate',{expression:'window.proof()',returnByValue:true,awaitPromise:true});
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
 try{await rm(dir,{recursive:true,force:true});}catch(e){if((e as NodeJS.ErrnoException).code!=='ENOTEMPTY')throw e;}
}
