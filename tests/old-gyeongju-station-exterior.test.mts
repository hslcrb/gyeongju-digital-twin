import {parseFixture} from './fixture-json.mts';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const file=(n:string)=>readFile(new URL('../'+n,import.meta.url));
test('old city station is a distinct georeferenced culture-centre exterior with mapped lawn',async()=>{
 const stem='old-gyeongju-station-exterior';
 const m=parseFixture<{focusNode:string;centerXYM:[number,number];visualBaseM:number;meshCount:number;lawnTraceCorners:number}>((await file('data/'+stem+'-metrics.json')).toString('utf8'));
 const d=parseFixture<{footprintWay:number;address:string;footprintLonLat:[number,number][];plazaTraceLonLat:[number,number][]}>((await file('data/'+stem+'.json')).toString('utf8'));
 assert.equal(d.footprintWay,560878472);assert.equal(d.address,'경주시 원화로 266');
 assert.deepEqual(d.footprintLonLat[0],d.footprintLonLat.at(-1));
 assert.deepEqual(d.plazaTraceLonLat[0],d.plazaTraceLonLat.at(-1));
 const b=await file('assets/'+stem+'.glb');const j=parseFixture<{images?:unknown[]}>(b.toString('utf8',20,20+b.readUInt32LE(12)));assert.ok(!j.images?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);
 const root=scene.getObjectByName(m.focusNode);assert.ok(root);assert.equal(root.userData.osm_way,560878472);
 const p=root.getWorldPosition(new Vector3());assert.ok(Math.abs(p.x*1000-m.centerXYM[0])<.012 && Math.abs(-p.z*1000-m.centerXYM[1])<.012);
 assert.ok(Math.abs(p.y*1000-m.visualBaseM)<.012);
 assert.equal(root.children.length,m.meshCount);
 for(const feature of ['running_bond_visible_brickwork','historic_middle_roof','white_preserved_old','2023-present_public_lawn_overlay'])
  assert.ok(root.children.some(n=>n.name.includes(feature)),feature);
 const bounds=new Box3().setFromObject(root);const v=bounds.getSize(new Vector3()).multiplyScalar(1000);
 assert.ok(v.y>7&&v.z>96);assert.ok(m.lawnTraceCorners>=8);
});
