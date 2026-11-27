type Rows=Awaited<ReturnType<typeof import('./browser-fixtures/paired-gpu.ts').measure>>;
import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
/* Local, deterministic actual WebGL fixture; not a claim about hardware FPS. */
import assert from 'node:assert/strict';
import { createServer } from 'vite';
import { mkdtemp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { spawn } from 'node:child_process';

const dir=await mkdtemp(join(tmpdir(),'paired-gpu-proof-'));
const local=await createServer({configFile:false,publicDir:false,server:{host:'127.0.0.1',port:0,fs:{allow:[resolve('.'),...process.env.STATIC_BATCH_FS?[process.env.STATIC_BATCH_FS]:[]]}}});
await local.listen();
const port=tcpPort(local.httpServer);
const p=spawn(process.env.CHROMIUM??'chromium',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'});
const sleep=(ms:number)=>new Promise(r=>setTimeout(r,ms));let ws:WebSocket|undefined;
const errors:string[]=[];
try {
 let dev;
 for(let i=0;i<60&&!dev;i++){try{dev=+((await readFile(join(dir,'DevToolsActivePort'),'utf8')).split('\n')[0]);}catch{await sleep(100);}}
 assert.ok(dev);
  const cdp=await connectDevTools(dev,{errors});
  ws=cdp.socket;
  const call=cdp.call;
 await call('Page.enable');await call('Runtime.enable');await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/tests/browser-fixtures/paired-gpu.html'});
 let ready=false;
 for(let i=0;i<100&&!ready;i++){
   ready=(await call<boolean>('Runtime.evaluate',{expression:'typeof window.measure === "function"',returnByValue:true})).result.value;
   if(!ready)await sleep(100);
 }
 assert.ok(ready,'fixture module initialised');
 const run=async<T=unknown>(expression:string)=>{
   const result=await call<T>('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
   assert.ok(!result.exceptionDetails,JSON.stringify(result.exceptionDetails));
   return result.result.value;
 };
 const results:Record<string,Rows>={};
 for(const asset of await run<string[]>('window.assets')){
   const rows=await run<Rows>('window.measure('+JSON.stringify(asset)+')');
   for(const {a,b,delta} of rows){
     assert.equal(a.faces,b.faces,JSON.stringify([asset,a,b]));
     assert.ok(b.calls<=a.calls,JSON.stringify([asset,a,b]));
     assert.ok(delta.n/Math.max(1,delta.pixels)<.001,JSON.stringify([asset,delta]));
   }
   results[asset]=rows;
   console.error(asset,rows.map(({a,b})=>a.calls+'→'+b.calls).join(' '));
 }
 if(process.env.PROOF_IMAGE_DIR){
   const output=resolve(process.env.PROOF_IMAGE_DIR);
   await mkdir(output,{recursive:true});
   for(const [w,h] of [[390,300],[900,520]])for(let mode=0;mode<2;mode++){
     await call('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:false});
     await run(`window.capture("bomun-woodland.glb",${mode},${w},${h})`);
     const {data}=await call('Page.captureScreenshot',{format:'jpeg',quality:87,clip:{x:0,y:0,width:w,height:h,scale:1}});
     await writeFile(join(output,`bomun-woodland-instancing-${w}-${mode?'after':'before'}.jpg`),Buffer.from(data,'base64'));
   }
 }
 assert.deepEqual(errors,[]);
 console.log(JSON.stringify(results,null,2));
} finally {
 ws?.close();p.kill();await local.close();
 try{await rm(dir,{recursive:true,force:true});}catch(e){if((e as NodeJS.ErrnoException).code!=='ENOTEMPTY')throw e;}
}
