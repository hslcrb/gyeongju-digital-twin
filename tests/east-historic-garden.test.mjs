import test from 'node:test';
import a from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {Box3,Matrix4,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const r=new URL('../',import.meta.url);
const path=n=>new URL(n,r);
const rj=n=>JSON.parse(read(path(n)));
const raw=read(path('assets/east-historic-garden.glb'));
const info=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString());
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
const d=rj('data/east-historic-garden.odbl.json'), places=rj('src/east-historic-garden-places.json');
scene.updateMatrixWorld(true);
const inst=[],farInst=[],geo=[];
scene.traverse(o=>{if(o.isInstancedMesh)(o.name.startsWith('GardenFar_')?farInst:inst).push(o);else if(o.isMesh)geo.push(o);});
const pIn=(q,pts)=>{
 let c=false;
 for(let i=1;i<pts.length;i++){
  const [x0,y0]=pts[i-1],[x1,y1]=pts[i];
  if((y0>q[1])===(y1>q[1]))continue;
  if(q[0]<(x1-x0)*(q[1]-y0)/(y1-y0)+x0)c=!c;
 }
 return c;
};
const covered=(q,s)=>pIn(q,s.outer)&&s.holes.every(h=>!pIn(q,h));
test('all publicly modelled surfaces keep their own place and do not duplicate neighbouring heritage',()=>{
 a.equal(d.northWay,42437451);a.deepEqual(d.southernBoundaries,[382133887,382133888]);
 a.ok(d.nearbyDistanceM.Cheomseongdae>54);a.ok(d.nearbyDistanceM.Gyerim>75);a.ok(d.nearbyDistanceM.Daereungwon>300);
 a.deepEqual(places.map(p=>p.xy),d.targets);
 a.ok(places.every(p=>p.detail.includes('현재 개화와 무관')));
 const area=d.beds.reduce((n,o)=>n+o.area,0);a.ok(area>7100&&area<7150);
 a.equal(d.beds.length,30);a.equal(Object.values(d.paths).flat().length,31);
 a.equal(info.images?.length||0,0);
 a.ok(!geo.some(o=>/검수용|계림|대릉원|첨성대_/.test(o.name)));
});
test('grass/stem/flower instance transforms stay inside selected beds and use spatial culling groups',()=>{
 a.ok(info.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 a.ok(info.extensionsUsed.includes('EXT_meshopt_compression'));
 a.equal(inst.length,81);a.equal(farInst.length,81);
 a.ok(inst.reduce((s,o)=>s+o.count,0)>10500);
 const {setFromMatrixPosition}=Vector3.prototype;
 const m=new Matrix4(), pos=new Vector3();
 for(const o of inst){
  a.ok(o.frustumCulled&&o.count>1);
  o.computeBoundingBox();const w=o.boundingBox.getSize(new Vector3());a.ok(w.x<.046&&w.z<.046);
  const attribute=o.geometry.getAttribute('position'), c=o.geometry.getAttribute('color');
  a.ok(attribute.count>40&&c.count===attribute.count);
  for(let i=0;i<o.count;i++){
   o.getMatrixAt(i,m);setFromMatrixPosition.call(pos,m).applyMatrix4(o.matrixWorld);
   const world=[pos.x*1000,-pos.z*1000];
   a.ok(d.beds.some(b=>covered(world,b.rings)),`plant outside its authored bed ${world}`);
  }
 }
});

test('far silhouettes at the same botanical coordinates are a cheap 3-D mesh rather than a pop-in',()=>{
 const k=n=>n.replace(/^(?:GardenFar_|초화묶음_)/,'');
 const byKey=new Map(inst.map(n=>[k(n.name),n]));
 let t=0;
 for(const far of farInst){
  const near=byKey.get(k(far.name));a.ok(near);a.equal(far.count,near.count);
  a.deepEqual(far.matrixWorld.elements,near.matrixWorld.elements);
  a.deepEqual(far.instanceMatrix.array,near.instanceMatrix.array);
  a.ok(far.geometry.index.count/3<=14);
  a.ok(far.geometry.index.count/3<near.geometry.index.count/3);
  t+=far.count*(far.geometry.index.count/3);
 }
 a.ok(t<150000);
});
