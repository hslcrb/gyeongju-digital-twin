import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Group,Mesh,BoxGeometry,MeshStandardMaterial,Vector3} from 'three';
import {loadSource} from './load-source.mjs';
const {createContinuousWorld,presentationFor,applyWorldComposition,makeTerrainJoin,detailCameraNear}=await loadSource('../src/continuous-world.ts');
const layer=(asset, priority=0)=>({asset,revision:'rev',priority});
const groupWith=(...names)=>{
  const g=new Group();const m=new MeshStandardMaterial();
  for(const name of names){const n=new Mesh(new BoxGeometry(),m);n.name=name;g.add(n);}
  return g;
};
test('all mounted details remain in one world through camera selection and retries',async()=>{
  const attempts={};const root=new Group();
  let failure;
  const world=createContinuousWorld(root,async spec=>{
    attempts[spec.asset]=(attempts[spec.asset]??0)+1;
    if(spec.asset==='c'&&attempts.c===1)throw Error('expired');
    const model=new Group();model.position.set(Number(spec.priority),7,-3);return model;
  },(spec,model,error)=>{if(error)failure=error});
  const a=layer('a',1),b=layer('b',2),c=layer('c',3);
  await Promise.all([world.ensure(a),world.ensure(a),world.ensure(b),world.ensure(c)]);
  assert.equal(failure.message,'expired');assert.equal(root.children.length,2);
  assert.equal(world.get(a).position.x,1);assert.equal(world.get(b).position.x,2);
  await world.ensure(c);await world.ensure(a);
  assert.deepEqual(attempts,{a:1,b:1,c:2});assert.equal(root.children.length,3);
  assert.ok(root.children.every(o=>o.visible&&o.parent===root));
});
test('regional and detailed ground survive, with local cuts and only duplicate landmark meshes hidden',()=>{
  const base=groupWith('terrain','motorway','첨성대_하부_사각_받침','월정교_하부','경주역_지붕_개념');
  const tabs=new Map([['gyeongju.glb',base]]);
  applyWorldComposition(tabs);
  assert.ok(base.children.every(x=>x.visible));
  const city=groupWith('terrainland','building-facadesfacade_grey','streetsasphalt');
  tabs.set('city-detail.glb',city);tabs.set('cheomseongdae.glb',groupWith('detail'));tabs.set('gampo.glb',groupWith('detail'));tabs.set('hwangnamgwan.glb',groupWith('detail')); 
  applyWorldComposition(tabs);
  assert.equal(base.children[0].visible,true); assert.equal(base.children[1].visible,true);
  assert.equal(base.children[2].visible,false);assert.equal(base.children[3].visible,true);assert.equal(base.children[4].visible,true);
  assert.equal(base.children[0].material.userData.cityCutWindows.length,2);
  assert.equal(city.children[0].material.userData.cityCutWindows.length,0);
  assert.equal(city.children[1].material.userData.cityCutWindows.length,1);
  assert.equal(city.children[2].material.userData.cityCutWindows.length,0);
  const schema={vertexShader:'#include <common>\n#include <worldpos_vertex>',fragmentShader:'#include <common>\n#include <clipping_planes_fragment>',uniforms:{}};
  base.children[0].material.onBeforeCompile(schema);
  assert.match(schema.fragmentShader,/discard/);
  assert.equal(schema.uniforms.cityWindows.value.length,4);
  assert.deepEqual(base.children[4].material.userData.cityCutWindows,[]);
});
test('camera framing neither switches worlds nor cuts off the distant city',()=>{
  const vector=new Vector3(0,0,0);
  const s=presentationFor({center:vector,radius:.07,direction:[-.2,.16,1]},42,.55);
  assert.ok(s.distance>.07);assert.ok(s.far>=150);assert.ok(s.near<.001);
});
test('local elevation join is an upward-facing mesh with a closed ground patch',()=>{
  const patch=makeTerrainJoin({rect:[.6,.2,.7,.4],nx:1,nz:1,heights:[.09,.09,.08,.08],color:'#859a75'});
  assert.equal(patch.geometry.index.count,6);
  assert.ok(patch.geometry.getAttribute('normal').getY(0)>.9);
});
test('a missing road tile retains the legacy roads; the full network is activated together',()=>{
  const base=groupWith('primary','rail','경주역_지붕_개념');
  const tabs=new Map([['gyeongju.glb',base]]);
  for(const id of ['northwest','northeast','southwest','southeast']){
    tabs.set('road-network-'+id+'.glb',groupWith('Surface'));
  }
  applyWorldComposition(tabs);
  assert.ok(base.children.every(o=>o.visible));
  assert.equal(tabs.get('road-network-northwest.glb').visible,false);
  tabs.set('road-network-central.glb',groupWith('Surface'));
  applyWorldComposition(tabs);
  assert.equal(base.children[0].visible,false);
  assert.equal(base.children[1].visible,true);
  assert.equal(tabs.get('road-network-northwest.glb').visible,true);
});


