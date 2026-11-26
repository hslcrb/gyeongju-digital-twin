/** Standalone Chromium smoke for the actual Seokguram web GLB, no application config changes. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const root=resolve('.'),requestPaths=[],errors=[];
const page=`<!doctype html><html lang="ko"><meta charset="utf-8"><title>석굴암 보호각 · 외관 검증</title>
<style>body{margin:0;background:#8aa6bc;color:#fff} canvas{display:block} #caption{position:absolute;left:18px;top:16px;background:#182622;color:#fff;padding:10px 16px;border-radius:8px;font:17px system-ui}</style>
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<div id="caption">석굴암 · 목조 보호각 외관 · 실제 웹 GLB</div>
<script type="module">
import {AmbientLight,Box3,BufferGeometry,Color,DirectionalLight,Float32BufferAttribute,Mesh,MeshLambertMaterial,PerspectiveCamera,Scene,Vector3,WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const resp=await fetch('/data/seokguram-exterior.json');
const {shell}=await resp.json();
const {scene:model}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/seokguram-exterior.glb');
const scene=new Scene();
scene.background=new Color(0x99b3c3);
scene.add(model);
const a=new AmbientLight(0xf0f5ff,.82), d=new DirectionalLight(0xfff2df,2.0);
const aim=new Vector3(shell.center[0]*.001,shell.datum*.001,-shell.center[1]*.001);
d.position.copy(aim).add(new Vector3(.03,.035,.04));
d.target.position.copy(aim);
scene.add(a,d,d.target);
const g=new BufferGeometry();
const points=[],ids=[];
for(let i=0;i<4;i++){
  const x=aim.x+[-.03,.03,.03,-.03][i];
  const z=aim.z+[-.03,-.03,.03,.03][i];
  const h=aim.y-.00155-.25*(z-aim.z)-.013*(x-aim.x);
  points.push(x,h,z);
}
g.setAttribute('position',new Float32BufferAttribute(points,3));
g.setIndex([0,3,2,0,2,1]);g.computeVertexNormals();
scene.add(new Mesh(g,new MeshLambertMaterial({color:0x626651}))); 
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(innerWidth,innerHeight);
document.body.append(renderer.domElement);
const camera=new PerspectiveCamera(42,innerWidth/innerHeight,.0003,3);
camera.position.copy(aim).add(new Vector3(.018,.0057,.010));
camera.lookAt(aim.x,aim.y+.0022,aim.z);
renderer.render(scene,camera);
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
    if(pathname==='/'){res.writeHead(200,{'Content-Type':'text/html'}).end(page);return;}
    if(!/^\/(?:assets\/seokguram-exterior\.glb|data\/seokguram-exterior\.json|node_modules\/three\/)/.test(pathname)){res.writeHead(404).end();return;}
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
    assert.fail('School state missing '+label+' '+JSON.stringify({detail:await panel('detail'),layers:await panel('worldLayers'),errors}));
  };
  const grab=async name=>{
    if(!shot)return;
    const {data}=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
    writeFileSync(resolve(shot,name+'.jpg'),Buffer.from(data,'base64'));
  };
  await send('Emulation.setDeviceMetricsOverride',{width:1280,height:850,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:'http://127.0.0.1:'+port+'/'});
  await until(async()=>await js("document.body?.dataset.ready")==='yes','actual GLB render');
  assert.equal(requestPaths.filter(p=>p==='/assets/seokguram-exterior.glb').length,1);
  assert.ok(Number(await js("document.body.dataset.tri"))>15000);
  assert.equal(await js("document.querySelectorAll('canvas').length"),1);
  await grab('seokguram-exterior-browser');
  assert.deepEqual(errors,[]);
  console.log('Actual Chromium WebGL2 decodes and renders the public shell asset (standalone, not deployed)');

} finally {
  ws?.close();p.kill('SIGTERM');server.close();
  await Promise.race([new Promise(r=>p.once('exit',r)),wait(500)]);
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}
