import {parseFixture} from './fixture-json.mts';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3, Raycaster, Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(f:string)=>readFileSync(new URL('../'+f,import.meta.url));
test('georeferenced Mulneoul curve keeps both termini connected to one physical wood deck',async()=>{
 const data=parseFixture<{bridgeWay:number;lakeWay:number;bridgePathENH:[number,number,number][];modelSpanLengthFromOSMM:number}>(read('data/bomun-mulneoul.odbl.json').toString('utf8'));
 assert.equal(data.bridgeWay,441854112);
 assert.equal(data.lakeWay,28419792);
 assert.equal(data.bridgePathENH.length,8);
 assert.ok(Math.abs(data.modelSpanLengthFromOSMM-124.213043)<.01);
 const bytes=read('assets/bomun-mulneoul.glb');
 assert.ok(bytes.length<1400000);
 const {scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(bytes).buffer,'');
 scene.updateWorldMatrix(true,true);
 const wood=scene.getObjectByName('Mulneoul_OSM_ROUTE_Pedestrian_Wood_deck');
 const arch=scene.getObjectByName('Mulneoul_single_open_white_moon_arch');
 assert.ok(wood&&arch&&scene.getObjectByName('Mulneoul_oblique_visible_hangers'));
 assert.ok(scene.getObjectByName('Mulneoul_visible_concrete_context'));
 const doc=parser.json as {materials:{alphaMode?:string;name:string}[];images?:unknown[]};
 assert.ok(doc.materials.filter(m=>m.alphaMode==='BLEND'&&m.name.includes('pane')).length===2);
 const bbox=new Box3().setFromObject(wood,true), archB=new Box3().setFromObject(arch,true);
 assert.ok(bbox.min.x>4.917&&bbox.max.x<5.009&&bbox.min.z > -2.065&&bbox.max.z < -1.974);
 assert.ok(archB.max.y>bbox.max.y+.010);
 const ray=new Raycaster();
 for(const [x,y] of data.bridgePathENH.slice(1,-1)){
  ray.set(new Vector3(x/1000,1,-y/1000),new Vector3(0,-1,0));
  assert.ok(ray.intersectObject(wood,true)[0]?.point.y>.18,'wrapped wood deck at the pinned route');
 }
 assert.ok(!doc.images?.length,'reference photo is not republished');
});