test('all eight mapped addresses retain their proxy cuts with adjacent landmarks',()=>{
  const city=groupWith('building-facades', 'streetsasphalt');
  const tabs=new Map([
    ['city-detail.glb',city],['hwangnamgwan.glb',groupWith('gate')],
    ['hwangridan-center.glb',groupWith('center')],['woljeonggyo.glb',groupWith('bridge')],
    ['hwangridan-streetfronts.glb',groupWith('shops')],
  ]);
  const cuts=Array.from({length:8},(_,i)=>[i,i,i+1,i+1]);
  applyWorldComposition(tabs,cuts);
  const mat=city.children[0].material;
  const shader={vertexShader:'#include <common>',fragmentShader:'#include <common>',uniforms:{}};
  mat.onBeforeCompile(shader);
  assert.equal(mat.userData.cityCutWindows.length,11);
  assert.deepEqual(shader.uniforms.cityWindows.value[10].toArray(),[7,7,8,8]);
  assert.equal(city.children[1].material.userData.cityCutWindows.length,1);
  assert.ok(!city.children[1].material.userData.cityCutWindows.some(r=>r[0]===7));
});

test('Gampo actual coastline hides the oversized conceptual harbour symbol, not the sea',()=>{
  const line=groupWith('감포읍','국도_표면_링크');
  const coast=groupWith('동해_수심');
  const map=new Map([['gampo-corridor.glb',line],['gampo.glb',coast]]);
  applyWorldComposition(map);
  assert.equal(line.children[0].visible,false);
  assert.equal(coast.children[0].visible,true);
});

test('the yellow civic boundary is map-only; cut physical corridor behind real Gampo roads',()=>{
  const regional=groupWith('경주시_외곽선','동해_수평면');
  const gampo=groupWith('감포_도로_아스팔트_폐합_볼륨');
  const corridor=groupWith('국도4호선_포장_메시','감포연결_포장_메시','OSM_교량_데크_메시');
  const layers=new Map([['gyeongju.glb',regional],['gampo.glb',gampo],['gampo-corridor.glb',corridor]]);
  applyWorldComposition(layers);
  assert.equal(regional.children[0].visible,false);
  assert.equal(regional.children[1].visible,true);
  assert.equal(gampo.children[0].visible,true);
  assert.ok(corridor.children.every(n=>n.material.userData.cityCutWindows.some(r=>r[0]===25)));
});

test('Bulguksa replaces only the regional temple proxy and its local terrain window after detail load',()=>{
  const regional=groupWith('경주시_전역_Copernicus_DSM','불국사_목가구_개념','석굴암_표식','primary');
  const temple=groupWith('Terrain_Bulguksa_apron');
  const map=new Map([['gyeongju.glb',regional]]);
  applyWorldComposition(map);
  assert.ok(regional.children.every(n=>n.visible));
  map.set('bulguksa.glb',temple);
  applyWorldComposition(map);
  assert.equal(regional.children[1].visible,false);
  assert.equal(regional.children[2].visible,true);
  assert.equal(regional.children[3].visible,true);
  assert.deepEqual(regional.children[0].material.userData.cityCutWindows,[[10.792,4.522,11.026,4.746]]);
  assert.equal(temple.children[0].visible,true);
});

