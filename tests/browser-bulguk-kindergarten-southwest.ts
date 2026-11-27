import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
/** Production public Gyeongju Bulguk Kindergarten exterior smoke, no fixtures. */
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
  await send('Page.enable');
  const js=async<T=unknown>(expression:string)=>(await send<T>('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  const panel=(key:string)=>js<string>(`document.querySelector('#map')?.dataset.${key}`);
  const until=async(test:()=>unknown|Promise<unknown>,label:string,n=170)=>{
    for(let i=0;i<n;i++){if(await test())return;await wait(140);}
    assert.fail('Bulguk Kindergarten state missing '+label+' '+JSON.stringify({detail:await panel('detail'),layers:await panel('worldLayers'),errors}));
  };
  const grab=async(name:string)=>{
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
  await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&place=bulguk-kindergarten'});
  await until(async()=>await panel('detail')==='bulguk-kindergarten-exterior.glb','Bulguk Kindergarten public exterior ready');
  const chosen=await js("document.querySelector('#places [aria-current=true]')?.textContent");
  assert.equal(chosen,'불국유치원');
  assert.equal(requestPaths.filter(p=>p==='/bulguk-kindergarten-exterior.glb').length,1);
  assert.equal(await panel('worldLayers').then(x=>x.includes('bulguk-kindergarten-exterior.glb')),true);
  await js(`(()=>{const s=document.querySelector('#street-minute');if(s){s.value='850';s.dispatchEvent(new Event('input',{bubbles:true}));}})()`);
  await wait(2000);
  // Circle from the preserved 2018 road view to the photographed outside southwest display.
  const rect=await js<{x:number;y:number;width:number;height:number}>("(()=>{const {x,y,width,height}=document.querySelector('#map canvas').getBoundingClientRect();return {x,y,width,height}})()");
  const px=Math.round(rect.x+rect.width*.26),py=Math.round(rect.y+rect.height*.51);
  await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:px,y:py});
  await send('Input.dispatchMouseEvent',{type:'mousePressed',x:px,y:py,button:'left',buttons:1,clickCount:1});
  for(let j=1;j<=20;j++){
    await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:px+Math.round(395*j/20),y:py,button:'left',buttons:1});
    await wait(36);
  }
  await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:px+395,y:py,button:'left',buttons:0,clickCount:1});
  await wait(1600);
  await grab('bulguk-kindergarten-southwest-web');
  assert.deepEqual(errors,[]);
  console.log('actual Chromium: Bulguk Kindergarten loaded and orbited after one request for the updated Meshopt asset');


} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
