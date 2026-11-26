import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {deriveLifelongCurrentProxy} from '../scripts/derive-lifelong-current-proxy.mjs';

const cityFile=process.env.CITY_DETAIL_GLB??new URL('../assets/city-detail.glb',import.meta.url);
test('derives exact sole owner, rejects conflicts and malformed city', async()=>{
 const city=await readFile(cityFile);
 const m=await deriveLifelongCurrentProxy(city);
 assert(m);
 assert.deepEqual(m.check['1167508592'],{sourceVertices:8,wallTriangles:16,roofTriangles:6});
 assert.equal(Object.values(m.trianglesByMesh).flat().length,22);
 for(const [key,ix] of Object.entries(m.trianglesByMesh)){
   assert.equal(new Set(ix).size,ix.length);const c=m.meshCounts[key];
   assert.notEqual(c.originalIndexSha256LE,c.retainedIndexSha256LE);
   assert(ix.every(i=>i<c.triangleCount&&i>=0));
 }
 assert.equal(await deriveLifelongCurrentProxy(city,[m]),null);
 assert.equal(await deriveLifelongCurrentProxy(city,[{...m,cityDetailSha256:'f'.repeat(64)}]),null);
 assert.equal(await deriveLifelongCurrentProxy(Buffer.from('not gltf')),null);
});

test('runtime masks replace only verified faces and restore baseline when unloaded',async()=>{
 const {createHash}=await import('node:crypto');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const runtime=process.env.PROXY_RUNTIME_MODULE??new URL('../src/proxy-triangles.ts',import.meta.url);
 const {prepareLayeredProxyExclusion}=await import(runtime);
 const city=await readFile(cityFile);
 const spec=await deriveLifelongCurrentProxy(city);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(city).buffer,'');
 const map=Object.fromEntries(Object.keys(spec.trianglesByMesh).map(n=>[n,scene.getObjectByName(n).geometry]));
 const original=Object.fromEntries(Object.entries(map).map(([n,g])=>[n,g.index]));
 const hash=i=>{const b=Buffer.alloc(i.count*4);for(let x=0;x<i.count;x++)b.writeUInt32LE(i.getX(x),4*x);return createHash('sha256').update(b).digest('hex')};
 const terrain=scene.getObjectByName('terrainland').geometry.index;
 assert.equal(prepareLayeredProxyExclusion(scene,{lifelong:spec},'bad'),undefined);
 const plan=prepareLayeredProxyExclusion(scene,{lifelong:spec},spec.cityDetailSha256);assert(plan);
 assert.equal(plan.counts.lifelong,22);
 plan.showOwners(['lifelong']);
 for(const [n,g] of Object.entries(map)){
  assert.equal(hash(original[n]),spec.meshCounts[n].originalIndexSha256LE);
  assert.equal(hash(g.index),spec.meshCounts[n].retainedIndexSha256LE);
 }
 assert.equal(terrain,scene.getObjectByName('terrainland').geometry.index);
 plan.showOwners([]);
 for(const [n,g] of Object.entries(map))assert.equal(g.index,original[n]);
});