test('local Gampo asphalt survives even when all nationwide road tiles stream in',()=>{
  const coast=groupWith('감포_도로_아스팔트_폐합_볼륨');
  const layers=new Map([['gampo.glb',coast]]);
  for(const tile of ['northwest','northeast','southwest','southeast','central']){
    layers.set('road-network-'+tile+'.glb',groupWith('Surface_Road','DeckEdge_Guard'));
  }
  applyWorldComposition(layers);
  assert.equal(coast.children[0].visible,true);
  const tile=layers.get('road-network-southeast.glb');
  assert.equal(tile.visible,true);
  assert.deepEqual(tile.children[0].material.userData.cityCutWindows,[[25,1.75,27.375,4]]);
  assert.deepEqual(tile.children[1].material.userData.cityCutWindows,[]);
});

test('beach insets replace only the matching regional ground and sea windows; harbour and roads remain',()=>{
 const regional=groupWith('Copernicus_DSM','동해_수평면','primary');
 const harbour=groupWith('동해_수심','감포_도로_아스팔트_폐합_볼륨');
 const coast=groupWith('Terrain_GampoNature_남부','BeachDry_Oryu');
 const layers=new Map([['gyeongju.glb',regional],['gampo.glb',harbour]]);
 applyWorldComposition(layers);
 assert.equal(regional.children[0].material.userData.cityCutWindows.length,1);
 layers.set('gampo-nature-coast.glb',coast);applyWorldComposition(layers);
 const expected=[[25,1.75,27.375,4],[25.20,4.60,25.75,5.65],[26.78,.70,27.38,1.65],[25.82,4.33,26.15,4.54]];
 assert.deepEqual(regional.children[0].material.userData.cityCutWindows,expected);
 assert.deepEqual(regional.children[1].material.userData.cityCutWindows,expected);
 assert.deepEqual(regional.children[2].material.userData.cityCutWindows,expected.slice(0,1));
 assert.ok(harbour.children.every(p=>p.visible));
});

test('loaded highway and Gyeongju gate replace exclusively their own regional symbols and keep other traffic',()=>{
 const sample=groupWith('motorway','motorway_link','primary','rail','요금소_포장_광장과_테이퍼','경주_요금소_횡단_캐노피','경주역_지붕_개념');
 const m=new Map([['gyeongju.glb',sample]]);
 applyWorldComposition(m);assert.ok(sample.children.every(c=>c.visible));
 m.set('gyeongju-expressways.glb',groupWith('Expressway_Main_1'));applyWorldComposition(m);
 assert.deepEqual(sample.children.map(c=>c.visible),[false,false,true,true,true,true,true]);
 m.set('gyeongju-toll.glb',groupWith('Roof'));applyWorldComposition(m);
 assert.deepEqual(sample.children.map(c=>c.visible),[false,false,true,true,false,false,true]);
});

test('museum footprint switches just its courtyard terrain after the real mesh loads',()=>{
 const base=groupWith('Copernicus_DSM','primary','동해_수평면');
 const m=new Map([['gyeongju.glb',base]]);
 applyWorldComposition(m);assert.ok(base.children.every(n=>n.visible));
 m.set('gyeongju-museum-exterior.glb',groupWith('Terrain_Museum_Courtyard'));applyWorldComposition(m);
 assert.deepEqual(base.getObjectByName('Copernicus_DSM').material.userData.cityCutWindows,[[1.393,.218,1.651,.417]]);
 assert.deepEqual(base.getObjectByName('primary').material.userData.cityCutWindows,[]);
 assert.deepEqual(base.getObjectByName('동해_수평면').material.userData.cityCutWindows,[]);
});

