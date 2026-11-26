import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {deriveHyanggyoCurrentProxy} from '../scripts/derive-hyanggyo-current-proxy.mjs';
const A='hyanggyo-daeseongjeon-exterior',get=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));
const b=await get('assets/'+A+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const l=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const parse=async bytes=>{const {scene}=await l.parseAsync(Uint8Array.from(bytes).buffer,'');scene.updateMatrixWorld(true);return scene;};
const obj=await parse(b),r=obj.getObjectByName(m.focusNode),cv=r.getWorldPosition(new Vector3());
const path=process.env.HYANGGYO_PROJECT_CITY;const bytes=path?await readFile(path):await get('assets/city-detail.glb');
const city=await parse(bytes);
const ray=(o,e,n)=>new Raycaster(new Vector3(e*.001,.25,-n*.001),new Vector3(0,-1,0)).intersectObject(o,true);
test('Only the south-facing Daeseongjeon, open DSM, no other hall or complex perimeter',()=>{
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!g.images?.length);assert.ok(b.length<540000);
 assert.equal(d.osmMainBuilding,'1157435580');assert.equal(d.osmSite,'1157435574');
 assert.equal(obj.getObjectByName('Daeseongjeon_two_slope_gable_and_side_panels').userData.two_slopes,true);
 assert.equal(d.mainRoofType,'gable');assert.equal(r.children.length,8);
 assert.ok(obj.getObjectByName('殿成大')||obj.getObjectByName('Daeseongjeon_plaque_relief_letters'));
 assert.ok(Math.abs(cv.x*1000-m.centerXYM[0])<.015&&Math.abs(-cv.z*1000-m.centerXYM[1])<.015&&Math.abs(cv.y*1000-m.visualBaseM)<.015);
 const bbox=new Box3().setFromObject(r);
 assert.ok(bbox.min.x>.521&&bbox.max.x<.551&&bbox.min.z>.068&&bbox.max.z<.102);
 assert.ok(Math.abs(bbox.max.y*1000-m.roofRidgeM)<.35);
});
test('Central exterior stones at 4 terrain contacts without replacing any city streets',()=>{
 const stones=obj.getObjectByName('Daeseongjeon_short_court_paving_and_two_stone_posts');
 for(const [e,n,z] of m.courtGroundProbesM){
  const terrain=ray(city,e,n).find(h=>h.object.name.startsWith('terrain')||h.object.parent?.name.startsWith('terrain'));
  assert.ok(terrain&&Math.abs(terrain.point.y*1000-z)<.035);
  const h=ray(stones,e,n)[0];assert.ok(h);
  assert.ok(Math.abs(h.point.y*1000-z)<.13);
 }
 assert.equal(m.courtGroundProbesM.length,4);
});
test('Re-derived footprint matches 16 faces with a proven pitched roof; invalid, replaced or overlapping is skipped',async()=>{
 const m=await deriveHyanggyoCurrentProxy(bytes);assert.ok(m);
 assert.deepEqual(m.check['1157435580'],{sourceVertices:5,wallTriangles:10,roofTriangles:6});
 assert.ok(Object.keys(m.trianglesByMesh).some(n=>n.startsWith('mapped-or-inferred-pitch')));
 const [k,ids]=Object.entries(m.trianglesByMesh)[0];
 assert.equal(await deriveHyanggyoCurrentProxy(bytes,[{cityDetailSha256:m.cityDetailSha256,trianglesByMesh:{[k]:[ids[1]]}}]),null);
 assert.equal(await deriveHyanggyoCurrentProxy(bytes,[{cityDetailSha256:'not-the-same',trianglesByMesh:{}}]),null);
 assert.equal(await deriveHyanggyoCurrentProxy(b),null);
 const alt=process.env.HYANGGYO_REPACKED_CITY;
 if(alt){
  const v=await deriveHyanggyoCurrentProxy(await readFile(alt));assert.ok(v);
  assert.notEqual(v.cityDetailSha256,m.cityDetailSha256);assert.deepEqual(v.check,m.check);
 }
});
