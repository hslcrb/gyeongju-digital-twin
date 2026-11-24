/* Real GLB rendering check using local Chromium's DevTools test protocol. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const dir=mkdtempSync(resolve(tmpdir(),'gyeongju-browser-'));
const root=resolve('dist');
const req=[];
const server=createServer((request,res)=>{
  try{
    const uv=new URL(request.url,'http://localhost');
    const f=resolve(root,'.'+(uv.pathname==='/'?'/index.html':uv.pathname));
    if(!f.startsWith(root+sep)){res.writeHead(404).end();return;}
    const bytes=readFileSync(f); req.push(uv.pathname);
    res.writeHead(200,{'Content-Type':({'js':'text/javascript','css':'text/css','html':'text/html','glb':'model/gltf-binary'})[extname(f).slice(1)]??'application/octet-stream'}).end(bytes);
  }catch{res.writeHead(404).end();}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const port=server.address().port;
const bin=process.env.CHROMIUM??'chromium';
const p=spawn(bin,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:['ignore','ignore','pipe']});
const nap=(ms)=>new Promise(r=>setTimeout(r,ms));
let ws;
const pending=new Map(); let seq=0;
try {
  let dev;
  for(let i=0;i<50&&!dev;i++){
    try{dev=Number(readFileSync(resolve(dir,'DevToolsActivePort'),'utf8').split('\n')[0]);}catch{await nap(150);}
  }
  assert.ok(dev,'Chromium debug port available');
  const [tab]=await (await fetch('http://127.0.0.1:'+dev+'/json/list')).json();
  ws=new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});
  ws.addEventListener('message',e=>{
    const m=JSON.parse(e.data);if(!m.id)return;
    const cb=pending.get(m.id);if(!cb)return;pending.delete(m.id);m.error?cb.reject(new Error(m.error.message)):cb.resolve(m.result);
  });
  function call(method,params={}){
    const id=++seq;
    return new Promise((resolve,reject)=>{pending.set(id,{resolve,reject});ws.send(JSON.stringify({method,params,id}));});
  }
  const evalJs=async(expression)=>(await call('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  for(const [width,height] of [[1280,850],[390,844]]){
    const before=req.filter(x=>x==='/gyeongju.glb').length;
    await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<500});
    await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/?size='+width});
    let ok=false;
    for(let k=0;k<120&&!ok;k++){
      ok=await evalJs("document.querySelector('#status')?.textContent === '경주시 전역 · 초기 모델'");
      if(!ok)await nap(250);
    }
    assert.ok(ok,'real GLB did not render at '+width);
    assert.equal(req.filter(x=>x==='/gyeongju.glb').length-before,1);
    const cameraCanv=await evalJs("document.querySelector('canvas').getBoundingClientRect().width");
    assert.ok(cameraCanv>250&&cameraCanv<=width);
    for(const [spot,file] of [['황리단길','district'],['경주 요금소','toll']]){
      const result=await evalJs(`(()=>{const b=[...document.querySelectorAll('#places button')].find(b=>b.textContent===${JSON.stringify(spot)});b?.click();return {active:document.querySelector('#active').textContent,selected:b?.getAttribute('aria-current')};})()`);
      assert.equal(result.selected,'true');
      assert.ok(result.active.startsWith(spot));
      await nap(350);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:86});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-'+file+'.jpg'),Buffer.from(shot.data,'base64'));
      }
    }
    assert.equal(await evalJs("document.querySelectorAll('canvas').length"),1);
    await evalJs("document.querySelector('#reset').click()");
    assert.equal(await evalJs("document.querySelector('#active').hidden"),true);
    console.log(width+'px: initial model, one GLB request, two locations, reset; OK');
  }
}finally{
  ws?.close();p.kill('SIGTERM');server.close();await Promise.race([new Promise(r=>p.once('exit',r)),nap(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
