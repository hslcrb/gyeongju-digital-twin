import {verifiedExpresswayFurniture} from './scripts/expressway-furniture-readiness.ts';
import {verifiedDongToll} from './scripts/dong-toll-approach-readiness.ts';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {deriveSkunkworksCurrentProxy} from './scripts/derive-skunkworks-current-proxy.ts';
import {proveSkunkworksSpacing} from './scripts/prove-skunkworks-spacing.ts';
import {verifiedNogokRailBridge} from './scripts/nogok-rail-bridge-readiness.ts';
import {deriveDaereungwonWall,sameVerifiedWall} from './scripts/derive-daereungwon-wall-spans.ts';
import {inspectExistingHousing} from './scripts/check-hwangseong-hyundai-host.ts';
import {proveHwangridanPocket} from './scripts/hwangridan-pocket-readiness.ts';
import {verifiedHwarangGrade} from './scripts/hwarang-grade-readiness.ts';
import {inspectGeunhwaGrade} from './scripts/geunhwa-grade-road-readiness.ts';
import {geunhwaEarthFieldReady} from './scripts/geunhwa-earth-field-readiness.ts';
import {fileURLToPath} from 'node:url';
import {proveBirdparkRoadOwnership} from './scripts/birdpark-road-ownership.ts';
import {createRoadPlantingAsset} from './scripts/road-planting-asset.ts';
import {inspectCampRoads} from './scripts/najeong-camp-road-projection.ts';
import {cheonbukRoadGate} from './scripts/cheonbuk-road-coverage.ts';
import {existsSync, readFileSync} from 'node:fs';
import {defineConfig} from 'vite';
import regionalPlaces from './src/places.json';
import {POSEOK1068_PAVING,POSEOK1068_HOST,POSEOK_MAIN_SIDEWALK,type Poseok1068Proof} from './src/poseok1068-paving.ts';
import poseok1068Place from './src/poseok1068-paving-place.json';
import poseokMainSidewalkPlace from './src/poseok-main-sidewalk-place.json';
import {deriveHwangnamBreadCurrentProxy} from './scripts/derive-hwangnam-bread-current-proxy.ts';
import {deriveLifelongCurrentProxy} from './scripts/derive-lifelong-current-proxy.ts';
import {deriveHyanggyoCurrentProxy} from './scripts/derive-hyanggyo-current-proxy.ts';
import {deriveSorabolCurrentProxy} from './scripts/derive-sorabol-current-proxy.ts';
import {deriveBusCurrentProxy,deriveEupseongCurrentProxy,deriveGyochonCurrentProxy} from './scripts/derive-gyochon-proxy-triangles.ts';

function bytes(path: string) {
  const url = new URL(path, import.meta.url);
  return existsSync(url) ? readFileSync(url) : undefined;
}
function revision(data: Buffer) {
  return createHash('sha256').update(data).digest('hex').slice(0, 12);
}

const model = bytes('./assets/gyeongju.glb');
if (!model) throw new Error('Missing regional model assets/gyeongju.glb');
const schoolFacade='./assets/geunhwa-middle-exterior.glb';
const geunhwaGrade=await inspectGeunhwaGrade({regional:model,school:bytes(schoolFacade),
  grade:bytes('./assets/geunhwa-continuous-grade.glb'),northeast:bytes('./assets/road-network-northeast.glb')})
  .catch((error:unknown)=>({ready:false,reason:error instanceof Error?error.message:'grade-proof-failed'}));
console.info('Geunhwa grade:',geunhwaGrade);
const hwangseongFacade=bytes('./assets/hwangseong-elementary-exterior.glb');
const bulgukKindFacade=bytes('./assets/bulguk-kindergarten-exterior.glb');
const education = bytes('./src/education-exteriors.json');
const additions = education && bytes('./assets/education-exteriors.glb')
  ? JSON.parse(education.toString('utf8')) as {id:string; detail:string; exteriorConfidence:string}[] : [];