test('the academy replacement switches only the studio storefront object',()=>{
 const base=groupWith('shop_premium-dance-studio','shop_hwangnam-toad');
 const m=new Map([['hwangridan-streetfronts.glb',base]]);
 applyWorldComposition(m);
 assert.ok(base.children.every(n=>n.visible));
 m.set('premium-dance-building.glb',groupWith('Premium_Dance_Address'));applyWorldComposition(m);
 assert.deepEqual(base.children.map(n=>n.visible),[false,true]);
});

test('Silla Bell replaces only the 24 by 26 metre city terrain and building window',()=>{
 const city=groupWith('terrainland','building-facades','streetsasphalt');
 const m=new Map([['city-detail.glb',city]]);
 applyWorldComposition(m);
 assert.ok(city.children.every(o=>!o.material.userData.cityCutWindows.length));
 m.set('silla-great-bell-city.glb',groupWith('pavilion'));applyWorldComposition(m);
 for(const o of city.children.slice(0,2))assert.deepEqual(o.material.userData.cityCutWindows,[[.0712116449,-.944619556,.0952116449,-.918619556]]);
 assert.deepEqual(city.children[2].material.userData.cityCutWindows,[]);
});

test('the sloped kindergarten site patch preserves roadway and the surrounding DSM',()=>{
 const base=groupWith('Copernicus_DSM','primary');
 const m=new Map([['gyeongju.glb',base]]);
 applyWorldComposition(m);assert.deepEqual(base.children[0].material.userData.cityCutWindows,[]);
 m.set('bulguk-kindergarten-exterior.glb',groupWith('Terrain_BulgukKindergarten_Apron'));
 applyWorldComposition(m);
 assert.deepEqual(base.children[0].material.userData.cityCutWindows,[[2.516,-2.081,2.575,-2.017]]);
 assert.deepEqual(base.children[1].material.userData.cityCutWindows,[]);
});

test('night exterior substitutions retire only their explicit proxies and use every required cut',()=>{
 const base=groupWith('Copernicus_DSM','동궁과_월지_하부','경주역_역동_개념','경주역_지붕_개념','수역_28419792','primary');
 const city=groupWith('building-facadesfacade_grey','terrainland','streetsasphalt','flat-roofsroof_red');
 const m=new Map([['gyeongju.glb',base],['city-detail.glb',city]]);
 const shops=Array.from({length:8},(_,i)=>[i,i,i+.4,i+.4]);
 for(const name of ['hwangnamgwan','hwangridan-center','woljeonggyo','hwangridan-streetfronts','silla-great-bell-city'])m.set(name+'.glb',groupWith('detail'));
 applyWorldComposition(m,shops);
 assert.ok(base.children.slice(1).every(o=>o.visible));
 assert.equal(city.children[0].material.userData.cityCutWindows.length,12);
 const prior=city.children.slice(1,3).map(o=>o.material.userData.cityCutWindows);
 for(const name of ['gyeongju-station-exterior','donggung-wolji','gyeongju-central-market-city'])m.set(name+'.glb',groupWith('detail'));
 applyWorldComposition(m,shops);
 assert.deepEqual(base.children.slice(1).map(n=>n.visible),[false,false,false,true,true]);
 assert.ok(base.children[0].material.userData.cityCutWindows.some(r=>r[0]===1.225));
 assert.equal(city.children[0].material.userData.cityCutWindows.length,13);
 assert.deepEqual(city.children[0].material.userData.cityCutWindows.at(-1),[-.46113,-1.40388,-.39811,-1.39560]);
 assert.deepEqual(city.children.slice(1,3).map(o=>o.material.userData.cityCutWindows),prior);
 assert.equal(city.children[3].material.userData.cityCutWindows.length,13);
});

test('the lighthouse does not hang above water unless its real Gampo breakwater is present',()=>{
 const model=groupWith('tower');
 const m=new Map([['gampo-south-breakwater-lighthouse-city.glb',model]]);
 applyWorldComposition(m);
 assert.equal(model.visible,false);
 m.set('gampo.glb',groupWith('감포·척사 방파제'));
 applyWorldComposition(m);
 assert.equal(model.visible,true);
});

