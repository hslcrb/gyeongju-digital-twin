import {parseFixture} from './fixture-json.mts';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector3} from 'three';
const file=(p:string)=>readFile(new URL('../'+p,import.meta.url));
const stems='gyeongju-arts-center-exterior';
test('georeferenced Arts Center is composed of two mapped envelopes and one mapped plaza',async()=>{
 const m=parseFixture<{worldFocus:string;centerXYM:[number,number];visualBaseM:number;meshByZone:Record<string,number>}>((await file('data/'+stems+'-metrics.json')).toString('utf8')),d=parseFixture<{buildings:{id:number;outlineLonLat:[number,number][] }[];fountain:{id:number}}>((await file('data/'+stems+'.json')).toString('utf8'));
 assert.deepEqual(d.buildings.map(i=>i.id),[535888372,535888373]);assert.equal(d.fountain.id,5192889488);
 for (const b of d.buildings) assert.deepEqual(b.outlineLonLat[0],b.outlineLonLat.at(-1));
 const b=await file('assets/'+stems+'.glb');
 const gltf=parseFixture<{images?:unknown[]}>(b.toString('utf8',20,b.readUInt32LE(12)+20));assert.ok(!gltf.images?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);
 const root=scene.getObjectByName(m.worldFocus);assert.ok(root);assert.equal(root.userData.osm_node,'10852816435');
 const a=root.getWorldPosition(new Vector3());assert.ok(Math.abs(a.x*1e3-m.centerXYM[0])<.01);
 assert.ok(Math.abs(-a.z*1e3-m.centerXYM[1])<.01 && Math.abs(a.y*1e3-m.visualBaseM)<.01);
 assert.deepEqual(new Set(root.children.map(n=>n.userData.osm_source)),new Set(['535888372','535888373','5192889488']));
 assert.equal(root.children.length,Object.values(m.meshByZone).reduce((a,b)=>a+b,0));
 const names=root.children.map(n=>n.name);
 for(const feature of ['porcelain_convex_central_vessel','swept_aluminum_roof','low_curved_white_shell','fountain_inner_basin'])
  assert.ok(names.some(n=>n.includes(feature)),feature);
 assert.ok(new Box3().setFromObject(root).getSize(new Vector3()).y>.030);
});
