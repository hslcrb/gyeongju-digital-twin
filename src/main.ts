import {syncGampoCentralEdge,type GampoCentralEdgeProof} from './gampo-central-edge';
import {installExpresswayAsphalt} from './expressway-furniture-materials';
import {createWalkSurfaces} from './walk-surfaces';
import {createWalkGrass} from './walk-grass';
import {worldStreamOrder} from './world-stream-priority';
import {createLocalWorldQueue,localWorldAnchor,localWorldMode,localWorldStreamOrder,localWorldWindowKey} from './local-world-stream';
import {DONG_TOLL_ASSET,type DongTollProof} from './dong-toll-approach';
import {setNogokRailReplacement,type NogokProof} from './nogok-rail-ownership';
import {createMobileMotionResolution} from './mobile-motion-resolution';
import {createSpatialAA,requestedSpatialAA} from './spatial-aa';
import {createViewerPerfObserver} from './viewer-perf-observer';
import {syncTaggedRoadFeatures,TAGGED_ROAD_FEATURE_ASSET,TAGGED_ROAD_CONTEXT} from './tagged-road-features';
import {CENTRAL_MARKET_ASSET,createCentralMarketLighting} from './central-market-lighting';
import {syncBirdparkRoadOwnership} from './birdpark-road-transition';
import {decodeRoadPlantingMask} from './road-planting-mask';
import {batchStaticWorldMeshRepeats} from './static-world-batches';
import {createPairedModelLod} from './paired-model-lod';
import {createTohamWoodyLod} from './toham-woody-lod';
import tohamWoodyForestFootprints from './toham-woody-forest-footprints.json';
import {createBukcheonFlowerLod} from './bukcheon-flower-lod';
import {createDanseokHillLod} from './danseok-hill-lod';
import danseokHillForestFootprints from './danseok-hill-forest-footprints.json';
import wonseongMoundFootprint from '../data/wonseong-forest-footprint.json';
import sportsRoofFootprint from '../data/sports-center-forest-footprint.json';
import {createBomunNorthCanopyLod} from './bomun-north-canopy-lod';
import bomunNorthForestFootprints from './bomun-north-forest-footprints.json';
import {createGwanseongPineLod} from './gwanseong-pine-lod';
import gwanseongForestFootprints from './gwanseong-forest-footprints.json';
import {createBomunWoodlandTreeLod} from './bomun-woodland-tree-lod';
import bomunWoodlandForest from './bomun-woodland-forest-footprints.json';
import {createSamneungPineLod} from './samneung-pine-lod';
import samneungForestFootprints from './samneung-forest-footprints.json';
import {JEONCHON_COAST,JEONCHON_GROVE,syncJeonchonPines} from './jeonchon-readiness';
import jeonchonPolygons from './jeonchon-pine-grove-footprints.json';
import {createSeocheonPlantLod} from './seocheon-plant-lod';
import {createHwangseongParkLod} from './hwangseong-park-lod';
import hwangseongParkWoodland from './hwangseong-park-forest-footprints.json';
import {createOreungPineLod} from './oreung-pine-lod';
import oreungForestFootprints from './oreung-forest-footprints.json';
import {createBoundaryVisibility,type BoundaryStatus} from './admin-boundary-data';
// Keep the boundary source in the application's current version, not a later CDN request.
import {createAdminBoundary} from './admin-boundary';
import {createEastSea} from './east-sea';
import {BOMUN_WATER_ASSET,createBomunWater} from './bomun-water';
import {exactCivicRoadsReady} from './civic-road-readiness';
import {updateJjondeugiSignOwnership} from './jjondeugi-sign-ownership';
import './style.css';
import {retainStaticGLBTransforms} from './static-glb-transforms';
import {prepareLayeredProxyExclusion,type ProxyFaceSpec} from './proxy-triangles';
import './free-flight.css';
import {createFlightTerrain} from './flight-terrain';
import {createFlightSolids} from './flight-solids';
import {createFreeFlight} from './free-flight';
import './gyeongju-forest-menu.css';
import {AmbientLight,Color,DirectionalLight,Group,PerspectiveCamera,Scene,Sphere,Vector3,WebGLRenderer,Box3,SpotLight,PCFShadowMap,Mesh,FogExp2} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import regionalPlaces from './places.json';
import mountains from './gyeongju-mountains.json';
import terrainJoins from './world-ground.json';
import {strictGlb} from './detail-layers';
import {createStreetSky} from './street-sky';
import {dateInKorea,koreanMinutes,naturalFrame,startOfKoreanDay,sunsetInGyeongju} from './street-astronomy';
import {dressStreetfront,setStreetDampness} from './street-material';
import {chooseWeatherPreset,sampleForecast,readForecast} from './street-weather';
import {nightWeatherOptics} from './night-weather-optics';
import {createNightExteriors} from './night-exteriors';
import {createDrakenScene} from './draken-scene';
import type {CircuitSource} from './draken-ride';
import {applyWorldComposition,bomunPavilion,nawonClearing,muyeolSteleClearing,createContinuousWorld,detailCameraNear,makeTerrainJoin,presentationFor,type WorldLayer,type Rect} from './continuous-world';
type Place = (typeof regionalPlaces)[number] & {eyeOffsetMetres?:[number,number,number];modelNode?:string;frameFovDegrees?:number;minHorizontalFovDegrees?:number;frameNearMetres?:number; facadeFrame?:[widthMetres:number,heightMetres:number,distanceMetres:number]};
declare const __MODEL_REVISION__: string;
declare const __DETAIL_LAYERS__: Record<string, WorldLayer>;
declare const __EXTRA_PLACES__: Place[];
declare const __ROAD_GROUND_EDGE_HASHES__:Record<string,string>|null;
declare const __EXPRESSWAY_FURNITURE__:Record<string,string>|null;
declare const __DONG_TOLL_PROOF__:DongTollProof|null;
declare const __NOGOK_PROOF__:NogokProof|null;
import {POSEOK1068_PAVING, POSEOK_MAIN_SIDEWALK, syncPoseok1068Paving, type Poseok1068Proof} from './poseok1068-paving';
declare const __POSEOK1068_PROOF__:Poseok1068Proof|null;
declare const __POSEOK_MAIN_SIDEWALK_PROOF__:Poseok1068Proof|null;
declare const __GAMPO_CENTRAL_EDGE_PROOF__:GampoCentralEdgeProof|null;
declare const __BIRDPARK_ROAD_PROOF__:Parameters<typeof syncBirdparkRoadOwnership>[0];
declare const __ROAD_PLANTING_MASK_REV__:string;
declare const __BACKGROUND_LAYERS__:WorldLayer[];
declare const __SHOP_CUTS__:Rect[];
declare const __CITY_PROXY_OWNERS__:Record<string,ProxyFaceSpec>;
declare const __GAMPO_PROXY_OWNERS__:Record<string,ProxyFaceSpec>;
declare const __CHEONBUK_ROAD_HOSTS__:Record<string,string>;
declare const __DRAKEN_RIDE__:{routeRevision:string;revision:string;ktx?:{power:string;coach:string}}|null;
const frontageIds = new Set(['hwangnamgwan-frontage','hwangridan-center',...__EXTRA_PLACES__.filter(p=>p.modelNode&&p.group.startsWith("황리단길")).map(p=>p.id)]);
const replacements = new Map(__EXTRA_PLACES__.map(place=>[place.id,place]));
const regionalIds = new Set(regionalPlaces.map(place=>place.id));
const places: Place[] = regionalPlaces.flatMap(place => place.id === 'hwangridan'
  ? [place, ...__EXTRA_PLACES__.filter(detail => frontageIds.has(detail.id))]
  : [replacements.has(place.id)?{...replacements.get(place.id)!,group:place.group}:place]);
places.push(...__EXTRA_PLACES__.filter(place => !frontageIds.has(place.id)&&!regionalIds.has(place.id)));
const mountainPlaces:Place[]=mountains.places.map(({osmElevation,...p})=>({...p,zoom:300}));
const ridgeShortcuts=['토함산','금오봉','고위봉','단석산','구미산','무장산','삼태봉','소금강산','낭산'];
places.push(...ridgeShortcuts.flatMap(name=>mountainPlaces.find(p=>p.name===name)??[]));

