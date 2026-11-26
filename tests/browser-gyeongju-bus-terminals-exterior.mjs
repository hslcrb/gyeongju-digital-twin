/** Standalone Chromium smoke for the actual Gyeongju bus terminal exteriors and exact owner-masked read-only city GLB, no application config changes. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
import {deriveBusCurrentProxy} from '../scripts/derive-gyochon-proxy-triangles.mjs';
const buildMask=await deriveBusCurrentProxy(readFileSync(new URL('../assets/city-detail.glb',import.meta.url)));
const root=resolve('.'),requestPaths=[],errors=[];
const page=`<!doctype html><html lang="ko"><meta charset="utf-8"><title>경주 버스터미널 · 외관 검증</title>
<style>body{margin:0;background:#8aa6bc;color:#fff} canvas{display:block} #caption{position:absolute;left:18px;top:16px;background:#182622;color:#fff;padding:10px 16px;border-radius:8px;font:17px system-ui}</style>
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<div id="caption">경주 버스터미널 · 공개 외관 · 비교용 로컬 WebGL</div>
<script type="module">
import {AmbientLight,Box3,BufferGeometry,Color,DirectionalLight,Float32BufferAttribute,Mesh,MeshLambertMaterial,PerspectiveCamera,Scene,Vector3,WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const load=async k=>(await fetch(k)).json();
const [ref,mask,cityBinary]=await Promise.all([
 load('/data/gyeongju-bus-terminals-exterior.json'),load('/data/gyeongju-bus-terminal-proxy-triangles.json'),
 (await fetch('/assets/city-detail.glb')).arrayBuffer()
]);
const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',cityBinary));
const hash=Array.from(bytes,k=>k.toString(16).padStart(2,'0')).join('');
if(mask.cityDetailSha256!==hash)throw Error('City binary mismatch: do not apply triangle mask');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [{scene:city},{scene:model}]=await Promise.all([
 loader.parseAsync(cityBinary,location.href),loader.loadAsync('/assets/gyeongju-bus-terminals-exterior.glb')
]);
let omitted=0;
for(const [key,tri] of Object.entries(mask.trianglesByMesh)){
 const node=city.getObjectByName(key);const src=node.geometry.index;
 if(src.count/3!==mask.meshCounts[key].triangleCount||node.geometry.attributes.position.count!==mask.meshCounts[key].vertexCount)throw Error('City geometry revision mismatch');
 const remove=new Set(tri),out=[];
 for(let k=0;k<src.count;k+=3){
  if(remove.has(k/3)){omitted++;continue}
  out.push(src.getX(k),src.getX(k+1),src.getX(k+2))
 }
 node.geometry.setIndex(out);
}
if(omitted!==47)throw Error('Expected exactly 47 proxy triangles');
const scene=new Scene();scene.background=new Color(0x9eb3c5);scene.add(model,city);
const which=new URL(location.href).searchParams.get('view')==='intercity'?'intercity':'express';
const place=ref.buildings[which];const c=place.center;
const target=which==='express'?[-16.5,-4]:[-5,6],r=place.rotationDegrees*Math.PI/180;
const [a0,b0]=[c[0]+target[0]*Math.cos(r)-target[1]*Math.sin(r),c[1]+target[0]*Math.sin(r)+target[1]*Math.cos(r)];
const aim=new Vector3(a0*.001,(place.displayDatumMetres+3)*.001,-b0*.001);
const a=new AmbientLight(0xe6efff,1.45),d=new DirectionalLight(0xffeacb,2.35);
d.position.copy(aim).add(new Vector3(.05,.07,.03));d.target.position.copy(aim);
for(const k of ['left','bottom']) d.shadow.camera[k]=-.05;
for(const k of ['right','top']) d.shadow.camera[k]=.05;
d.shadow.camera.far=.25;d.shadow.camera.near=.005;d.shadow.mapSize.set(1024,1024);d.shadow.bias=-.00030;d.shadow.normalBias=.000065;d.castShadow=true;
model.traverse(o=>{if(o.isMesh){o.receiveShadow=true;o.castShadow=!/Forecourt_Draped/.test(o.name)}});
city.traverse(o=>{if(o.isMesh&&o.name.startsWith('terrain'))o.receiveShadow=true});
scene.add(a,d,d.target);
document.body.dataset.omitted=String(omitted);
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(innerWidth,innerHeight);renderer.shadowMap.enabled=true;
document.body.append(renderer.domElement);
const camera=new PerspectiveCamera(53,innerWidth/innerHeight,.0003,3);
camera.position.copy(aim).add((which==='express'?new Vector3(.027,.015,.046):new Vector3(-.046,.014,.031)));
camera.lookAt(aim.x,aim.y+.0022,aim.z);
renderer.render(scene,camera);
document.querySelector('#caption').textContent=(which==='express'?'경주고속버스터미널':'경주시외버스터미널')+' · 기준 모델 비교용 로컬 WebGL';
document.body.dataset.view=which;
const bounds=new Box3().setFromObject(model);
document.body.dataset.ready='yes';document.body.dataset.tri=renderer.info.render.triangles;
document.body.dataset.bounds=bounds.getCenter(new Vector3()).toArray().join(',');
</script></html>`;
const shot=process.env.SHOT_DIR;
if(shot)mkdirSync(resolve(shot),{recursive:true});
const types={js:'text/javascript',css:'text/css',json:'application/json',html:'text/html',
  glb:'model/gltf-binary',wasm:'application/wasm',bin:'application/octet-stream'};
const server=createServer((request,res)=>{
  try{
    const pathname=new URL(request.url,'http://localhost').pathname;
    requestPaths.push(pathname);
    if(pathname==='/data/gyeongju-bus-terminal-proxy-triangles.json'){
      res.writeHead(200,{'Content-Type':'application/json'}).end(JSON.stringify(buildMask));return;
    }
    if(pathname==='/'){res.writeHead(200,{'Content-Type':'text/html'}).end(page);return;}
    if(!/^\/(?:assets\/(?:gyeongju-bus-terminals-exterior|city-detail)\.glb|data\/(?:gyeongju-bus-terminals-exterior|gyeongju-bus-terminal-proxy-triangles)\.json|node_modules\/three\/)/.test(pathname)){res.writeHead(404).end();return;}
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
  await send('Page.enable');
  const js=async expression=>(await send('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  const panel=key=>js(`document.querySelector('#map')?.dataset.${key}`);
  const until=async(test,label,n=170)=>{
    for(let i=0;i<n;i++){if(await test())return;await wait(140);}
    assert.fail('School state missing '+label+' '+JSON.stringify({detail:await panel('detail'),layers:await panel('worldLayers'),errors}));
  };
  const grab=async name=>{
    if(!shot)return;
    const {data}=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
    writeFileSync(resolve(shot,name+'.jpg'),Buffer.from(data,'base64'));
  };
  await send('Emulation.setDeviceMetricsOverride',{width:1120,height:750,deviceScaleFactor:1,mobile:false});
  for(const which of ['express','intercity']){
    await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/?view='+which});
    await until(async()=>await js("document.body?.dataset.ready")==='yes'&&await js("document.body?.dataset.view")===which,'actual GLB render '+which);
    assert.ok(Number(await js("document.body.dataset.tri"))>10000);
    assert.equal(await js("document.body.dataset.omitted"),'47');
    assert.equal(await js("document.querySelectorAll('canvas').length"),1);
    await grab('gyeongju-bus-terminals-exterior-'+which+'-browser');
  }
  assert.equal(requestPaths.filter(p=>p==='/assets/gyeongju-bus-terminals-exterior.glb').length,2);
  assert.deepEqual(errors,[]);
  console.log('Actual Chromium WebGL2 decodes and renders both asset and frozen city context (47 specified baseline faces omitted for local QA only)');

} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
