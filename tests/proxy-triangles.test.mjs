import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {loadSource} from './load-source.mjs';
const {prepareProxyExclusion}=await loadSource('../src/proxy-triangles.ts');
const input=readFileSync(new URL('../assets/city-detail.glb',import.meta.url));
import {deriveGyochonCurrentProxy} from '../scripts/derive-gyochon-proxy-triangles.mjs';
const source=await deriveGyochonCurrentProxy(input);
const open=()=>new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(input).buffer,'');
test('82 photographed-home proxy triangles are reversibly removed without changing any remaining indices',async()=>{
 const assetHash=createHash('sha256').update(input).digest('hex');
 assert.equal(assetHash,source.cityDetailSha256);
 const {scene}=await open();
 const names=Object.keys(source.meshCounts);
 const original=names.map(n=>scene.getObjectByName(n).geometry.index);
 assert.equal(prepareProxyExclusion(scene,source,'bad-sha'),undefined);
 const mask=prepareProxyExclusion(scene,source,assetHash);
 assert.ok(mask);assert.equal(mask.faceCount,82);
 const nearby=scene.getObjectByName('terrainland');const before=nearby?.geometry.index;
 scene.updateMatrixWorld(true);
 const box=new Box3().setFromObject(scene);
 mask.hide(true);
 for(const [i,n] of names.entries()){
  const s=new Set(source.trianglesByMesh[n]),idx=scene.getObjectByName(n).geometry.index;
  assert.equal(idx.count,original[i].count-3*s.size);
  assert.deepEqual([...idx.array],[...original[i].array].filter((_,k)=>!s.has(Math.floor(k/3))));
 }
 assert.equal(nearby?.geometry.index,before);
 assert.ok(box.getSize(new Vector3()).distanceTo(new Box3().setFromObject(scene).getSize(new Vector3()))<1e-8);
 mask.hide(false);names.forEach((n,i)=>assert.equal(scene.getObjectByName(n).geometry.index,original[i]));
});
test('an ordinal/signature mismatch leaves every neighboring mesh unchanged',async()=>{
 const {scene}=await open();
 const data=structuredClone(source),n=Object.keys(data.trianglesByMesh).at(-1);
 const first=Object.keys(data.trianglesByMesh)[0],geo=scene.getObjectByName(first).geometry;
 const raw=geo.index;
 data.trianglesByMesh[n].push(data.meshCounts[n].triangleCount+1);
 assert.equal(prepareProxyExclusion(scene,data,source.cityDetailSha256),undefined);
 assert.equal(geo.index,raw);
});

test('two loaded overlays preserve the union of removals on one city index instead of overwriting each other',async()=>{
 const {prepareLayeredProxyExclusion}=await loadSource('../src/proxy-triangles.ts');
 const {scene}=await open(),name='building-facadesfacade_grey',geometry=scene.getObjectByName(name).geometry;
 const base=geometry.index,extra={
   cityDetailSha256:source.cityDetailSha256,meshCounts:{[name]:source.meshCounts[name]},
   trianglesByMesh:{[name]:[1,2,3]},
 };
 const masks=prepareLayeredProxyExclusion(scene,{gyochon:source,transit:extra},source.cityDetailSha256);
 assert.ok(masks);assert.deepEqual(masks.counts,{gyochon:82,transit:3});
 const original=[...base.array],a=source.trianglesByMesh[name],b=extra.trianglesByMesh[name];
 const expect=(owners,removed)=>{
  masks.showOwners(owners);
  assert.deepEqual([...geometry.index.array],original.filter((_,i)=>!removed.includes(Math.floor(i/3))));
 };
 expect(['gyochon'],a);
 expect(['gyochon','transit'],[...a,...b]);
 const both=geometry.index; masks.showOwners(['transit','gyochon','transit']);assert.equal(geometry.index,both);
 expect(['transit'],b);
 expect([],[]); assert.equal(geometry.index,base);
 assert.throws(()=>masks.showOwners(['unexpected']),/unknown/i);
});