let forest:Awaited<ReturnType<typeof import('./gyeongju-forest').createGyeongjuForest>>|undefined;
const canvas=document.querySelector<HTMLCanvasElement>('#scene')!;
const map=document.querySelector<HTMLElement>('#map')!;
const menu=document.querySelector<HTMLElement>('#places')!;
const layout=document.querySelector<HTMLElement>('#layout')!;
const quietView=document.querySelector<HTMLButtonElement>('#quiet-view')!;
function setQuietView(on:boolean){
  layout.toggleAttribute('data-quiet-view',on);
  quietView.setAttribute('aria-pressed',String(on));
  quietView.setAttribute('aria-label',on?'장소와 안내 다시 보기':'장면만 보기');
  quietView.title=on?'장소와 안내 다시 보기 (I)':'장면만 보기 (I)';
}
const toggleQuietView=()=>setQuietView(!layout.hasAttribute('data-quiet-view'));
quietView.addEventListener('click',toggleQuietView);
document.addEventListener('keydown',event=>{
  if(event.defaultPrevented||event.isComposing||event.repeat||event.altKey||event.ctrlKey||event.metaKey||event.shiftKey||event.key.toLowerCase()!=='i')return;
  if(event.target instanceof Element&&event.target.closest('input,select,textarea,[contenteditable]:not([contenteditable="false"])'))return;
  event.preventDefault();
  const focusWouldHide=event.target instanceof Element&&!!event.target.closest('#panel');
  toggleQuietView();
  if(focusWouldHide&&layout.hasAttribute('data-quiet-view'))canvas.focus({preventScroll:true});
});

const status=document.querySelector<HTMLElement>('#status')!;
const active=document.querySelector<HTMLElement>('#active')!;
const reset=document.querySelector<HTMLButtonElement>('#reset')!;
const boundaryToggle=document.querySelector<HTMLButtonElement>('#boundary-toggle')!;
const boundaryLegend=document.querySelector<HTMLElement>('#boundary-legend')!;
const buttons=new Map<string,HTMLButtonElement>();
const lightSwitch=document.querySelector<HTMLButtonElement>('#street-light')!;
const lightStatus=document.querySelector<HTMLElement>('#street-light-status')!;
const lookUp=document.querySelector<HTMLButtonElement>('#street-look-up')!;
const magic=document.querySelector<HTMLButtonElement>('#street-magic')!;
const nowButton=document.querySelector<HTMLButtonElement>('#street-now')!;
const dateInput=document.querySelector<HTMLInputElement>('#street-date')!;
const minuteInput=document.querySelector<HTMLInputElement>('#street-minute')!;
const entry=new URLSearchParams(location.search);
// Optional direct scene links can start without the navigator, without replacing the canvas.
if(entry.get('quiet')==='1')setQuietView(true);
let calendarDay=startOfKoreanDay(entry.get('date')??dateInKorea(Date.now()));
if(!Number.isFinite(calendarDay))calendarDay=startOfKoreanDay(dateInKorea(Date.now()));
let liveClock=!entry.has('date')&&!entry.has('light');
let naturalTime=liveClock?Date.now():calendarDay+(entry.get('light')==='night'?1320:870)*60000;
let forecast:Awaited<ReturnType<typeof readForecast>>;
let weatherInFlight=false;
let night=false;
const timeLabel=(minute:number)=>String(Math.floor(minute/60)).padStart(2,'0')+':'+String(minute%60).padStart(2,'0');
// Same-origin Blender GLBs. Details load only after selection; rendering is demand-driven.
const scene=new Scene();
const skyFog=new FogExp2(0xa0afbc,.019);
scene.fog=skyFog;
const cityRoot=new Group();
cityRoot.name='Gyeongju continuous coordinate scene';
scene.add(cityRoot);
const exteriorNight=createNightExteriors();
const updateCentralMarketLighting=createCentralMarketLighting(cityRoot);
const ambient=new AmbientLight(0xecf3ff,1.55);
scene.add(ambient);
const sun=new DirectionalLight(0xfff4d5,2.0);
const lamp=new SpotLight(0xffc483, .00185, .035, .78, .55, 2);
lamp.visible=false;
scene.add(sun,sun.target,lamp,lamp.target);
const camera=new PerspectiveCamera(42,1,.0008,300);
const sky=createStreetSky(camera,draw);
scene.add(sky.group);
sun.shadow.mapSize.set(1024,1024);
sun.shadow.camera.left=sun.shadow.camera.bottom=-.022;
sun.shadow.camera.right=sun.shadow.camera.top=.022;
sun.shadow.camera.near=.001;
sun.shadow.camera.far=.12;
sun.shadow.bias=-.000075;
sun.shadow.normalBias=.00015;
lamp.shadow.mapSize.set(512,512);
lamp.shadow.camera.near=.0004;
lamp.shadow.camera.far=.035;
lamp.shadow.bias=-.00009;
lamp.shadow.normalBias=.00012;
let renderer:WebGLRenderer;
try{renderer=new WebGLRenderer({canvas,antialias:true,powerPreference:'low-power',logarithmicDepthBuffer:true});}
catch{
  canvas.hidden=true;
  status.textContent='이 브라우저에서는 WebGL 2로 3D 장면을 열 수 없어요.';
  reset.disabled=true;
  throw new Error('WebGL 2 unavailable');
}

const spatialAA=createSpatialAA(renderer,requestedSpatialAA(location.search));
const coarsePointer=matchMedia('(pointer: coarse)');
const streamHints=navigator as Navigator&{deviceMemory?:number;connection?:{saveData?:boolean}};
const useLocalWorld=localWorldMode({memory:streamHints.deviceMemory,cores:navigator.hardwareConcurrency,
  coarse:coarsePointer.matches,saveData:streamHints.connection?.saveData,override:entry.get('stream')});
map.dataset.streamMode=useLocalWorld?'local':'full';
const renderResolution=createMobileMotionResolution(renderer,{coarse:()=>coarsePointer.matches,
  deviceRatio:()=>window.devicePixelRatio,draw,constrained:useLocalWorld});
