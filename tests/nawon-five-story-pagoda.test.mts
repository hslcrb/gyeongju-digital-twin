import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster, type Object3DEventMap, Object3D} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='nawon-five-story-pagoda',get=(p:string)=>readFile(new URL('../'+p,import.meta.url));
const d=parseFixture<typeof import('../data/nawon-five-story-pagoda.json')>((await get('data/'+A+'.json')).toString('utf8')),m=parseFixture<typeof import('../data/nawon-five-story-pagoda-metrics.json')>((await get('data/'+A+'-metrics.json')).toString('utf8'));
const b=await get('assets/'+A+'.glb'),g=glbFixture(b);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const parse=async (raw:Buffer<ArrayBuffer>)=>{const {scene}=await loader.parseAsync(Uint8Array.from(raw).buffer,'');scene.updateMatrixWorld(true);return scene;};
const p=await parse(b),a=p.getObjectByName(m.focusNode);
const h=(o:Object3D|undefined,e:number,n:number)=>{assert.ok(o);return new Raycaster(new Vector3(e*.001,.4,-n*.001),new Vector3(0,-1,0)).intersectObject(o,true);};
const inset=p.getObjectByName(m.insetNode);
test('Five exterior roof stones, two podium stages and surviving finial form on original map',()=>{
 assert.ok(a);const v=a.getWorldPosition(new Vector3());
 assert.ok(Math.abs(v.x*1000-m.centerXYM[0])<.008&&Math.abs(-v.z*1000-m.centerXYM[1])<.008&&Math.abs(v.y*1000-m.visualBaseM)<.008);
 assert.equal(a.userData.osm_site_identity,String(d.osmMonumentNode));
 assert.equal(a.children.length,m.meshCount);
 assert.equal(d.modelTiers.length,5);assert.ok(b.length<600000);assert.ok(!g.images?.length);
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(g.meshes.some(m=>m.primitives.some(p=>p.attributes.COLOR_0!==undefined)));
 let prior=Infinity;
 for(const row of d.modelTiers){
  const rock=p.getObjectByName(`Nawon_story_${row.story}_roof_five_stepped_corbels`);
  const body=p.getObjectByName(`Nawon_story_${row.story}_body`);
  assert.ok(rock&&body);
  assert.equal(rock.userData.corbel_rows,5);
  assert.equal(rock.userData.visible_piece_join,row.story<=2);
  const bbox=new Box3().setFromObject(rock);const w=bbox.max.x-bbox.min.x;
  assert.ok(w<prior);prior=w;
  assert.ok(Math.abs(bbox.max.y*1000-(m.visualBaseM+row.roofTopM))<.035);
 }
 const top=p.getObjectByName('Nawon_remaining_finial_base_and_short_stub');
 assert.ok(top);assert.equal(top.userData.complete_finial,false);
 assert.ok(Math.abs(new Box3().setFromObject(top).max.y*1000-(m.visualBaseM+10))<.045);
 assert.equal(p.getObjectByName('Nawon_lower_podium_three_pilasters_each_face')?.userData.intermediary_pilasters,3);
 assert.equal(p.getObjectByName('Nawon_upper_podium_two_pilasters_each_face')?.userData.intermediary_pilasters,2);
});
test('Local grass clearing blends to packed regional DSM on all four edges and seats the plinth',async ()=>{
 const path=process.env.NAWON_PROJECT_TERRAIN;
 const dsm=await parse(path?await readFile(path):await get('assets/gyeongju.glb'));
 const [cx,cy]=m.centerXYM;
 for(const [e,n,z] of m.perimeterProbeM){
  const terrain=h(dsm,e,n).find(o=>/DSM/.test(o.object.name));assert.ok(terrain);assert.ok(Math.abs(terrain.point.y*1000-z)<.045);
  const dx=e<cx?.09:e>cx?-.09:0,dy=n<cy?.09:n>cy?-.09:0;
  const edge=h(inset,e+dx,n+dy)[0];assert.ok(edge);assert.ok(Math.abs(edge.point.y*1000-z)<.13);
 }
 for(const [e,n,z] of m.baseProbeM){
  const approach=h(inset,e,n)[0];assert.ok(approach);assert.ok(Math.abs(approach.point.y*1000-z)<.035);
 }
 const atCenter=h(p.getObjectByName('Nawon_lower_podium_three_pilasters_each_face'),cx,cy)[0];
 assert.ok(atCenter&&atCenter.point.y*1000>m.courtCenterM+.7);
});
