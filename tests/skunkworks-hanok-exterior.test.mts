import {Mesh} from 'three';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile,stat} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {deriveSkunkworksCurrentProxy} from '../scripts/derive-skunkworks-current-proxy.ts';
import {proveSkunkworksSpacing,load,geoms} from '../scripts/prove-skunkworks-spacing.ts';
const root=process.env.SKUNKWORKS_DELIVERY??resolve('.');
const assets=process.env.SKUNKWORKS_HOST??join(root,'assets');
const path=join(root,'assets','skunkworks-hanok-exterior.glb');
let city,ownership;
test('source-matched masks affect the three Skunk Works wings only, including the hipped roof',async()=>{
 city=await readFile(join(assets,'city-detail.glb'));
 ownership=await deriveSkunkworksCurrentProxy(city,[],console.warn);
 assert(ownership);
 assert.deepEqual(ownership.check,{
  1481128744:{sourceVertices:6,wallTriangles:12,roofTriangles:4},
  1481128745:{sourceVertices:4,wallTriangles:8,roofTriangles:6},
  1481128746:{sourceVertices:8,wallTriangles:16,roofTriangles:6},
 });
 assert(ownership.neighborSourcesObservedButUnchanged.includes(1481128754));
 assert(ownership.neighborSourcesObservedButUnchanged.length>10);
 assert.equal(Object.values(ownership.trianglesByMesh).flat().length,52);
 assert.equal(await deriveSkunkworksCurrentProxy(city,[ownership]),null,'duplicate mask claim must fail closed');
});
test('optimized photo-backed GLB decodes with archived surfaces and spatial separation',async()=>{
 ownership??=await deriveSkunkworksCurrentProxy(await readFile(join(assets,'city-detail.glb')),[],console.warn);
 const result=await proveSkunkworksSpacing(assets,path,ownership);console.log(result);assert(result.ready);
 assert(result.triangles>75_000&&result.triangles<150_000);
 assert((await stat(path)).size<2_100_000);
 const [scene]=await load(path);
 assert(scene.getObjectByName('skunkworks-hanok-focus'));
 const names: string[]=[];let textureCount=0,meshCount=0;
 scene.traverse(o=>{
  names.push(o.name);
  if(!(o instanceof Mesh))return;
  meshCount++;if(o.material.map){textureCount++;assert(o.geometry.getAttribute('uv'));}
  geoms(o,t=>{for(const p of t)assert(p[2]>78.7&&p[2]<87.6,JSON.stringify(p));});
 });
 assert(meshCount>=24&&textureCount>=10);
 for(const q of ['CarpenteredFenestration','LappedCeramicRoofPans','IndividuallyModeledCourtyardLeaves','IndividualGreyFlagstones','WickerCourtyardChairs'])assert(names.some(n=>n.includes(q)),q);
});