test('verified Yonggul exterior replaces only the two proxies and its local cliff heightfield',()=>{
 const coast=groupWith('Terrain_GampoNature_암벽','Terrain_GampoNature_남부','RockGrotto_Saryong','RockGrotto_Danyong','동해_수평면_자연해안_암벽');
 const model=groupWith('exterior');
 const m=new Map([['gampo-yonggul-exterior-city.glb',model]]);
 applyWorldComposition(m);assert.equal(model.visible,false);
 m.set('gampo-nature-coast.glb',coast);applyWorldComposition(m);
 assert.equal(model.visible,true);
 assert.deepEqual(coast.children.map(i=>i.visible),[true,true,false,false,true]);
 assert.equal(coast.children[0].material.userData.cityCutWindows.length,1);
 assert.equal(coast.children.at(-1).material.userData.cityCutWindows.length,0);
});

test('unrelated layers do not walk immutable GLB subtrees, but geometry dependencies, cut variants and replacement groups do',()=>{
 const regional=groupWith('Copernicus_DSM','경주역_지붕_개념','동해_수평면');
 const city=groupWith('building-facadesfacade_grey','terrainland','streetsasphalt');
 const coast=groupWith('Terrain_GampoNature_암벽','RockGrotto_Saryong');
 const taps=new Map();
 function watch(g){
   let count=0;
   for(const child of g.children){const traverse=child.traverse;child.traverse=function(fn){count++;return traverse.call(this,fn);};}
   return ()=>count;
 }
 const br=watch(regional),bc=watch(city),bs=watch(coast);
 taps.set('gyeongju.glb',regional);taps.set('city-detail.glb',city);taps.set('gampo-nature-coast.glb',coast);
 applyWorldComposition(taps);
 const first=[br(),bc(),bs()];
 taps.set('gyeongju-cityhall-exterior.glb',groupWith('public outside'));
 taps.set('gyeongju-arts-center-exterior.glb',groupWith('separate world asset'));
 applyWorldComposition(taps);
 assert.deepEqual([br(),bc(),bs()],first);
 taps.set('gyeongju-station-exterior.glb',groupWith('station'));
 applyWorldComposition(taps);
 assert.ok(br()>first[0]);assert.equal(bc(),first[1]);assert.equal(bs(),first[2]);
 assert.equal(regional.getObjectByName('경주역_지붕_개념').visible,false);
 taps.delete('gyeongju-station-exterior.glb');applyWorldComposition(taps);
 assert.equal(regional.getObjectByName('경주역_지붕_개념').visible,true);
 taps.set('hwangridan-streetfronts.glb',groupWith('facades'));
 applyWorldComposition(taps,[[0,0,1,1]]);
 const after=bc();
 applyWorldComposition(taps,[[0,0,1,1]]);
 assert.equal(bc(),after);
 applyWorldComposition(taps,[[4,4,5,5]]);
 assert.equal(bc(),after+3);
 assert.deepEqual(city.children[0].material.userData.cityCutWindows.at(-1),[4,4,5,5]);
 taps.set('gampo-yonggul-exterior-city.glb',groupWith('grotto'));
 applyWorldComposition(taps);assert.equal(coast.getObjectByName('RockGrotto_Saryong').visible,false);
 const updated=groupWith('building-facadesfacade_grey');
 taps.set('city-detail.glb',updated);applyWorldComposition(taps,[[4,4,5,5]]);
 assert.deepEqual(updated.children[0].material.userData.cityCutWindows.at(-1),[4,4,5,5]);
});