coarsePointer.addEventListener('change',draw);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=PCFShadowMap;
renderer.shadowMap.autoUpdate=false;
const controls=new OrbitControls(camera,canvas);
controls.minDistance=.011;
controls.maxDistance=132;
controls.maxPolarAngle=Math.PI*.49;
controls.listenToKeyEvents(canvas);
const flightTerrain=createFlightTerrain(),flightSolids=createFlightSolids();
const walkSurfaces=createWalkSurfaces(flightTerrain.surfaceHeight);
const walkGrass=createWalkGrass(cityRoot,draw);
walkGrass.setSurface((x,z)=>{
  const t=walkSurfaces.sample(x,z);
  return t&&!t.blocked&&t.grass?t.height:undefined;
});
const flight=createFreeFlight({
  camera,canvas,map,terrain:flightTerrain,solids:flightSolids,draw,
  button:document.querySelector<HTMLButtonElement>('#flight-toggle')!,
  hint:document.querySelector<HTMLElement>('#hint')!,
  walk:{button:document.querySelector<HTMLButtonElement>('#walk-toggle')!,
    pad:document.querySelector<HTMLElement>('#motion-pad')!,support:walkSurfaces.sample,
    origin:()=>new Vector3(controls.target.x,Math.max(camera.position.y,controls.target.y+.004),controls.target.z),
    step:walkGrass.step,clear:walkGrass.clear},

  orbit:enabled=>{
    controls.enabled=enabled;
    if(enabled){
      const heading=camera.getWorldDirection(new Vector3());
      controls.maxPolarAngle=Math.PI*.999;
      controls.target.copy(camera.position).addScaledVector(heading,.05);
      controls.update();
    }
  },
});
const eastSea=createEastSea(),bomunWater=createBomunWater();
const seaAssets=new Set(['gyeongju.glb','gampo.glb','gampo-nature-coast.glb','munmu-daewangam.glb','gampo-yonggul-exterior-city.glb','songdaemal-rock-shore.glb']);
const oreungPines=createOreungPineLod();
const bomunNorthCanopy=createBomunNorthCanopyLod();
const gwanseongPines=createGwanseongPineLod();
const bukcheonFlowers=createBukcheonFlowerLod();
const danseokHill=createDanseokHillLod();
const tohamWoody=createTohamWoodyLod();
const danseokShadowReceivers=new Map<Mesh,boolean>();
const samneungPines=createSamneungPineLod();
const hwangseongPark=createHwangseongParkLod();
const bomunWoodland=createBomunWoodlandTreeLod();
const seocheonPlants=createSeocheonPlantLod();
const reducedSeaMotion=matchMedia('(prefers-reduced-motion: reduce)');
reducedSeaMotion.addEventListener('change',draw);
document.addEventListener('visibilitychange',draw);
let pending=0;
let regionalMounted=false;
const reportViewerDraw=createViewerPerfObserver();
const eastGarden=createPairedModelLod(name=>{
  if(name.startsWith('GardenFar_'))return ['Far',name.slice('GardenFar_'.length)];
  if(name.startsWith('초화묶음_'))return ['Near',name.slice('초화묶음_'.length)];
},()=>({near:.056,variation:34,band:.010,far:.65}));
function draw(){
  if(pending)return;
  pending=requestAnimationFrame((now)=>{pending=0;
      checkLocalWorld();
      const pixelMode=renderResolution.frame(camera,now);
      if(map.dataset.renderPixels!==pixelMode)map.dataset.renderPixels=pixelMode;
      sky.update(renderer.getPixelRatio());forest?.update(camera);
      if(forest){
        const detail=[forest.stats.far,forest.stats.mid,forest.stats.near].join('/');
        if(map.dataset.forestTrees!==detail)map.dataset.forestTrees=detail;
        map.dataset.forestUnderstory=String(forest.stats.under);
        const gpu=String(forest.batchStats.allocated);
        if(map.dataset.forestGPUAllocations!==gpu)map.dataset.forestGPUAllocations=gpu;
      }
      camera.updateMatrixWorld();
      const grassMoving=!document.hidden&&walkGrass.frame(now);
      const seaMoving=eastSea.frame(now,camera,document.hidden,reducedSeaMotion.matches);
      const lakeMoving=bomunWater.frame(now,camera,document.hidden,reducedSeaMotion.matches);
      if(map.dataset.bomunWaterMotion!==(lakeMoving?'moving':'still'))map.dataset.bomunWaterMotion=lakeMoving?'moving':'still';
      if(map.dataset.seaWaves!==(seaMoving?'moving':'still'))map.dataset.seaWaves=seaMoving?'moving':'still';
      const flowers=eastGarden.update(camera);
      if(flowers){
        map.dataset.flowerBatches=String(flowers[0]);
        map.dataset.flowerSilhouettes=String(flowers[1]);
      }
      const woody=tohamWoody.update(camera);
      if(woody){
        const key=woody.join('/');
        if(map.dataset.tohamWoodyLayers!==key)map.dataset.tohamWoodyLayers=key;
      }
      const hill=danseokHill.update(camera);
      if(hill){
        const key=hill.join('/');
        if(map.dataset.danseokHillTrees!==key)map.dataset.danseokHillTrees=key;
        if(selected?.id.startsWith('danseok-hill-'))renderer.shadowMap.needsUpdate=true;
      }
      const bukcheon=bukcheonFlowers.update(camera);
      if(bukcheon){
        const key=bukcheon.join('/');
        if(map.dataset.bukcheonFlowers!==key)map.dataset.bukcheonFlowers=key;
      }
      const gwanseong=gwanseongPines.update(camera);
      if(gwanseong){
        const key=gwanseong.join('/');
        if(map.dataset.gwanseongPines!==key)map.dataset.gwanseongPines=key;
      }
      const bomunNorth=bomunNorthCanopy.update(camera);
      if(bomunNorth){
        const key=bomunNorth.join('/');
        if(map.dataset.bomunNorthCanopy!==key)map.dataset.bomunNorthCanopy=key;
      }
      const oreung=oreungPines.update(camera);
      if(oreung){
        const key=oreung.join('/');
        if(map.dataset.oreungPines!==key)map.dataset.oreungPines=key;
      }
      const parkCanopy=hwangseongPark.update(camera);
      if(parkCanopy){
        const key=parkCanopy.join('/');
        if(map.dataset.hwangseongCanopy!==key)map.dataset.hwangseongCanopy=key;
      }
      const bankPlants=seocheonPlants.update(camera);
      if(bankPlants){
        const key=bankPlants.join('/');
        if(map.dataset.seocheonPlants!==key)map.dataset.seocheonPlants=key;
      }
      const samneung=samneungPines.update(camera);
      if(samneung){
        const key=samneung.join('/');
        if(map.dataset.samneungPines!==key)map.dataset.samneungPines=key;
      }
      const lakeside=bomunWoodland.update(camera);
      if(lakeside){
        const key=lakeside.join('/');
        if(map.dataset.bomunWoodlandPines!==key)map.dataset.bomunWoodlandPines=key;
      }
      const aaMode=spatialAA.render(scene,camera);
      reportViewerDraw(regionalMounted);
      if(map.dataset.antialias!==aaMode)map.dataset.antialias=aaMode;
      if(seaMoving||lakeMoving||grassMoving)draw();});
}
function fit(){
  const w=map.clientWidth,h=map.clientHeight;
  if(!w||!h)return;
  camera.aspect=w/h;
  if(!flight.active&&selected?.facadeFrame)camera.fov=streetFov(selected.facadeFrame[0],selected.facadeFrame[2]);
  if(!flight.active&&selected?.minHorizontalFovDegrees)camera.fov=authoredFov(selected);
  flight.fitProjection();
  renderResolution.sync();
  renderer.setSize(w,h,false);
  draw();
}
new ResizeObserver(fit).observe(map);
controls.addEventListener('change',draw);
let sphere:Sphere|undefined;
const initialStatus='경주시 전역 · 한 장면';
const mounted=new Map<string,Group>();
const roadGroundEdgeAsset='road-ground-edges.glb';
function syncRoadGroundEdges(){
  const layer=mounted.get(roadGroundEdgeAsset);
  if(!layer)return;
  layer.visible=!!__ROAD_GROUND_EDGE_HASHES__&&Object.entries(__ROAD_GROUND_EDGE_HASHES__).every(
    ([name,sha])=>mounted.get(name)?.userData.verifiedRoadGroundEdgeSHA===sha&&
      (name===roadGroundEdgeAsset||mounted.get(name)?.visible===true));
  map.dataset.roadGroundEdges=layer.visible?"verified":"waiting";
}
const verifiedRoadFurniture=()=>!!__EXPRESSWAY_FURNITURE__&&Object.entries(__EXPRESSWAY_FURNITURE__).every(
  ([asset,sha])=>mounted.get(asset)?.userData.expresswayFurnitureSha===sha);

const failures=new Map<string,unknown>();
const streamLayers=[...Object.values(__DETAIL_LAYERS__),...__BACKGROUND_LAYERS__];
let localStream:ReturnType<typeof createLocalWorldQueue<WorldLayer>>|undefined;
let localWindow='';
function checkLocalWorld(){
  if(!localStream)return;
  const e=camera.position,t=controls.target;
  const anchor=localWorldAnchor([e.x,e.y,e.z],[t.x,t.y,t.z],flight.active,selected);
  const key=localWorldWindowKey(anchor);
  if(key===localWindow)return;
  localWindow=key;
  localStream.update(anchor?localWorldStreamOrder(streamLayers,__DETAIL_LAYERS__,places,anchor):[]);
}
let selected:Place|undefined;
let selectionVersion=0;
type AdminLayer=ReturnType<typeof createAdminBoundary>;
let adminLayer:AdminLayer|undefined,adminReframe=0;
function reportAdministrative(state:BoundaryStatus){
  const on=state==='loading'||state==='ready';
  map.dataset.administrative=state;
  boundaryToggle.setAttribute('aria-pressed',String(on));
  boundaryLegend.hidden=state==='off';
  boundaryLegend.textContent=state==='ready'
    ? '흰 점선: 경주시 외곽 · 하늘색 실선: 읍·면·동 '+adminLayer!.unitCount+'곳의 경계'
    : state==='loading'?'행정 경계를 불러오는 중…'
    : state==='error'?'경계를 불러오지 못했습니다. 다시 눌러 시도하세요.':'';
}
const administrative=createBoundaryVisibility(async()=>{
  const admin=createAdminBoundary(flightTerrain.height);
  adminLayer=admin;cityRoot.add(admin.root);
  map.dataset.administrativeUnits=String(admin.unitCount);
  map.dataset.administrativeRings=String(admin.cityCount);
  return admin;
},(layer,on)=>{layer.root.visible=on;if(on)redrapeAdministrative();draw();},reportAdministrative);
function redrapeAdministrative(){
  if(adminReframe||!adminLayer?.root.visible)return;
  adminReframe=requestAnimationFrame(()=>{adminReframe=0;if(adminLayer?.root.visible){adminLayer.rebuild();draw();}});
}
boundaryToggle.addEventListener('click',()=>void administrative.show(!administrative.requested));
reportAdministrative('off');

