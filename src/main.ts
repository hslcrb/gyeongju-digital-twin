import './style.css';
import {AmbientLight,Color,DirectionalLight,Group,PerspectiveCamera,Scene,Sphere,Vector3,WebGLRenderer,Box3} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import regionalPlaces from './places.json';
import terrainJoins from './world-ground.json';
import {strictGlb} from './detail-layers';
import {createDrakenScene} from './draken-scene';
import type {CircuitSource} from './draken-ride';
import {applyWorldComposition,createContinuousWorld,makeTerrainJoin,presentationFor,type WorldLayer,type Rect} from './continuous-world';
type Place = (typeof regionalPlaces)[number];
declare const __MODEL_REVISION__: string;
declare const __DETAIL_LAYERS__: Record<string, WorldLayer>;
declare const __EXTRA_PLACES__: (Place & {modelNode?:string})[];
declare const __BACKGROUND_LAYERS__:WorldLayer[];
declare const __SHOP_CUTS__:Rect[];
declare const __DRAKEN_RIDE__:{routeRevision:string;revision:string;ktx?:{power:string;coach:string}}|null;
const frontageIds = new Set(['hwangnamgwan-frontage','hwangridan-center',...__EXTRA_PLACES__.filter(p=>p.modelNode).map(p=>p.id)]);
const places: Place[] = regionalPlaces.flatMap(place => place.id === 'hwangridan'
  ? [place, ...__EXTRA_PLACES__.filter(detail => frontageIds.has(detail.id))]
  : [place]);
places.push(...__EXTRA_PLACES__.filter(place => !frontageIds.has(place.id)));

const canvas=document.querySelector<HTMLCanvasElement>('#scene')!;
const map=document.querySelector<HTMLElement>('#map')!;
const menu=document.querySelector<HTMLElement>('#places')!;
const status=document.querySelector<HTMLElement>('#status')!;
const active=document.querySelector<HTMLElement>('#active')!;
const reset=document.querySelector<HTMLButtonElement>('#reset')!;
const buttons=new Map<string,HTMLButtonElement>();
// Same-origin Blender GLBs. Details load only after selection; rendering is demand-driven.
const scene=new Scene();
const cityRoot=new Group();
cityRoot.name='Gyeongju continuous coordinate scene';
scene.add(cityRoot);
scene.background=new Color(0x182b31);
scene.add(new AmbientLight(0xecf3ff,1.55));
const sun=new DirectionalLight(0xfff4d5,2.0);sun.position.set(-28,50,24);scene.add(sun);
const camera=new PerspectiveCamera(42,1,.0008,300);
let renderer:WebGLRenderer;
try{renderer=new WebGLRenderer({canvas,antialias:true,powerPreference:'low-power',logarithmicDepthBuffer:true});}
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
const initialStatus='경주시 전역 · 한 장면';
const mounted=new Map<string,Group>();
const failures=new Map<string,unknown>();
const queue=[...new Map([...Object.values(__DETAIL_LAYERS__),...__BACKGROUND_LAYERS__].map(spec=>[spec.asset,spec])).values()]
  .sort((a,b)=>a.priority-b.priority);
let selected:Place|undefined;
let selectionVersion=0;

class AccessExpired extends Error {}
async function modelResponse(asset:string, revision:string) {
  const url = new URL('./' + asset, document.baseURI);
  if (url.origin !== location.origin) throw new Error('Unexpected model origin');
  url.searchParams.set('v', revision);
  const response = await fetch(url, {credentials:'same-origin', redirect:'manual'});
  if (response.type === 'opaqueredirect' || response.status === 401 || response.status === 403 ||
      response.status >= 300 && response.status < 400) throw new AccessExpired();
  if (!response.ok || response.status === 206 || response.headers.get('content-type')?.includes('text/html')) {
    throw new Error('Unexpected model response');
  }
  return {response,url};
}
async function modelData(asset:string,revision:string):Promise<Group>{
  const {response,url}=await modelResponse(asset,revision);
  const data=await response.arrayBuffer();
  strictGlb(data);
  return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(data,url.href)).scene;
}
const world=createContinuousWorld(cityRoot,
  spec=>modelData(spec.asset,spec.revision),
  (spec,model,error)=>{
    if(model){
      const join=terrainJoins.find(item=>item.asset===spec.asset);
      if(join)cityRoot.add(makeTerrainJoin(join));
      mounted.set(spec.asset,model);
      failures.delete(spec.asset);
      applyWorldComposition(mounted,__SHOP_CUTS__);
    }else failures.set(spec.asset,error);
    map.dataset.worldLayers=[...mounted.keys()].sort().join(' ');
    map.dataset.worldFailures=[...failures.keys()].sort().join(' ');
    draw();
  });