test('material grows clipping storage past sixteen windows without losing the last active footprint',()=>{
 const g=groupWith('building-facadesfacade_grey');
 const m=new Map([['city-detail.glb',g],['hwangridan-streetfronts.glb',groupWith('facades')]]);
 const compile=()=>{
   const shader={vertexShader:'#include <common>\n#include <worldpos_vertex>',
     fragmentShader:'#include <common>\n#include <clipping_planes_fragment>',uniforms:{}};
   g.children[0].material.onBeforeCompile(shader);
   return shader;
 };
 applyWorldComposition(m,[[0,0,1,1]]);
 assert.equal(compile().uniforms.cityWindows.value.length,4);
 const v=Array.from({length:17},(_,i)=>[i,i,i+.8,i+.7]);
 applyWorldComposition(m,v);
 const small=compile();
 assert.equal(small.uniforms.cityWindows.value.length,20);
 assert.deepEqual(small.uniforms.cityWindows.value[16].toArray(),v[16]);
 assert.match(small.fragmentShader,/cityWindows\[20\]/);
 assert.match(g.children[0].material.customProgramCacheKey(),/\/20$/);
 applyWorldComposition(m,[[2,2,3,3]]);
 const again=compile();
 assert.equal(again.uniforms.cityWindows.value.length,20);
 assert.deepEqual(again.uniforms.cityWindows.value[16].toArray(),[1,1,-1,-1]);
});

test('Songdaemal replaces only its own ten simplified tower meshes and one rock proxy on matching terrain',()=>{
 const land=groupWith('송대말등대_기단','송대말등대_탑','감포·척사 방파제','송대말_가까운_길','감포 DSM');
 const shore=groupWith('RockShelf_Songdaemal','RockShelf_Elsewhere','Terrain_GampoNature_암벽','동해_수평면_자연해안_암벽');
 const newer=groupWith('detailed exterior');
 const m=new Map([['gampo-nature-coast.glb',shore],['songdaemal-lighthouse-exterior.glb',newer]]);
 applyWorldComposition(m);assert.equal(newer.visible,false);assert.ok(shore.children.every(n=>n.visible));
 m.set('gampo.glb',land);applyWorldComposition(m);
 assert.equal(newer.visible,true);
 assert.deepEqual(land.children.map(n=>n.visible),[false,false,true,true,true]);
 assert.deepEqual(shore.children.map(n=>n.visible),[false,true,true,true]);
 assert.ok(land.children.every(n=>!n.material.userData.cityCutWindows.length));
 m.delete('songdaemal-lighthouse-exterior.glb');applyWorldComposition(m);
 assert.ok(land.children.every(n=>n.visible));assert.ok(shore.children.every(n=>n.visible));
});

test('Oryu pine strips stay anchored to the mapped coast without replacing water or sand',()=>{
 const pines=groupWith('OryuPine_00_Canopy_Bark'),coast=groupWith('Terrain_GampoNature_북부','동해_수평면','BeachDry_Oryu');
 const m=new Map([['oryu-pine-strips-city.glb',pines]]);
 applyWorldComposition(m);assert.equal(pines.visible,false);
 m.set('gampo-nature-coast.glb',coast);applyWorldComposition(m);
 assert.equal(pines.visible,true);
 assert.ok(coast.children.every(n=>n.visible&&!n.material.userData.cityCutWindows.length));
});

test('Najeong dry fringe waits for its physical coastline and never removes water or sand faces',()=>{
 const fringe=groupWith('Najeong_LandwardSandFringe'),coast=groupWith('Terrain_GampoNature_남부','동해_수평면_자연해안_남부','BeachDry_Najeong','BeachWet_Najeong');
 const m=new Map([['najeong-sand-fringe-city.glb',fringe]]);
 applyWorldComposition(m);assert.equal(fringe.visible,false);
 m.set('gampo-nature-coast.glb',coast);applyWorldComposition(m);
 assert.equal(fringe.visible,true);
 assert.ok(coast.children.every(n=>n.visible&&!n.material.userData.cityCutWindows.length));
});