if (!bytes(schoolFacade)) {
  const place=additions.find(p=>p.id==='geunhwa-girls-middle');
  if (place) {
    place.detail='여중·여고 공유 부지의 위치 표식 · 본관 외관 파일 없음';
    place.exteriorConfidence='site-marker-only';
  }
}
if(hwangseongFacade){
  const place=additions.find(p=>p.id==='hwangseong-elementary');
  if(place){
    place.detail='황성초등학교 본관 외관 · 황토빛 벽돌과 녹청색 수직창 · 공개 사진·OSM 외곽 기준';
    place.exteriorConfidence='photo-and-osm-main-exterior';
  }
}
if(bulgukKindFacade){
  const place=additions.find(p=>p.id==='bulguk-kindergarten');
  if(place){
    place.detail='불국유치원 · 2018년 공개 외관·항공영상 기반 모델 · 현재 상태 미확인';
    place.exteriorConfidence='historical-photo-and-aerial-outline';
  }
}
const city = bytes('./src/city-detail-places.json');
const cityPlaces = city && bytes('./assets/city-detail.glb') ? JSON.parse(city.toString('utf8')) : [];
type ExpressPlace = {id:string;detail:string;asset:string;frameDirection:[number,number,number]};
const expressData=bytes('./src/gyeongju-express-places.json');
const expressPlaces=expressData?(JSON.parse(expressData.toString('utf8')) as ExpressPlace[]).filter(p=>bytes('./assets/'+p.asset)):[];
const civic=bytes('./src/silla-great-bell-place.json');
const civicPlaces=civic&&bytes('./assets/silla-great-bell-city.glb')?JSON.parse(civic.toString('utf8')):[];
const museumData=bytes('./src/gyeongju-museum-places.json');
const museumPlaces=museumData&&bytes('./assets/gyeongju-museum-exterior.glb')
  ?JSON.parse(museumData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[] : [];
const nature=bytes('./src/gampo-nature-places.json');
const naturePlaces=nature&&bytes('./assets/gampo-nature-coast.glb')?JSON.parse(nature.toString('utf8')) as {
  id:string; detail:string; frameDirection:[number,number,number]
}[]:[];
const corridor = bytes('./src/gampo-corridor-places.json');
const corridorPlaces = corridor && bytes('./assets/gampo-corridor.glb') ? JSON.parse(corridor.toString('utf8')) : [];
const frontage = bytes('./src/hwangnamgwan-place.json');
const frontagePlaces = frontage && bytes('./assets/hwangnamgwan.glb') ? JSON.parse(frontage.toString('utf8')) : [];
const centers = bytes('./src/hwangridan-center-place.json');
const centerPlaces = centers && bytes('./assets/hwangridan-center.glb') ? JSON.parse(centers.toString('utf8')) : [];
type Streetfront = {
  id:string; modelNode:string; detail:string; frameDirection:[number,number,number];
  cut:[number,number,number,number];
};
const storefront=bytes('./src/hwangridan-streetfronts-places.json');
const storefronts=storefront&&bytes('./assets/hwangridan-streetfronts.glb')
  ? JSON.parse(storefront.toString('utf8')) as Streetfront[] : [];
const sipwonFrontage=bytes('./assets/gyeongju-sipwonppang-frontage.glb');
const sipwonReady=sipwonFrontage&&revision(sipwonFrontage)==='91366ac0b9e1'&&
  !!bytes('./assets/city-detail.glb')&&storefronts.some(v=>v.id==='gyeongju-sipwonppang');
const visibleStorefronts=storefronts.map(p=>p.id==='gyeongju-sipwonppang'&&sipwonReady?{
  ...p,modelNode:'gyeongju-sipwonppang-1083-frontage',
  lon:129.209664,lat:35.837858,xy:[-120.55,651.05],elevation:39.45,zoom:13,
  mapPoint:[35.837858,129.209664],
  source:'https://iaudience.kbs.co.kr/broadcast/10652',
  detail:'포석로 1083 · 2026년 공개 외관 사진과 좁은 골목 방향 기준 · 치수와 위치는 근사',
  frameDirection:[.996,.15,-.087] as [number,number,number]
}:p);
const templePlacesData=bytes('./src/bulguksa-places.json');
const templePlaces=templePlacesData&&bytes('./assets/bulguksa.glb')?JSON.parse(templePlacesData.toString('utf8')) as {
  id:string; detail:string; frameDirection:[number,number,number]
}[]:[];
const parkPlacesData=bytes('./src/gyeongju-world-park-places.json');
const parkAsset=bytes('./assets/gyeongju-world-park.glb');
const drakenPoints=bytes('./src/draken-track.json');
const drakenTrain=bytes('./assets/draken-mugunghwaho.glb');
const ktxPower=bytes('./assets/ktx-sancheon-power.glb');
const ktxCoach=bytes('./assets/ktx-sancheon-coach.glb');
const parkPlaces=parkPlacesData&&parkAsset?JSON.parse(parkPlacesData.toString('utf8')) as {
  id:string; name:string; detail:string; frameDirection:[number,number,number]
}[]:[];
const readyRide=parkAsset&&drakenPoints&&drakenTrain?{
  routeRevision:revision(drakenPoints), revision:revision(drakenTrain),
  ktx:ktxPower&&ktxCoach?{power:revision(ktxPower),coach:revision(ktxCoach)}:undefined
}:null;
if(readyRide?.ktx){
  const station=parkPlaces.find(place=>place.id==='draken-station');
  if(station){
    station.name='드라켄 · 가상 탑승';
    station.detail='드라켄 승강장 · 무궁화호 / KTX-산천';
  }
}
const birdparkRoadProof=await proveBirdparkRoadOwnership(new URL('./',import.meta.url));
const details: Record<string, unknown> = {};
const background: unknown[] = [];
function detail(ids: string[], asset: string, priority: number, note: string, frameAsset?: boolean, frameDirection?: [number,number,number], frameNode?: string, focusOnly=false) {
  if (!/^[a-z0-9-]+\.glb$/.test(asset)) throw new Error('Invalid detail asset name');
  const blob = bytes('./assets/' + asset);
  if (!blob) return;
  const spec = {asset, revision: revision(blob), priority, note, frameAsset, frameDirection, frameNode, focusOnly};
  if(!ids.length)background.push(spec);
  for (const id of ids) details[id] = spec;
}
detail(['hwangridan','central-blocks','taejong-axis'], 'city-detail.glb', 0,
  '도심 확대 · 공개 지도 윤곽 · 건물 높이와 재질은 근사');
detail(['gampo'], 'gampo.glb', 1, '감포항 확대 · 공개 지도 해안·방파제 · 시설은 근사');
detail(['bomun'],'bomun-water.glb',2,'보문호 · 공개 지도 호안 안에 재삼각화한 담수 수면 · 수심은 시각적 근사');
if(geunhwaGrade.ready)detail([],'geunhwa-continuous-grade.glb',6,'근화여중 연속 지형 · 동북 도로 원본 검증');
if(geunhwaGrade.ready&&await geunhwaEarthFieldReady(new URL('./',import.meta.url)))
  detail([],'geunhwa-earth-field.glb',7,'근화여중 공개 항공영상의 운동장 흙바닥 일부');
const furnitureData=bytes('./data/gyeongju-expressway-furniture-proof.json');
const furnitureProof=furnitureData?JSON.parse(furnitureData.toString('utf8')):null;
const furnitureReady=verifiedExpresswayFurniture(furnitureProof,bytes('./assets/gyeongju-expressways.glb'),
  model,bytes('./assets/gyeongju-expressway-furniture.glb'));
const expresswayFurnitureFiles=furnitureReady?{
  'gyeongju.glb':furnitureProof.terrainSHA256,
  'gyeongju-expressways.glb':furnitureProof.hostSHA256,
  'gyeongju-expressway-furniture.glb':furnitureProof.overlaySHA256,
}:null;
console.info('Expressway furniture:',expresswayFurnitureFiles?'CERTIFIED':'ORIGINAL RETAINED');
if(expresswayFurnitureFiles)detail([],'gyeongju-expressway-furniture.glb',9,'고속국도 1·20·65호선 · 검증한 도색 메시와 표시용 가드레일');
const dongTollData=bytes('./data/dong-toll-approach-proof.json');
const dongTollProof=verifiedDongToll(dongTollData?JSON.parse(dongTollData.toString('utf8')):null,
  name=>bytes('./assets/'+name));
console.info('Donggyeongju approach:',dongTollProof?'CERTIFIED':'OLD SURFACE KEPT');
if(dongTollProof)detail([],'dong-toll-approach.glb',6,'동경주 요금광장 진입부 · 경사와 차로 연결 보정 · 고도 근사');
for(const place of expressPlaces)detail([place.id],place.asset,6,place.detail,place.id.endsWith('toll'),place.frameDirection);
detail(['silla-great-bell'],'silla-great-bell-city.glb',5,
  '경주시 사진·OSM 기반 신라대종 종각과 공원 지면 · 단청과 부조는 근사',true,[.46,.40,1]);
const daldongnaeData=bytes('./src/daldongnae-place.json');
const daldongnaePlaces=daldongnaeData&&bytes('./assets/daldongnae-exterior.glb')
  ? JSON.parse(daldongnaeData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of daldongnaePlaces)detail([place.id],'daldongnae-exterior.glb',4,place.detail,false);
const marketData=bytes('./src/gyeongju-central-market-place.json');
const marketPlaces=marketData&&bytes('./assets/gyeongju-central-market-city.glb')
  ? JSON.parse(marketData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of marketPlaces)detail([place.id],'gyeongju-central-market-city.glb',4,place.detail,false,[.08,.22,-1]);
const localViewMetadata=regionalPlaces.flatMap(p=>{
  if(p.id==='daereungwon'&&bytes('./assets/daereungwon-exterior.glb'))return [{
    ...p,xy:[108,685],zoom:235,elevation:41.749,detail:'지도에 기록된 봉분 16곳과 야외 보행선 17구간'
  }];
  if(p.id==='munmu'&&bytes('./assets/munmu-daewangam.glb'))return [{
    ...p,xy:[24891.75,-10414],zoom:74,eyeOffsetMetres:[-73,50,77],
    detail:'봉길리 앞 대왕암의 보이는 암초와 주변 물결 · 구체 치수는 근사'
  }];
  if(p.id==='gam-eun'&&bytes('./assets/gameunsa-pagodas.glb'))return [{
    ...p,xy:[24006.1,-9320.85],zoom:63,elevation:17.0,eyeOffsetMetres:[13,24,80],
    detail:'공개 지도와 사진에 맞춘 동·서 삼층석탑과 보행선'
  }];
  if(p.id==='donggung'&&bytes('./assets/donggung-wolji.glb'))return [{
    ...p,zoom:185,detail:'실제 연못과 두 섬 · 복원 누각 세 동과 물가 석축'
  }];
  if(p.id==='station'&&bytes('./assets/gyeongju-station-exterior.glb'))return [{
    ...p,detail:'현 경주역 지상 외관 · 파형 철골 지붕·유리 전면·광장'
  }];
  return [];
});
detail(['daereungwon'],'daereungwon-exterior.glb',3,
  '대릉원 외부 · OSM 봉분 16곳과 산책로 · 천마총·황남대총의 기록 치수 참고',false,[.55,.66,1]);
const portalHostProof=bytes('./data/cheonmachong-portal-hosts.json');
const portalHostHashes=portalHostProof?JSON.parse(portalHostProof.toString('utf8')):{};
const portalReady=['city-detail.glb','daereungwon-exterior.glb','cheonmachong-portal.glb'].every(name=>{
  const data=bytes('./assets/'+name);
  return data&&portalHostHashes[name]===createHash('sha256').update(data).digest('hex');
});
const portalPlaces=portalReady?[{
  id:'cheonmachong-portal',name:'대릉원 · 천마총 외부',group:'역사 도심',
  xy:[-49.471998,707.936976],elevation:40.4,zoom:18,
  eyeOffsetMetres:[-4,1.4,15],frameFovDegrees:57,frameNearMetres:.12,
  detail:'공개 외관의 현대 석재 입면과 문턱 · 내부와 전시는 포함하지 않음',
  source:'https://access.visitkorea.or.kr/ms/detail.do?cotId=4d4046c2-28ea-4b82-b110-0ca59fd327a9',
}]:[];
for(const place of portalPlaces)detail([place.id],'cheonmachong-portal.glb',4,place.detail);
const assetsDirectory=fileURLToPath(new URL('./assets/',import.meta.url));
type ExtraPlace={id:string;detail:string;frameDirection:[number,number,number]};
async function exactFeaturePlaces<Plan>(placePath:string,asset:string,planPath:string,
    verified:(plan:Plan)=>Promise<boolean>,priority:number){
  const placeData=bytes('./src/'+placePath),plan=bytes('./data/'+planPath);
  if(!placeData||!plan||!bytes('./assets/'+asset))return [];
  let ready=false;
  try{ready=await verified(JSON.parse(plan.toString('utf8')) as Plan);}
  catch(error){console.warn(asset,'local fit held:',error instanceof Error?error.message:String(error));}
  console.info(asset,ready?'ACTIVE':'REFERENCE ONLY');
  if(!ready)return [];
  const places=JSON.parse(placeData.toString('utf8')) as ExtraPlace[];
  for(const place of places)detail([place.id],asset,priority,place.detail,false,place.frameDirection);
  return places;
}
const stonewallPlaces=await exactFeaturePlaces('daereungwon-stonewall-places.json','daereungwon-stonewall-city.glb',
  'daereungwon-stonewall-plan.json',async (p:Parameters<typeof deriveDaereungwonWall>[1]&Parameters<typeof sameVerifiedWall>[1])=>sameVerifiedWall(await deriveDaereungwonWall(assetsDirectory,p),p),7);
const housingPlaces=await exactFeaturePlaces('hwangseong-hyundai1-places.json','hwangseong-hyundai1-exterior.glb',
  'hwangseong-hyundai1-plan.json',async (p:Parameters<typeof inspectExistingHousing>[1])=>(await inspectExistingHousing(assetsDirectory,p)).clear,9);
const pocketPlaces=await exactFeaturePlaces('hwangridan-pocket-places.json','hwangridan-pocket-streetscape.glb',
  'hwangridan-pocket-plan.json',async (p:Parameters<typeof proveHwangridanPocket>[1])=>(await proveHwangridanPocket(assetsDirectory,p)).ready,8);


const seokguramData=bytes('./src/seokguram-exterior-place.json');
const seokguramPlaces=seokguramData&&bytes('./assets/seokguram-exterior.glb')
  ? JSON.parse(seokguramData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of seokguramPlaces)detail([place.id],'seokguram-exterior.glb',4,place.detail,false,[.88,.26,.46]);
const yangdongData=bytes('./src/yangdong-gwangajeong-place.json');
const yangdongPlaces=yangdongData&&bytes('./assets/yangdong-gwangajeong.glb')
  ? JSON.parse(yangdongData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of yangdongPlaces)detail([place.id],'yangdong-gwangajeong.glb',5,place.detail,false,place.frameDirection);
const lighthouseData=bytes('./src/gampo-lighthouse-place.json');
const lighthousePlaces=lighthouseData&&bytes('./assets/gampo-south-breakwater-lighthouse-city.glb')&&bytes('./assets/gampo.glb')
  ? JSON.parse(lighthouseData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of lighthousePlaces)detail([place.id],'gampo-south-breakwater-lighthouse-city.glb',5,place.detail,false,[-1,.22,.5]);
detail(['munmu'],'munmu-daewangam.glb',6,
  '문무대왕릉 대왕암 · 실제 노출 규모와 공개 사진 기반 암초·포말 · 수중 제외',false,[-.72,.43,.76]);
const artsData=bytes('./src/gyeongju-arts-center-place.json');
const artsPlaces=artsData&&bytes('./assets/gyeongju-arts-center-exterior.glb')
  ? JSON.parse(artsData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of artsPlaces)detail([place.id],'gyeongju-arts-center-exterior.glb',5,place.detail,true,[.52,.39,1]);
detail(['gam-eun'],'gameunsa-pagodas.glb',5,
  '감은사지 동·서 삼층석탑 · 두 탑 위치와 공개 보행선 · 부재 치수 근사',false,[.28,.36,1]);
const cityHallData=bytes('./src/gyeongju-cityhall-exterior-place.json');
const cityHallPlaces=cityHallData&&bytes('./assets/gyeongju-cityhall-exterior.glb')
  ? JSON.parse(cityHallData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of cityHallPlaces)detail([place.id],'gyeongju-cityhall-exterior.glb',4,place.detail,false,[.11,.18,1]);
const bonghwangData=bytes('./src/bonghwangdae-place.json');
const bonghwangPlaces=bonghwangData&&bytes('./assets/bonghwangdae-exterior.glb')
  ?JSON.parse(bonghwangData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of bonghwangPlaces)detail([place.id],'bonghwangdae-exterior.glb',5,place.detail,false,place.frameDirection);
const hwarangData=bytes('./src/hwarang-village-place.json');
const hwarangProof=bytes('./data/hwarang-grade-summary.json');
const hwarangGrade=hwarangProof&&verifiedHwarangGrade(JSON.parse(hwarangProof.toString('utf8')),
  bytes('./assets/hwarang-village-hall-grade.glb'),model,bytes('./assets/road-network-central.glb'));
const hwarangAsset=hwarangGrade?'hwarang-village-hall-grade.glb':'hwarang-village-hall.glb';
const hwarangPlaces=hwarangData&&bytes('./assets/'+hwarangAsset)
  ? (JSON.parse(hwarangData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[])
    .map(p=>hwarangGrade?{...p,...hwarangGrade,detail:'화랑전시관 외관 · 지형을 넓게 접합하고 실제 중부 노면과 진입부 높이를 대조'}:p):[];
for(const place of hwarangPlaces)detail([place.id],hwarangAsset,5,place.detail,false,place.frameDirection);
const yonggulBytes=bytes('./data/gampo-yonggul-exterior-placement.json');
type CaveView={wgs84:[number,number];focusWorld:[number,number,number];cameraExampleWorld:[number,number,number];};
const caves=yonggulBytes&&bytes('./assets/gampo-yonggul-exterior-city.glb')&&bytes('./assets/gampo-nature-coast.glb')
  ? JSON.parse(yonggulBytes.toString('utf8')) as Record<'saryong'|'danyong',CaveView>:undefined;
const yonggulPlaces=caves?([
  ['gampo-jeonchon-yonggul','전촌 용굴 해안',caves.saryong],
  ['gampo-jeonchon-danyong','전촌 단용굴 · 바다 쪽',caves.danyong],
] as const).map(([id,name,p])=>({
  id,name,group:'감포 · 해변과 자연',lat:p.wgs84[0],lon:p.wgs84[1],
  xy:[p.focusWorld[0]*1000,-p.focusWorld[2]*1000],elevation:p.focusWorld[1]*500,zoom:17,
  detail:'저작된 실제 입구 바깥 암벽 · 공개 사진과 OSM 기준, 내부와 통행 정보 제외',
  eyeOffsetMetres:p.cameraExampleWorld.map((point,i)=>(point-p.focusWorld[i])*1000),
})):[];
const oldStationData=bytes('./src/old-gyeongju-station-place.json');
const oldStationPlaces=oldStationData&&bytes('./assets/old-gyeongju-station-exterior.glb')
  ? JSON.parse(oldStationData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of oldStationPlaces)detail([place.id],'old-gyeongju-station-exterior.glb',5,place.detail,true,[-1,.31,-.23]);
const stadiumData=bytes('./src/gyeongju-civic-stadium-exterior-place.json');
const stadiumPlaces=stadiumData&&bytes('./assets/gyeongju-civic-stadium-exterior.glb')
  ? JSON.parse(stadiumData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of stadiumPlaces)detail([place.id],'gyeongju-civic-stadium-exterior.glb',5,place.detail,false,[-.7,.34,.65]);
const yangnamData=bytes('./src/yangnam-columnar-fan-place.json');
const yangnamPlaces=yangnamData&&bytes('./assets/yangnam-columnar-fan-city.glb')
  ? JSON.parse(yangnamData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of yangnamPlaces)detail([place.id],'yangnam-columnar-fan-city.glb',5,place.detail,false,[-.38,.62,.69]);
const mulneoulData=bytes('./src/bomun-mulneoul-place.json');
const mulneoulPlaces=mulneoulData&&bytes('./assets/bomun-mulneoul.glb')
  ? JSON.parse(mulneoulData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of mulneoulPlaces)detail([place.id],'bomun-mulneoul.glb',5,place.detail,false,[-.53,.39,.80]);
const donggungwonData=bytes('./src/bomun-donggungwon-place.json');
const donggungwonPlaces=donggungwonData&&bytes('./assets/bomun-donggungwon-exterior.glb')
  ? JSON.parse(donggungwonData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of donggungwonPlaces)detail([place.id],'bomun-donggungwon-exterior.glb',5,place.detail,true,[-.972,.24,-.237]);
const bomunStageData=bytes('./src/bomun-stage-place.json');
const bomunStagePlaces=bomunStageData&&bytes('./assets/bomun-stage-exterior.glb')
  ? JSON.parse(bomunStageData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of bomunStagePlaces)detail([place.id],'bomun-stage-exterior.glb',5,place.detail,false,place.frameDirection);
const gyeongjuTowerData=bytes('./src/gyeongju-tower-place.json');
const gyeongjuTowerPlaces=gyeongjuTowerData&&bytes('./assets/gyeongju-tower-city.glb')
  ? JSON.parse(gyeongjuTowerData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of gyeongjuTowerPlaces)detail([place.id],'gyeongju-tower-city.glb',5,place.detail,true,[.06,.20,-1]);
const bomunPavilionData=bytes('./src/bomun-pavilion-exterior-place.json');
const bomunPavilionPlaces=bomunPavilionData&&bytes('./assets/bomun-pavilion-exterior.glb')
  ? JSON.parse(bomunPavilionData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of bomunPavilionPlaces)detail([place.id],'bomun-pavilion-exterior.glb',4,place.detail,false,[-.8,.16,.56]);
const solgeoData=bytes('./src/solgeo-museum-exterior-place.json');
const solgeoPlaces=solgeoData&&bytes('./assets/solgeo-museum-exterior.glb')
  ? JSON.parse(solgeoData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of solgeoPlaces)detail([place.id],'solgeo-museum-exterior.glb',5,place.detail,false,[.82,.42,.48]);
const hwangnyongHistoryData=bytes('./src/hwangnyong-history-center-place.json');
const hwangnyongHistoryPlaces=hwangnyongHistoryData&&bytes('./assets/hwangnyong-history-center.glb')
  ? JSON.parse(hwangnyongHistoryData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of hwangnyongHistoryPlaces)detail([place.id],'hwangnyong-history-center.glb',4,place.detail,false,[.62,.24,.85]);
const seokbinggoData=bytes('./src/wolseong-seokbinggo-place.json');
const seokbinggoPlaces=seokbinggoData&&bytes('./assets/wolseong-seokbinggo-exterior-city.glb')
  ? JSON.parse(seokbinggoData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of seokbinggoPlaces)detail([place.id],'wolseong-seokbinggo-exterior-city.glb',4,place.detail,false,place.frameDirection);
const eastGardenData=bytes('./src/east-historic-garden-places.json');
const eastGardenPlaces=eastGardenData&&bytes('./assets/east-historic-garden.glb')
  ? JSON.parse(eastGardenData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of eastGardenPlaces)detail([place.id],'east-historic-garden.glb',7,place.detail,false,place.frameDirection);
const songdaemalData=bytes('./src/songdaemal-lighthouse-place.json');
const songdaemalPlaces=songdaemalData&&bytes('./assets/songdaemal-lighthouse-exterior.glb')&&bytes('./assets/gampo.glb')
  ? JSON.parse(songdaemalData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of songdaemalPlaces)detail([place.id],'songdaemal-lighthouse-exterior.glb',5,place.detail,false,[.77,.40,.51]);
const oryuPineData=bytes('./src/oryu-pine-strips-place.json');
const oryuPinePlaces=oryuPineData&&naturePlaces.length&&bytes('./assets/oryu-pine-strips-city.glb')
  ? JSON.parse(oryuPineData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of oryuPinePlaces)detail([place.id],'oryu-pine-strips-city.glb',5,place.detail,false,place.frameDirection);
const gyochonData=bytes('./src/gyochon-choi-exterior-place.json');
const gyochonAsset=gyochonData&&bytes('./assets/gyochon-choi-exterior.glb');
const citySource=bytes('./assets/city-detail.glb');
const hwangnamCivicData=bytes('./src/hwangnam-civic-places.json');
const hwangnamCivicPlaces=citySource&&hwangnamCivicData&&bytes('./assets/hwangnam-civic-exterior-city.glb')
  ? JSON.parse(hwangnamCivicData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of hwangnamCivicPlaces)detail([place.id],'hwangnam-civic-exterior-city.glb',5,place.detail,false,place.frameDirection);
const seongdongData=bytes('./src/seongdong-market-entrance-places.json');
const seongdongPlaces=citySource&&seongdongData&&bytes('./assets/seongdong-market-entrance.glb')
  ? JSON.parse(seongdongData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of seongdongPlaces)detail([place.id],'seongdong-market-entrance.glb',5,place.detail,false,place.frameDirection);
const munhwaData=bytes('./src/munhwa-stationery-places.json');
const munhwaPlaces=citySource&&munhwaData&&bytes('./assets/munhwa-stationery-frontage.glb')
  ? JSON.parse(munhwaData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of munhwaPlaces)detail([place.id],'munhwa-stationery-frontage.glb',5,place.detail,false,place.frameDirection);
const misilData=bytes('./src/misil-cafe-places.json');
const misilPlaces=citySource&&misilData&&bytes('./assets/misil-cafe-frontage.glb')
  ? JSON.parse(misilData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of misilPlaces)detail([place.id],'misil-cafe-frontage.glb',5,place.detail,false,place.frameDirection);
const ryomiData=bytes('./src/ryomi-hanok-front-places.json');
const ryomiPlaces=citySource&&ryomiData&&bytes('./assets/ryomi-hanok-front.glb')
  ? JSON.parse(ryomiData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of ryomiPlaces)detail([place.id],'ryomi-hanok-front.glb',5,place.detail,false,place.frameDirection);
const cafeNeungData=bytes('./src/cafe-neung-places.json');
const cafeNeungAsset=bytes('./assets/cafe-neung-frontage.glb');
const cafeNeungRoad=bytes('./assets/road-network-central.glb');
const cafeNeungPlaces=citySource&&revision(citySource)==='73be9a6e635b'&&
  cafeNeungRoad&&revision(cafeNeungRoad)==='7f6e98440fde'&&cafeNeungData&&
  cafeNeungAsset&&revision(cafeNeungAsset)==='1b5a31c3ba30'
    ? JSON.parse(cafeNeungData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of cafeNeungPlaces)detail([place.id],'cafe-neung-frontage.glb',5,place.detail,false,place.frameDirection);
const songhwaData=bytes('./src/songhwa-library-places.json');
const songhwaPlaces=songhwaData&&bytes('./assets/songhwa-library-exterior-city.glb')
  ? JSON.parse(songhwaData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of songhwaPlaces)detail([place.id],'songhwa-library-exterior-city.glb',5,place.detail,false,place.frameDirection);
if(citySource&&bytes('./assets/hwangridan-streetfronts.glb'))
  detail([],'hwangnam-jjondeugi-sign.glb',5,'포석로 1078의 확인한 흰 글자 메시 · 기존 정면 유지');
const hwangnamSandData=bytes('./src/hwangnam-sand-storefront-places.json');
const hwangnamSandPlaces=citySource&&hwangnamSandData&&bytes('./assets/hwangnam-sand-storefront.glb')
  ? JSON.parse(hwangnamSandData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of hwangnamSandPlaces)detail([place.id],'hwangnam-sand-storefront.glb',5,place.detail,false,place.frameDirection);
const gyochonProxy=citySource&&gyochonAsset?await deriveGyochonCurrentProxy(citySource):null;
const gyochonPlaces=gyochonData&&gyochonProxy
  ? JSON.parse(gyochonData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of gyochonPlaces)detail([place.id],'gyochon-choi-exterior.glb',4,place.detail,false,[.75,.31,.44]);
const tohamWoodyData=bytes('./src/toham-woody-places.json');
const tohamWoodyPlaces=tohamWoodyData&&bytes('./assets/toham-woody-slope.glb')
  ? JSON.parse(tohamWoodyData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of tohamWoodyPlaces)detail([place.id],'toham-woody-slope.glb',5,place.detail,false,place.frameDirection);
const danseokHillData=bytes('./src/danseok-hill-places.json');
const danseokHillPlaces=danseokHillData&&bytes('./assets/danseok-hill-wood-edge.glb')
  ? JSON.parse(danseokHillData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of danseokHillPlaces)detail([place.id],'danseok-hill-wood-edge.glb',5,place.detail,false,place.frameDirection);
const bukcheonFlowersData=bytes('./src/bukcheon-flower-places.json');
const bukcheonFlowersPlaces=bukcheonFlowersData&&bytes('./assets/bukcheon-flower-verge.glb')
  ? JSON.parse(bukcheonFlowersData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of bukcheonFlowersPlaces)detail([place.id],'bukcheon-flower-verge.glb',5,place.detail,false,place.frameDirection);
const gwanseongData=bytes('./src/gwanseong-places.json');
const gwanseongPlaces=gwanseongData&&bytes('./assets/gwanseong-pine-edge.glb')
  ? JSON.parse(gwanseongData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of gwanseongPlaces)detail([place.id],'gwanseong-pine-edge.glb',5,place.detail,false,place.frameDirection);
const bomunNorthData=bytes('./src/bomun-north-places.json');
const bomunNorthPlaces=bomunNorthData&&bytes('./assets/bomun-north-verge.glb')
  ? JSON.parse(bomunNorthData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of bomunNorthPlaces)detail([place.id],'bomun-north-verge.glb',5,place.detail,false,place.frameDirection);
const bomunNorthShoreData=bytes('./src/bomun-north-shore-places.json');
const bomunNorthShorePlaces=bomunNorthShoreData&&bytes('./assets/bomun-north-shore.glb')
  ? JSON.parse(bomunNorthShoreData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of bomunNorthShorePlaces)detail([place.id],'bomun-north-shore.glb',5,place.detail,false,place.frameDirection);
const oreungData=bytes('./src/oreung-places.json');
const oreungPlaces=oreungData&&bytes('./assets/oreung-exterior.glb')
  ? JSON.parse(oreungData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of oreungPlaces)detail([place.id],'oreung-exterior.glb',5,place.detail,false,place.frameDirection);
const hwangnyongRuinsData=bytes('./src/hwangnyong-ruins-place.json');
const hwangnyongRuinsPlaces=hwangnyongRuinsData&&bytes('./assets/hwangnyong-ruins-exterior.glb')
  ? JSON.parse(hwangnyongRuinsData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of hwangnyongRuinsPlaces)detail([place.id],'hwangnyong-ruins-exterior.glb',5,place.detail,false,[.73,.56,.88]);
const bonggilLandwardData=bytes('./src/bonggil-landward-places.json');
const bonggilLandwardPlaces=bonggilLandwardData&&bytes('./assets/bonggil-landward-sandscape.glb')
  ? JSON.parse(bonggilLandwardData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of bonggilLandwardPlaces)detail([place.id],'bonggil-landward-sandscape.glb',5,place.detail,false,place.frameDirection);
const haseoJinriData=bytes('./src/haseo-jinri-places.json');
const haseoJinriPlaces=haseoJinriData&&bytes('./assets/haseo-jinri-shingle.glb')
  ? JSON.parse(haseoJinriData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of haseoJinriPlaces)detail([place.id],'haseo-jinri-shingle.glb',5,place.detail,false,place.frameDirection);
const jeonchonOutcropData=bytes('./src/jeonchon-outer-rock-places.json');
const jeonchonOutcropPlaces=jeonchonOutcropData&&bytes('./assets/jeonchon-outer-rock-exposure.glb')
  ? JSON.parse(jeonchonOutcropData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of jeonchonOutcropPlaces)detail([place.id],'jeonchon-outer-rock-exposure.glb',5,place.detail,false,place.frameDirection);
const rockShoreData=bytes('./src/songdaemal-rock-place.json');
const rockShorePlaces=rockShoreData&&bytes('./assets/songdaemal-rock-shore.glb')
  ? JSON.parse(rockShoreData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of rockShorePlaces)detail([place.id],'songdaemal-rock-shore.glb',5,place.detail,false,place.frameDirection);
const cheoksaData=bytes('./src/cheoksa-north-rock-places.json');
const cheoksaPlaces=cheoksaData&&bytes('./assets/cheoksa-north-rock.glb')
  ? JSON.parse(cheoksaData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of cheoksaPlaces)detail([place.id],'cheoksa-north-rock.glb',5,place.detail,false,place.frameDirection);
const yongoreumPlazaData=bytes('./src/gampo-yongoreum-plaza-places.json');
const yongoreumPlazaPlaces=yongoreumPlazaData&&bytes('./assets/gampo-yongoreum-plaza.glb')
  ? JSON.parse(yongoreumPlazaData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of yongoreumPlazaPlaces)detail([place.id],'gampo-yongoreum-plaza.glb',5,place.detail,false,place.frameDirection);
const campGroundInfo=bytes('./data/najeong-campgrounds-metrics.json');
const campGroundPlaces=bytes('./src/najeong-campgrounds-places.json');
const campGroundAsset=bytes('./assets/najeong-campgrounds-city.glb');
type CampGroundPlace={id:string;detail:string;frameDirection:[number,number,number]};
let verifiedCampPlaces:CampGroundPlace[]=[];
if(campGroundInfo&&campGroundPlaces&&campGroundAsset&&naturePlaces.length){
  const dir=fileURLToPath(new URL('./assets/',import.meta.url));
  const p=JSON.parse(campGroundInfo.toString('utf8'));
  const proof=await inspectCampRoads(dir,p,{campgrounds:p.footprint})
    .catch(()=>({certified:false,missing:['check-error'],overlaps:-1,tested:0,reports:[]}));
  if(proof.certified)verifiedCampPlaces=JSON.parse(campGroundPlaces.toString('utf8')) as CampGroundPlace[];
  console.info('Najeong campgrounds certification:',verifiedCampPlaces.length?'ACTIVE':'REFERENCE_ONLY',
    'tested='+proof.tested,'projections='+proof.overlaps,'missing='+proof.missing.join(','));
}
for(const p of verifiedCampPlaces)detail([p.id],'najeong-campgrounds-city.glb',5,p.detail,true,p.frameDirection);
if(verifiedCampPlaces.length)detail([],'najeong-campgrounds-city.glb',5,'나정 캠핑장의 확인된 포장과 야영면');
const najeongInfoData=bytes('./src/najeong-camp-info-places.json');
const najeongInfoPlacement=bytes('./data/najeong-camp-info-placement.json');
let najeongInfoPlaces:CampGroundPlace[]=[];
if(najeongInfoData&&najeongInfoPlacement&&bytes('./assets/najeong-camp-info-exterior-city.glb')&&naturePlaces.length){
  const directory=fileURLToPath(new URL('./assets/',import.meta.url));
  const placement=JSON.parse(najeongInfoPlacement.toString('utf8'));
  const road=await inspectCampRoads(directory,placement)
    .catch(()=>({certified:false,missing:['check-error'],overlaps:-1,tested:0,reports:[]}));
  if(road.certified)najeongInfoPlaces=JSON.parse(najeongInfoData.toString('utf8'));
  console.info('Najeong kiosk certification:',najeongInfoPlaces.length?'ACTIVE':'REFERENCE_ONLY',
    'tested='+road.tested,'projections='+road.overlaps,'missing='+road.missing.join(','));
}
for(const place of najeongInfoPlaces)detail([place.id],'najeong-camp-info-exterior-city.glb',5,place.detail,false,place.frameDirection);
if(najeongInfoPlaces.length)detail([],'najeong-camp-info-exterior-city.glb',5,'나정 오토캠핑장 공개 안내실');
const gampoBaradaData=bytes('./src/gampo-barada-places.json');
const gampoBaradaPlaces=gampoBaradaData&&bytes('./assets/gampo-barada-frontage.glb')&&bytes('./assets/gampo.glb')
  ? JSON.parse(gampoBaradaData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of gampoBaradaPlaces)detail([place.id],'gampo-barada-frontage.glb',5,place.detail,false,place.frameDirection);
const najeongData=bytes('./src/najeong-sand-fringe-place.json');
const najeongFringePlaces=najeongData&&naturePlaces.length&&bytes('./assets/najeong-sand-fringe-city.glb')
  ? JSON.parse(najeongData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of najeongFringePlaces)detail([place.id],'najeong-sand-fringe-city.glb',5,place.detail,false,place.frameDirection);
const hwangseongParkData=bytes('./src/hwangseong-park-places.json');
const hwangseongParkPlaces=hwangseongParkData&&bytes('./assets/hwangseong-park-woodland.glb')
  ? JSON.parse(hwangseongParkData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of hwangseongParkPlaces)detail([place.id],'hwangseong-park-woodland.glb',5,place.detail,false,place.frameDirection);
const busData=bytes('./src/gyeongju-bus-terminals-exterior-places.json');
const busAsset=busData&&bytes('./assets/gyeongju-bus-terminals-exterior.glb');
const terminalPaintData=bytes('./src/terminal-crossing-places.json');
const terminalPaintPlaces=terminalPaintData&&bytes('./assets/terminal-crossing-paint.glb')
  ? JSON.parse(terminalPaintData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const p of terminalPaintPlaces)detail([p.id],'terminal-crossing-paint.glb',7,p.detail,false,p.frameDirection);
detail([],'terminal-crossing-paint.glb',12,'시외터미널 남쪽 강변로 · 항공에서 읽힌 도색 일부');
const transitProxy=citySource&&busAsset?await deriveBusCurrentProxy(citySource):null;
const busPlaces=busData&&transitProxy
  ? JSON.parse(busData.toString('utf8')) as {id:string;detail:string;frameDirection?:[number,number,number]}[]:[];
for(const place of busPlaces)detail([place.id],'gyeongju-bus-terminals-exterior.glb',4,place.detail,false,place.frameDirection??[.5,.26,.82]);
const eupseongData=bytes('./src/gyeongju-eupseong-place.json');
const eupseongAsset=eupseongData&&bytes('./assets/gyeongju-eupseong-exterior.glb');
const eupseongProxy=citySource&&eupseongAsset?await deriveEupseongCurrentProxy(citySource):null;
const eupseongPlaces=eupseongData&&eupseongProxy
  ? JSON.parse(eupseongData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of eupseongPlaces)detail([place.id],'gyeongju-eupseong-exterior.glb',5,place.detail,false,place.frameDirection);
const sorabolData=bytes('./src/sorabol-cultural-hall-places.json');
const sorabolAsset=sorabolData&&bytes('./assets/sorabol-cultural-hall-exterior.glb');
const sorabolProxy=citySource&&sorabolAsset?await deriveSorabolCurrentProxy(citySource,[gyochonProxy,transitProxy,eupseongProxy],console.warn):null;
if(sorabolProxy)console.info('Seorabeol exteriors: 22 owner faces matched the checked-out city.');
const sorabolPlaces=sorabolData&&sorabolProxy
  ? JSON.parse(sorabolData.toString('utf8')) as {id:string;detail:string;modelNode:string}[]:[];
for(const place of sorabolPlaces)detail([place.id],'sorabol-cultural-hall-exterior.glb',5,place.detail,false,[-.9507,.28,.3102]);
const hyanggyoData=bytes('./src/hyanggyo-daeseongjeon-places.json');
const hyanggyoAsset=hyanggyoData&&bytes('./assets/hyanggyo-daeseongjeon-exterior.glb');
const hyanggyoProxy=citySource&&hyanggyoAsset?await deriveHyanggyoCurrentProxy(citySource,[gyochonProxy,transitProxy,eupseongProxy,sorabolProxy],console.warn):null;
if(hyanggyoProxy)console.info('Hyanggyo Daeseongjeon: 16 owner faces matched the checked-out city.');
const hyanggyoPlaces=hyanggyoData&&hyanggyoProxy
  ? JSON.parse(hyanggyoData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of hyanggyoPlaces)detail([place.id],'hyanggyo-daeseongjeon-exterior.glb',5,place.detail,false,place.frameDirection);
const lifelongData=bytes('./src/gyeongju-lifelong-family-places.json');
const lifelongAsset=lifelongData&&bytes('./assets/gyeongju-lifelong-family-exterior-city.glb');
const lifelongProxy=citySource&&lifelongAsset?await deriveLifelongCurrentProxy(citySource,[gyochonProxy,transitProxy,eupseongProxy,sorabolProxy,hyanggyoProxy],console.warn):null;
if(lifelongProxy)console.info('Lifelong Family Center: 22 owner faces matched the checked-out city.');
const lifelongPlaces=lifelongData&&lifelongProxy
  ? JSON.parse(lifelongData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of lifelongPlaces)detail([place.id],'gyeongju-lifelong-family-exterior-city.glb',5,place.detail,false,place.frameDirection);
const hwangnamBreadData=bytes('./src/hwangnam-bread-main-places.json');
const hwangnamBreadAsset=hwangnamBreadData&&bytes('./assets/hwangnam-bread-main-exterior.glb');
const hwangnamBreadProxy=citySource&&hwangnamBreadAsset?await deriveHwangnamBreadCurrentProxy(citySource,[gyochonProxy,transitProxy,eupseongProxy,sorabolProxy,hyanggyoProxy,lifelongProxy],console.warn):null;
if(hwangnamBreadProxy)console.info('Hwangnam Bread main: 20 owner faces matched the checked-out city.');
const hwangnamBreadPlaces=hwangnamBreadData&&hwangnamBreadProxy
  ? JSON.parse(hwangnamBreadData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of hwangnamBreadPlaces)detail([place.id],'hwangnam-bread-main-exterior.glb',5,place.detail,false,place.frameDirection);
const skunkworksData=bytes('./src/skunkworks-hanok-places.json');
const skunkworksAsset=skunkworksData&&bytes('./assets/skunkworks-hanok-exterior.glb');
const skunkworksCandidate=citySource&&skunkworksAsset
  ? await deriveSkunkworksCurrentProxy(citySource,[gyochonProxy,transitProxy,eupseongProxy,sorabolProxy,hyanggyoProxy,lifelongProxy,hwangnamBreadProxy],console.warn):null;
const skunkworksFit=skunkworksCandidate?await proveSkunkworksSpacing(assetsDirectory,join(assetsDirectory,'skunkworks-hanok-exterior.glb'),skunkworksCandidate)
  .catch((error:unknown)=>{console.warn('Skunkworks fit held:',error);return null;}):null;
const skunkworksProxy=skunkworksFit?.ready?skunkworksCandidate:null;
console.info('Skunkworks owned frontage:',skunkworksProxy?'ACTIVE':'REFERENCE ONLY');
const skunkworksPlaces=skunkworksData&&skunkworksProxy?JSON.parse(skunkworksData.toString('utf8')) as ExtraPlace[]:[];
for(const p of skunkworksPlaces)detail([p.id],'skunkworks-hanok-exterior.glb',8,p.detail,false,p.frameDirection);
const proxyOwners=Object.fromEntries(Object.entries({
  'gyochon-choi-exterior.glb':gyochonProxy,'gyeongju-bus-terminals-exterior.glb':transitProxy,'gyeongju-eupseong-exterior.glb':eupseongProxy,
  'sorabol-cultural-hall-exterior.glb':sorabolProxy,
  'hyanggyo-daeseongjeon-exterior.glb':hyanggyoProxy,
  'gyeongju-lifelong-family-exterior-city.glb':lifelongProxy,
  'hwangnam-bread-main-exterior.glb':hwangnamBreadProxy,
  'skunkworks-hanok-exterior.glb':skunkworksProxy,
}).flatMap(([asset,p])=>p?[[asset,{cityDetailSha256:p.cityDetailSha256,meshCounts:p.meshCounts,trianglesByMesh:p.trianglesByMesh}]]:[]));
const tongiljeonData=bytes('./src/tongiljeon-place.json');
const tongiljeonPlaces=tongiljeonData&&bytes('./assets/tongiljeon-exterior.glb')
  ? JSON.parse(tongiljeonData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of tongiljeonPlaces)detail([place.id],'tongiljeon-exterior.glb',5,place.detail,false,place.frameDirection);
const sportsData=bytes('./src/gyeongju-sports-center-places.json');
const sportsPlaces=sportsData&&bytes('./assets/gyeongju-sports-center-exterior-city.glb')
  ? JSON.parse(sportsData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of sportsPlaces)detail([place.id],'gyeongju-sports-center-exterior-city.glb',5,place.detail,false,place.frameDirection);
const hicoData=bytes('./src/gyeongju-hico-exterior-place.json');
const hicoPlaces=hicoData&&bytes('./assets/gyeongju-hico-exterior.glb')
  ? JSON.parse(hicoData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of hicoPlaces)detail([place.id],'gyeongju-hico-exterior.glb',5,place.detail,false,[-.95,.32,-.17]);
const wooyangData=bytes('./src/wooyang-museum-places.json');
const wooyangPlaces=wooyangData&&bytes('./assets/wooyang-museum-exterior.glb')&&bytes('./assets/gyeongju.glb')
  ? JSON.parse(wooyangData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of wooyangPlaces)detail([place.id],'wooyang-museum-exterior.glb',5,place.detail,false,place.frameDirection);
const gampoMarketData=bytes('./src/gampo-public-market-place.json');
const gampoMarketPlaces=gampoMarketData&&bytes('./assets/gampo-public-market-exterior-city.glb')&&bytes('./assets/gampo.glb')
  ? JSON.parse(gampoMarketData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of gampoMarketPlaces)detail([place.id],'gampo-public-market-exterior-city.glb',5,place.detail,false,place.frameDirection);
const gampoOwnerSource=bytes('./src/gampo-office-proxy.json');
const gampoOfficeOwnersource=gampoOwnerSource?JSON.parse(gampoOwnerSource.toString('utf8')):undefined;
const gampoOriginal=bytes('./assets/gampo.glb');
const haveExactGampoOffice=!!(gampoOriginal&&gampoOfficeOwnersource&&bytes('./assets/gampo-office.glb')&&
  createHash('sha256').update(gampoOriginal).digest('hex')===gampoOfficeOwnersource.cityDetailSha256);
const gampoProxyOwners=haveExactGampoOffice?{'gampo-office.glb':gampoOfficeOwnersource}:{};
const gampoOfficePlacesData=bytes('./src/gampo-office-place.json');
const gampoOfficePlaces=haveExactGampoOffice&&gampoOfficePlacesData
  ? JSON.parse(gampoOfficePlacesData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of gampoOfficePlaces)detail([place.id],'gampo-office.glb',5,place.detail,false,[-.61,.25,.75]);
const seocheonData=bytes('./src/seocheon-left-bank-places.json');
const seocheonPlaces=seocheonData&&bytes('./assets/seocheon-left-bank.glb')
  ? JSON.parse(seocheonData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of seocheonPlaces)detail([place.id],'seocheon-left-bank.glb',5,place.detail,false,place.frameDirection);
const cityLibraryData=bytes('./src/gyeongju-city-library-exterior-place.json');
const cityLibraryPlaces=cityLibraryData&&bytes('./assets/gyeongju-city-library-exterior.glb')
  ? JSON.parse(cityLibraryData.toString('utf8')) as {id:string;detail:string;frameDirection?:[number,number,number]}[]:[];
for(const place of cityLibraryPlaces)detail([place.id],'gyeongju-city-library-exterior.glb',5,place.detail,false,place.frameDirection??[.56,.25,.82]);
const jeonchonPineData=bytes('./src/jeonchon-pine-grove-place.json');
const jeonchonPinePlaces=jeonchonPineData&&naturePlaces.length&&bytes('./assets/jeonchon-pine-grove-city.glb')
  ? JSON.parse(jeonchonPineData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of jeonchonPinePlaces)detail([place.id],'jeonchon-pine-grove-city.glb',5,place.detail,false,place.frameDirection);
const oksanData=bytes('./src/gyeongju-oksan-seowon-exterior-places.json');
const oksanPlaces=oksanData&&bytes('./assets/gyeongju-oksan-seowon-exterior.glb')
  ? JSON.parse(oksanData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of oksanPlaces)detail([place.id],'gyeongju-oksan-seowon-exterior.glb',5,place.detail,false,place.frameDirection??[-.8,.22,-.5]);
const sungdeokjeonData=bytes('./src/gyeongju-sungdeokjeon-exterior-place.json');
const sungdeokjeonPlaces=sungdeokjeonData&&bytes('./assets/gyeongju-sungdeokjeon-exterior.glb')
  ? JSON.parse(sungdeokjeonData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of sungdeokjeonPlaces)detail([place.id],'gyeongju-sungdeokjeon-exterior.glb',5,place.detail,false,[.86,.22,.32]);
const cheongunData=bytes('./src/cheongun-pagodas-place.json');
const cheongunPlaces=cheongunData&&bytes('./assets/cheongun-pagodas.glb')
  ? JSON.parse(cheongunData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of cheongunPlaces)detail([place.id],'cheongun-pagodas.glb',5,place.detail,false,place.frameDirection??[-.20,.20,.95]);
const yongjangData=bytes('./src/yongjang-pagoda-place.json');
const yongjangPlaces=yongjangData&&bytes('./assets/yongjang-pagoda.glb')
  ? JSON.parse(yongjangData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of yongjangPlaces)detail([place.id],'yongjang-pagoda.glb',5,place.detail,false,place.frameDirection??[-.6,.28,.74]);
const hyangdanGateData=bytes('./src/hyangdan-gate-place.json');
const hyangdanGatePlaces=hyangdanGateData&&bytes('./assets/hyangdan-gate.glb')
  ? JSON.parse(hyangdanGateData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of hyangdanGatePlaces)detail([place.id],'hyangdan-gate.glb',5,place.detail,false,place.frameDirection??[.9,.22,.31]);
const janghangData=bytes('./src/janghang-west-pagoda-place.json');
const janghangPlaces=janghangData&&bytes('./assets/janghang-west-pagoda.glb')
  ? JSON.parse(janghangData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of janghangPlaces)detail([place.id],'janghang-west-pagoda.glb',5,place.detail,false,place.frameDirection??[.25,.25,.95]);
const nawonData=bytes('./src/nawon-five-story-pagoda-place.json');
const nawonPlaces=nawonData&&bytes('./assets/nawon-five-story-pagoda.glb')
  ? JSON.parse(nawonData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of nawonPlaces)detail([place.id],'nawon-five-story-pagoda.glb',5,place.detail,false,place.frameDirection);
const postOfficeData=bytes('./src/gyeongju-post-office-exterior-place.json');
const postOfficePlaces=postOfficeData&&bytes('./assets/gyeongju-post-office-exterior.glb')
  ? JSON.parse(postOfficeData.toString('utf8')) as {id:string;detail:string;frameDirection?:[number,number,number]}[]:[];
for(const place of postOfficePlaces)detail([place.id],'gyeongju-post-office-exterior.glb',5,place.detail,false,place.frameDirection??[-.40,.31,-.90]);
const samneungData=bytes('./src/samneung-places.json');
const samneungPlaces=samneungData&&bytes('./assets/samneung-exterior.glb')
  ? JSON.parse(samneungData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of samneungPlaces)detail([place.id],'samneung-exterior.glb',5,place.detail,false,place.frameDirection);
const geumjangdaeData=bytes('./src/geumjangdae-pavilion-places.json');
const geumjangdaePlaces=geumjangdaeData&&bytes('./assets/geumjangdae-pavilion-exterior-city.glb')
  ? JSON.parse(geumjangdaeData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of geumjangdaePlaces)detail([place.id],'geumjangdae-pavilion-exterior-city.glb',5,place.detail,false,place.frameDirection);
const kimYusinData=bytes('./src/kim-yusin-tomb-places.json');
const kimYusinPlaces=kimYusinData&&bytes('./assets/kim-yusin-tomb-exterior.glb')
  ? JSON.parse(kimYusinData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of kimYusinPlaces)detail([place.id],'kim-yusin-tomb-exterior.glb',5,place.detail,false,place.frameDirection);
const wiseCentennialData=bytes('./src/wise-centennial-places.json');
const wiseCentennialPlaces=wiseCentennialData&&bytes('./assets/wise-centennial-exterior-city.glb')
  ? JSON.parse(wiseCentennialData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of wiseCentennialPlaces)detail([place.id],'wise-centennial-exterior-city.glb',5,place.detail,false,place.frameDirection);
const igyeondaeData=bytes('./src/igyeondae-pavilion-places.json');
const igyeondaePlaces=igyeondaeData&&bytes('./assets/igyeondae-pavilion-exterior-city.glb')
  ? JSON.parse(igyeondaeData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of igyeondaePlaces)detail([place.id],'igyeondae-pavilion-exterior-city.glb',5,place.detail,false,place.frameDirection);
const wonseongData=bytes('./src/wonseong-tomb-place.json');
const wonseongPlaces=wonseongData&&bytes('./assets/wonseong-tomb.glb')
  ? JSON.parse(wonseongData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of wonseongPlaces)detail([place.id],'wonseong-tomb.glb',5,place.detail,false,[.20,.24,.95]);
const oedongMarketData=bytes('./src/oedong-market-places.json');
const oedongMarketPlaces=oedongMarketData&&bytes('./assets/oedong-market-exterior-city.glb')
  ? JSON.parse(oedongMarketData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of oedongMarketPlaces)detail([place.id],'oedong-market-exterior-city.glb',5,place.detail,false,place.frameDirection);
const angangOfficeData=bytes('./src/angang-office-place.json');
const angangOfficePlaces=angangOfficeData&&bytes('./assets/angang-office.glb')
  ? JSON.parse(angangOfficeData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of angangOfficePlaces)detail([place.id],'angang-office.glb',5,place.detail,false,[-.62,.23,.73]);
const yangnamHallData=bytes('./src/yangnam-hall-places.json');
const yangnamHallPlaces=yangnamHallData&&bytes('./assets/yangnam-residents-hall-exterior-city.glb')
  ? JSON.parse(yangnamHallData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of yangnamHallPlaces)detail([place.id],'yangnam-residents-hall-exterior-city.glb',5,place.detail,false,place.frameDirection);
const cheonbukPlanBytes=bytes('./data/cheonbuk-plan.json');
const cheonbukPlacesBytes=bytes('./src/cheonbuk-community-places.json');
const cheonbukHostShas:Record<string,string>={};
let cheonbukPlaces:{id:string;detail:string;frameDirection:[number,number,number]}[]=[];
if(cheonbukPlanBytes&&cheonbukPlacesBytes&&bytes('./assets/cheonbuk-community-exterior-city.glb')){
  const access=await cheonbukRoadGate(fileURLToPath(new URL('./assets/',import.meta.url)),JSON.parse(cheonbukPlanBytes.toString('utf8')))
    .catch(()=>({ready:false,reason:'road-check-error',processed:[],testedTriangles:0,overlapTriangles:0,missing:[]}));
  if(access.ready===true&&access.processed.length===7){
    for(const entry of access.processed){
      const data=bytes('./assets/'+entry.name);
      if(data)cheonbukHostShas[entry.name]=createHash('sha256').update(data).digest('hex');
    }
    if(Object.keys(cheonbukHostShas).length===7)
      cheonbukPlaces=JSON.parse(cheonbukPlacesBytes.toString('utf8'));
  }
  console.info('Cheonbuk road certification:',cheonbukPlaces.length===2?'ACTIVE':'REFERENCE_ONLY',
    'reason='+access.reason,'tested='+access.testedTriangles,'projections='+access.overlapTriangles,
    'missing='+access.missing.map(x=>x.name).join(','));
}
for(const p of cheonbukPlaces)detail([p.id],'cheonbuk-community-exterior-city.glb',5,p.detail,false,p.frameDirection);
const sannaeOfficeData=bytes('./src/sannae-office-place.json');
const sannaeOfficePlaces=sannaeOfficeData&&bytes('./assets/sannae-office.glb')
  ? JSON.parse(sannaeOfficeData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of sannaeOfficePlaces)detail([place.id],'sannae-office.glb',5,place.detail,false,[-.22,.24,.94]);
const muyeolData=bytes('./src/muyeol-royal-tomb-places.json');
const muyeolPlaces=muyeolData&&bytes('./assets/muyeol-royal-tomb-exterior.glb')
  ? JSON.parse(muyeolData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of muyeolPlaces)detail([place.id],'muyeol-royal-tomb-exterior.glb',5,place.detail,false,place.frameDirection);
const sillaScienceData=bytes('./src/silla-science-museum-places.json');
const sillaSciencePlaces=sillaScienceData&&bytes('./assets/silla-science-museum-exterior-city.glb')
  ? JSON.parse(sillaScienceData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of sillaSciencePlaces)detail([place.id],'silla-science-museum-exterior-city.glb',5,place.detail,false,place.frameDirection);
const birdparkData=bytes('./src/gyeongju-birdpark-places.json');
const birdparkPlaces=birdparkData&&bytes('./assets/gyeongju-birdpark-exterior-city.glb')
  ? JSON.parse(birdparkData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of birdparkPlaces)detail([place.id],'gyeongju-birdpark-exterior-city.glb',5,place.detail,false,place.frameDirection);
const jungdoTowerData=bytes('./src/gyeongju-jungdo-tower-exterior-place.json');
const jungdoTowerPlaces=jungdoTowerData&&bytes('./assets/gyeongju-jungdo-tower-exterior.glb')
  ? JSON.parse(jungdoTowerData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of jungdoTowerPlaces)detail([place.id],'gyeongju-jungdo-tower-exterior.glb',5,place.detail,false,[-.87,.14,.46]);
const bomunWoodlandData=bytes('./src/bomun-woodland-places.json');
const bomunWoodlandPlaces=bomunWoodlandData&&bytes('./assets/bomun-woodland.glb')
  ? JSON.parse(bomunWoodlandData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of bomunWoodlandPlaces)detail([place.id],'bomun-woodland.glb',5,place.detail,false,place.frameDirection);
detail(['station'],'gyeongju-station-exterior.glb',5,
  '현 경주역 · 파형 철골 지붕과 광장 외관 · 코레일 사진·OSM 기준',false,[.59,.45,-.81]);
detail(['donggung'],'donggung-wolji.glb',4,'동궁과 월지 · 물가 석축과 복원 누각 세 동 · 현재 실제 해안선과 섬 윤곽',false,[1.05,.47,.64]);
detail(['museum'],'gyeongju-museum-exterior.glb',6,'국립경주박물관 전시관 네 곳 · 공개 사진 외관 재구성',true,[.55,.53,.95]);
for(const p of museumPlaces)detail([p.id],'gyeongju-museum-exterior.glb',6,p.detail,false,p.frameDirection);
for(const place of naturePlaces)detail([place.id],'gampo-nature-coast.glb',2,place.detail,false,place.frameDirection);
// Register exact cave views after the coast fallback so the shared place ID resolves to the higher-detail asset.
for(const p of yonggulPlaces)detail([p.id],'gampo-yonggul-exterior-city.glb',6,p.detail,false,[-1,.18,.2]);
detail([],'education-exteriors.glb',7,'교육시설 · 선택 외관이 없을 때 기존 위치 표기');
detail(['bulguk-kindergarten','hwangseong-elementary','geunhwa-girls-middle'],
  'education-exteriors.glb', 7, '교육시설 · 위치 표기와 공개 자료 기반 외관 도식');
// Keep the shared schematic as the build fallback if the optional facade is absent.
detail(['geunhwa-girls-middle'], 'geunhwa-middle-exterior.glb', 6,
  '근화여중 본관 외관 · 창호·시계부·벽돌턱 상세 · 공개 사진 기준', true, [-.20,.45,1]);

detail(['hwangseong-elementary'], 'hwangseong-elementary-exterior.glb', 6,
  '황성초등학교 본관 외관 · 사진과 OSM 외곽에 맞춘 근사', true, [-.12,.19,1]);

detail(['bulguk-kindergarten'],'bulguk-kindergarten-exterior.glb',6,
  '불국유치원 · 2018년 도로 외관과 공식 대표 사진의 서남쪽 창 · 현재 상태 미확인',true,[1,.32,.53]);

detail(['gampo-corridor'], 'gampo-corridor.glb', 8,
  '경주 도심–감포항 개관 · 국도4호선 기반 · 통행 안내 아님', true);

detail(['hwangnamgwan-frontage'], 'hwangnamgwan.glb', 3,
  '황남관 정면 · 실사진으로 재구성 · 치수는 근사', true, [-1,.15,.07]);

detail(['hwangridan-center'], 'hwangridan-center.glb', 4,
  '생활문화센터 · 2026년 외관 사진과 경사로 자료 · 치수 근사', true, [.35,.24,1]);
const bunhwangPlacesData=bytes('./src/bunhwangsa-place.json');
const bunhwangPlaces=bunhwangPlacesData&&bytes('./assets/bunhwangsa.glb')
  ? JSON.parse(bunhwangPlacesData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of bunhwangPlaces)detail([place.id], 'bunhwangsa.glb', 3, place.detail, false, [-.45,.34,1]);
const gyerimData=bytes('./src/gyerim-woodland-place.json');
const gyerimPlaces=gyerimData&&bytes('./assets/gyerim-woodland.glb')
  ? JSON.parse(gyerimData.toString('utf8')) as {id:string;detail:string}[]:[];
for(const place of gyerimPlaces)detail([place.id],'gyerim-woodland.glb',5,place.detail,false,[-.32,.34,1]);
detail(['cheomseongdae'], 'cheomseongdae.glb', 2,
  '첨성대 · 국가유산·공개 실측 자료 기반 · 풍화와 이음은 근사', true, [.37,.20,.98]);

detail(['woljeonggyo'], 'woljeonggyo.glb', 5,
  '월정교 · 경주시 복원 자료와 외관 사진 기반 · 부재 치수 근사', true, [-.95,.34,.50]);

const roadTiles=['northwest','northeast','southwest','southeast','central']
  .map(name=>'road-network-'+name+'.glb');
if(roadTiles.every(tile=>bytes('./assets/'+tile))){
  for(const tile of roadTiles)detail([],tile,11,'OSM 도로망 · Blender 메시');
  detail([],'road-detail.glb',12,'공개 태그 기반 차선 · 가로등 위치는 추정');
}

const edgeProofData=bytes('./data/road-ground-edges-proof.json');
const edgeModel=bytes('./assets/road-ground-edges.glb');
const edgeProof=edgeProofData?JSON.parse(edgeProofData.toString('utf8')) as {
  modelSHA256:string;roadSha256:Record<string,string>;
}:null;
const edgeRuntimeHosts=[...roadTiles,'gyeongju.glb','road-detail.glb'];
const edgeHashes=edgeProof&&edgeModel&&edgeProof.modelSHA256===createHash('sha256').update(edgeModel).digest('hex')
  &&Object.keys(edgeProof.roadSha256).length===12&&edgeRuntimeHosts.every(name=>Object.hasOwn(edgeProof.roadSha256,name))
  &&Object.entries(edgeProof.roadSha256).every(([name,sha])=>{
    if(!/^[a-z0-9-]+\.glb$/.test(name)||!/^([a-f0-9]{64})$/.test(sha))return false;
    const asset=bytes('./assets/'+name);
    return !!asset&&createHash('sha256').update(asset).digest('hex')===sha;
  })?Object.fromEntries([...edgeRuntimeHosts.map(name=>[name,edgeProof.roadSha256[name]]),['road-ground-edges.glb',edgeProof.modelSHA256]]):null;
if(edgeHashes)detail([],'road-ground-edges.glb',13,'동남 산지도로 · 지면과 연결한 노면 가장자리');

const gampoEdgeData=bytes('./data/gampo-central-edge-proof.json');
const gampoEdgeCandidate=gampoEdgeData?JSON.parse(gampoEdgeData.toString('utf8')) as import('./src/gampo-central-edge').GampoCentralEdgeProof:null;
const gampoCentralEdgeProof=gampoEdgeCandidate&&gampoEdgeCandidate.regional==='road-network-southeast.glb'&&gampoEdgeCandidate.owner==='gampo.glb'&&
  ([[gampoEdgeCandidate.regional,gampoEdgeCandidate.regionalSHA256],[gampoEdgeCandidate.owner,gampoEdgeCandidate.ownerSHA256]] as const)
    .every(([name,sha])=>{
      const source=bytes('./assets/'+name);
      return !!source&&createHash('sha256').update(source).digest('hex')===sha;
    })?{
    regional:gampoEdgeCandidate.regional,owner:gampoEdgeCandidate.owner,
    regionalSHA256:gampoEdgeCandidate.regionalSHA256,ownerSHA256:gampoEdgeCandidate.ownerSHA256,
    meshName:gampoEdgeCandidate.meshName,positionCount:gampoEdgeCandidate.positionCount,
    indexCount:gampoEdgeCandidate.indexCount,remove:gampoEdgeCandidate.remove,sourceIndices:gampoEdgeCandidate.sourceIndices,
  }:null;

const nogokData=bytes('./data/nogok-rail-bridge-metrics.json');
const nogokPlaceData=bytes('./src/nogok-rail-bridge-place.json');
const nogokProof=nogokData&&nogokPlaceData&&roadTiles.every(tile=>bytes('./assets/'+tile))
  ? verifiedNogokRailBridge(JSON.parse(nogokData.toString('utf8')),model,bytes('./assets/road-network-southwest.glb'),bytes('./assets/nogok-rail-bridge.glb')):null;
const nogokPlaces=nogokProof&&nogokPlaceData?JSON.parse(nogokPlaceData.toString('utf8')) as ExtraPlace[]:[];
for(const p of nogokPlaces)detail([p.id],'nogok-rail-bridge.glb',7,p.detail,false,p.frameDirection);
const oedongEnvelopeData=bytes('./data/oedong-seongu-envelope-fit.json');
const oedongEnvelopeLabel=bytes('./src/oedong-seongu-envelope-place.json');
const oedongEnvelopeProof=oedongEnvelopeData?JSON.parse(oedongEnvelopeData.toString('utf8')) as {
  roadOverlapM2:number;otherGeometryOverlapM2:number;roadNearestM:number;reviewedAssets:{name:string;sha256:string}[]
}:null;
const oedongEnvelopeGeometry=bytes('./assets/oedong-seongu-envelope.glb');
const oedongEnvelopeReady=!!oedongEnvelopeGeometry
  &&createHash('sha256').update(oedongEnvelopeGeometry).digest('hex')==='3f25312f72e12e02709660d720587bfccf8782ee47b6b681161793ccf398add5'
  &&!!oedongEnvelopeProof&&oedongEnvelopeProof.roadOverlapM2===0&&oedongEnvelopeProof.otherGeometryOverlapM2===0
  &&oedongEnvelopeProof.roadNearestM>4&&oedongEnvelopeProof.reviewedAssets.length>=10
  &&oedongEnvelopeProof.reviewedAssets.every(row=>{
    if(!/^[a-z0-9-]+\.glb$/.test(row.name))return false;
    const data=bytes('./assets/'+row.name);
    return !!data&&createHash('sha256').update(data).digest('hex')===row.sha256;
  });
console.info('Oedong GIS envelope:',oedongEnvelopeReady?'AVAILABLE ON FOCUS':'REFERENCE ONLY');
const oedongEnvelopePlaces=oedongEnvelopeReady&&oedongEnvelopeLabel
  ?JSON.parse(oedongEnvelopeLabel.toString('utf8')) as ExtraPlace[]:[];
for(const p of oedongEnvelopePlaces)detail([p.id],'oedong-seongu-envelope.glb',10,p.detail,false,p.frameDirection,undefined,true);
const taggedRoadData=bytes('./src/wonhwa-tagged-road-places.json');
const taggedRoadPlaces=taggedRoadData&&roadTiles.every(tile=>bytes('./assets/'+tile))&&bytes('./assets/road-detail.glb')&&bytes('./assets/tagged-road-features.glb')
  ? JSON.parse(taggedRoadData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const p of taggedRoadPlaces)detail([p.id],'tagged-road-features.glb',14,p.detail,false,p.frameDirection);

const poseokHost=bytes('./assets/'+POSEOK1068_HOST);
const observedSha=(input:Buffer)=>createHash('sha256').update(input).digest('hex');
const poseokHostSha=poseokHost&&observedSha(poseokHost);
function verifiedPoseokSurface(asset:string):Poseok1068Proof|null{
  const mesh=bytes('./assets/'+asset), proof=mesh&&bytes('./data/'+asset.replace(/\.glb$/,'-proof.json'));
  if(!proof||!mesh||!poseokHostSha)return null;
  const candidate=JSON.parse(proof.toString('utf8')) as Poseok1068Proof;
  return candidate.ownerSHA256===poseokHostSha&&candidate.modelSHA256===observedSha(mesh)
    ? {modelSHA256:candidate.modelSHA256,ownerSHA256:poseokHostSha}:null;
}
const poseokProof=verifiedPoseokSurface(POSEOK1068_PAVING);
const poseokMainSidewalkProof=verifiedPoseokSurface(POSEOK_MAIN_SIDEWALK);
const poseokPavingPlaces=poseokProof?poseok1068Place:[];
const poseokMainSidewalkPlaces=poseokMainSidewalkProof?poseokMainSidewalkPlace:[];
for(const [asset,places] of [[POSEOK1068_PAVING,poseokPavingPlaces],[POSEOK_MAIN_SIDEWALK,poseokMainSidewalkPlaces]] as const)
  for(const place of places)detail([place.id],asset,10,place.detail,false,
    [place.frameDirection[0],place.frameDirection[1],place.frameDirection[2]]);

const roadStreetPlace=bytes('./assets/road-streetscape.glb') ? [{"id":"poseok-cheomseong-crossing","name":"포석로·첨성로 교차로","group":"황리단길 · 거리 설비","lat":35.8330153,"lon":129.2095008,"zoom":12,"detail":"한국형 도로명판·가로 신호기·연석·노면 단면 · 공개 지도 기반 근사","xy":[-135.305,112.832],"elevation":37.7085},{"id":"poseok-paving","name":"포석로1050번길 · 포장 골목","group":"황리단길 · 거리 설비","lat":35.83501134,"lon":129.21417291,"zoom":8,"detail":"OSM 포장 태그 · 독립 3D 석재 포장 블록","xy":[286.359,334.656],"elevation":43.2382}] : [];
detail(roadStreetPlace.map(p=>p.id),'road-streetscape.glb',13,
  '경주 도심 도로명판·신호등·포장 메시 · 공개 위치 기반, 세부 위치 근사',false,[-.54,.27,.80]);

detail([],'poseok-lane-markings.glb',14,'포석로·첨성로 접근 차선 · 노면 도색 위치와 형식은 추정');

detail(['bulguksa'],'bulguksa.glb',5,
  '불국사 외부 · 국가유산 도면·현황 및 공개 지도 기반 · 치수 근사',true,[.60,.46,1]);
for(const place of templePlaces)
  detail([place.id],'bulguksa.glb',5,place.detail,false,place.frameDirection);
for(const place of parkPlaces){
  if(place.id==='draken-station'&&!readyRide)continue;
  detail([place.id],'gyeongju-world-park.glb',10,place.detail,false,place.frameDirection);
}
for(const place of visibleStorefronts){
  const asset=place.id==='gyeongju-sipwonppang'&&sipwonReady?'gyeongju-sipwonppang-frontage.glb':'hwangridan-streetfronts.glb';
  detail([place.id],asset,4,place.detail,true,place.frameDirection,place.modelNode);
}
if(sipwonReady)detail([],'gyeongju-sipwonppang-frontage.glb',5,'포석로 1083 외관 · 확인한 간판과 벽면, 치수 근사');

detail(['premium-dance-studio'],'premium-dance-building.glb',4,
  '중앙로29번길 4 · 2층 학원 · 2024-10-31 로드뷰 대조 동쪽 외관 · 높이·치수 근사',true,[1,.23,.22]);

export default defineConfig({
  base:'./', publicDir:'assets', server:{fs:{strict:true}},
  // Keep the versioned renderer reusable across asset and place changes.
  build:{rollupOptions:{output:{manualChunks(id){
    const name=id.replaceAll('\\','/');
    if(name.includes('/node_modules/three/build/')||name.includes('/node_modules/three/src/'))return 'viewer-three-core';
  }}}},

  plugins:[{name:'preload-regional-world',transformIndexHtml(_html,context){
    // The same revision and credential mode as modelResponse; no alternate URL.
    if(!context.bundle)return;
    return [{tag:'link',injectTo:'head',attrs:{rel:'preload',as:'fetch',
      href:'./gyeongju.glb?v='+revision(model),crossorigin:'anonymous',fetchpriority:'low',media:'(min-width: 691px) and (pointer: fine)'}}];
  }},createRoadPlantingAsset(new URL('./',import.meta.url)),{name:'draken-authoring-route',
    generateBundle(){
      if(readyRide&&drakenPoints)this.emitFile({type:'asset',fileName:'draken-track.json',source:drakenPoints});
    },
    configureServer(server){
      server.middlewares.use('/draken-track.json',(_req,res,next)=>{
        if(!readyRide||!drakenPoints)return next();
        res.setHeader('Content-Type','application/json');res.end(drakenPoints);
      });
    },
  }],
  define:{
    __MODEL_REVISION__:JSON.stringify(revision(model)),
    __DETAIL_LAYERS__:JSON.stringify(details),
    __BACKGROUND_LAYERS__:JSON.stringify(background),
    __DRAKEN_RIDE__:JSON.stringify(readyRide),
    __SHOP_CUTS__:JSON.stringify(storefronts.map(v=>v.cut)),
    __CITY_PROXY_OWNERS__:JSON.stringify(proxyOwners),
    __GAMPO_PROXY_OWNERS__:JSON.stringify(gampoProxyOwners),
    __ROAD_GROUND_EDGE_HASHES__:JSON.stringify(edgeHashes),
    __EXPRESSWAY_FURNITURE__:JSON.stringify(expresswayFurnitureFiles),
    __DONG_TOLL_PROOF__:JSON.stringify(dongTollProof),
    __NOGOK_PROOF__:JSON.stringify(nogokProof),
    __POSEOK1068_PROOF__:JSON.stringify(poseokProof),
    __POSEOK_MAIN_SIDEWALK_PROOF__:JSON.stringify(poseokMainSidewalkProof),
    __GAMPO_CENTRAL_EDGE_PROOF__:JSON.stringify(gampoCentralEdgeProof),
    __BIRDPARK_ROAD_PROOF__:JSON.stringify(birdparkRoadProof),
    __CHEONBUK_ROAD_HOSTS__:JSON.stringify(cheonbukPlaces.length?cheonbukHostShas:{}),
    __EXTRA_PLACES__:JSON.stringify([...cityPlaces, ...additions, ...corridorPlaces, ...naturePlaces.filter(p=>!yonggulPlaces.some(q=>q.id===p.id)), ...museumPlaces, ...civicPlaces, ...yonggulPlaces,...expressPlaces, ...frontagePlaces, ...centerPlaces, ...visibleStorefronts,...hwangnamCivicPlaces,...hwangnamBreadPlaces,...skunkworksPlaces,...hwangnamSandPlaces,...ryomiPlaces,...cafeNeungPlaces,...misilPlaces,...munhwaPlaces,...templePlaces,...bunhwangPlaces,...marketPlaces,...daldongnaePlaces,...stonewallPlaces,...portalPlaces,...housingPlaces,...pocketPlaces,...seongdongPlaces,...seokguramPlaces,...yangdongPlaces,...hyangdanGatePlaces,...cityHallPlaces,...oldStationPlaces,...stadiumPlaces,...sportsPlaces,...artsPlaces,...hwarangPlaces,...bonghwangPlaces,...mulneoulPlaces,...donggungwonPlaces,...birdparkPlaces,...bomunStagePlaces,...gyeongjuTowerPlaces,...bomunPavilionPlaces,...solgeoPlaces,...hwangnyongHistoryPlaces,...hwangnyongRuinsPlaces,...seokbinggoPlaces,...eastGardenPlaces,...songdaemalPlaces,...oryuPinePlaces,...jeonchonPinePlaces,...bonggilLandwardPlaces,...najeongFringePlaces,...verifiedCampPlaces,...najeongInfoPlaces,...gampoBaradaPlaces,...yongoreumPlazaPlaces,...cheoksaPlaces,...rockShorePlaces,...jeonchonOutcropPlaces,...haseoJinriPlaces,...gyochonPlaces,...hyanggyoPlaces,...oreungPlaces,...bomunNorthShorePlaces,...bomunNorthPlaces,...gwanseongPlaces,...bukcheonFlowersPlaces,...danseokHillPlaces,...tohamWoodyPlaces,...sungdeokjeonPlaces,...oksanPlaces,...samneungPlaces,...hwangseongParkPlaces,...cityLibraryPlaces,...songhwaPlaces,...sorabolPlaces,...lifelongPlaces,...tongiljeonPlaces,...bomunWoodlandPlaces,...jungdoTowerPlaces,...sillaSciencePlaces,...hicoPlaces,...wooyangPlaces,...gampoMarketPlaces,...gampoOfficePlaces,...seocheonPlaces,...eupseongPlaces,...postOfficePlaces,...nawonPlaces,...cheongunPlaces,...janghangPlaces,...yongjangPlaces,...muyeolPlaces,...wonseongPlaces,...sannaeOfficePlaces,...cheonbukPlaces,...angangOfficePlaces,...yangnamHallPlaces,...oedongMarketPlaces,...kimYusinPlaces,...wiseCentennialPlaces,...geumjangdaePlaces,...igyeondaePlaces,...busPlaces,...terminalPaintPlaces,...yangnamPlaces,...lighthousePlaces,...localViewMetadata,...gyerimPlaces,...roadStreetPlace,...poseokPavingPlaces,...poseokMainSidewalkPlaces,...taggedRoadPlaces,...nogokPlaces,...oedongEnvelopePlaces,...parkPlaces.filter(p=>p.id!=='world'&&(p.id!=='draken-station'||readyRide))]),
  },
});

