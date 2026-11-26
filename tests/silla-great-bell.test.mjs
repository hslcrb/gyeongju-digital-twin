import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3} from 'three';

test('actual city-aligned Silla bell comes with editable pavilion and verified apron rectangle',async()=>{
 const file=name=>readFileSync(new URL('../'+name,import.meta.url));
 const p=JSON.parse(file('data/silla-great-bell-placement.json'));
 const b=file('assets/silla-great-bell-city.glb');
 const doc=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(!doc.images?.length);
 assert.equal(p.proxyBuildingWay,712570851);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 const bounds=new Box3().setFromObject(scene,true),meshes=[];
 scene.traverse(o=>{if(o.isMesh)meshes.push(o)});
 assert.ok(meshes.length>=75);
 const expected=p.terrainAndProxyCutWorldXZ;
 const actual=[bounds.min.x,bounds.min.z,bounds.max.x,bounds.max.z];
 assert.ok(actual.every((q,i)=>Math.abs(q-expected[i])<.000003),actual);
 assert.ok(meshes.some(n=>/interpretive/.test(n.name)));
 assert.ok(b.length<1_800_000);
});
