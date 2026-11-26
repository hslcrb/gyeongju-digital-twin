/** Production scene smoke: use an actual headless Chromium and its DevTools, no mocked trees. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const root=resolve('dist'),requestPaths=[],errors=[];
const shot=process.env.SHOT_DIR;
if(shot)mkdirSync(resolve(shot),{recursive:true});
const types={js:'text/javascript',css:'text/css',json:'application/json',html:'text/html',
  glb:'model/gltf-binary',wasm:'application/wasm',bin:'application/octet-stream'};
const server=createServer((request,res)=>{
  try{
    const pathname=new URL(request.url,'http://localhost').pathname;
    requestPaths.push(pathname);
    const f=resolve(root,'.'+(pathname==='/'?'/index.html':pathname));
    if(!f.startsWith(root+sep)){res.writeHead(404).end();return;}
    const bytes=readFileSync(f);
    res.writeHead(200,{'Content-Type':types[extname(f).slice(1)]??'application/octet-stream'}).end(bytes);
  }catch{res.writeHead(404).end();}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const port=server.address().port;
const dir=mkdtempSync(resolve(tmpdir(),'gyeongju-forest-cdp-'));
const bin=process.env.CHROMIUM??'chromium';
const p=spawn(bin,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader',
  '--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
let ws,seq=0;
const pending=new Map();
try{
  let dev;
  for(let i=0;i<80&&!dev;i++){try{dev=Number(readFileSync(resolve(dir,'DevToolsActivePort'),'utf8').split('\n')[0]);}catch{await wait(100);}}
  assert.ok(dev,'Chromium DevTools started');
  const [tab]=await(await fetch('http://127.0.0.1:'+dev+'/json/list')).json();
  ws=new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
  ws.addEventListener('message',e=>{
    const o=JSON.parse(e.data);
    if(o.method==='Runtime.exceptionThrown')errors.push(o.params.exceptionDetails?.exception?.description??o.params.exceptionDetails?.text);
    if(o.method==='Runtime.consoleAPICalled'&&o.params.type==='error'){
      const message=o.params.args.map(a=>a.value??a.description??'').join(' ');
      if(/WebGLProgram|VALIDATE_STATUS|shader error/i.test(message))errors.push(message);
    }
    const item=pending.get(o.id);
    if(item){pending.delete(o.id);o.error?item.reject(o.error):item.agree(o.result);}
  });
  const send=(method,params={})=>new Promise((agree,reject)=>{
    const id=++seq;pending.set(id,{agree,reject});ws.send(JSON.stringify({id,method,params}));
  });
  await send('Runtime.enable');
  const js=async expression=>(await send('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  const panel=key=>js(`document.querySelector('#map')?.dataset.${key}`);
  const until=async(test,label,n=170)=>{
    for(let i=0;i<n;i++){if(await test())return;await wait(140);}
    assert.fail('Forest state missing '+label+'; check upper thresholds / KTX2 worker errors: '+JSON.stringify({state:await panel('forest'),trees:await panel('forestTrees'),errors,requests:requestPaths.filter(p=>p.includes('forest'))}));
  };
  const grab=async name=>{
    if(!shot)return;
    const {data}=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
    writeFileSync(resolve(shot,name+'.jpg'),Buffer.from(data,'base64'));
  };
  for(const [width,height] of [[1280,850],[390,844]]){
    const start=performance.now();
    const from=requestPaths.length;
    await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<500});
    await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&forest-test='+width});
    await until(async()=>await panel('forest')==='mapped','mapped');
    assert.equal(await panel('forestCells'),'1625380');
    assert.equal(requestPaths.slice(from).filter(p=>p==='/forest-leaf-lod.glb').length,1,'one Blender leaf LOD asset');
    const firstMs=Math.round(performance.now()-start);
    assert.ok(Number((await panel('forestTrees')).split('/')[0])>30000);
    assert.ok(!requestPaths.slice(from).some(p=>/^\/forest-(oak|pine|cherry|ginkgo)\.glb$/.test(p)),'no near stock at city altitude');
    // The test shows the scene, not a permanent clock setting: choose known
    // daytime using the same UI. Civil time in the Korean timezone is preserved.
    await js(`(()=>{const s=document.querySelector('#street-minute');if(s){s.value='850';s.dispatchEvent(new Event('input',{bubbles:true}));}})()`);
    if(width>500)await grab('gyeongju-forest-regional');
    const beforeNear=performance.now();
    const found=await js(`(()=>{const b=[...document.querySelectorAll('#places button')].find(b=>b.textContent==='토함산');if(!b||b.disabled)return false;b.click();return true;})()`);
    assert.equal(found,true,'an actual peak shortcut');
    await until(async()=>await panel('forest')==='detailed','detailed');
    const nearMs=Math.round(performance.now()-beforeNear);
    const detail=(await panel('forestTrees')).split('/').map(Number);
    assert.ok(Number(await panel('forestUnderstory'))>1000,'ground fill is present at same anchors');
    assert.ok(detail[2]>80&&detail[2]<=510);
    assert.equal(requestPaths.slice(from).filter(p=>/^\/forest-(oak|pine|cherry|ginkgo)\.glb$/.test(p)).length,4);
    assert.ok(requestPaths.slice(from).some(p=>p.endsWith('/basis_transcoder.wasm')));
    await grab(width>500?'gyeongju-forest-tohamsan':'gyeongju-forest-mobile');
    if(width>500){
      const lowland=await js(`(()=>{const b=[...document.querySelectorAll('#places button')].find(b=>b.textContent==='낭산');if(!b)return false;b.click();return true;})()`);
      assert.equal(lowland,true);
      await until(async()=>await panel('forest')==='detailed','낭산');
      const rect=await js("document.querySelector('canvas').getBoundingClientRect().toJSON()");
      const x=rect.x+rect.width*.63,y=rect.y+rect.height*.55;
      for(let i=0;i<5;i++)await send('Input.dispatchMouseEvent',{type:'mouseWheel',x,y,deltaX:0,deltaY:-164});
      await wait(330);
      await grab('gyeongju-forest-lowland');
    }
    assert.equal(await js("document.querySelectorAll('canvas').length"),1);
    assert.deepEqual(errors,[]);
    console.log(width+'px · far/mid/near '+detail.join('/')+' · one Blender leaf atlas GLB + four CC0 close stocks · mapped '+firstMs+'ms · close '+nearMs+'ms');
  }
} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
