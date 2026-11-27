import type {Object3D} from 'three';
import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Box3} from 'three';
const f=(p:string)=>readFile(new URL('../'+p,import.meta.url)),stem='bomun-donggungwon-exterior';
test('Bomun public conservatories georeference distinct mapped building exteriors',async()=>{
 const d=parseFixture<typeof import('../data/bomun-donggungwon-exterior.json')>((await f('data/'+stem+'.json')).toString('utf8'));
 const m=parseFixture<typeof import('../data/bomun-donggungwon-exterior-metrics.json')>((await f('data/'+stem+'-metrics.json')).toString('utf8'));
 assert.equal(d.address,'경주시 보문로 74-14');assert.deepEqual(d.conservatories.map(r=>r.osmWay),[1005942369,1005942367]);
 for(const row of d.conservatories)assert.deepEqual(row.outlineLonLat[0],row.outlineLonLat.at(-1));
 assert.ok(m.zones[0].axisM[0]>72 && m.zones[1].axisM[0]<39);
 const b=await f('assets/'+stem+'.glb');const gltf=glbFixture(b);assert.ok(!gltf.images?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);const root=scene.getObjectByName(m.focusNode);assert.ok(root);
 const v=root.getWorldPosition(new Vector3());assert.ok(Math.abs(v.x*1e3-m.centerXYM[0])<.012);
 assert.ok(Math.abs(v.y*1e3-m.visualBaseM)<.012&&Math.abs(-v.z*1e3-m.centerXYM[1])<.012);
 for(const row of m.zones){
  const kids:Object3D[]=root.children.filter(x=>x.userData.osm_way===row.osmWay);
  assert.equal(kids.length,row.meshCount);
  for(const prefix of ['verified_OSM_footprint','reflective_hipped_roof','roof_structural_lattice'])assert.ok(kids.some(x=>x.name.includes(prefix)));
  assert.ok(!kids.some(x=>x.name.includes('animal')||x.name.includes('interior')));
 }
 assert.ok(root.children.some(x=>x.name.includes('stone_lantern_pair')));
 assert.ok(new Box3().setFromObject(root).getSize(new Vector3()).y>.017);
});
