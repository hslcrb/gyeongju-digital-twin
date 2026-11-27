type ProofResult=Awaited<ReturnType<typeof import('./browser-fixtures/forest-clearance.ts').runForestClearance>>;
import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
/* Fixed-camera local WebGL regression fixture for actual forest GLBs/DSM. */
import assert from 'node:assert/strict';
import { createServer } from 'vite';
import { mkdtemp, readFile, rm, writeFile, mkdir } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { spawn } from 'node:child_process';

const dir=await mkdtemp(join(tmpdir(),'forest-clearance-proof-'));
const basisMaterials=new Map([['basis_transcoder.js','text/javascript'],['basis_transcoder.wasm','application/wasm']]);
const basis:import('vite').Plugin={name:'local-forest-basis',configureServer(server){server.middlewares.use((req,res,next)=>{
 const match=/^\/forest-basis\/(basis_transcoder\.(?:js|wasm))(?:\?|$)/.exec(req.url??'');
 if(!match)return next();
 readFile(join(process.cwd(),'assets','forest-basis',match[1])).then(bytes=>{
  res.setHeader('Content-Type',basisMaterials.get(match[1])??'application/octet-stream');res.end(bytes);
 },next);
});}};
const local=await createServer({configFile:false,publicDir:false,plugins:[basis],server:{host:'127.0.0.1',port:0,fs:{allow:[resolve('.'),...process.env.FOREST_BROWSER_FS?process.env.FOREST_BROWSER_FS.split(":"):[]]}}});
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
 await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/tests/browser-fixtures/forest-clearance.html'});
 let ready=false;
 for(let i=0;i<100&&!ready;i++){
   const res=await call<boolean>('Runtime.evaluate',{expression:'typeof window.runForestClearance === "function"',returnByValue:true});
   ready=res.result.value;if(!ready)await sleep(100);
 }
 assert.ok(ready);
 const res=await call<ProofResult>('Runtime.evaluate',{expression:'window.runForestClearance()',returnByValue:true,awaitPromise:true});
 assert.ok(!res.exceptionDetails,JSON.stringify(res.exceptionDetails));
 const {MSAA,capture,candidate}=res.result.value;
 assert.ok(MSAA>0);assert.equal(capture.length,2);
 assert.ok(capture[0].sample.inside>0);assert.equal(capture[1].sample.inside,0);
 assert.ok(capture[0].sample.near>0&&capture[1].sample.near>0);
 assert.ok(capture[1].sample.minimum>-.000003);assert.ok(capture[1].sample.grounded>0);
 assert.ok(capture[0].stable.newlyAllocated>25);assert.equal(capture[1].stable.newlyAllocated,0);
 for(const [i,c] of capture.entries())await writeFile('docs/renders/forest-clearance-'+(i?'after':'before')+'.jpg',Buffer.from(c.image,'base64'));
 console.log(JSON.stringify({MSAA,candidate,capture:capture.map(({image,...x})=>x)},null,2));
} finally {
 ws?.close();p.kill();await local.close();
 try{await rm(dir,{recursive:true,force:true});}catch(e){if((e as NodeJS.ErrnoException).code!=='ENOTEMPTY')throw e;}
}
