import {parseFixture} from './fixture-json.mts';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector3,Mesh} from 'three';
const file=(p:string)=>readFile(new URL('../'+p,import.meta.url));
test('OSM 175745978 current Gyeongju Station exterior decodes with georeferenced structures and no textures',async()=>{
 const m=parseFixture<{viewNode:string;centerXYM:[number,number];visualBaseM:number;meshCount:number;footprintAxisM:[number,number];frontUnitEN:number[]}>((await file('data/gyeongju-station-exterior-metrics.json')).toString('utf8'));
 const src=parseFixture<{osmWay:number;footprintLonLat:[number,number][]}>((await file('data/gyeongju-station-exterior.json')).toString('utf8'));
 const b=await file('assets/gyeongju-station-exterior.glb');
 const g=parseFixture<{images?:unknown[]}>(b.toString('utf8',20,20+b.readUInt32LE(12)));assert.ok(!g.images?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);
 const node=scene.getObjectByName(m.viewNode);assert.ok(node);assert.equal(node.userData.osm_way,175745978);
 assert.equal(src.osmWay,175745978);assert.deepEqual(src.footprintLonLat.at(0),src.footprintLonLat.at(-1));
 const p=node.getWorldPosition(new Vector3());
 assert.ok(Math.abs(p.x*1000-m.centerXYM[0])<.01&&Math.abs(-p.z*1000-m.centerXYM[1])<.01);
 assert.ok(Math.abs(p.y*1000-m.visualBaseM)<.01);
 let meshes=0;node.traverse(o=>{if(o instanceof Mesh)meshes++});assert.equal(meshes,m.meshCount);
 assert.ok(m.footprintAxisM[0]>345&&m.footprintAxisM[1]>82&&m.frontUnitEN.every(k=>k>0));
 assert.ok(new Box3().setFromObject(node).getSize(new Vector3()).x>.30);
 for(const prefix of ['Canopy_rib','Gridded_exterior','Broad_plaza','Current_station_name','Exterior_wing_canopy'])
  assert.ok(node.children.some(n=>n.name.startsWith(prefix)),prefix);
});
