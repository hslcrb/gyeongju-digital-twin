import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
/** Production free flight + actual Copernicus DSM test in headless Chromium. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const root=resolve('dist'),requestPaths:string[]=[],errors:string[]=[];
const shot=process.env.SHOT_DIR;
if(shot)mkdirSync(resolve(shot),{recursive:true});
const types: Readonly<Record<string,string>> = {js:'text/javascript',css:'text/css',json:'application/json',html:'text/html',
  glb:'model/gltf-binary',wasm:'application/wasm',bin:'application/octet-stream'};
const server=createServer((request,res)=>{
  try{
    const pathname=new URL(request.url??'/','http://localhost').pathname;
    requestPaths.push(pathname);
    const f=resolve(root,'.'+(pathname==='/'?'/index.html':pathname));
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
  const js=async<T=unknown>(expression:string)=>(await send<T>('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  const panel=(key:string)=>js<string>(`document.querySelector('#map')?.dataset.${key}`);
  const until=async(test:()=>unknown|Promise<unknown>,label:string,n=170)=>{
    for(let i=0;i<n;i++){if(await test())return;await wait(140);}
    assert.fail('Flight scenario failed: '+label+' '+JSON.stringify({state:await panel('flight'),position:await panel('flightPosition'),agl:await panel('flightAgl'),floor:await panel('flightFloor'),errors}));
  };
  const grab=async(name:string)=>{
    if(!shot)return;
    const {data}=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
    writeFileSync(resolve(shot,name+'.jpg'),Buffer.from(data,'base64'));
  };
  await send('Emulation.setDeviceMetricsOverride',{width:1280,height:850,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&flight-test=1'});
  const clickText=(label:string)=>js(`(()=>{const b=[...document.querySelectorAll('#places button')].find(b=>b.textContent===${JSON.stringify(label)});if(!b||b.disabled)return false;b.click();return true;})()`);
  await until(async()=>await js("!document.querySelector('#flight-toggle').disabled"),'actual regional DSM collider ready');
  await until(()=>clickText('토함산'),'mountain shortcut');
  const key=(code:string,type='keyDown')=>send('Input.dispatchKeyEvent',{type,code,key:code.length===4?code[3].toLowerCase():code});
  await key('KeyF');await key('KeyF','keyUp');
  await until(async()=>await panel('flight')==='active','enable F');
  const before=Number(await panel('flightAgl'));
  const floor=Number(await panel('flightFloor'));
  assert.ok(before>40,before+'m starting clearance');
  assert.ok(floor>300,floor+'m is real raised mountain, not zero');
  await key('ShiftLeft');await key('KeyQ');
  try{
    await until(async()=>+(await panel('flightAgl'))<3.25,'descend onto real DSM surface',105);
    const agl=Number(await panel('flightAgl'));
    const pos=(await panel('flightPosition')).split(',').map(Number);
    assert.ok(agl>=3.19&&agl<=3.25,`constrained altitude ${agl}`);
    assert.ok(Math.abs(pos[1]-floor-3.2)<.02,'actual camera altitude, not just label');
    const rect=await js<{x:number;y:number;width:number;height:number}>("document.querySelector('canvas').getBoundingClientRect().toJSON()");
    const x=rect.x+rect.width*.32,y=rect.y+rect.height*.34;
    await send('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',buttons:1,clickCount:1,x,y});
    await send('Input.dispatchMouseEvent',{type:'mouseMoved',button:'none',buttons:1,x:x+230,y:y+160});
    await send('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',buttons:0,clickCount:1,x:x+230,y:y+160});
    await wait(400);
    await grab('gyeongju-free-flight-tohamsan');
    await wait(500);
    assert.equal(Number(await panel('flightAgl')),3.2,'holding descent still cannot penetrate');
  }finally{await key('KeyQ','keyUp');await key('ShiftLeft','keyUp');}
  const begin=(await panel('flightPosition')).split(',').map(Number);
  await key('KeyW');
  try{await until(async()=>{
    const current=(await panel('flightPosition')).split(',').map(Number);
    return Math.hypot(begin[0]-current[0],begin[2]-current[2])>1;
  },'W changes position',32);}finally{await key('KeyW','keyUp');}
  const forward=(await panel('flightPosition')).split(',').map(Number);
  assert.ok(Math.hypot(begin[0]-forward[0],begin[2]-forward[2])>1,'W translates horizontal position');
  assert.ok(Number(await panel('flightAgl'))>=3.19,'horizontal travel respects current ground');
  await key('KeyE');
  try{await until(async()=>Number(await panel('flightAgl'))>5,'E climbs off surface',32);}
  finally{await key('KeyE','keyUp');}
  await key('Escape');await key('Escape','keyUp');
  await until(async()=>await panel('flight')==='off','Escape restores orbit');
  assert.equal(await js<string>("document.querySelector('#flight-toggle').getAttribute('aria-pressed')"),'false');
  assert.deepEqual(errors,[]);
  console.log(`actual DSM ${floor} display m · starting ${before.toFixed(1)}m AGL · descent clamped at 3.2m · WASD/ascend/Esc passed`);

} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
