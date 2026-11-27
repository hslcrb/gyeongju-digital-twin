/* Local, deterministic actual WebGL fixture; not a claim about hardware FPS. */
import assert from 'node:assert/strict';
import { createServer } from 'vite';
import { mkdtemp, readFile, rm, writeFile, mkdir } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { spawn } from 'node:child_process';

const dir=await mkdtemp(join(tmpdir(),'spatial-aa-proof-'));
const local=await createServer({configFile:false,publicDir:false,server:{host:'127.0.0.1',port:0,fs:{allow:[resolve('.'),...process.env.SPATIAL_AA_FS?[process.env.SPATIAL_AA_FS]:[]]}}});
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
 const measured=[];
 const captureDir=process.env.SPATIAL_AA_CAPTURE_DIR;
 if(captureDir)await mkdir(captureDir,{recursive:true});
 for(const dpr of [1,2]){
   await call('Emulation.setDeviceMetricsOverride',{width:480,height:320,deviceScaleFactor:dpr,mobile:false});
   await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/tests/browser-fixtures/spatial-aa.html?dpr='+dpr});
   let ready=false;
   for(let i=0;i<100&&!ready;i++){
     const r=await call('Runtime.evaluate',{expression:'typeof window.runSpatialProof === "function"',returnByValue:true});
     ready=r.result.value;if(!ready)await sleep(100);
   }
   assert.ok(ready,'fixture module initialised');
   const r=await call('Runtime.evaluate',{expression:'window.runSpatialProof()',returnByValue:true,awaitPromise:true});
   assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));
   const {captures,...sample}=r.result.value;
   assert.equal(sample.mode,'edge',JSON.stringify(sample));
   assert.equal(sample.requestedDevicePixelRatio,dpr);
   assert.equal(sample.extraCalls,1);
   assert.ok(sample.chromaQuality.changed.changed>40,'isoluminant red/green diagonal is not skipped');
   assert.ok(sample.chromaQuality.edge.mae<sample.chromaQuality.native.mae*.90,'chromatic edge improves against the oversampled reference');
   assert.equal(sample.largeMode,'native-budget');
   assert.ok(sample.largePixels>1850000);
   assert.equal(sample.resizedMode,'edge');
   assert.ok(sample.nativeMSAASamples>0);
   assert.ok(sample.quality.edge.mae<sample.quality.native.mae*.98, 'the deterministic angled-edge scene improves against its oversampled reference');
   assert.equal(sample.unchanged.detail.changed,0,'axis-aligned fine detail protected');
   assert.equal(sample.unchanged.flat.changed,0,'flat pixels copied exactly');
   assert.ok(sample.motion.every(q=>q.changed===0),'no history influence for identical current frame');
   assert.equal(sample.fallback,'native-fallback');
   assert.equal(sample.fallbackDiff.changed,0);
   assert.equal(sample.remains,'native-fallback');
   assert.ok(['edge','unavailable'].includes(sample.restored),JSON.stringify(sample));
   assert.ok(sample.ui.width>0&&sample.ui.height>0);
   assert.deepEqual(sample.ui,sample.uiNative,'DOM label layout unchanged');
   assert.deepEqual(sample.projectionEdge,sample.projectionNative,'camera projection unchanged');
   if(captureDir)for(const [name,bytes] of Object.entries(captures))
     await writeFile(join(captureDir,'spatial-aa-dpr'+dpr+'-'+name.replace(/PNG$/,'')+'.png'),Buffer.from(bytes,'base64'));
   measured.push(sample);
 }
 console.log(JSON.stringify(measured,null,2));
} finally {
 ws?.close();p.kill();await local.close();
 try{await rm(dir,{recursive:true,force:true});}catch(e){if(e.code!=='ENOTEMPTY')throw e;}
}
