import assert from 'node:assert/strict';import {test} from 'node:test';
import {loadSource} from './load-source.mts';
const {syncJeonchonPines,JEONCHON_COAST,JEONCHON_GROVE}=await loadSource<typeof import('../src/jeonchon-readiness.ts')>('../src/jeonchon-readiness.ts');
import {Group,Mesh} from 'three';
type Forest=NonNullable<Parameters<typeof syncJeonchonPines>[1]>;
const make=(nodes:string[])=>{const g=new Group();for(const n of nodes){const m=new Mesh();m.name=n;g.add(m);}return g;};
const pine=()=>make(['JeonchonPine_00_Canopy_Bark']),coast=()=>make(['Terrain_GampoNature_남부']);
test('loading or failed detailed coast hides the local grove and leaves all original crowns',()=>{
 const mounted=new Map([[JEONCHON_GROVE,pine()]]),f:Forest={setLocalPlantingPolygons(){throw new Error('must retain original forest')},clearLocalPlantingPolygons(){throw new Error('must not clear')}};
 assert.equal(syncJeonchonPines(mounted,f,[]),false);assert.equal(mounted.get(JEONCHON_GROVE)?.visible,false);
 mounted.set(JEONCHON_COAST,make([]));assert.equal(syncJeonchonPines(mounted,f,[]),false);
});
test('coast success without complete GLB keeps original forest and LOD',()=>{
 const m=new Map([[JEONCHON_COAST,coast()],[JEONCHON_GROVE,make([])]]),f:Forest={setLocalPlantingPolygons(){throw new Error('must retain original forest')},clearLocalPlantingPolygons(){throw new Error('must not clear')}};
 assert.equal(syncJeonchonPines(m,f,[]),false);assert.equal(m.get(JEONCHON_GROVE)?.visible,false);
});
test('either completion order and late forest startup may activate the same two polygons only',()=>{
 const polygons=[{outer:[[0,0],[1,1],[0,1],[0,0]],holes:[]},{outer:[[3,3],[4,4],[4,5],[3,3]],holes:[]}];
 const calls:Parameters<Forest['setLocalPlantingPolygons']>[]=[];
 const orders:[[string,Group],[string,Group]][]=[ [[JEONCHON_GROVE,pine()],[JEONCHON_COAST,coast()]],[[JEONCHON_COAST,coast()],[JEONCHON_GROVE,pine()]] ];
 for(const order of orders){
  const f:Forest={setLocalPlantingPolygons:(...params)=>{calls.push(params);},clearLocalPlantingPolygons(){throw Error('unexpected clear')}}; const m=new Map<string,Group>();m.set(...order[0]);assert.equal(syncJeonchonPines(m,f,polygons),false);
  m.set(...order[1]);assert.equal(syncJeonchonPines(m,undefined,polygons),true);
  assert.equal(syncJeonchonPines(m,f,polygons),true);assert.equal(m.get(JEONCHON_GROVE)?.visible,true);
 }
 assert.deepEqual(calls,[['jeonchon-pine',polygons],['jeonchon-pine',polygons]]);
});

test('loss after a previous success removes only the same local override',()=>{
 const calls:[string,string][]=[],f:Forest={setLocalPlantingPolygons:(key)=>{calls.push(['change',key]);},clearLocalPlantingPolygons:(key)=>{calls.push(['restore',key]);}};
 const m=new Map([[JEONCHON_GROVE,pine()],[JEONCHON_COAST,coast()]]);
 assert(syncJeonchonPines(m,f,[]));assert(syncJeonchonPines(m,f,[]));
 m.delete(JEONCHON_COAST);assert(!syncJeonchonPines(m,f,[]));assert(!m.get(JEONCHON_GROVE)?.visible);
 assert.deepEqual(calls,[['change','jeonchon-pine'],['restore','jeonchon-pine']]);
});
