import {expresswayFurnitureFeature,expresswayFurnitureReady,expresswayHostMark,route65Furniture} from './expressway-furniture-binding';
import {DONG_TOLL_ASSET,dongTollReady,dongObsoleteTollFace,dongRoadFeature,dongExpressRamp,dongRebasedFixture,type DongTollProof} from './dong-toll-approach';
import {isLegacySongdaemalPlatform,isRockCoastReady} from './rock-coast';
import bomunNorthShoreCutData from './bomun-north-shore-cut.json';
import {BufferGeometry,Float32BufferAttribute,Mesh,MeshStandardMaterial,Vector4, type Group, type Material, type Vector3} from 'three';
import seocheonVisualInset from './seocheon-left-bank-cut.json';
import wiseCutData from './wise-centennial-inset.json';
import kimYusinTerrain from '../data/kim-yusin-tomb-exterior-metrics.json';

export type WorldLayer = {
  asset:string;
  revision:string;
  priority:number;
  frameAsset?:boolean;
  focusOnly?:boolean;
  frameNode?:string;
  frameDirection?:[number,number,number];
  note:string;
};
type Loader<T> = (spec:WorldLayer)=>Promise<T>;

export function createContinuousWorld<T extends Group>(
  root:Group, load:Loader<T>,
  changed:(spec:WorldLayer,model?:T,error?:unknown)=>void,
) {
  const active=new Map<string,T>();
  const pending=new Map<string,Promise<T|undefined>>();
  const key=(spec:WorldLayer)=>spec.asset+'@'+spec.revision;
  return {
    get(spec:WorldLayer) { return active.get(key(spec)); },
    ensure(spec:WorldLayer):Promise<T|undefined> {
      const id=key(spec),cached=active.get(id), inFlight=pending.get(id);
      if(cached)return Promise.resolve(cached);
      if(inFlight)return inFlight;
      const task=Promise.resolve().then(()=>load(spec)).then(model=>{
        root.add(model);
        active.set(id,model);
        return model;
      }).then(model=>{changed(spec,model);return model;},error=>{
        changed(spec,undefined,error);
        return undefined;
      }).finally(()=>pending.delete(id));
      pending.set(id,task);
      return task;
    },
  };
}

export type Rect=readonly [x0:number,z0:number,x1:number,z1:number];
const city:Rect=[-.850,-2.390,1.120,.330];
const gampo:Rect=[25,1.75,27.375,4];
export const gampoNature:readonly Rect[]=[[25.20,4.60,25.75,5.65],[26.78,.70,27.38,1.65],[25.82,4.33,26.15,4.54]];
const yonggul:Rect=[25.8447476630,4.4035227984,25.9527476630,4.4825227984];
const namcheon:Rect=[.60460,.27142,.68118,.33798];
const bridgeJoin:Rect=[.586,.251,.700,.356];
const hwangnam:Rect=[-.14352,-.22921,-.10429,-.17219];
const culture:Rect=[-.06918,-.37873,-.02801,-.33918];
const gates:Rect=[.63247,.26099,.65345,.34856];
const kindergarten:Rect=[2.516,-2.081,2.575,-2.017];
const sila:Rect=[.0712116449,-.9446195560,.0952116449,-.9186195560];
const wolji:Rect=[1.225,-.455,1.556,-.162];
const gwangajeong:Rect=[3.657,-18.655,3.740,-18.575];
const hwarang:Rect=[-2.981,-3.248,-2.863,-3.143];
const hwarangGrade:Rect=[-3.11,-3.405,-2.715,-3];
const schoolGrade:Rect=[1.31025,-4.44975,1.52975,-4.26525];
const yangnamFan:Rect=[23.6812403429,16.0665603792,24.0452403429,16.3585603792];
const seocheonLocalCut:Rect=[seocheonVisualInset[0],seocheonVisualInset[1],seocheonVisualInset[2],seocheonVisualInset[3]];
const bomunNorthShoreCut:Rect=[bomunNorthShoreCutData[0],bomunNorthShoreCutData[1],bomunNorthShoreCutData[2],bomunNorthShoreCutData[3]];
const [kimMinX,kimMinZ,kimMaxX,kimMaxZ]=kimYusinTerrain.inlayRect;
const kimYusinCut:Rect=[kimMinX,kimMinZ,kimMaxX,kimMaxZ];
const [wiseX0,wiseZ0,wiseX1,wiseZ1]=wiseCutData;
const wiseCut:Rect=[wiseX0,wiseZ0,wiseX1,wiseZ1];
const nawonInset:Rect=[0.09713804943474763,-6.863497040717954,0.13213804943474763,-6.834497040717953];
export const muyeolSteleClearing:Rect=[-2.0294,.7581,-2.0187,.7688];
export const nawonClearing:Rect=[.103,-6.8605,.123,-6.8405];
const tongiljeonInset:Rect=[2.4680341767310194,3.6839418409912104,2.572034176731019,3.7679418409912104];
const expoTowerPad:Rect=[7.0321307242,.0300675980,7.1001307242,.0980675980];
export const bomunPavilion:Rect=[7.011309504,-1.028374932,7.099309504,-.974374932];
const gameunsa:Rect=[23.940,9.255,24.075,9.390];
const oldStation:Rect=[.61360,-1.41290,.63820,-1.31568];
const centralMarket:Rect=[-.46113,-1.40388,-.39811,-1.39560];
const museum:Rect=[1.393,.218,1.651,.417];
const bulguksa:Rect=[10.792,4.522,11.026,4.746];
const school:Rect=[1.333,-4.424,1.517,-4.295];
// Allocate clipping uniforms in buckets; do not truncate busy city layers.
const cutCapacity=(count:number)=>Math.max(4,Math.ceil(count/4)*4);
const cityRoad=/^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|footway|service|pedestrian|living_street)/;
const cityBuildings=/^(building-facades|flat-roofs|mapped-or-inferred-pitch)/;
const coarsePark=/^대릉원_고분_개념/;
const roadTiles=['northwest','northeast','southwest','southeast','central']
  .map(name=>'road-network-'+name+'.glb');

