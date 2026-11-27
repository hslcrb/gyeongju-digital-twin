type ProofResult=Awaited<ReturnType<typeof import('./browser-fixtures/wolji-roof.ts').runWoljiProof>>;
import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
/* Fixed-camera local WebGL regression fixture for actual Meshopt GLBs. */
import assert from 'node:assert/strict';
import { createServer } from 'vite';
import { mkdtemp, readFile, rm, writeFile, mkdir } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { spawn } from 'node:child_process';

const dir=await mkdtemp(join(tmpdir(),'wolji-roof-proof-'));
const local=await createServer({configFile:false,publicDir:false,server:{host:'127.0.0.1',port:0,fs:{allow:[resolve('.'),...process.env.WOLJI_BROWSER_FS?[process.env.WOLJI_BROWSER_FS]:[]]}}});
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
 await call('Page.enable');
 await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/tests/browser-fixtures/wolji-roof.html'});
 let ready=false;
 for(let i=0;i<100&&!ready;i++){
   const res=await call<boolean>('Runtime.evaluate',{expression:'typeof window.runWoljiProof === "function"',returnByValue:true});
   ready=res.result.value;if(!ready)await sleep(100);
 }
 assert.ok(ready);
 const source=process.env.WOLJI_BASELINE_URL??'/before/production.glb';
 const res=await call<ProofResult>('Runtime.evaluate',{expression:'window.runWoljiProof('+JSON.stringify([source,'/assets/donggung-wolji.glb'])+')',returnByValue:true,awaitPromise:true});
 assert.ok(!res.exceptionDetails,JSON.stringify(res.exceptionDetails));
 const {mode,MSAA,captures}=res.result.value;
 assert.ok(MSAA>0);assert.equal(captures.length,2);assert.notEqual(captures[0].canvas,captures[1].canvas);assert.ok(Math.abs(captures[0].calls-captures[1].calls)<=1);
 for(const [i,c] of captures.entries())await writeFile('docs/renders/wolji-web-roof-'+(i?'after':'before')+'.jpg',Buffer.from(c.canvas,'base64'));
 console.log({mode,MSAA,captures:captures.map(({calls,triangles})=>({calls,triangles}))});
} finally {
 ws?.close();p.kill();await local.close();
 try{await rm(dir,{recursive:true,force:true});}catch(e){if((e as NodeJS.ErrnoException).code!=='ENOTEMPTY')throw e;}
}
