import {parseFixture} from './fixture-json.mts';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {Vector3,Raycaster,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(name:string)=>readFile(new URL('../'+name,import.meta.url));
const root=process.env.GEUNHWA_TEST_ASSETS?pathToFileURL(resolve(process.env.GEUNHWA_TEST_ASSETS)+'/'):new URL('../assets/',import.meta.url);
async function model(b:Buffer<ArrayBuffer>){const r=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');r.scene.updateWorldMatrix(true,true);return r.scene;}
test('only positively traced exercise-field subset; building/road clear; broader approximation refused',async()=>{
 const d=parseFixture<{earthenInsetAreaM2:number;buildingOverlapM2:number;roadOverlapM2:number;insetDistanceToBuildingM:number;insetDistanceToRoadM:number;fullObservedOverlapM2:number;assetSeal:unknown[]}>((await read('data/geunhwa-earth-field-fit.json')).toString('utf8'));
 assert.ok(d.earthenInsetAreaM2>900&&d.earthenInsetAreaM2<930);
 assert.equal(d.buildingOverlapM2,0);assert.equal(d.roadOverlapM2,0);
 assert.ok(d.insetDistanceToBuildingM>7.5&&d.insetDistanceToRoadM>45);
 assert.ok(d.fullObservedOverlapM2>1400);
 assert.equal(d.assetSeal.length,9);
});
test('actual compressed GLB keeps dry-ground appearance on the live grade without resculpting',async()=>{
 const b=await read('assets/geunhwa-earth-field.glb');
 const j=parseFixture<{extensionsUsed:string[];images?:unknown[];meshes:unknown[]}>(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(!j.images?.length);assert.equal(j.meshes.length,1);
 const s=await model(b),p=s.getObjectByName('Geunhwa_Public_Earthen_Field_Inset');assert.ok(p instanceof Mesh);
 const base=await model(await readFile(new URL('geunhwa-continuous-grade.glb',root)));
 const grad=base.getObjectByName('Geunhwa_DSM_ContinuousApproach');assert.ok(grad instanceof Mesh);
 const ray=new Raycaster(),down=new Vector3(0,-1,0);let n=0;
 for(let x=1437.15;x<1478;x+=.52)for(let y=4401.75;y<4431;y+=.52){
  ray.set(new Vector3(x/1000,2,-y/1000),down);
  const [hit]=ray.intersectObject(p,false);
  if(!hit)continue;
  const [g]=ray.intersectObject(grad,false);
  assert.ok(g);
  const diff=(hit.point.y-g.point.y)*1000;
  assert.ok(diff>.013&&diff<.021,String(diff));
  n++;
 }
 assert.ok(n>3200);
});