test('Tongiljeon terrace hides only its exact existing regional DSM window on successful load',()=>{
 const old=groupWith('Copernicus_DSM','도심 월성','primary');
 const m=new Map([['gyeongju.glb',old]]);
 applyWorldComposition(m);assert.ok(old.children.every(n=>n.visible&&!n.material.userData.cityCutWindows.length));
 const terrain=groupWith('Tongiljeon_DSM_PhysicalInset');
 m.set('tongiljeon-exterior.glb',terrain);applyWorldComposition(m);
 const [cut]=old.children[0].material.userData.cityCutWindows;
 assert.ok(Math.abs((cut[2]-cut[0])*1000-104)<1e-6);
 assert.ok(Math.abs((cut[3]-cut[1])*1000-84)<1e-6);
 assert.ok(old.children.slice(1).every(n=>n.visible&&!n.material.userData.cityCutWindows.length));
 m.delete('tongiljeon-exterior.glb');applyWorldComposition(m);
 assert.equal(old.children[0].material.userData.cityCutWindows.length,0);
});

test('Gampo market depends on its actual coastal DSM and does not cut nearby ground or road',()=>{
 const market=groupWith('Market_OpaqueExteriorImplantedShell');
 const land=groupWith('감포 DSM','아스팔트 도로','감포항');
 const m=new Map([['gampo-public-market-exterior-city.glb',market]]);
 applyWorldComposition(m);assert.equal(market.visible,false);
 m.set('gampo.glb',land);applyWorldComposition(m);
 assert.equal(market.visible,true);
 assert.ok(land.children.every(n=>n.visible&&!n.material.userData.cityCutWindows.length));
});

test('the mapped Seocheon inset cuts regional DSM alone and keeps Namcheon, Woljeonggyo and local roads',()=>{
 const base=groupWith('Copernicus_DSM','남천','월정교_누각','residential_street','보문호');
 const m=new Map([['gyeongju.glb',base]]);
 applyWorldComposition(m);assert.ok(base.children.every(n=>!n.material.userData.cityCutWindows.length));
 m.set('seocheon-left-bank.glb',groupWith('Seocheon_Local_Bank_Paired_DSM'));applyWorldComposition(m);
 const only=base.children[0].material.userData.cityCutWindows;
 assert.equal(only.length,1);assert.ok(only[0][2]<-.850);
 assert.ok(base.children.slice(1).every(n=>n.visible&&!n.material.userData.cityCutWindows.length));
});

test('render decoration invalidation identifies only GLB groups whose actual material objects changed',()=>{
 const region=groupWith('Copernicus_DSM','동해_수평면','primary');
 const m=new Map([['gyeongju.glb',region]]);
 assert.deepEqual([...applyWorldComposition(m)],[]);
 m.set('gampo.glb',groupWith('감포 DSM'));
 assert.deepEqual([...applyWorldComposition(m)],['gyeongju.glb']);
 const coast=new Map(region.children.map(o=>[o.name,o.material]));
 m.set('gampo-nature-coast.glb',groupWith('Terrain_GampoNature_암벽','동해_수평면_자연해안_암벽'));
 assert.deepEqual([...applyWorldComposition(m)],[]);
 assert.ok(region.children.every(o=>o.material===coast.get(o.name)));
 m.set('hico.glb',groupWith('venue'));
 assert.deepEqual([...applyWorldComposition(m)],[]);
 m.delete('gampo.glb');m.delete('gampo-nature-coast.glb');
 assert.deepEqual([...applyWorldComposition(m)],[]);
 assert.ok(region.children.every(o=>o.material===coast.get(o.name)));
});

