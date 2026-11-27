interface RenderRun{drawCalls:number;triangles:number;matrixCalls:number}
import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
/** Test-only static transform fixture: actual Chromium plus paired instrumented Vite builds. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const root=resolve('out'),requestPaths:string[]=[],errors:string[]=[];
const shot=process.env.SHOT_DIR;
if(shot)mkdirSync(resolve(shot),{recursive:true});
const types: Readonly<Record<string,string>> = {js:'text/javascript',css:'text/css',json:'application/json',html:'text/html',
  glb:'model/gltf-binary',wasm:'application/wasm',bin:'application/octet-stream'};
const server=createServer((request,res)=>{
  try{
    const pathname=new URL(request.url??'/','http://localhost').pathname;
    requestPaths.push(pathname);
    const variant=request.headers.cookie?.match(/perfVariant=(baseline|optimized)/)?.[1]??'baseline';
    const f=resolve(root,variant,'.'+(pathname==='/'?'/index.html':pathname));
    if(!f.startsWith(root+sep)){res.writeHead(404).end();return;}
    const bytes=readFileSync(f);
    res.writeHead(200,{'Content-Type':types[extname(f).slice(1)]??'application/octet-stream'}).end(bytes);
  }catch{res.writeHead(404).end();}
});
await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
const port=tcpPort(server);
const dir=mkdtempSync(resolve(tmpdir(),'gyeongju-forest-cdp-'));
const bin=process.env.CHROMIUM??'chromium';
const p=spawn(bin,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader',
  '--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'});
const wait=(ms:number)=>new Promise(r=>setTimeout(r,ms));
let ws:WebSocket|undefined;

try{
  let dev;
  for(let i=0;i<80&&!dev;i++){try{dev=Number(readFileSync(resolve(dir,'DevToolsActivePort'),'utf8').split('\n')[0]);}catch{await wait(100);}}
  assert.ok(dev,'Chromium DevTools started');
  const cdp=await connectDevTools(dev,{errors});
  ws=cdp.socket;
  const send=cdp.call;
  await send('Runtime.enable');
  await send('Network.enable');
  await send('Network.setBlockedURLs',{urls:['*open-meteo*']});
  await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
  const js=async<T=unknown>(expression:string)=>{
    const v=await send<T>('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(v.exceptionDetails)throw Error(v.exceptionDetails.text+' '+v.exceptionDetails.exception?.description);
    return v.result.value;
  };
  const panel=(key:string)=>js<string>(`document.querySelector('#map')?.dataset.${key}`);
  const until=async(test:()=>unknown|Promise<unknown>,label:string,n=170)=>{
    for(let i=0;i<n;i++){if(await test())return;await wait(140);}
    assert.fail('Scene readiness missing '+label+' for paired transform benchmark: '+JSON.stringify({state:await panel('forest'),trees:await panel('forestTrees'),errors,requests:requestPaths.filter(p=>p.includes('forest'))}));
  };
  const grab=async(name:string)=>{
    if(!shot)return;
    const {data}=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
    writeFileSync(resolve(shot,name+'.jpg'),Buffer.from(data,'base64'));
  };
  const combine:Record<'baseline'|'optimized',Record<string,RenderRun[]>>={baseline:{},optimized:{}};
  for(const variant of (['baseline','optimized'] as const)){
    await send('Network.setCookie',{name:'perfVariant',value:variant,url:'http://127.0.0.1:'+port});
    await send('Emulation.setDeviceMetricsOverride',{width:1280,height:850,deviceScaleFactor:1,mobile:false});
    await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&measure='+variant});
    console.log('navigated '+variant);
    await until(async()=>await panel('worldStream')==='settled','world streamed '+variant);
    await until(async()=>await panel('forest')==='mapped','forest mapped '+variant);
    await js(`(()=>{const s=document.querySelector('#street-minute');if(s){s.value='850';s.dispatchEvent(new Event('input',{bubbles:true}));}})()`);
    const shots:Record<string,RenderRun[]>={};
    for(const district of ['overview','토함산','첨성대']){
      if(district!=='overview'){
        const ok=await js(`(()=>{const b=[...document.querySelectorAll('#places button')].find(b=>b.textContent.includes(${JSON.stringify(district)}));if(!b||b.disabled)return false;b.click();return true;})()`);
        assert.equal(ok,true,'known landmark '+district);
        await until(async()=>await panel('forest')==='detailed','detail '+district);
      }
      await wait(320);
      console.log('measuring '+variant+' '+district);
      await js('renderMeasure(3)');
      const runs:RenderRun[]=[];
      for(let i=0;i<3;i++)runs.push(await js<RenderRun>('renderMeasure(80)'));
      const capture=await js<{png:string;drawCalls:number;triangles:number}>('renderStill()');
      if(shot)writeFileSync(resolve(shot,variant+'-'+district+'.png'),Buffer.from(capture.png,'base64'));
      for(const run of runs){run.drawCalls=capture.drawCalls;run.triangles=capture.triangles;}
      console.log(JSON.stringify({variant,district,runs}));
      shots[district]=runs;
    }
    combine[variant]=shots;
  }
  const median=(a:number[])=>[...a].sort((x,y)=>x-y)[1];
  for(const name of Object.keys(combine.baseline)){
    const before=combine.baseline[name],after=combine.optimized[name];
    assert.equal(median(before.map(r=>r.drawCalls)),median(after.map(r=>r.drawCalls)));
    assert.equal(median(before.map(r=>r.triangles)),median(after.map(r=>r.triangles)));
    assert.ok(median(after.map(r=>r.matrixCalls))<median(before.map(r=>r.matrixCalls))*.6);
  }
  assert.deepEqual(errors,[]);
  if(shot)writeFileSync(resolve(shot,'measurements.json'),JSON.stringify(combine,null,2));
  console.log(JSON.stringify(combine));

} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