type RuleSnapshot={variant:string;dependencies:Map<string,boolean>};
const appliedRules=new WeakMap<Group,Map<string,RuleSnapshot>>();

/**
 * Local ground data replaces only the matching square. Facade footprints
 * remove proxy walls/roofs without removing the rest of the road network.
 */
export function applyWorldComposition(layers:ReadonlyMap<string,Group>,shopCuts:readonly Rect[] = [],dongProof:DongTollProof|null=null, furnitureVerified=false) {
  const replacedMaterials=new Set<string>();
  const presence=new Map<string,boolean>();
  const present=(asset:string)=>{
    const known=presence.get(asset);
    if(known!==undefined)return known;
    const mounted=layers.has(asset+'.glb');
    presence.set(asset,mounted);
    return mounted;
  };
  let reads:Map<string,boolean>|undefined;
  const has=(asset:string)=>{
    // All meshes in this synchronous pass see the same mounted layer set.
    // Each rule still records both present and absent dependencies once.
    const known=reads?.get(asset);
    if(known!==undefined)return known;
    const seen=present(asset);
    reads?.set(asset,seen);
    return seen;
  };
  const haveRoadNetwork=roadTiles.every(name=>layers.has(name));
  // Keep the fallback together until there is not a single missing network tile.
  for(const name of [...roadTiles,'road-detail.glb']){
    const layer=layers.get(name);
    if(layer)layer.visible=haveRoadNetwork;
  }
  // GLB child hierarchies are immutable once mounted. Remember exactly which
  // co-mounted assets a rule read along its branch paths. If an optional
  // dependency is absent, its absence is a dependency too. A new Group
  // (rebuild/revision) never inherits old state.
  const set=(asset:string,rule:(name:string)=>{visible:boolean;cuts:Rect[]},variant='')=>{
    const model=layers.get(asset+'.glb');if(!model)return;
    let states=appliedRules.get(model);
    if(!states)appliedRules.set(model,states=new Map());
    const old=states.get(asset);
    if(old?.variant===variant){
      let current=true;
      for(const [dep,flag] of old.dependencies)if(present(dep)!==flag){current=false;break;}
      if(current)return;
    }
    const dependencies=new Map<string,boolean>();
    reads=dependencies;
    try{
      for(const child of model.children)child.traverse(node=>{
        const mesh=node as Mesh;
        if(!mesh.isMesh)return;
        const feature=asset==='gyeongju-expressways'?dongRoadFeature(node.name,node.parent?.name):
          asset==='gyeongju-expressway-furniture'?expresswayFurnitureFeature(node.name,node.parent?.name):node.name;
        const {visible,cuts}=rule(feature);
        mesh.visible=visible;
        const oldMaterial=mesh.material;
        updateCuts(mesh,cuts);
        if(mesh.material!==oldMaterial)replacedMaterials.add(asset+'.glb');
      });
      states.set(asset,{variant,dependencies});
    }finally{reads=undefined;}
  };
  const dongApproach=layers.get(DONG_TOLL_ASSET);
  const dongReady=haveRoadNetwork&&dongTollReady(layers,dongProof);
  const dongRect=dongReady?dongProof?.rect:undefined;
  if(dongApproach)dongApproach.visible=dongReady;
  const roadVariant=(haveRoadNetwork?'all-road-tiles':'fallback-roads')+'|dong='+dongReady;
  set('gyeongju-dong-toll',name=>({
    visible:!(dongReady&&(dongObsoleteTollFace(name)||dongRebasedFixture(name))),cuts:[],
  }),roadVariant);
  const furniture=layers.get('gyeongju-expressway-furniture.glb');
  const furnitureReady=expresswayFurnitureReady(layers,furnitureVerified);
  if(furniture)furniture.visible=furnitureReady;
  const expresswayVariant=roadVariant+'|furniture='+furnitureReady;
  set('gyeongju-expressways',name=>({
    visible:!(furnitureReady&&expresswayHostMark(name,undefined)),cuts:dongRect&&dongExpressRamp(name)?[dongRect]:[],
  }),expresswayVariant);
  set('gyeongju-expressway-furniture',name=>({
    visible:true,cuts:dongRect&&route65Furniture.test(name)?[dongRect]:[],
  }),expresswayVariant);
  set('road-detail',name=>({
    visible:true,cuts:dongRect&&/^(?:Surface|Marking|Guard|Kerb|Curb|Rail)/.test(name)?[dongRect]:[],
  }),roadVariant);
  const continuousSchool=layers.get('geunhwa-continuous-grade.glb');
  if(continuousSchool)continuousSchool.visible=haveRoadNetwork&&layers.has('geunhwa-middle-exterior.glb');
  const schoolEarthField=layers.get('geunhwa-earth-field.glb');
  if(schoolEarthField)schoolEarthField.visible=!!continuousSchool?.visible;
  // The complete network is the sole road renderer at this modeled approach.
  const hwarangFallback=layers.get('hwarang-village-hall-grade.glb')?.getObjectByName('Hwarang_Mapped_VisitorApproach_971088526');
  if(hwarangFallback)hwarangFallback.visible=!haveRoadNetwork;
  // Use the exact host mesh at the authored location. Never float a painted band
  // above the regional proxy when neither validated host is available.
  const terminalPaint=layers.get('terminal-crossing-paint.glb');
  if(terminalPaint){
    const proof=terminalPaint.getObjectByName('terminal-gangbyeon-crossing-focus')?.userData;
    const same=(f:string,revision:unknown)=>typeof revision==='string'&&layers.get(f)?.userData.terminalPaintHostSha256===revision;
    const mode=haveRoadNetwork
      ? (same('road-network-central.glb',proof?.VerifiedCentralRev)?'network':'waiting')
      : (same('city-detail.glb',proof?.VerifiedCityRev)?'city':'waiting');
    const concrete=terminalPaint.getObjectByName('TerminalPaint_Central');
    const fallback=terminalPaint.getObjectByName('TerminalPaint_City');
    if(concrete)concrete.visible=mode==='network';
    if(fallback)fallback.visible=mode==='city';
    terminalPaint.visible=mode!=='waiting';
    terminalPaint.userData.terminalCrossingHost=mode;
  }
  const storefront=layers.get('hwangridan-streetfronts.glb');
  const sipwon=layers.get('gyeongju-sipwonppang-frontage.glb');
  const sipwonOld=storefront?.getObjectByName('shop_gyeongju-sipwonppang');
  const sipwonNew=sipwon?.getObjectByName('gyeongju-sipwonppang-1083-frontage');
  const sipwonReady=has('city-detail')&&!!sipwonOld&&!!sipwonNew&&
    sipwonOld.children.length===30&&sipwonNew.userData.paired_legacy===sipwonOld.name&&
    sipwonNew.userData.address==='포석로 1083 (황남동 278-1)'&&
    Math.abs(sipwonOld.position.x+.118898481)<.00000015&&
    Math.abs(sipwonOld.position.z+.636252046)<.00000015&&
    Math.abs(sipwonNew.position.z+.651050031)<.00000015;
  if(sipwonOld)sipwonOld.visible=!sipwonReady;
  if(sipwon)sipwon.visible=sipwonReady;
  const activeShopCuts=sipwonReady?shopCuts.filter(r=>r.join(',')!=='-0.12709,-0.64421,-0.11824,-0.6278'):shopCuts;
  const storefrontVariant=has('hwangridan-streetfronts')?activeShopCuts.map(r=>r.join(',')).join(';'):'';
  set('gyeongju',name=>{
    const cuts:Rect[]=[];
    if(/^경주시[ _]외곽선$/.test(name))return {cuts,visible:false};
    const coarse=/^황리단길_묶음/.test(name),terrain=/Copernicus_DSM|^terrain$/.test(name);
    if(has('city-detail')&&(terrain||coarse||coarsePark.test(name)||cityRoad.test(name)))cuts.push(city);
    if(has('gampo')&&(terrain||cityRoad.test(name)||/^동해_수평면/.test(name)))cuts.push(gampo);
    // Nature replaces only ground and water where that slice actually loaded.
    if(has('gampo-nature-coast')&&(terrain||/^동해[ _]수평면/.test(name)))cuts.push(...gampoNature);
    if(has('geunhwa-middle-exterior')&&terrain)cuts.push(haveRoadNetwork&&has('geunhwa-continuous-grade')?schoolGrade:school);
    if(has('bulguk-kindergarten-exterior')&&terrain)cuts.push(kindergarten);
    if(has('woljeonggyo')&&terrain)cuts.push(bridgeJoin);
    if(has('bulguksa')&&terrain)cuts.push(bulguksa);
    if(has('gyeongju-museum-exterior')&&terrain)cuts.push(museum);
    if(dongRect&&terrain)cuts.push(dongRect);
    const proxyToll=has('gyeongju-toll')&&/^(?:요금소|경주[ _]요금소)[ _]/.test(name);
    if(has('yangdong-gwangajeong')&&terrain)cuts.push(gwangajeong);
    if(terrain){
      if(has('hwarang-village-hall-grade'))cuts.push(hwarangGrade);
      else if(has('hwarang-village-hall'))cuts.push(hwarang);
    }
    if(has('yangnam-columnar-fan-city')&&terrain)cuts.push(yangnamFan);
    if(has('gyeongju-tower-city')&&terrain)cuts.push(expoTowerPad);
    if(has('tongiljeon-exterior')&&terrain)cuts.push(tongiljeonInset);
    if(has('nawon-five-story-pagoda')&&terrain)cuts.push(nawonInset);
    if(has('kim-yusin-tomb-exterior')&&terrain)cuts.push(kimYusinCut);
    if(has('wise-centennial-exterior-city')&&terrain)cuts.push(wiseCut);
    if(has('seocheon-left-bank')&&terrain)cuts.push(seocheonLocalCut);
    if(has('bomun-north-shore')&&terrain)cuts.push(bomunNorthShoreCut);
    if(has('bomun-pavilion-exterior')&&terrain)cuts.push(bomunPavilion);
    if(has('gameunsa-pagodas')&&terrain)cuts.push(gameunsa);
    if(has('donggung-wolji')&&terrain)cuts.push(wolji);
    const proxyDaereungwon=has('daereungwon-exterior')&&/^대릉원[ _]고분[ _]개념/.test(name);
    const proxyWolji=has('donggung-wolji')&&/^동궁과[ _]월지[ _]/.test(name);
    const proxyStation=has('gyeongju-station-exterior')&&/^경주역[ _](?:역동|지붕)[ _]개념/.test(name);
    const proxyExpress=has('gyeongju-expressways')&&/^motorway(?:_link)?$/.test(name);
    return {cuts,visible:!(proxyToll||proxyDaereungwon||proxyWolji||proxyStation||proxyExpress||haveRoadNetwork&&cityRoad.test(name)||has('cheomseongdae')&&name.startsWith('첨성대_')||has('woljeonggyo')&&name.startsWith('월정교_')||has('bulguksa')&&/^불국사[ _]/.test(name))};
  },roadVariant);
  set('city-detail',name=>{
    const cuts:Rect[]=[];
    if(has('bonghwangdae-exterior')&&/^mapped-tomb-relief[/_]?earth$/.test(name))cuts.push([-.07215,-1.07058,.00708,-.99149]);
    // The city proxy can sit 0.8 m closer to the close-up than the validated stone front.
    // The pinned city mesh has exactly one connected mound component in this rectangle.
    // Replace that component, never a section of its dome, only with both detailed layers ready.
    if(has('daereungwon-exterior')&&has('cheonmachong-portal')&&/^mapped-tomb-relief[/_]?earth$/.test(name)){
      cuts.push([-.0718,-.7587,-.0179,-.7049]);
    }
    if(cityBuildings.test(name)){
      if(has('hwangnamgwan'))cuts.push(hwangnam);
      if(has('hwangridan-center'))cuts.push(culture);
      if(has('woljeonggyo'))cuts.push(gates);
      if(has('hwangridan-streetfronts'))cuts.push(...activeShopCuts);
      if(has('silla-great-bell-city'))cuts.push(sila);
      if(has('gyeongju-central-market-city'))cuts.push(centralMarket);
      if(has('old-gyeongju-station-exterior'))cuts.push(oldStation);
    }
    if(has('woljeonggyo')&&/^terrain/.test(name))cuts.push(bridgeJoin);
    if(has('silla-great-bell-city')&&/^terrain/.test(name))cuts.push(sila);
    if(has('woljeonggyo')&&/^(mapped-green|street)/.test(name))cuts.push(namcheon);
    return {visible:!(haveRoadNetwork&&/^(streets|street-joints)/.test(name)),cuts};
  },roadVariant+'|'+storefrontVariant);
  // Gampo's closed shoreline-fitted asphalt is authoritative for this local window.
  // Keep bridge edge/guard objects and other regional roads outside it.
  for(const tile of roadTiles)set(tile.slice(0,-4),name=>({
    visible:true,cuts:[
      ...(has('gampo')&&/^Surface_/.test(name)?[gampo]:[]),
      ...(dongRect&&tile==='road-network-southeast.glb'&&/^(?:Surface|Marking|Guard|Kerb|Curb|Rail)/.test(name)?[dongRect]:[]),
    ],
  }),roadVariant);
  const munhwa=layers.get('munhwa-stationery-frontage.glb');
  if(munhwa)munhwa.visible=has('city-detail');
  const misil=layers.get('misil-cafe-frontage.glb');
  if(misil)misil.visible=has('city-detail');
  const cafeNeung=layers.get('cafe-neung-frontage.glb');
  if(cafeNeung)cafeNeung.visible=has('city-detail');
  const ryomi=layers.get('ryomi-hanok-front.glb');
  if(ryomi)ryomi.visible=has('city-detail');
  const hwangnamSand=layers.get('hwangnam-sand-storefront.glb');
  if(hwangnamSand)hwangnamSand.visible=has('city-detail');
  const seongdongMarket=layers.get('seongdong-market-entrance.glb');
  if(seongdongMarket)seongdongMarket.visible=has('city-detail');
  const hwangnamCivic=layers.get('hwangnam-civic-exterior-city.glb');
  if(hwangnamCivic)hwangnamCivic.visible=has('city-detail');
  const dance=storefront?.getObjectByName('shop_premium-dance-studio');
  if(dance)dance.visible=!has('premium-dance-building');
  const lighthouse=layers.get('gampo-south-breakwater-lighthouse-city.glb');
  if(lighthouse)lighthouse.visible=has('gampo');
  const campgrounds=layers.get('najeong-campgrounds-city.glb');
  if(campgrounds)campgrounds.visible=has('gampo-nature-coast');
  const najeongInfo=layers.get('najeong-camp-info-exterior-city.glb');
  if(najeongInfo)najeongInfo.visible=has('gampo-nature-coast');
  const gampoBarada=layers.get('gampo-barada-frontage.glb');
  if(gampoBarada)gampoBarada.visible=has('gampo');
  const najeongFringe=layers.get('najeong-sand-fringe-city.glb');
  if(najeongFringe)najeongFringe.visible=has('gampo-nature-coast');
  const oryuPines=layers.get('oryu-pine-strips-city.glb');
  if(oryuPines)oryuPines.visible=has('gampo-nature-coast');
  const gampoMarket=layers.get('gampo-public-market-exterior-city.glb');
  if(gampoMarket)gampoMarket.visible=has('gampo');
  const cheoksa=layers.get('cheoksa-north-rock.glb');
  if(cheoksa)cheoksa.visible=has('gampo');
  const yongoreumPlaza=layers.get('gampo-yongoreum-plaza.glb');
  if(yongoreumPlaza)yongoreumPlaza.visible=has('gampo');
  const songdaemal=layers.get('songdaemal-lighthouse-exterior.glb');
  const songdaemalReady=!!songdaemal&&has('gampo');
  if(songdaemal)songdaemal.visible=songdaemalReady;
  const rockShore=layers.get('songdaemal-rock-shore.glb');
  const rockReady=songdaemalReady&&isRockCoastReady(rockShore);
  if(rockShore)rockShore.visible=rockReady;
  set('songdaemal-lighthouse-exterior',name=>({visible:!rockReady||!isLegacySongdaemalPlatform(name),cuts:[]}),
    String(rockReady));
  const gorge=layers.get('gampo-yonggul-exterior-city.glb');
  if(gorge)gorge.visible=has('gampo-nature-coast');
  set('gampo-nature-coast',name=>({
    visible:!(gorge?.visible&&/^RockGrotto_(?:Saryong|Danyong)$/.test(name)||songdaemalReady&&name==='RockShelf_Songdaemal'),
    cuts:gorge?.visible&&/^Terrain_GampoNature_암벽$/.test(name)?[yonggul]:[],
  }),[gorge?.visible,songdaemalReady].join('|'));
  set('gampo',name=>({
    visible:!(haveRoadNetwork&&/^간선_중심선/.test(name)||songdaemalReady&&/^송대말등대[ _]/.test(name)),
    cuts:[],
  }),roadVariant+'|'+songdaemalReady);
  const education=layers.get('education-exteriors.glb');
  const schoolMarker=education?.getObjectByName('Education_geunhwa-girls-middle');
  if(schoolMarker)schoolMarker.visible=!has('geunhwa-middle-exterior');
  const elementaryMarker=education?.getObjectByName('Education_hwangseong-elementary');
  if(elementaryMarker)elementaryMarker.visible=!has('hwangseong-elementary-exterior');
  const kindergartenMarker=education?.getObjectByName('Education_bulguk-kindergarten');
  if(kindergartenMarker)kindergartenMarker.visible=!has('bulguk-kindergarten-exterior');
  set('gampo-corridor',name=>{
    const cuts:Rect[]=[];
    if(/표면_링크|접속_링크|교량_태그|^(?:국도4호선_포장|감포연결_포장|OSM_교량_데크)_메시$/.test(name)){
      if(has('city-detail'))cuts.push(city);
      if(has('gampo'))cuts.push(gampo);
      if(dongRect&&name!=='OSM_교량_데크_메시'&&!/교량_태그/.test(name))cuts.push(dongRect);
    }
    // Old enlarged endpoints are diagram symbols, not physical structures.
    // At street scale they used to cover the sky above Poseok-ro.
    return {visible:!(/^(도심_연결축_시작|감포항_연결축_끝)/.test(name)||has('gampo')&&name==='감포읍'),cuts};
  },roadVariant);
  return replacedMaterials;
}