// Preserve the authored eye and avoid backing through other geometry on phones.
function authoredFov(p:Place){
  const base=p.frameFovDegrees??51;
  const horizontal=p.minHorizontalFovDegrees;
  if(!horizontal)return base;
  const vertical=2*Math.atan(Math.tan(horizontal*Math.PI/360)/camera.aspect)*180/Math.PI;
  return Math.max(base,Math.min(108,vertical));
}
function streetFov(width:number,distance:number){
  return Math.min(92, Math.max(56,2*Math.atan(width*.60/(Math.max(.5,camera.aspect)*distance))*180/Math.PI));
}
function setIllumination(){
  const temple=selected?.id.startsWith('bulguksa')&&!!__DETAIL_LAYERS__[selected.id];
  const toll=selected?.id.endsWith('toll')&&!!__DETAIL_LAYERS__[selected.id];
  const culturalSite=selected&&__DETAIL_LAYERS__[selected.id]&&
    (selected.id==='hwangnyong-history-center'||selected.id==='solgeo-museum'||selected.id==='tongiljeon');
  const hill=selected?.id.startsWith('danseok-hill-')&&mounted.has('danseok-hill-wood-edge.glb');
  const local=(hill||culturalSite||toll||selected?.modelNode||selected?.id==='poseok-cheomseong-crossing'||selected?.id==='poseok-paving'||temple)?selected:undefined;
  const center=local?new Vector3(local.xy[0]/1000,local.elevation*2/1000,-local.xy[1]/1000):new Vector3(0,0,0);
  if(temple&&selected?.id==='bulguksa')center.add(new Vector3(-.010,.018,-.089));
  const shadowWidth=hill?(selected?.id.endsWith('needle') ? .042 : .130):temple?.130:culturalSite?.073:toll?.076:.022;
  const shadowDistance=hill ? .39 : temple?.34:culturalSite?.205:toll?.23:.12;
  if(sun.shadow.camera.right!==shadowWidth){
    sun.shadow.camera.left=sun.shadow.camera.bottom=-shadowWidth;
    sun.shadow.camera.right=sun.shadow.camera.top=shadowWidth;
    sun.shadow.camera.far=shadowDistance;sun.shadow.camera.updateProjectionMatrix();
  }
  const astro=naturalFrame(naturalTime);
  night=astro.altitude < -4.5;
  const warm=astro.warmth;
  const degree=astro.altitude;
  updateCentralMarketLighting(selected?.id,mounted.has(CENTRAL_MARKET_ASSET),degree);
  const magicHour=degree >= -7 && degree <= 11 ? (astro.direction[0]>0?'해뜰녘':'매직아워') : '';
  const weather=sampleForecast(forecast,naturalTime);
  const preset=chooseWeatherPreset(naturalTime,astro.altitude,weather);
  const optics=nightWeatherOptics(weather,astro.altitude);
  sky.setTime(naturalTime,astro,preset,weather,optics);
  canvas.dataset.nightStarTransmission=optics.starTransmission.toFixed(3);
  canvas.dataset.skyPreset=preset.variant.id;
  const cover=weather?weather.cover/100:preset.variant.cloud;
  canvas.dataset.nightExteriorWeight=exteriorNight.update(degree,cover).toFixed(3);
  eastSea.light((astro.day+.15*astro.afterglow)*(1-cover*.32));
  bomunWater.light(Math.min(1,astro.day+.19*astro.afterglow),astro.warmth,cover,astro.direction);
  skyFog.color.set(night?0x152337:preset.family==='golden'?0xb49c87:0xa3aeb8);
  const presetHaze=preset.family==='fog'?.6+preset.variant.haze:
    preset.family==='rain'||preset.family==='snow'?.16+preset.variant.haze*.11:.008+preset.variant.haze*.033;
  const localHaze=Math.max(presetHaze,optics.depth);
  // The overview camera stands tens of kilometres above the boundary, beyond
  // the surface aerosol layer. Keep regional relief legible; use full haze
  // when the camera is down in a mapped place.
  skyFog.density=selected?localHaze:Math.min(.0038,localHaze*.14);
  canvas.dataset.weatherFogDensity=skyFog.density.toFixed(4);
  setStreetDampness(weather?.precipitation ? Math.min(1,weather.precipitation/.8) : 0);
  canvas.dataset.light=night?'night':magicHour?'twilight':'day';
  lightSwitch.setAttribute('aria-pressed',String(night));
  lightSwitch.textContent=night?'낮으로 전환':'밤으로 전환';
  lookUp.hidden=!night;
  const date=dateInKorea(naturalTime),minute=koreanMinutes(naturalTime);
  dateInput.value=date;
  minuteInput.value=String(minute);
  minuteInput.setAttribute('aria-valuetext',timeLabel(minute)+' KST');
  nowButton.setAttribute('aria-pressed',String(liveClock));
  lightStatus.textContent=date.slice(5,7)+'월 '+date.slice(8,10)+'일 · '+timeLabel(minute)+' KST'+(magicHour?' · '+magicHour:'');
  ambient.color.set(night?0x9eb6e2:0xecf3ff);
  ambient.intensity=.45+.95*astro.day+.10*astro.afterglow;
  sun.intensity=degree>-.8?(.43+1.67*astro.day)*(1-cover*.66):0;
  sun.color.setRGB(1,.97-warm*.28,.88-warm*.46);
  sun.target.position.copy(center);
  sun.position.copy(center).addScaledVector(new Vector3(...astro.direction),hill ? .17 : temple?.155:culturalSite?.136:toll?.114:local?.055:55);
  sun.castShadow=!!local&&degree>.5;
  if(hill&&!danseokShadowReceivers.size){
    mounted.get('gyeongju.glb')?.traverse(node=>{
      if(node instanceof Mesh&&node.name.includes('Copernicus_DSM')){
        danseokShadowReceivers.set(node,node.receiveShadow);node.receiveShadow=true;
      }
    });
  }else if(!hill&&danseokShadowReceivers.size){
    for(const [node,was] of danseokShadowReceivers)node.receiveShadow=was;
    danseokShadowReceivers.clear();
  }
  lamp.visible=lamp.castShadow=!!local&&!hill&&!temple&&!toll&&!culturalSite&&degree<4;
  lamp.intensity=.00185*(1-astro.day);
  if(local){
    const v=__DETAIL_LAYERS__[local.id]?.frameDirection??[0,.1,1];
    const front=new Vector3(v[0],0,v[2]).normalize();
    lamp.position.copy(center).addScaledVector(front,.0065);
    lamp.position.y+=.0074;
    lamp.target.position.copy(center);
    lamp.target.position.y+=.001;
  }
  renderer.shadowMap.needsUpdate=true;
  draw();
}
lightSwitch.addEventListener('click',()=>{
  liveClock=false;applyTime(calendarDay+(night?870:1320)*60000);
  if(!flight.active&&!night&&controls.maxPolarAngle>Math.PI*.5){if(selected)show(selected);else frame();}
});
function applyTime(value:number){
  naturalTime=value;
  calendarDay=startOfKoreanDay(dateInKorea(value));
  setIllumination();
}
dateInput.addEventListener('change',()=>{
  const changed=startOfKoreanDay(dateInput.value);
  if(Number.isFinite(changed)){
    liveClock=false;
    applyTime(changed+koreanMinutes(naturalTime)*60000);
  }else dateInput.value=dateInKorea(naturalTime);
});
minuteInput.addEventListener('input',()=>{
  liveClock=false;
  applyTime(calendarDay+Number(minuteInput.value)*60000);
});
magic.addEventListener('click',()=>{
  liveClock=false;
  applyTime(sunsetInGyeongju(calendarDay)-9*60000);
});
nowButton.addEventListener('click',()=>{liveClock=true;applyTime(Date.now());});
setInterval(()=>{if(liveClock&&!document.hidden)applyTime(Date.now());},30000);
async function refreshWeather(){
  if(weatherInFlight||document.hidden)return;
  weatherInFlight=true;
  try{forecast=await readForecast()??forecast;setIllumination();}
  finally{weatherInFlight=false;}
}
setInterval(()=>{void refreshWeather();},45*60000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden){
  if(liveClock)applyTime(Date.now());
  void refreshWeather();
}});
void refreshWeather();
lookUp.addEventListener('click',()=>{
  flight.exit();
  // Hold this position; rotate the viewing direction upward from the same map.
  const forward=new Vector3();
  camera.getWorldDirection(forward);
  forward.setY(0).normalize();
  controls.maxPolarAngle=Math.PI*.83;
  const pos=camera.position.clone();
  const view=new Vector3(forward.x,.69,forward.z).normalize();
  const distance=Math.max(.003,Math.min(.021,controls.target.distanceTo(pos)));
  setCamera(pos.clone().addScaledVector(view,distance),view.negate(),distance,58);
});
setIllumination();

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
const plantedRoadTiles=['central','northwest','northeast','southwest','southeast'].map(x=>'road-network-'+x+'.glb');
let roadPlantingPending=false;
function syncRoadPlanting(){
  if(!forest||roadPlantingPending||!__ROAD_PLANTING_MASK_REV__||typeof DecompressionStream==='undefined'||
    !plantedRoadTiles.every(name=>mounted.get(name)?.visible))return;
  roadPlantingPending=true;
  void modelResponse('road-planting-mask.bin.gz',__ROAD_PLANTING_MASK_REV__)
    .then(({response})=>decodeRoadPlantingMask(response))
    .then(mask=>{
      if(!plantedRoadTiles.every(name=>mounted.get(name)?.visible))return;
      forest?.setRoadPlantingMask(mask.contains);
      map.dataset.roadPlanting='active';
      draw();
    }).catch(()=>{map.dataset.roadPlanting='fallback';});
}
const cityMasks=new WeakMap<Group,ReturnType<typeof prepareLayeredProxyExclusion>>();
const cityProxyAssets=Object.keys(__CITY_PROXY_OWNERS__);
const gampoMasks=new WeakMap<Group,ReturnType<typeof prepareLayeredProxyExclusion>>();
const gampoProxyAssets=Object.keys(__GAMPO_PROXY_OWNERS__);
const gampoProxyDataset:Record<string,string>={'gampo-office.glb':'gampoOfficeProxy'};
const proxyDataset:Record<string,string>={
  'gyochon-choi-exterior.glb':'gyochonProxy',
  'gyeongju-bus-terminals-exterior.glb':'busTerminalProxy',
  'gyeongju-eupseong-exterior.glb':'eupseongProxy',
  'sorabol-cultural-hall-exterior.glb':'sorabolProxy',
  'hyanggyo-daeseongjeon-exterior.glb':'hyanggyoProxy',
  'gyeongju-lifelong-family-exterior-city.glb':'lifelongProxy',
  'hwangnam-bread-main-exterior.glb':'hwangnamBreadProxy',
};
const worldModelLoader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function modelData(asset:string,revision:string,rigid=false):Promise<Group>{
  const {response,url}=await modelResponse(asset,revision);
  const data=await response.arrayBuffer();
  strictGlb(data);
  const {scene,animations}=await worldModelLoader.parseAsync(data,url.href);
  const wantCity=asset==='city-detail.glb'&&cityProxyAssets.length;
  const wantGampo=asset==='gampo.glb'&&gampoProxyAssets.length;
  const wantPaintHost=asset==='road-network-central.glb'||asset==='city-detail.glb';
  const wantCivicHost=Object.hasOwn(__CHEONBUK_ROAD_HOSTS__,asset);
  const wantBirdpark=asset===__BIRDPARK_ROAD_PROOF__?.route||asset===__BIRDPARK_ROAD_PROOF__?.owner;
  const wantDongToll=!!__DONG_TOLL_PROOF__&&Object.hasOwn(__DONG_TOLL_PROOF__.assets,asset);
  const wantFurniture=!!__EXPRESSWAY_FURNITURE__&&Object.hasOwn(__EXPRESSWAY_FURNITURE__,asset);
  const wantRoadGroundEdges=!!__ROAD_GROUND_EDGE_HASHES__&&Object.hasOwn(__ROAD_GROUND_EDGE_HASHES__,asset);
  const wantGampoCentralEdge=asset===__GAMPO_CENTRAL_EDGE_PROOF__?.owner||asset===__GAMPO_CENTRAL_EDGE_PROOF__?.regional;
  const wantPoseok1068=(!!__POSEOK1068_PROOF__&&asset===POSEOK1068_PAVING)||
    (!!__POSEOK_MAIN_SIDEWALK_PROOF__&&asset===POSEOK_MAIN_SIDEWALK);
  if((wantPoseok1068||wantGampoCentralEdge||wantRoadGroundEdges||wantCity||wantGampo||wantPaintHost||wantCivicHost||wantBirdpark||wantDongToll||wantFurniture)&&globalThis.crypto?.subtle){
    const digest=await crypto.subtle.digest('SHA-256',data).catch(()=>null);
    const sha=digest?[...new Uint8Array(digest)].map(b=>b.toString(16).padStart(2,'0')).join(''):'';
    if(wantPaintHost&&sha)scene.userData.terminalPaintHostSha256=sha;
    if(wantCivicHost&&sha)scene.userData.verifiedCivicRoadSha256=sha;
    if(wantRoadGroundEdges&&sha)scene.userData.verifiedRoadGroundEdgeSHA=sha;
    if(wantFurniture&&sha)scene.userData.expresswayFurnitureSha=sha;
    if(wantDongToll&&sha)scene.userData.dongTollSha=sha;
    if(wantPoseok1068&&sha)scene.userData.poseok1068SHA=sha;
    if(wantGampoCentralEdge&&sha)scene.userData.gampoCentralEdgeSHA=sha;
    if(wantBirdpark&&sha)scene.userData.birdparkRoadSHA256=sha;
    if(wantCity)cityMasks.set(scene,prepareLayeredProxyExclusion(scene,__CITY_PROXY_OWNERS__,sha));
    if(wantGampo)gampoMasks.set(scene,prepareLayeredProxyExclusion(scene,__GAMPO_PROXY_OWNERS__,sha));
  }
  return rigid&&animations.length===0?retainStaticGLBTransforms(scene):scene;
}
const world=createContinuousWorld(cityRoot,
  spec=>modelData(spec.asset,spec.revision,true),
  (spec,model,error)=>{
    if(model){
      let addedGround=false;
      const join=terrainJoins.find(item=>item.asset===spec.asset);
      if(join){
        const mesh=makeTerrainJoin(join);
        cityRoot.add(mesh);
        addedGround=flightTerrain.add(mesh);
      }
      const groundSource={asset:spec.asset,active:spec.asset==='geunhwa-continuous-grade.glb'
        ?()=>model.visible&&mounted.has('geunhwa-middle-exterior.glb')&&plantedRoadTiles.every(name=>mounted.get(name)?.visible)
        :spec.asset==='songdaemal-rock-shore.glb'?()=>model.visible
        :spec.asset==='cheoksa-north-rock.glb'?()=>mounted.has('gampo.glb')&&model.visible
        :spec.asset===DONG_TOLL_ASSET?()=>model.visible:undefined};
      const modelGroundChanged=flightTerrain.add(model,groundSource)||addedGround;
      if(modelGroundChanged){
        redrapeAdministrative();
        flight.sync();
      }
      if(spec.asset==='bomun-north-shore.glb')model.traverse(node=>{
        if(!(node instanceof Mesh)||node.name!=='Terrain_BomunNorthShore_Reconciled')return;
        for(const m of Array.isArray(node.material)?node.material:[node.material]){
          // Same-height, protected seam overlap; deterministic depth winner.
          m.polygonOffset=true;
          m.polygonOffsetFactor=0;
          m.polygonOffsetUnits=-12;
        }
      });
      if(spec.asset===DONG_TOLL_ASSET)model.traverse(n=>{
        if(n instanceof Mesh){
          if(/DongToll_Closed_Pavement/.test(n.name+' '+n.parent?.name))n.receiveShadow=true;
          if(/^DongToll_(?:Fixture|Canopy)/.test(n.name))n.castShadow=n.receiveShadow=true;
        }
      });
      if(spec.asset==='hwangridan-streetfronts.glb')dressStreetfront(model);
      if(/^gyeongju-(?:seo-|dong-|nam-)?toll\.glb$/.test(spec.asset))model.traverse(node=>{
        if(node instanceof Mesh){node.receiveShadow=true;node.castShadow=!/asphalt|paving|surface|stripe/i.test(node.name);}
      });
      if(spec.asset==='bulguksa.glb')model.traverse(node=>{if(node instanceof Mesh){
        node.receiveShadow=!/roof|eaves|ridge|hips/i.test(node.name);
        node.castShadow=!/^Terrain_Bulguksa/.test(node.name);
      }});
      if(spec.asset===POSEOK1068_PAVING||spec.asset===POSEOK_MAIN_SIDEWALK||spec.asset===roadGroundEdgeAsset||spec.asset==='city-detail.glb'||spec.asset.startsWith('road-network-')||spec.asset==='road-detail.glb'||spec.asset==='road-streetscape.glb'){
        model.traverse(node=>{if(node instanceof Mesh){
          node.receiveShadow=true;
          if(spec.asset==='road-streetscape.glb'&&/Kit|glyph|signal|plaque/i.test(node.name))node.castShadow=true;
        }});
      }
      if(spec.asset==='nawon-five-story-pagoda.glb')forest?.setLocalPlanting(nawonClearing);
      if(spec.asset==='muyeol-royal-tomb-exterior.glb')forest?.setLocalPlanting(muyeolSteleClearing);
      if(spec.asset==='bomun-pavilion-exterior.glb'){
        forest?.setLocalPlanting(bomunPavilion);
        model.traverse(node=>{if(node instanceof Mesh){
          node.receiveShadow=true;
          node.castShadow=!/^(BomunScenicBank|BomunDisplayOnly|11_PrimaryPond)/.test(node.name);
        }});
      }
      if(spec.asset==='bomun-mulneoul.glb')model.traverse(node=>{
        if(node instanceof Mesh){
          node.receiveShadow=true;
          node.castShadow=/^Mulneoul_single_open_white/.test(node.name);
        }
      });
      if(spec.asset==='hwangnyong-history-center.glb'||spec.asset==='solgeo-museum-exterior.glb'||spec.asset==='tongiljeon-exterior.glb')model.traverse(node=>{
        if(node instanceof Mesh){
          node.receiveShadow=true;
          node.castShadow=!/Immediate_Photographed_Paving|PhotoVisibleTactilePavers|published_pond|existing_public_park_path|apron|water|shore|DSM|foreground|lawn|surface/i.test(node.name);
        }
      });
      if(spec.asset==='gyerim-woodland.glb'){
        forest?.setLocalWoodland(true);
        model.traverse(node=>{if(node instanceof Mesh){
          node.receiveShadow=true;node.castShadow=!/^Gyerim_walkway/.test(node.name);
        }});
      }
      if(spec.asset==='east-historic-garden.glb')eastGarden.install(model);
      if(spec.asset==='toham-woody-slope.glb')tohamWoody.install(model);
      if(spec.asset==='danseok-hill-wood-edge.glb'){
        danseokHill.install(model);
        model.traverse(node=>{
          if(node instanceof Mesh){
            node.castShadow=/^DanseokRidge/.test(node.name);node.receiveShadow=true;
          }
        });
      }
      if(spec.asset==='bukcheon-flower-verge.glb')bukcheonFlowers.install(model);
      if(spec.asset==='gwanseong-pine-edge.glb'){
        gwanseongPines.install(model);
      }
      if(spec.asset==='bomun-north-verge.glb'){
        bomunNorthCanopy.install(model);
      }
      if(spec.asset==='oreung-exterior.glb'){
        oreungPines.install(model);
        forest?.setLocalPlantingPolygons('oreung',oreungForestFootprints);
      }
      if(spec.asset==='hwangseong-park-woodland.glb'){
        hwangseongPark.install(model);
        forest?.setLocalPlantingPolygons('hwangseong-woodland',hwangseongParkWoodland);
      }
      if(spec.asset==='seocheon-left-bank.glb')seocheonPlants.install(model);
      if(spec.asset==='samneung-exterior.glb')samneungPines.install(model);
      if(spec.asset==='bomun-woodland.glb')bomunWoodland.install(model);
      mounted.set(spec.asset,model);
      if(spec.asset==='wonseong-tomb.glb'&&forest){
        forest.setLocalPlantingPolygons('wonseong-mound',wonseongMoundFootprint);
        map.dataset.wonseongMoundForest='ready';
      }
      if(spec.asset==='gyeongju-sports-center-exterior-city.glb'&&forest){
        forest.setLocalPlantingPolygons('sports-center-roof',sportsRoofFootprint);
        map.dataset.sportsRoofForest='ready';
      }
      if(spec.asset==='bomun-north-verge.glb'&&forest){
        forest.setLocalPlantingPolygons('bomun-north',bomunNorthForestFootprints);
        map.dataset.bomunNorthForest='ready';
      }
      if(spec.asset==='danseok-hill-wood-edge.glb'&&selected?.id.startsWith('danseok-hill-'))setIllumination();
      if(spec.asset==='toham-woody-slope.glb'&&forest){
        forest.setLocalPlantingPolygons('toham-woody-slope',tohamWoodyForestFootprints);
        map.dataset.tohamWoodyForest='ready';
      }
      if(spec.asset==='danseok-hill-wood-edge.glb'&&forest){
        forest.setLocalPlantingPolygons('danseok-hill',danseokHillForestFootprints);
        map.dataset.danseokHillForest='ready';
      }
      if(spec.asset==='gwanseong-pine-edge.glb'&&forest){
        forest.setLocalPlantingPolygons('gwanseong',gwanseongForestFootprints);
        map.dataset.gwanseongForest='ready';
      }
      if(spec.asset==='bomun-woodland.glb'&&forest){
        forest.setLocalPlantingPolygons('bomun-west-lakeside',bomunWoodlandForest);
        map.dataset.bomunLakesideForest='ready';
      }
      if(spec.asset==='samneung-exterior.glb'&&forest){
        forest.setLocalPlantingPolygons('samneung',samneungForestFootprints);
        map.dataset.samneungForest='ready';
      }
      if(spec.asset===JEONCHON_COAST||spec.asset===JEONCHON_GROVE){
        map.dataset.jeonchonGrove=syncJeonchonPines(mounted,forest,jeonchonPolygons)?'ready':'fallback';
      }
      if(spec.asset==='gampo.glb'||Object.hasOwn(__GAMPO_PROXY_OWNERS__,spec.asset)){
        const base=mounted.get('gampo.glb'),mask=base?gampoMasks.get(base):undefined;
        const ready=gampoProxyAssets.filter(asset=>mounted.has(asset));
        mask?.showOwners(ready);
        for(const asset of ready){
          mounted.get(asset)!.visible=!!mask;
          const label=gampoProxyDataset[asset];
          if(label)map.dataset[label]=mask?String(mask.counts[asset]):'fallback';
        }
      }
      if(spec.asset==='city-detail.glb'||Object.hasOwn(__CITY_PROXY_OWNERS__,spec.asset)){
        const city=mounted.get('city-detail.glb'),mask=city?cityMasks.get(city):undefined;
        const ready=cityProxyAssets.filter(asset=>mounted.has(asset));
        mask?.showOwners(ready);
        for(const asset of ready){
          mounted.get(asset)!.visible=!!mask;
          const label=proxyDataset[asset];
          if(label)map.dataset[label]=mask?String(mask.counts[asset]):'fallback';
        }
      }
      renderer.shadowMap.needsUpdate=true;
      failures.delete(spec.asset);
      // New GLBs need a first pass. Previously decorated GLBs need another
      // only when the composition clones their material object.
      const shading=applyWorldComposition(mounted,__SHOP_CUTS__,__DONG_TOLL_PROOF__,verifiedRoadFurniture());
      const dongApproach=mounted.get(DONG_TOLL_ASSET);
      if(dongApproach&&__DONG_TOLL_PROOF__){
        const state=dongApproach.visible?'verified':'fallback';
        if(map.dataset.dongTollApproach!==state){
          map.dataset.dongTollApproach=state;
          if(dongApproach.visible){
            forest?.setLocalPlantingPolygons('dong-toll-approach',__DONG_TOLL_PROOF__.planting);
            forest?.setLocalGround('dong-toll-approach',{rect:__DONG_TOLL_PROOF__.rect,height:flightTerrain.height});
          }else{
            forest?.clearLocalPlantingPolygons('dong-toll-approach');
            forest?.setLocalGround('dong-toll-approach');
          }
          flight.sync();
        }
      }
      if(spec.asset==='gampo.glb'||spec.asset==='cheoksa-north-rock.glb'||spec.asset.startsWith('songdaemal-'))flight.sync();
      const roadway=mounted.get('gyeongju-expressways.glb');
      if(roadway&&(spec.asset==='gyeongju-expressways.glb'||shading.has('gyeongju-expressways.glb')))installExpresswayAsphalt(roadway);
      const furniture=mounted.get('gyeongju-expressway-furniture.glb');
      if(furniture)map.dataset.expresswayFurniture=furniture.visible?'verified':'fallback';
      shading.add(spec.asset);
      for(const name of shading){
        const layer=mounted.get(name)!;
        if(seaAssets.has(name))eastSea.install(layer);
        forest?.decorate(layer);
      }
      // Walls and roofs use exact visible layer triangles, never building-height columns.
      if(spec.asset!==POSEOK1068_PAVING)walkSurfaces.add(model);
      if(spec.asset!==POSEOK1068_PAVING&&spec.asset!==POSEOK_MAIN_SIDEWALK&&flightSolids.add(model))flight.sync();
      const railBridge=mounted.get('nogok-rail-bridge.glb'),railRegional=mounted.get('gyeongju.glb');
      if(railBridge){
        const ready=!!railRegional&&!!__NOGOK_PROOF__&&plantedRoadTiles.every(tile=>mounted.get(tile)?.visible);
        railBridge.visible=false;
        if(railRegional&&__NOGOK_PROOF__){
          const ok=setNogokRailReplacement(railRegional,__NOGOK_PROOF__,ready);
          railBridge.visible=ready&&ok;
        }
        map.dataset.nogokRail=railBridge.visible?'verified':'fallback';
      }
      batchStaticWorldMeshRepeats(spec.asset,model);
      forest?.protectWorld(model,modelGroundChanged);
      // These accepted terrain layers can become active after their own load.
      if(forest&&plantedRoadTiles.includes(spec.asset)&&plantedRoadTiles.every(name=>mounted.get(name)?.visible)){
        const schoolGround=mounted.get('geunhwa-continuous-grade.glb');
        if(schoolGround?.visible)forest.protectWorld(schoolGround,true);
      }
      if(forest&&spec.asset==='gampo.glb'){
        const coastalGround=mounted.get('cheoksa-north-rock.glb');
        if(coastalGround?.visible)forest.protectWorld(coastalGround,true);
      }
      for(const name of shading)exteriorNight.install(name,mounted.get(name)!);
      if(plantedRoadTiles.includes(spec.asset))syncRoadPlanting();
    }else{
      if(spec.asset==='wonseong-tomb.glb'){
        forest?.clearLocalPlantingPolygons('wonseong-mound');
        map.dataset.wonseongMoundForest='fallback';
      }
      if(spec.asset==='gyeongju-sports-center-exterior-city.glb'){
        forest?.clearLocalPlantingPolygons('sports-center-roof');
        map.dataset.sportsRoofForest='fallback';
      }
      if(spec.asset==='toham-woody-slope.glb')map.dataset.tohamWoodyForest='fallback';
      if(spec.asset==='danseok-hill-wood-edge.glb')map.dataset.danseokHillForest='fallback';
      if(spec.asset==='gwanseong-pine-edge.glb')map.dataset.gwanseongForest='fallback';
      if(spec.asset==='samneung-exterior.glb')map.dataset.samneungForest='fallback';
      if(spec.asset==='bomun-north-verge.glb')map.dataset.bomunNorthForest='fallback';
      if(spec.asset==='bomun-woodland.glb')map.dataset.bomunLakesideForest='fallback';
      failures.set(spec.asset,error);
    }
    if(['city-detail.glb','hwangridan-streetfronts.glb','hwangnam-jjondeugi-sign.glb'].includes(spec.asset)){
      const installed=updateJjondeugiSignOwnership(mounted.get('hwangridan-streetfronts.glb'),
        mounted.get('hwangnam-jjondeugi-sign.glb'),mounted.has('city-detail.glb'));
      map.dataset.jjondeugiSign=installed?'verified':'fallback';
    }
    const birdProof=__BIRDPARK_ROAD_PROOF__;
    if(birdProof&&(spec.asset===birdProof.route||plantedRoadTiles.includes(spec.asset))){
      const available=plantedRoadTiles.every(name=>mounted.get(name)?.visible);
      const removed=syncBirdparkRoadOwnership(birdProof,mounted,available);
      map.dataset.birdparkRoadOwner=removed?'verified':'fallback';
    }
    const cheonbuk=mounted.get('cheonbuk-community-exterior-city.glb');
    if(cheonbuk&&(spec.asset==='cheonbuk-community-exterior-city.glb'||Object.hasOwn(__CHEONBUK_ROAD_HOSTS__,spec.asset))){
      cheonbuk.visible=exactCivicRoadsReady(__CHEONBUK_ROAD_HOSTS__,mounted);
      map.dataset.cheonbukRoad=cheonbuk.visible?'verified':'waiting';
    }
    if(spec.asset===TAGGED_ROAD_FEATURE_ASSET||spec.asset==='road-detail.glb'||TAGGED_ROAD_CONTEXT.includes(spec.asset))
      map.dataset.taggedRoads=syncTaggedRoadFeatures(mounted);
    if(spec.asset===BOMUN_WATER_ASSET)
      map.dataset.bomunWater=bomunWater.mount(mounted.get('gyeongju.glb'),model)?'verified':'fallback';
    if(__ROAD_GROUND_EDGE_HASHES__&&Object.hasOwn(__ROAD_GROUND_EDGE_HASHES__,spec.asset))syncRoadGroundEdges();
    if(__GAMPO_CENTRAL_EDGE_PROOF__&&(spec.asset===__GAMPO_CENTRAL_EDGE_PROOF__.owner||plantedRoadTiles.includes(spec.asset))){
      map.dataset.gampoCentralEdges=syncGampoCentralEdge(__GAMPO_CENTRAL_EDGE_PROOF__,mounted,
        plantedRoadTiles.every(name=>mounted.get(name)?.visible))?'verified':'fallback';
    }
    if(__POSEOK1068_PROOF__&&(spec.asset===POSEOK1068_PAVING||plantedRoadTiles.includes(spec.asset))){
      map.dataset.poseok1068Paving=syncPoseok1068Paving(__POSEOK1068_PROOF__,mounted,
        plantedRoadTiles.every(name=>mounted.get(name)?.visible));
    }
    if(__POSEOK_MAIN_SIDEWALK_PROOF__&&(spec.asset===POSEOK_MAIN_SIDEWALK||plantedRoadTiles.includes(spec.asset))){
      map.dataset.poseokMainSidewalk=syncPoseok1068Paving(__POSEOK_MAIN_SIDEWALK_PROOF__,mounted,
        plantedRoadTiles.every(name=>mounted.get(name)?.visible),POSEOK_MAIN_SIDEWALK);
    }
    map.dataset.worldLayers=[...mounted.keys()].sort().join(' ');
    map.dataset.worldFailures=[...failures.keys()].sort().join(' ');
    const terminalPaint=mounted.get('terminal-crossing-paint.glb');
    if(terminalPaint){
      const mode=terminalPaint.userData.terminalCrossingHost??'waiting';
      map.dataset.terminalCrossingHost=mode;
      const chosen=selected&&__DETAIL_LAYERS__[selected.id];
      if(chosen?.asset==='terminal-crossing-paint.glb'){
        status.textContent=mode==='waiting'?'일치하는 원 노면을 불러오지 못해 도색은 숨겼어요. 기존 도로는 그대로예요.':chosen.note;
      }
    }
    if(spec.asset===CENTRAL_MARKET_ASSET)setIllumination();
    if(mounted.has('najeong-camp-info-exterior-city.glb'))map.dataset.najeongInfoGround=mounted.get('najeong-camp-info-exterior-city.glb')?.visible?'ready':'ground-missing';
    if(mounted.has('gyeongju-sipwonppang-frontage.glb'))
      map.dataset.sipwonFrontage=mounted.get('gyeongju-sipwonppang-frontage.glb')?.visible?'ready':'waiting';
    if(mounted.has('gampo-barada-frontage.glb'))map.dataset.gampoBaradaGround=mounted.get('gampo-barada-frontage.glb')?.visible?'ready':'ground-missing';
    if(mounted.has('gampo-yongoreum-plaza.glb'))map.dataset.yongoreumGround=mounted.get('gampo-yongoreum-plaza.glb')?.visible?'ready':'ground-missing';
    if(mounted.has('songdaemal-rock-shore.glb'))map.dataset.rockShore=mounted.get('songdaemal-rock-shore.glb')?.visible?'verified':'waiting';
    if(mounted.has('cheoksa-north-rock.glb'))map.dataset.cheoksaGround=mounted.get('cheoksa-north-rock.glb')?.visible?'ready':'ground-missing';
    draw();
  });
