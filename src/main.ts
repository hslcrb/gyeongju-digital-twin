import './style.css';
import {AmbientLight,Color,DirectionalLight,PerspectiveCamera,Scene,Sphere,Vector3,WebGLRenderer,Box3, type Group} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import regionalPlaces from './places.json';
import {createLayerController, strictGlb, type LayerSpec} from './detail-layers';
import {createTerrainWindow} from './terrain-window';
type Place = (typeof regionalPlaces)[number];
declare const __MODEL_REVISION__: string;
declare const __DETAIL_LAYERS__: Record<string, LayerSpec>;
declare const __EXTRA_PLACES__: Place[];
const frontageIds = new Set(['hwangnamgwan-frontage','hwangridan-center']);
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
renderer.localClippingEnabled=true;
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
let regionalModel:Group|undefined;
let visibleDetail:Group|undefined;
let terrainWindow:ReturnType<typeof createTerrainWindow>|undefined;
const initialStatus='경주시 전역 · 초기 모델';
class AccessExpired extends Error {}
async function modelData(asset:string, revision:string): Promise<Group> {
  const url = new URL('./' + asset, document.baseURI);
  if (url.origin !== location.origin) throw new Error('Unexpected model origin');
  url.searchParams.set('v', revision);
  const response = await fetch(url, {credentials:'same-origin', redirect:'manual'});
  if (response.type === 'opaqueredirect' || response.status === 401 || response.status === 403 ||
      response.status >= 300 && response.status < 400) throw new AccessExpired();
  if (!response.ok || response.status === 206 || response.headers.get('content-type')?.includes('text/html')) {
    throw new Error('Unexpected model response');
  }
  const data=await response.arrayBuffer();
  strictGlb(data);
  return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(data,url.href)).scene;
}
const layers = createLayerController(
  spec => modelData(spec.asset, spec.revision),
  state => {
    if (visibleDetail) {
      visibleDetail.visible = false;
      visibleDetail = undefined;
    }
    if (regionalModel) regionalModel.visible = true;
    terrainWindow?.select();
    camera.near=.0008;
    camera.far=300;
    controls.minDistance=.011;
    controls.maxDistance=132;
    if (state.phase === 'regional' && regionalModel) status.textContent = initialStatus;
    if (state.phase === 'loading') status.textContent = '확대 모델을 불러오는 중 · 전역 모델 표시';
    if (state.phase === 'error') {
      status.textContent = state.reason instanceof AccessExpired
        ? '인증이 만료되어 전역 모델만 표시해요. 새로고침해 주세요.'
        : '확대 모델을 읽지 못해 전역 모델만 표시해요. 장소를 눌러 재시도할 수 있어요.';
    }
    if (state.phase === 'ready') {
      visibleDetail=state.model;
      if (!visibleDetail.parent) scene.add(visibleDetail);
      visibleDetail.visible=true;
      if (regionalModel) regionalModel.visible=!state.spec.replacesRegional || !!state.spec.window;
      terrainWindow?.select(state.spec.window);
      if (state.spec.replacesRegional) {
        // Depth precision close to thin road patches improves with a smaller range.
        camera.near=.0025;
        camera.far=22;
        controls.maxDistance=state.spec.range ?? 3.8;
        controls.update();
      }
      if(state.spec.frameDirection){
        // This measured-in-metres frontage needs a closer near plane than the city.
        camera.near=.0002;
        camera.far=.35;
        controls.minDistance=.003;
      }
      if(state.spec.frameAsset){
        const extent=new Box3().setFromObject(visibleDetail).getBoundingSphere(new Sphere());
        const halfV=camera.fov*Math.PI/360;
        const halfH=Math.atan(Math.tan(halfV)*camera.aspect);
        const distance=extent.radius*1.10/Math.sin(Math.min(halfV,halfH));
        controls.target.copy(extent.center);
        camera.position.copy(extent.center).add(new Vector3(...(state.spec.frameDirection ?? [.07,.90,.65])).normalize().multiplyScalar(distance));
        controls.update();
      }
      status.textContent=state.spec.note;
    }
    map.dataset.detail=state.phase === 'ready' ? state.spec.asset : state.phase;
    camera.updateProjectionMatrix();
    draw();
  },
);
function frame(){
  void layers.select();
  const center=sphere?.center??new Vector3(2,0,-3);
  const distance=sphere?.radius??34;
  const fitScale=Math.max(1,.85/camera.aspect);
  controls.target.copy(center);
  camera.position.copy(center).add(new Vector3(.70,1.14,1.48).multiplyScalar(distance*fitScale));
  controls.maxDistance=Math.max(132, camera.position.distanceTo(center)*1.18);
  controls.update();draw();active.hidden=true;
  for(const b of buttons.values())b.removeAttribute('aria-current');
}
function show(p:Place){
  const detail = __DETAIL_LAYERS__[p.id];
  void layers.select(detail);
  const x=p.xy[0]/1000,z=-p.xy[1]/1000,y=p.elevation*2/1000;
  const radius=p.zoom/1000;
  const target=new Vector3(x,y,z);
  controls.target.copy(target);
  camera.position.copy(target).add(new Vector3(.55,.8,1.05).multiplyScalar(radius));
  controls.update();draw();
  active.hidden=false;
  active.textContent=detail?.frameDirection ? p.name : p.name+' · '+p.detail;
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
async function openModel(){
  try{
    regionalModel=await modelData('gyeongju.glb',__MODEL_REVISION__);
    scene.add(regionalModel);
    terrainWindow=createTerrainWindow(regionalModel);
    sphere=new Box3().setFromObject(regionalModel).getBoundingSphere(new Sphere());
    for(const b of buttons.values())b.disabled=false;
    reset.disabled=false;
    frame();
  }catch(reason){
    status.textContent=reason instanceof AccessExpired
      ? '인증이 끝났거나 만료됐어요. 현재 페이지를 새로고침해 주세요.'
      : '3D 모델을 읽지 못했어요. 같은 페이지를 새로고침해 주세요.';
  }
}
void openModel();
canvas.addEventListener('webglcontextlost',(event)=>{event.preventDefault();status.textContent='그래픽 연결이 끊겼어요.';});
canvas.addEventListener('webglcontextrestored',()=>{if(sphere) frame(); else status.textContent='3D 모델을 불러오는 중';draw();});