test('late unrelated layers no longer revisit every old forest and sea subtree',()=>{
 const layers=new Map([['gyeongju.glb',groupWith('Copernicus_DSM','동해_수평면')]]);
 const sea=new Set(['gyeongju.glb','gampo.glb','gampo-nature-coast.glb','munmu-daewangam.glb','gampo-yonggul-exterior-city.glb']);
 let previousAll=0,incrementalAll=0,previousSea=0,incrementalSea=0;
 const arrivals=[
  ['gampo.glb',groupWith('감포 DSM')],
  ['gampo-nature-coast.glb',groupWith('Terrain_GampoNature_암벽','동해_수평면_풍경')],
  ['munmu-daewangam.glb',groupWith('동해_수심_대왕암')],
  ['gampo-yonggul-exterior-city.glb',groupWith('Terrain_Yonggul')],
  ...Array.from({length:56},(_,i)=>['venue-'+i+'.glb',groupWith('venue')]),
 ];
 for(const [name,group] of arrivals){
  layers.set(name,group);
  previousAll+=layers.size;
  previousSea+=[...layers.keys()].filter(k=>sea.has(k)).length;
  const needed=applyWorldComposition(layers);needed.add(name);
  incrementalAll+=needed.size;
  incrementalSea+=[...needed].filter(k=>sea.has(k)).length;
 }
 assert.deepEqual({previousAll,incrementalAll,previousSea,incrementalSea},
                  {previousAll:1890,incrementalAll:62,previousSea:294,incrementalSea:6});
});

test('Nawon only substitutes the exact 35 × 29 metre grass court after its real base is present',()=>{
 const base=groupWith('Copernicus_DSM','primary','농로_임시');
 const m=new Map([['gyeongju.glb',base]]);
 applyWorldComposition(m);assert.ok(base.children.every(n=>!n.material.userData.cityCutWindows.length));
 m.set('nawon-five-story-pagoda.glb',groupWith('Nawon_DSM_PhysicalInset'));applyWorldComposition(m);
 const only=base.children[0].material.userData.cityCutWindows;
 assert.equal(only.length,1);
 assert.ok(Math.abs((only[0][2]-only[0][0])*1000-35)<1e-6&&Math.abs((only[0][3]-only[0][1])*1000-29)<1e-6);
 assert.ok(base.children.slice(1).every(n=>n.visible&&!n.material.userData.cityCutWindows.length));
});

test('far landmark framed from a pavilion keeps nearby columns instead of applying the usual 12m clipping',()=>{
 assert.equal(detailCameraNear(.735),.012);
 assert.equal(detailCameraNear(.735,.22),.00022);
 assert.equal(detailCameraNear(.735,-1),.012);
 assert.equal(detailCameraNear(.002),.0002);
});

test('Sipwon storefront replaces only its legacy root after both owners and signed replacement arrive',()=>{
 const city=groupWith('flat-roofs','streets');
 const old=new Group(),other=new Group(),shops=new Group(),newLayer=new Group(),patch=new Group();
 old.name='shop_gyeongju-sipwonppang';
 old.position.set(-.118898481,.0788827613,-.636252046);
 for(let i=0;i<30;i++)old.add(new Group());
 other.name='neighbor';
 patch.name='gyeongju-sipwonppang-1083-frontage';
 patch.position.set(-.120550007,.0789000019,-.651050031);
 patch.userData={paired_legacy:old.name,address:'포석로 1083 (황남동 278-1)'};
 shops.add(old,other);newLayer.add(patch);
 const layers=new Map([['hwangridan-streetfronts.glb',shops],['gyeongju-sipwonppang-frontage.glb',newLayer]]);
 const cuts=[[-.12709,-.64421,-.11824,-.6278]];
 applyWorldComposition(layers,cuts);
 assert.ok(old.visible&&!newLayer.visible&&other.visible);
 layers.set('city-detail.glb',city);
 applyWorldComposition(layers,cuts);
 assert.ok(!old.visible&&newLayer.visible&&other.visible);
 patch.userData.address='different address';
 applyWorldComposition(layers,cuts);
 assert.ok(old.visible&&!newLayer.visible&&other.visible);
});

test('Najeong campgrounds waits for exact coastal ground, without hiding general coast fallback',()=>{
 const model=groupWith('najeong-ground');
 const layers=new Map([['najeong-campgrounds-city.glb',model]]);
 applyWorldComposition(layers);assert.equal(model.visible,false);
 layers.set('gampo-nature-coast.glb',groupWith('Terrain_GampoNature_남부'));
 applyWorldComposition(layers);assert.equal(model.visible,true);
});