function setCamera(center:Vector3,direction:Vector3,distance:number,fov=42,nearMetres?:number){
  camera.fov=fov;
  camera.near=detailCameraNear(distance,nearMetres);
  map.dataset.cameraNearMetres=(camera.near*1000).toFixed(2);
  camera.far=300;
  camera.updateProjectionMatrix();
  controls.target.copy(center);
  if(direction.lengthSq()===0)direction.set(.55,.80,1.05);
  camera.position.copy(center).add(direction.normalize().multiplyScalar(distance));
  controls.update();
  draw();
}
function frame(){
  flight.exit();
  ++selectionVersion;
  ride?.select(false);
  selected=undefined;
  controls.maxPolarAngle=Math.PI*.49;
  setIllumination();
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
  flight.exit();
  selected=p;
  controls.maxPolarAngle=Math.PI*.49;
  setIllumination();
  ride?.select(p.id==='draken-station');
  const token=++selectionVersion;
  const spec=__DETAIL_LAYERS__[p.id];
  const preferred=spec?.frameDirection??[.55,.80,1.05];
  const view=()=>{
    const model=spec?world.get(spec):undefined;
    const center=new Vector3(p.xy[0]/1000,p.elevation*2/1000,-p.xy[1]/1000);
    if(p.eyeOffsetMetres&&(model||p.id==='songdaemal-rock-shore')){
      const delta=new Vector3(...p.eyeOffsetMetres);
      setCamera(center,delta,delta.length()/1000,p.id==='bulguksa-court'&&!p.frameFovDegrees?Math.min(113,2*Math.atan(Math.tan(Math.PI*47/180)/camera.aspect)*180/Math.PI):authoredFov(p),p.frameNearMetres);
    }else if(spec?.frameNode){
      // Keep the eye inside Poseok-ro's street section, not across it in the next building.
      // Metadata xy lies on the façade edge, unlike the origin used for whole buildings.
      const [width,height,distance]=p.facadeFrame??[0,1.9,8.4];
      center.y+=height/1000;
      setCamera(center,new Vector3(preferred[0],.18,preferred[2]),distance/1000,width?streetFov(width,distance):62);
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
  active.textContent=spec?.frameDirection||p.id.startsWith('mountain-')?p.name:p.name+' · '+p.detail;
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
    const paintWaiting=spec.asset==='terminal-crossing-paint.glb'&&model?.userData.terminalCrossingHost==='waiting';
    const lakeFallback=spec.asset===BOMUN_WATER_ASSET&&map.dataset.bomunWater==='fallback';
    status.textContent=paintWaiting?'일치하는 원 노면을 불러오지 못해 도색은 숨겼어요. 기존 도로는 그대로예요.':lakeFallback?'새 수면을 검증하지 못해 기존 보문호 수면을 표시 중이에요.':model?spec.note:failures.get(spec.asset) instanceof AccessExpired
      ?'인증이 만료되어 이 장소의 상세 모델을 읽지 못했어요. 현재 장면은 그대로예요.'
      :'상세 모델을 불러오는 중이에요. 현재 장면은 그대로예요.';
  };
  annotate();
  if(!world.get(spec))void world.ensure(spec).then(model=>{
    if(token!==selectionVersion||selected!==p)return;
    annotate();
    if(model&&(spec.frameAsset||p.eyeOffsetMetres)&&!flight.active)view();
    else if(!model&&!(failures.get(spec.asset) instanceof AccessExpired))
      status.textContent='상세 모델을 읽지 못했어요. 장소를 눌러 재시도할 수 있어요.';
  });
}
const ride=__DRAKEN_RIDE__?createDrakenScene({
  root:cityRoot,camera,panel:document.querySelector<HTMLElement>('#draken-ride')!,draw,
  freeCamera:free=>{flight.ride(!free);controls.enabled=free&&!flight.active;},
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
const placeFragment=document.createDocumentFragment();
const placeByButton=new WeakMap<HTMLButtonElement,Place>();
let group='';
let groupEl:DocumentFragment|HTMLElement=placeFragment;
for(const p of places){
  if(group!==p.group){
    group=p.group;
    const h=document.createElement('h2');h.className='place-group';h.textContent=group;placeFragment.append(h);
    groupEl=document.createElement('div');groupEl.className='place-set';placeFragment.append(groupEl);
  }
  const b=document.createElement('button');b.type='button';b.textContent=p.name;b.disabled=true;
  placeByButton.set(b,p);buttons.set(p.id,b);groupEl.append(b);
}
menu.addEventListener('click',event=>{
  const button=event.target instanceof Element?event.target.closest('button'):null;
  if(!(button instanceof HTMLButtonElement)||button.disabled)return;
  const place=placeByButton.get(button);
  if(place)show(place);
});
const summitMenu=document.createElement('details');
summitMenu.className='forest-summit-menu';
const summitSummary=document.createElement('summary');
summitSummary.textContent='경주시 OSM 봉우리 '+mountainPlaces.length+'곳';
summitMenu.append(summitSummary);
const summitChoice=document.createElement('select');
summitChoice.setAttribute('aria-label','산 이름으로 이동');
summitChoice.append(new Option('산 이름으로 이동',''));
for(const p of [...mountainPlaces].sort((a,b)=>a.name.localeCompare(b.name,'ko')||b.elevation-a.elevation)){
  summitChoice.append(new Option(p.name+' · '+Math.round(p.elevation)+' m DSM',p.id));
}
summitChoice.addEventListener('change',()=>{
  if(!sphere)return;
  const p=mountainPlaces.find(p=>p.id===summitChoice.value);
  if(p)show(p);
});
summitMenu.append(summitChoice);
placeFragment.append(summitMenu);
menu.append(placeFragment);
reset.disabled=true;
reset.addEventListener('click',frame);
fit();frame();
async function openModel(){
  try{
    const regionalModel=await modelData('gyeongju.glb',__MODEL_REVISION__,true);
    cityRoot.add(regionalModel);
    mounted.set('gyeongju.glb',regionalModel);
    regionalMounted=true;
    applyWorldComposition(mounted,__SHOP_CUTS__,__DONG_TOLL_PROOF__,verifiedRoadFurniture());
    eastSea.install(regionalModel);
    exteriorNight.install('gyeongju.glb',regionalModel);
    walkSurfaces.add(regionalModel);
    flightTerrain.add(regionalModel);
    flightSolids.add(regionalModel);
    flight.sync();
    map.dataset.worldLayers='gyeongju.glb';
    sphere=new Box3().setFromObject(regionalModel).getBoundingSphere(new Sphere());
    for(const b of buttons.values())b.disabled=false;
    reset.disabled=false;
    boundaryToggle.disabled=false;
    if(entry.get('boundary')==='1')void administrative.show(true);
    const place=[...places,...mountainPlaces].find(p=>p.id===entry.get('place'));
    if(place)show(place);else frame();
    // Forest demand is independent: an absent or Access-expired optional layer
    // must not change the original city, roads, or leisure asset state.
    requestAnimationFrame(()=>requestAnimationFrame(async()=>{
      map.dataset.forest='loading';
      try {
        const {createGyeongjuForest}=await import('./gyeongju-forest');
        forest=await createGyeongjuForest({root:cityRoot,renderer,draw,initialWorld:mounted.values(),groundHeight:flightTerrain.height,
          load:async file=>(await modelResponse(file,'esa-v200-forest-v1')).response.arrayBuffer(),
          report:status=>{map.dataset.forest=status;},
        });
        forest.setLocalWoodland(mounted.has('gyerim-woodland.glb'));
        if(mounted.get(DONG_TOLL_ASSET)?.visible&&__DONG_TOLL_PROOF__){
          forest.setLocalPlantingPolygons('dong-toll-approach',__DONG_TOLL_PROOF__.planting);
          forest.setLocalGround('dong-toll-approach',{rect:__DONG_TOLL_PROOF__.rect,height:flightTerrain.height});
        }
        if(mounted.has('bomun-pavilion-exterior.glb'))forest.setLocalPlanting(bomunPavilion);
        if(mounted.has('bomun-woodland.glb')){
          forest.setLocalPlantingPolygons('bomun-west-lakeside',bomunWoodlandForest);
          map.dataset.bomunLakesideForest='ready';
        }
        if(mounted.has('nawon-five-story-pagoda.glb'))forest.setLocalPlanting(nawonClearing);
        if(mounted.has('muyeol-royal-tomb-exterior.glb'))forest.setLocalPlanting(muyeolSteleClearing);
        if(mounted.has('wonseong-tomb.glb')){
          forest.setLocalPlantingPolygons('wonseong-mound',wonseongMoundFootprint);
          map.dataset.wonseongMoundForest='ready';
        }
        if(mounted.has('gyeongju-sports-center-exterior-city.glb')){
          forest.setLocalPlantingPolygons('sports-center-roof',sportsRoofFootprint);
          map.dataset.sportsRoofForest='ready';
        }
        if(mounted.has('toham-woody-slope.glb')){
          forest.setLocalPlantingPolygons('toham-woody-slope',tohamWoodyForestFootprints);
          map.dataset.tohamWoodyForest='ready';
        }
        if(mounted.has('danseok-hill-wood-edge.glb')){
          forest.setLocalPlantingPolygons('danseok-hill',danseokHillForestFootprints);
          map.dataset.danseokHillForest='ready';
        }
        if(mounted.has('gwanseong-pine-edge.glb')){
          forest.setLocalPlantingPolygons('gwanseong',gwanseongForestFootprints);
          map.dataset.gwanseongForest='ready';
        }
        if(mounted.has('bomun-north-verge.glb')){
          forest.setLocalPlantingPolygons('bomun-north',bomunNorthForestFootprints);
          map.dataset.bomunNorthForest='ready';
        }
        if(mounted.has('oreung-exterior.glb'))forest.setLocalPlantingPolygons('oreung',oreungForestFootprints);
        if(mounted.has('samneung-exterior.glb')){
          forest.setLocalPlantingPolygons('samneung',samneungForestFootprints);
          map.dataset.samneungForest='ready';
        }
        if(mounted.has('hwangseong-park-woodland.glb'))forest.setLocalPlantingPolygons('hwangseong-woodland',hwangseongParkWoodland);
        if(mounted.has(JEONCHON_GROVE))syncJeonchonPines(mounted,forest,jeonchonPolygons);
        for(const layer of mounted.values())forest.decorate(layer);
        syncRoadPlanting();
        map.dataset.forestCells=String(forest.coverage);
        draw();
      }catch{map.dataset.forest='unavailable';}
    }));
    // A constrained device streams the current window, not every district.
    requestAnimationFrame(()=>requestAnimationFrame(()=>{
      if(useLocalWorld){
        localStream=createLocalWorldQueue(spec=>world.ensure(spec),busy=>{map.dataset.worldStream=busy?'loading':'settled';});
        checkLocalWorld();
        return;
      }
      const queue=worldStreamOrder(streamLayers,__DETAIL_LAYERS__,places,selected);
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