const materialStates=new WeakMap<Mesh, {vectors:Vector4[]; materials:Material[]; key:string}|null>();
function updateCuts(mesh:Mesh,cuts:Rect[]) {
  let state=materialStates.get(mesh);
  const key=cuts.map(r=>r.join(',')).join(';');
  if(!state&&!key){
    if(!materialStates.has(mesh)){
      const listed=Array.isArray(mesh.material)?mesh.material:[mesh.material];
      // Keep test/inspection metadata separate from the shader cache.
      for(const m of listed)m.userData.cityCutWindows=[];
      materialStates.set(mesh,null);
    }
    return;
  }
  if(!state){
    const array=Array.isArray(mesh.material);
    const original=Array.isArray(mesh.material)?mesh.material:[mesh.material];
    const vectors=Array.from({length:cutCapacity(cuts.length)},()=>new Vector4(1,1,-1,-1));
    const materials=original.map(m=>{
      const material=m.clone();
      material.onBeforeCompile=shader=>{
        const slots=vectors.length;
        shader.uniforms.cityWindows={value:vectors};
        shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vCityXZ;')
          .replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvCityXZ = (modelMatrix * vec4(transformed, 1.0)).xz;');
        shader.fragmentShader=shader.fragmentShader
          .replace('#include <common>','#include <common>\nvarying vec2 vCityXZ;\nuniform vec4 cityWindows['+slots+'];')
          .replace('#include <clipping_planes_fragment>',
            '#include <clipping_planes_fragment>\nfor (int i = 0; i < '+slots+'; i++) { vec4 w = cityWindows[i]; if (all(greaterThan(vCityXZ, w.xy)) && all(lessThan(vCityXZ, w.zw))) discard; }');
      };
      material.customProgramCacheKey=()=> 'city-local-overlay-v3/'+vectors.length;
      return material;
    });
    mesh.material=array?materials:materials[0];
    state={vectors,materials,key:''};
    materialStates.set(mesh,state);
  }
  if(key===state.key)return;
  state.key=key;
  const slots=cutCapacity(cuts.length);
  if(slots>state.vectors.length){
    while(state.vectors.length<slots)state.vectors.push(new Vector4(1,1,-1,-1));
    for(const m of state.materials)m.needsUpdate=true;
  }
  // Do not shrink a compiled program as assets reload; disable unused slots.
  for(let i=0;i<state.vectors.length;i++){
    const rect=cuts[i];
    if(rect)state.vectors[i].set(...rect);
    else state.vectors[i].set(1,1,-1,-1);
  }
  for(const m of state.materials)m.userData.cityCutWindows=cuts;
}

