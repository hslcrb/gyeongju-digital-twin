import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {Box3,Vector3,Raycaster,Matrix4} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=new URL('../',import.meta.url),readj=p=>JSON.parse(read(new URL(p,root)));
const d=readj('data/hwangseong-park-woodland.odbl.json'),m=readj('src/hwangseong-park-places.json');
const b=read(new URL('assets/hwangseong-park-woodland.glb',root)),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)).toString());
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
scene.updateMatrixWorld(true);
const N=[],F=[],mesh=[];scene.traverse(x=>{if(x.isMesh)mesh.push(x);if(x.name.startsWith('HwangseongNear_'))N.push(x);if(x.name.startsWith('HwangseongFar_'))F.push(x);});
const ray=(p,ob)=>new Raycaster(new Vector3(p[0]/1000,.8,-p[1]/1000),new Vector3(0,-1,0),0,1).intersectObject(ob,true)[0]?.point.y*1000;
function inside([x,y],p){
 let d=false;
 for(let i=1;i<p.length;i++){
  const [a,b]=p[i-1],[c,e]=p[i];
  if((b>y)!==(e>y)&&x<(c-a)*(y-b)/(e-b)+a)d=!d;
 }
 return d;
}
const covers=(p,r)=>inside(p,r.outer)&&r.holes.every(h=>!inside(p,h));
test('only the bounded public park shapes are added; no athletics or art building mesh',()=>{
 assert.equal(d.parkWay,545261145);
 assert.equal(d.stands.length,6);assert.equal(Object.keys(d.paths).length,5);
 assert.ok(d.distanceToStadiumOutlineM>119);assert.ok(d.distanceToArtsOutlineM>683);
 assert.deepEqual(m.map(p=>p.xy),[d.targets.mature,d.junction]);
 assert.ok(m[1].detail.includes('계절 예시'));
 assert.equal(j.images?.length||0,0);
 assert.ok(!mesh.some(o=>/검수용|Copernicus|Stadium|ArtCenter/.test(o.name)));
 const asphalt=scene.getObjectByName('Hwangseong_OSM_Asphalt_Path');
 assert.equal(d.paths['535902975'].surface,'asphalt');
 assert.ok(Number.isFinite(ray(d.targets.fork,asphalt)));
 const bounds=new Box3().setFromObject(asphalt);
 assert.ok(bounds.min.y>.07&&bounds.max.y<.15);
});
test('each of 866 plants uses a matched LOD at its same root and stays within an imagery-clipped patch',()=>{
 const key=o=>o.name.replace(/^Hwangseong(?:Near|Far)_/,'');
 const paired=new Map(N.map(o=>[key(o),o]));const pos=new Vector3(),mx=new Matrix4(),counts={tree:0,tuft:0};
 const number=o=>o.isInstancedMesh?o.count:1;
 assert.equal(F.length,74);assert.equal(N.length,74);
 for(const f of F){
  const n=paired.get(key(f));assert.ok(n);assert.equal(number(n),number(f));assert.deepEqual(f.matrixWorld.elements,n.matrixWorld.elements);
  assert.ok(f.geometry.index.count<n.geometry.index.count*.43);
  if(n.isInstancedMesh)assert.deepEqual(n.instanceMatrix.array,f.instanceMatrix.array);
  const isTuft=n.name.includes('tuft');const patches=isTuft?d.understory:d.stands;
  for(let i=0;i<number(n);i++){
   if(n.isInstancedMesh)n.getMatrixAt(i,mx);else mx.identity();
   pos.setFromMatrixPosition(mx).applyMatrix4(n.matrixWorld);
   const world=[pos.x*1000,-pos.z*1000];
   assert.ok(patches.some(q=>covers(world,q.rings)),`root outside source groups: ${world}`);
   counts[isTuft?'tuft':'tree']++;
  }
 }
 assert.deepEqual(counts,{tree:359,tuft:507});
});
test('fallback exclusion is the same six closed patches, not a rectangle covering the stadium',()=>{
 const mask=readj('src/hwangseong-park-forest-footprints.json');assert.deepEqual(mask,d.stands.map(p=>p.rings));
 assert.ok(mask.every(q=>q.outer[0].every((x,i)=>x===q.outer.at(-1)[i])&&!covers([108.3105,3105.0447],q)&&!covers([-439.659,3393.671],q)));
});
