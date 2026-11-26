import assert from 'node:assert/strict';import {test} from 'node:test';
import {loadSource} from './load-source.mjs';
const {syncJeonchonPines,JEONCHON_COAST,JEONCHON_GROVE}=await loadSource('../src/jeonchon-readiness.ts');
const make=(nodes)=>({visible:true,getObjectByName:(k)=>nodes.includes(k)?{isMesh:true}:undefined});
const pine=()=>make(['JeonchonPine_00_Canopy_Bark']),coast=()=>make(['Terrain_GampoNature_남부']);
test('loading or failed detailed coast hides the local grove and leaves all original crowns',()=>{
 const mounted=new Map([[JEONCHON_GROVE,pine()]]),f={setLocalPlantingPolygons(){throw new Error('must retain original forest')}};
 assert.equal(syncJeonchonPines(mounted,f,[1,2]),false);assert.equal(mounted.get(JEONCHON_GROVE).visible,false);
 mounted.set(JEONCHON_COAST,make([]));assert.equal(syncJeonchonPines(mounted,f,[1,2]),false);
});
test('coast success without complete GLB keeps original forest and LOD',()=>{
 const m=new Map([[JEONCHON_COAST,coast()],[JEONCHON_GROVE,make([])]]),f={setLocalPlantingPolygons(){throw new Error('must retain original forest')}};
 assert.equal(syncJeonchonPines(m,f,[]),false);assert.equal(m.get(JEONCHON_GROVE).visible,false);
});
test('either completion order and late forest startup may activate the same two polygons only',()=>{
 const polygons=[{outer:[[0,0],[1,1],[0,1],[0,0]],holes:[]},{outer:[[3,3],[4,4],[4,5],[3,3]],holes:[]}];
 const calls=[];
 for(const order of [ [[JEONCHON_GROVE,pine()],[JEONCHON_COAST,coast()]],[[JEONCHON_COAST,coast()],[JEONCHON_GROVE,pine()]] ]){
  const f={setLocalPlantingPolygons:(...params)=>calls.push(params)}; const m=new Map();m.set(...order[0]);assert.equal(syncJeonchonPines(m,f,polygons),false);
  m.set(...order[1]);assert.equal(syncJeonchonPines(m,undefined,polygons),true);
  assert.equal(syncJeonchonPines(m,f,polygons),true);assert.equal(m.get(JEONCHON_GROVE).visible,true);
 }
 assert.deepEqual(calls,[['jeonchon-pine',polygons],['jeonchon-pine',polygons]]);
});

test('loss after a previous success removes only the same local override',()=>{
 const calls=[],f={setLocalPlantingPolygons:(key)=>calls.push(['change',key]),clearLocalPlantingPolygons:(key)=>calls.push(['restore',key])};
 const m=new Map([[JEONCHON_GROVE,pine()],[JEONCHON_COAST,coast()]]);
 assert(syncJeonchonPines(m,f,[]));assert(syncJeonchonPines(m,f,[]));
 m.delete(JEONCHON_COAST);assert(!syncJeonchonPines(m,f,[]));assert(!m.get(JEONCHON_GROVE).visible);
 assert.deepEqual(calls,[['change','jeonchon-pine'],['restore','jeonchon-pine']]);
});