function setCamera(center:Vector3,direction:Vector3,distance:number,fov=42){
  camera.fov=fov;
  camera.near = Math.max(.00020, Math.min(.012,distance*.025));
  camera.far=300;
  camera.updateProjectionMatrix();
  controls.target.copy(center);
  if(direction.lengthSq()===0)direction.set(.55,.80,1.05);
  camera.position.copy(center).add(direction.normalize().multiplyScalar(distance));
  controls.update();
  draw();
}
function frame(){
  ++selectionVersion;
  ride?.select(false);
  selected=undefined;
  map.dataset.detail='regional';
  if(sphere)status.textContent=initialStatus;
  if(failures.size)for(const spec of __BACKGROUND_LAYERS__)if(failures.has(spec.asset))void world.ensure(spec);
  const center=sphere?.center??new Vector3(2,0,-3);
  const distance=sphere?.radius??34;
  const fitScale=Math.max(1,.85/camera.aspect);
  const dir=new Vector3(.70,1.14,1.48);
  controls.minDistance=.0025;
  controls.maxDistance=Math.max(132, distance*fitScale*dir.length()*1.18);
  setCamera(center,dir,distance*fitScale*dir.length());
  active.hidden=true;
  for(const b of buttons.values())b.removeAttribute('aria-current');
}
function show(p:Place){
  selected=p;
  ride?.select(p.id==='draken-station');
  const token=++selectionVersion;
  const spec=__DETAIL_LAYERS__[p.id];
  const preferred=spec?.frameDirection??[.55,.80,1.05];
  const view=()=>{
    const model=spec?world.get(spec):undefined;
    const center=new Vector3(p.xy[0]/1000,p.elevation*2/1000,-p.xy[1]/1000);
    if(spec?.frameNode){
      // Keep the eye inside Poseok-ro's street section, not across it in the next building.
      // Metadata xy lies on the façade edge, unlike the origin used for whole buildings.
      center.y+=.0019;
      setCamera(center,new Vector3(preferred[0],.18,preferred[2]),.0084,62);
    }else if(spec?.frameAsset&&model){
      const subject=spec.frameNode?model.getObjectByName(spec.frameNode)??model:model;
      const extent=new Box3().setFromObject(subject).getBoundingSphere(new Sphere());
      const pose=presentationFor({center:extent.center,radius:extent.radius,direction:preferred},camera.fov,camera.aspect);
      setCamera(pose.center,new Vector3(...pose.direction),pose.distance);
    }else{
      const radius=p.zoom/1000;
      setCamera(center,new Vector3(...preferred),Math.max(.012,radius*1.52));
    }
  };
  view();
  active.hidden=false;
  active.textContent=spec?.frameDirection?p.name:p.name+' · '+p.detail;
  for(const [id,b] of buttons){if(id===p.id)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current');}
  if(!spec){
    status.textContent=p.detail;
    map.dataset.detail='regional';
    return;
  }
  const annotate=()=>{
    if(token!==selectionVersion||selected!==p)return;
    const model=world.get(spec);
    map.dataset.detail=model?spec.asset:failures.has(spec.asset)?'error':'loading';
    status.textContent=model?spec.note:failures.get(spec.asset) instanceof AccessExpired
      ?'인증이 만료되어 이 장소의 상세 모델을 읽지 못했어요. 현재 장면은 그대로예요.'
      :'상세 모델을 불러오는 중이에요. 현재 장면은 그대로예요.';
  };
  annotate();
  if(!world.get(spec))void world.ensure(spec).then(model=>{
    if(token!==selectionVersion||selected!==p)return;
    annotate();
    if(model&&spec.frameAsset)view();
    else if(!model&&!(failures.get(spec.asset) instanceof AccessExpired))
      status.textContent='상세 모델을 읽지 못했어요. 장소를 눌러 재시도할 수 있어요.';
  });
}
const ride=__DRAKEN_RIDE__?createDrakenScene({
  root:cityRoot,camera,panel:document.querySelector<HTMLElement>('#draken-ride')!,draw,
  freeCamera:free=>{controls.enabled=free;},
  returnCamera:()=>{if(selected)show(selected);else frame();},
  ktxAvailable:!!__DRAKEN_RIDE__.ktx,
  loadRoute:async()=>{
    const cfg=__DRAKEN_RIDE__!;
    const park=__DETAIL_LAYERS__['draken-station'];
    if(!park||!await world.ensure(park))throw Error('Draken rails unavailable');
    const {response}=await modelResponse('draken-track.json',cfg.routeRevision);
    return response.json() as Promise<CircuitSource>;
  },
  loadStock:async id=>{
    const cfg=__DRAKEN_RIDE__!;
    if(id==='mugunghwa')return [await modelData('draken-mugunghwaho.glb',cfg.revision)];
    if(!cfg.ktx)throw Error('KTX-Sancheon stock unavailable');
    return Promise.all([modelData('ktx-sancheon-power.glb',cfg.ktx.power),
      modelData('ktx-sancheon-coach.glb',cfg.ktx.coach)]);
  },
}):null;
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
async function openModel(){
  try{
    const regionalModel=await modelData('gyeongju.glb',__MODEL_REVISION__);
    cityRoot.add(regionalModel);
    mounted.set('gyeongju.glb',regionalModel);
    map.dataset.worldLayers='gyeongju.glb';
    sphere=new Box3().setFromObject(regionalModel).getBoundingSphere(new Sphere());
    for(const b of buttons.values())b.disabled=false;
    reset.disabled=false;
    frame();
    // Start the whole city after the first visible frame, not only on place clicks.
    requestAnimationFrame(()=>requestAnimationFrame(()=>{
      let i=0;
      async function stream(){
        for(let item=queue[i++];item;item=queue[i++])await world.ensure(item);
      }
      void Promise.all([stream(),stream()]).then(()=>{map.dataset.worldStream='settled';});
    }));
  }catch(reason){
    status.textContent=reason instanceof AccessExpired
      ? '인증이 끝났거나 만료됐어요. 현재 페이지를 새로고침해 주세요.'
      : '3D 모델을 읽지 못했어요. 같은 페이지를 새로고침해 주세요.';
  }
}
void openModel();
canvas.addEventListener('webglcontextlost',(event)=>{event.preventDefault();status.textContent='그래픽 연결이 끊겼어요.';});
canvas.addEventListener('webglcontextrestored',()=>{if(sphere) frame(); else status.textContent='3D 모델을 불러오는 중';draw();});