/** This low grid blends each exterior apron into the coarse district relief. */
export function makeTerrainJoin(
  {rect,nx,nz,heights,color}:{rect:readonly number[];nx:number;nz:number;heights:readonly number[];color:string},
){
  const [x0,z0,x1,z1]=rect;
  if(heights.length!==(nx+1)*(nz+1))throw new Error('Invalid terrain join grid');
  const verts:number[]=[], indices:number[]=[];
  for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){
    verts.push(x0+(x1-x0)*i/nx,heights[j*(nx+1)+i],z0+(z1-z0)*j/nz);
    if(i<nx&&j<nz){
      const a=j*(nx+1)+i,b=a+nx+1;
      indices.push(a,b,b+1,a,b+1,a+1);
    }
  }
  const g=new BufferGeometry();
  g.setAttribute('position',new Float32BufferAttribute(verts,3));
  g.setIndex(indices);g.computeVertexNormals();
  // color matches adjacent land approximately; the grade is not a survey.
  const part=new Mesh(g,new MeshStandardMaterial({color,roughness:1,polygonOffset:true,polygonOffsetFactor:1}));
  part.name='Blended terrain join';
  return part;
}

export function presentationFor(
  target:{center:Vector3;radius:number;direction:readonly [number,number,number]},
  fov:number,aspect:number,
) {
  const halfV=fov*Math.PI/360,halfH=Math.atan(Math.tan(halfV)*Math.max(.1,aspect));
  return {
    ...target,
    distance:Math.max(.011,target.radius*1.17/Math.sin(Math.min(halfV,halfH))),
    near:.00025,
    far:300,
  };
}



/** A far view may still be framed through a nearby colonnade. Heights are in view metres. */
export function detailCameraNear(distanceKm:number,nearMetres?:number){
  if(nearMetres!==undefined&&Number.isFinite(nearMetres)&&nearMetres>0){
    return Math.max(.0002,Math.min(.012,nearMetres/1000));
  }
  return Math.max(.0002,Math.min(.012,distanceKm*.025));
}
