/** Production public Gyeongju City Hall exterior smoke, no fixtures. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const root=resolve(process.env.DIST_ROOT||'dist'),requestPaths=[],errors=[];
const version=process.env.CITYHALL_PUBLIC_ASSET;
const shot=process.env.SHOT_DIR;
const width=Number(process.env.WIDTH)||1280;
const mode=process.env.PARKING_VIEW==='1'?'cityhall-public-parking':'cityhall';
const relevant=new Set(['/gyeongju.glb','/gyeongju-cityhall-exterior.glb','/city-detail.glb','/road-network-central.glb','/road-network-northeast.glb']);
if(shot)mkdirSync(resolve(shot),{recursive:true});
const types={js:'text/javascript',css:'text/css',json:'application/json',html:'text/html',
  glb:'model/gltf-binary',wasm:'application/wasm',bin:'application/octet-stream'};
const server=createServer((request,res)=>{
  try{
    const pathname=new URL(request.url,'http://localhost').pathname;
    requestPaths.push(pathname);
    if(process.env.CITYHALL_ONLY==='1'&&
      (pathname.endsWith('.glb')&&!relevant.has(pathname)||pathname==='/gyeongju-forest.bin')){
      res.writeHead(404).end();return;
    }
    const f=resolve(root,'.'+(pathname==='/'?'/index.html':pathname));
    if(!f.startsWith(root+sep)){res.writeHead(404).end();return;}
    const bytes=readFileSync(version&&pathname==='/gyeongju-cityhall-exterior.glb'?resolve(version):f);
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
    assert.fail('City Hall state missing '+label+' '+JSON.stringify({detail:await panel('detail'),layers:await panel('worldLayers'),errors}));
  };
  const grab=async name=>{
    if(!shot)return;
    let data,cause;
    for(let n=0;n<4&&!data;n++){
      try{({data}=await send('Page.captureScreenshot',{format:'jpeg',quality:89,fromSurface:n%2===0}));}
      catch(e){cause=e;await wait(900);}
    }
    if(!data)throw cause;
    writeFileSync(resolve(shot,name+'.jpg'),Buffer.from(data,'base64'));
  };
  await send('Emulation.setDeviceMetricsOverride',{width,height:850,deviceScaleFactor:1,mobile:width<500});
  await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&place='+mode});
  await until(async()=>await panel('detail')==='gyeongju-cityhall-exterior.glb','City Hall public exterior ready');
  const chosen=await js("document.querySelector('#places [aria-current=true]')?.textContent");
  assert.equal(chosen,mode==='cityhall'?'경주시청':'경주시청 · 공영주차장 쪽');
  assert.equal(requestPaths.filter(p=>p==='/gyeongju-cityhall-exterior.glb').length,1);
  assert.equal(await panel('worldLayers').then(x=>x.includes('gyeongju-cityhall-exterior.glb')),true);
  await js(`(()=>{const s=document.querySelector('#street-minute');if(s){s.value='850';s.dispatchEvent(new Event('input',{bubbles:true}));}})()`);
  await wait(900);
  await grab('cityhall-public-'+width+'-browser');
  assert.deepEqual(errors,[]);
  console.log('actual Chromium: City Hall deep link requested and mounted its dedicated external GLB');

} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
