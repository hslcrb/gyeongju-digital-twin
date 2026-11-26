import test from 'node:test';
import a from 'node:assert/strict';
import fs from 'node:fs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Matrix4,Raycaster} from 'three';
const raw=fs.readFileSync('assets/bukcheon-flower-verge.glb');
const j=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString());
const data=JSON.parse(fs.readFileSync('data/bukcheon-flower-verge.odbl.json'));
const po=JSON.parse(fs.readFileSync('src/bukcheon-flower-places.json'));
const env={regional:['BUKCHEON_DSM','gyeongju.glb'],road:['BUKCHEON_ROADS','road-network-central.glb']};
async function load(b){
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 scene.updateMatrixWorld(true);return scene;
}
function asset(key){const [envName,f]=env[key];return fs.readFileSync(process.env[envName]??new URL('../assets/'+f,import.meta.url))}
const model=await load(raw);
const pairs=new Map(),indexed=new Map();
for(const n of j.nodes){const m=n.name?.match(/^BukFlower(Near|Far)_(.*)$/);if(!m)continue;if(!indexed.has(m[2]))indexed.set(m[2],{});indexed.get(m[2])[m[1]]=n}
model.traverse(o=>{if(!o.isMesh)return;const m=o.name.match(/^BukFlower(Near|Far)_(.*)$/);if(!m)return;if(!pairs.has(m[2]))pairs.set(m[2],{});pairs.get(m[2])[m[1]]=o;});
function boundaryDist(l,x,y,closed=false){
 let d=Infinity;for(let i=0;i<l.length-(closed?0:1);i++){
  const [px,py]=l[i],[qx,qy]=l[(i+1)%l.length],dx=qx-px,dy=qy-py,t=Math.max(0,Math.min(1,((x-px)*dx+(y-py)*dy)/(dx*dx+dy*dy)));
  d=Math.min(d,Math.hypot(x-px-t*dx,y-py-t*dy));
 }return d;
}
function inRing(P,x,y){
 let inside=false;
 for(let i=0,j=P.length-1;i<P.length;j=i++){
  const [xi,yi]=P[i],[xj,yj]=P[j];
  if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)inside=!inside;
 }return inside;
}
test('geometry-only spatial instance groups; no terrain, river or bicycle asset',()=>{
 a.ok(raw.length<550_000);
 a.ok(j.extensionsRequired.includes('EXT_meshopt_compression'));
 a.ok(j.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 a.ok(!j.images?.length&&!j.textures?.length&&!j.animations?.length);
 model.traverse(o=>{if(o.isMesh)a.match(o.name,/^BukFlower(?:Near|Far)_/)});
 a.equal(po.length,2);po.forEach(p=>a.match(p.detail,/2025년 6월/));
});
test('equal transforms and shared instance attributes in each level',()=>{
 a.ok(pairs.size>85&&pairs.size<155,pairs.size);a.equal(pairs.size,indexed.size);
 let total=0,drawCount=0,instancedRoots=0;
 for(const [key,{Near:n,Far:f}]of pairs){
  a.ok(n&&f&&n.matrixWorld.equals(f.matrixWorld),key);
  const row=indexed.get(key), E='EXT_mesh_gpu_instancing';
  a.deepEqual(row.Near.extensions?.[E]?.attributes,row.Far.extensions?.[E]?.attributes);
  a.ok(n.geometry.index.count>f.geometry.index.count*2.25,key);
  n.geometry.computeBoundingBox();f.geometry.computeBoundingBox();
  const nBox=n.geometry.boundingBox,fBox=f.geometry.boundingBox;
  // Largest visible bloom/stem remains the same height at the same virtual root.
  a.ok(Math.abs(nBox.max.y-fBox.max.y)<.000019,key);
  a.ok(nBox.max.distanceTo(fBox.max)<.000095,key);
  const count=n.count??1;a.equal(count,f.count??1);total+=count;drawCount+=Number(!!n.isInstancedMesh);if(n.isInstancedMesh)instancedRoots+=count;
 }
 a.ok(total>4000&&total<5350,total);a.ok(instancedRoots/total>.99);
 console.log('LOD pairs=',pairs.size,'instanced groups=',drawCount,'plant roots=',total,'instanced roots=',instancedRoots);
});
test('every root stays in actual dry validated footprint and clear of independent wet / route controls',async()=>{
 const rscene=await load(asset('regional'));const rmesh=[];rscene.traverse(n=>{if(n.isMesh&&n.name.includes('Copernicus_DSM'))rmesh.push(n)});
 const road=await load(asset('road'));const roadM=[];road.traverse(n=>{if(n.isMesh&&/^Surface_Public/.test(n.name))roadM.push(n)});
 const O=new Vector3(),D=new Vector3(0,-1,0),M=new Matrix4();let k=0,measured=0,maxErr=0,dry=Infinity,edge=Infinity,guard=Infinity;
 for(const {Near:n} of pairs.values())for(let i=0;i<(n.count??1);i++){
  if(n.isInstancedMesh){n.getMatrixAt(i,M);O.setFromMatrixPosition(M).applyMatrix4(n.matrixWorld);}
  else n.getWorldPosition(O);
  const x=O.x*1000,y=-O.z*1000; a.ok(inRing(data.clip.outer,x,y));
  edge=Math.min(edge,boundaryDist(data.clip.outer,x,y,true));
  for(const p of data.riverPolygons){a.ok(!inRing(p.outer,x,y));dry=Math.min(dry,boundaryDist(p.outer,x,y,true))}
  for(const p of data.wayGuards)for(const l of p.lines)guard=Math.min(guard,boundaryDist(l,x,y)-p.buffer);
  if(k++%13)continue;
  const ray=new Raycaster(new Vector3(O.x,.6,O.z),D);
  const hit=ray.intersectObjects(rmesh,false)[0];
  a.ok(hit);maxErr=Math.max(maxErr,Math.abs((hit.point.y-O.y)*1000-.019));measured++;
  a.equal(ray.intersectObjects(roadM,false).length,0);
 }
 assertDry();
 function assertDry(){a.ok(dry>21.0,dry);a.ok(edge>.51,edge);a.ok(guard>.80,guard);a.ok(maxErr<.001,maxErr);a.ok(measured>300);}
 console.log('minimum root-to-OSM-water m=',dry,'to crop rim m=',edge,'clearance from protected route buffers m=',guard,'paired ray sample=',measured,'ground error m=',maxErr);
});
