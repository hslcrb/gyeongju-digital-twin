import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(f:string)=>fs.readFileSync(new URL('../'+f,import.meta.url));
test('paired towers retain the pins and west study height, with a tiny local ground swap',async()=>{
 const d=parseFixture<typeof import('../data/gameunsa-pagodas.odbl.json')>((read('data/gameunsa-pagodas.odbl.json')).toString('utf8'));
 assert.equal(d.siteWay,137066472);
 assert.deepEqual(d.pagodas.map(x=>x.osmNode),[6218931187,7396521298]);
 assert.deepEqual(d.visibleFootways.map(x=>x.id).sort(),[1002201982,1002201983,1002201984,1002201985]);
 const raw=read('assets/gameunsa-pagodas.glb');
 assert.ok(raw.length<370000);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(raw).buffer,'');
 scene.updateWorldMatrix(true,true);
 const pad=scene.getObjectByName('Gameunsa_DSM_PhysicalInset');
 assert.ok((pad instanceof Mesh)&&pad.geometry.getAttribute('color').count>2000);
 const bounds=new Box3().setFromObject(pad,true);
 assert.ok(Math.abs(bounds.min.x-23.94)<.00004&&Math.abs(bounds.max.x-24.075)<.00004);
 for(const p of d.pagodas){
   const name=p.key[0].toUpperCase()+p.key.slice(1),selected=scene.children.filter(o=>o.name.startsWith('Gameunsa_'+name+'_'));
   assert.equal(selected.length,5);
   const box=new Box3();for(const x of selected)box.expandByObject(x,true);
   assert.ok(Math.abs((box.max.y*1000-p.base)-13.4)<.015);
   assert.ok(Math.abs((box.min.x+box.max.x)*500-p.center[0])<.2);
   assert.ok(Math.abs(-(box.min.z+box.max.z)*500-p.center[1])<.2);
   const ray=new Raycaster(new Vector3(p.center[0]/1000,1,-p.center[1]/1000),new Vector3(0,-1,0));
   const ground=ray.intersectObject(pad)[0].point.y*1000;
   assert.ok(Math.abs(ground-p.base)<.33);
 }
 assert.ok(scene.getObjectByName('Gameunsa_mapped_public_footways'));
});
