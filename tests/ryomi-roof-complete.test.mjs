import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const candidate=process.env.RYOMI_NEW_GLB??new URL('../assets/ryomi-hanok-front.glb',import.meta.url);
const host=process.env.RYOMI_HOST_GLB??new URL('../assets/city-detail.glb',import.meta.url);
const baseline=process.env.RYOMI_OLD_GLB;
async function read(p) {
 const b=await readFile(p);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);return scene;
}
const [scene,city]=await Promise.all([read(candidate),read(host)]);
const root=scene.getObjectByName('ryomi-hanok-front-focus');
assert.ok(root);
const u=new Vector3(.98609908,0,.16615837),v=new Vector3(.16615837,0,-.98609908);
const point=(x,y,z=0)=>root.getWorldPosition(new Vector3()).addScaledVector(u,x/1000).addScaledVector(v,y/1000).add(new Vector3(0,z/1000,0));
const ray=(x,y)=>new Raycaster(point(x,y,12),new Vector3(0,-1,0),0,.03);
const hit=(r,o)=>r.intersectObject(o,true)[0];
test('North and both hip meshes replace the empty overlay views without suppressing city context',()=>{
 const names=['Ryomi_Inferred_North_Roof','Ryomi_Inferred_West_Hip','Ryomi_Inferred_East_Hip'];
 const actual=names.map(k=>root.getObjectByName(k));
 assert.ok(actual.every(Boolean));
 for(const o of actual) o.traverse(n=>{
  if(!n.isMesh)return;
  assert.ok(!n.material.transparent&&n.geometry.getAttribute('position').count>0);
 });
 let near=Infinity, lowest=Infinity, highest=-Infinity, samples=0;
 for(const x of [-4.2,-2.1,0,2.1,4.2]) for(const y of [3.25,3.6,4.1,4.75,5.25,5.85,6.2]) {
  const r=ray(x,y),roof=hit(r,actual[0]),old=r.intersectObject(city,true).find(a=>a.object.name.startsWith('mapped-or-inferred-pitch'));
  assert.ok(roof&&old,JSON.stringify([x,y]));
  const lift=(roof.point.y-old.point.y)*1000;
  near=Math.min(near,lift);lowest=Math.min(lowest,lift);highest=Math.max(highest,lift);samples++;
 }
 for(const [ob,x] of [[actual[1],-7.25],[actual[2],7.25]]) for(const y of [1.0,2.0,3.6,4.8]) assert.ok(hit(ray(x,y),ob),JSON.stringify([ob.name,x,y]));
 console.log(JSON.stringify({samples,minClearance:lowest,maxClearance:highest}));
 assert.ok(near>.06&&highest<2,'The new overlay must remain clearly above the exact retained host');
 assert.equal(hit(ray(0,6.8),actual[0]),undefined,'Do not overshoot the OSM-backed geographic boundary');
 assert.equal(root.userData.host_retained,true);
});
test('Existing south visible mesh receives no geometric regression', {skip: !baseline},async()=>{
 const old=await read(baseline),oldRoot=old.getObjectByName(root.name);
 assert.equal(root.children.length-oldRoot.children.length,3);
 let max=0, rays=0;
 for(const x of [-5,-3.5,-2,-.5,.5,2,3.5,5])for(const y of [-.5,-.12,.2,.8,1.4,2,2.6,3.0]) {
  const r=ray(x,y),a=hit(r,old),b=hit(r,root);
  assert.equal(!!a,!!b);
  if(a&&b){max=Math.max(max,Math.abs(a.point.y-b.point.y)*1000);rays++;}
 }
 console.log(JSON.stringify({southRays:rays,maxSouthDifferenceM:max}));
 assert.equal(rays,64);assert.ok(max<.005);
 assert.deepEqual(oldRoot.position.toArray(),root.position.toArray());
});
