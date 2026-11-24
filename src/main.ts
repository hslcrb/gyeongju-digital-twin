import './style.css';
import {AmbientLight,Color,DirectionalLight,PerspectiveCamera,Scene,Sphere,Vector3,WebGLRenderer,Box3} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import places from './places.json';

const canvas=document.querySelector<HTMLCanvasElement>('#scene')!;
const map=document.querySelector<HTMLElement>('#map')!;
const menu=document.querySelector<HTMLElement>('#places')!;
const status=document.querySelector<HTMLElement>('#status')!;
const active=document.querySelector<HTMLElement>('#active')!;
const reset=document.querySelector<HTMLButtonElement>('#reset')!;
const buttons=new Map<string,HTMLButtonElement>();
// Same origin and a single Blender GLB. Rendering runs only when camera/viewport changes.
const scene=new Scene();
scene.background=new Color(0x182b31);
scene.add(new AmbientLight(0xecf3ff,1.55));
const sun=new DirectionalLight(0xfff4d5,2.0);sun.position.set(-28,50,24);scene.add(sun);
const camera=new PerspectiveCamera(42,1,.0008,300);
let renderer:WebGLRenderer;
try{renderer=new WebGLRenderer({canvas,antialias:true,powerPreference:'low-power'});}
catch{
  canvas.hidden=true;
  status.textContent='이 브라우저에서는 WebGL 2로 3D 장면을 열 수 없어요.';
  reset.disabled=true;
  throw new Error('WebGL 2 unavailable');
}
const controls=new OrbitControls(camera,canvas);
controls.minDistance=.011;
controls.maxDistance=132;
controls.maxPolarAngle=Math.PI*.49;
controls.listenToKeyEvents(canvas);
let pending=0;
function draw(){
  if(pending)return;
  pending=requestAnimationFrame(()=>{pending=0;renderer.render(scene,camera);});
}
function fit(){
  const w=map.clientWidth,h=map.clientHeight;
  if(!w||!h)return;
  camera.aspect=w/h;camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.65));
  renderer.setSize(w,h,false);
  draw();
}
new ResizeObserver(fit).observe(map);
controls.addEventListener('change',draw);
let sphere:Sphere|undefined;
function frame(){
  const center=sphere?.center??new Vector3(2,0,-3);
  const distance=sphere?.radius??34;
  const fitScale=Math.max(1,.85/camera.aspect);
  controls.target.copy(center);
  camera.position.copy(center).add(new Vector3(.70,1.14,1.48).multiplyScalar(distance*fitScale));
  controls.maxDistance=Math.max(132, camera.position.distanceTo(center)*1.18);
  controls.update();draw();active.hidden=true;
  for(const b of buttons.values())b.removeAttribute('aria-current');
}
function show(p:(typeof places)[number]){
  const x=p.xy[0]/1000,z=-p.xy[1]/1000,y=p.elevation*2/1000;
  const radius=p.zoom/1000;
  const target=new Vector3(x,y,z);
  controls.target.copy(target);
  camera.position.copy(target).add(new Vector3(.55,.8,1.05).multiplyScalar(radius));
  controls.update();draw();
  active.hidden=false;active.textContent=p.name+' · '+p.detail;
  for(const [id,b] of buttons){if(id===p.id)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current');}
}
let group='';
let groupEl:HTMLElement=menu;
for(const p of places){
  if(group!==p.group){
    group=p.group;
    const h=document.createElement('h2');h.className='place-group';h.textContent=group;menu.append(h);
    groupEl=document.createElement('div');groupEl.className='place-set';menu.append(groupEl);
  }
  const b=document.createElement('button');b.type='button';b.textContent=p.name;b.disabled=true;
  b.addEventListener('click',()=>show(p));buttons.set(p.id,b);groupEl.append(b);
}
reset.disabled=true;
reset.addEventListener('click',frame);
fit();frame();
declare const __MODEL_REVISION__: string;
const modelUrl=new URL('./gyeongju.glb',document.baseURI);
modelUrl.searchParams.set('v',__MODEL_REVISION__);
async function openModel(){
  try{
    const response=await fetch(modelUrl,{credentials:'same-origin',redirect:'manual'});
    if(response.type==='opaqueredirect'||response.status===401||response.status===403||response.status>=300&&response.status<400){
      status.textContent='인증이 끝났거나 만료됐어요. 현재 페이지를 새로고침해 주세요.';
      return;
    }
    if(!response.ok||response.status===206||response.headers.get('content-type')?.includes('text/html')){
      throw new Error('Unexpected model response');
    }
    const data=await response.arrayBuffer();
    if(data.byteLength<20||new DataView(data).getUint32(8,true)!==data.byteLength)throw new Error('Incomplete GLB');
    const {scene:model}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(data,modelUrl.href);
    scene.add(model);
    sphere=new Box3().setFromObject(model).getBoundingSphere(new Sphere());
    for(const b of buttons.values())b.disabled=false;
    reset.disabled=false;
    status.textContent='경주시 전역 · 초기 모델';
    frame();
  }catch{
    status.textContent='3D 모델을 읽지 못했어요. 같은 페이지를 새로고침해 주세요.';
  }
}
void openModel();
canvas.addEventListener('webglcontextlost',(event)=>{event.preventDefault();status.textContent='그래픽 연결이 끊겼어요.';});
canvas.addEventListener('webglcontextrestored',()=>{status.textContent=sphere?'경주시 전역 · 초기 모델':'3D 모델을 불러오는 중';draw();});
