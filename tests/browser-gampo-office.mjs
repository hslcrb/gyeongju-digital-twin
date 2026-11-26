/** Production public Gyeongju Gampo office exterior smoke, no fixtures. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const root=resolve('dist'),requestPaths=[],errors=[];
const shot=process.env.SHOT_DIR,mismatch=process.env.CHECK_PROXY_FALLBACK==='1';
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
    // GLB stays valid and all geometry unchanged, but the signed identity changes.
    if(mismatch&&pathname==='/gampo.glb'){
      const json=bytes.subarray(20,20+bytes.readUInt32LE(12));
      const key=Buffer.from('"generator"');
      const at=json.indexOf(key);
      if(at<0)throw Error('Expected valid generator metadata');
      json[at+1]='x'.charCodeAt(0);
    }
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
    if(item){pending.delete(o.id);o.error?item.reject(new Error(item.method+': '+o.error.message)):item.agree(o.result);}
  });
  const send=(method,params={})=>new Promise((agree,reject)=>{
    const id=++seq;pending.set(id,{agree,reject,method});ws.send(JSON.stringify({id,method,params}));
  });
  await send('Runtime.enable');
  await send('Page.enable');
  const js=async expression=>(await send('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  const panel=key=>js(`document.querySelector('#map')?.dataset.${key}`);
  const until=async(test,label,n=170)=>{
    for(let i=0;i<n;i++){if(await test())return;await wait(140);}
    assert.fail('Gampo office state missing '+label+' '+JSON.stringify({detail:await panel('detail'),layers:await panel('worldLayers'),errors}));
  };
  const grab=async name=>{
    if(!shot)return;
    let cause;
    for(let i=0;i<8;i++){
      try{
        const {data}=await send('Page.captureScreenshot',{format:'jpeg',quality:90,captureBeyondViewport:false,fromSurface:i<5});
        writeFileSync(resolve(shot,name+'.jpg'),Buffer.from(data,'base64'));
        return;
      }catch(error){cause=error;await wait(750);}
    }
    throw cause;
  };
  await send('Emulation.setDeviceMetricsOverride',{width:1152,height:800,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&place=gampo-office'});
  await until(async()=>await panel('detail')==='gampo-office.glb','Gampo office public exterior ready');
  await until(async()=>await panel('gampoOfficeProxy')===(mismatch?'fallback':'10'),'gampo local signed proxy validation');
  const chosen=await js("document.querySelector('#places [aria-current=true]')?.textContent");
  assert.equal(chosen,'감포읍 · 감포읍행정복지센터');
  assert.equal(requestPaths.filter(p=>p==='/gampo-office.glb').length,1);
  assert.equal(requestPaths.filter(p=>p==='/gampo.glb').length,1);
  assert.equal(await panel('worldLayers').then(x=>x.includes('gampo-office.glb')),true);
  await js(`(()=>{const s=document.querySelector('#street-minute');if(s){s.value='850';s.dispatchEvent(new Event('input',{bubbles:true}));}})()`);
  await wait(2000);
  if(!mismatch)await grab('gampo-office-browser');
  assert.deepEqual(errors,[]);
  console.log(mismatch?'actual Chromium: changed base digest kept original proxy, suppressed unsafe detailed overlay':'actual Chromium: exact DSM/base mounted, office replaced only 10 signed proxy triangles');

} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
