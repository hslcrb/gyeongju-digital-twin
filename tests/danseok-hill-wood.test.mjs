import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Box3,Raycaster} from 'three';
const file=p=>new URL('../'+p,import.meta.url);
const asset=file('assets/danseok-hill-wood-edge.glb');
const filename=process.env.DANSEOK_DSM??file('assets/gyeongju.glb');
const raw=fs.readFileSync(asset);
const meta=JSON.parse(fs.readFileSync(file('src/danseok-hill-places.json')));
const footprints=JSON.parse(fs.readFileSync(file('src/danseok-hill-forest-footprints.json')));
const provenance=JSON.parse(fs.readFileSync(file('data/danseok-hill.odbl.json')));
const j=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString());
async function load(b){
 const obj=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 obj.scene.updateMatrixWorld(true);return obj.scene;
}
const model=await load(raw);
const placed=new Map();
model.traverse(o=>{
 if(!o.isMesh)return;
 const m=o.name.match(/^DanseokRidge(Near|Far)_single_(\d)_(\d+)$/);if(!m)return;
 if(!placed.has(m[3]))placed.set(m[3],{arch:Number(m[2])});
 placed.get(m[3])[m[1]]=o;
});
const dist=(a,x,y)=>{
 let d=Infinity;
 for(const l of a)for(let i=1;i<l.length;i++){
  const [x1,y1]=l[i-1],[x2,y2]=l[i],dx=x2-x1,dy=y2-y1;
  const t=Math.max(0,Math.min(1,((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy)));
  d=Math.min(d,Math.hypot(x-x1-t*dx,y-y1-t*dy));
 }
 return d;
};
test('pure geometry Meshopt; actual terrain, roads and source imagery never exported',()=>{
 assert.equal(raw.readUInt32LE(8),raw.length);assert.ok(raw.length<2_600_000);
 assert.ok(j.extensionsRequired.includes('EXT_meshopt_compression'));
 assert.ok(j.bufferViews.some(v=>v.extensions.EXT_meshopt_compression.filter==='EXPONENTIAL'));
 assert.ok(!j.images?.length&&!j.animations?.length);
 let grass=0;
 model.traverse(o=>{if(o.isMesh){assert.match(o.name,/^(DanseokRidge|DanseokRealGrass)/);if(o.name.startsWith('DanseokRealGrass'))grass+=o.geometry.index.count/3}});
 assert.ok(grass>10000);
});
test('22 same anchors, transformations and directional silhouette preserved by paired LOD',()=>{
 assert.equal(placed.size,22);
 const counts={};
 for(const [i,{arch,Near:n,Far:f}]of placed){
  assert.ok(n&&f);
  assert.ok(n.matrixWorld.equals(f.matrixWorld));
  assert.ok(n.geometry.index.count>f.geometry.index.count*1.25);
  const A=new Box3().setFromObject(n,true).getSize(new Vector3()),B=new Box3().setFromObject(f,true).getSize(new Vector3());
  assert.ok(Math.abs(A.y-B.y)<.00040,[i,A.y,B.y]);
  assert.ok(Math.abs(A.x-B.x)<.00060);assert.ok(Math.abs(A.z-B.z)<.00060);
  counts[arch]=(counts[arch]??0)+1;
 }
 assert.deepEqual(counts,{0:4,1:2,2:6,3:7,4:3});
});
test('reported roots use DEM ray paired to existing regional triangles; no profiles reach mapped routes',async()=>{
 const dsm=await load(fs.readFileSync(filename));const terrain=[];dsm.traverse(o=>{if(o.isMesh&&o.name.includes('Copernicus_DSM'))terrain.push(o)});
 assert.equal(terrain.length,1);const down=new Vector3(0,-1,0);const ways=provenance.guard.flatMap(p=>p.lines);
 assert.equal(provenance.guard.length,10);
 let clearance=Infinity,rootFit=0,minGap=Infinity;
 const W=new Vector3(),T=new Vector3();
 for(const [i,{Near:n}] of placed){
  const p=n.getWorldPosition(W);const source=provenance.trees[Number(i)];
  assert.ok(Math.hypot(p.x*1000-source.xy[0],-p.z*1000-source.xy[1])<.003);
  const ground=new Raycaster(new Vector3(p.x,1.5,p.z),down).intersectObjects(terrain,false)[0];assert.ok(ground);
  const dz=(ground.point.y-p.y)*1000;rootFit=Math.max(rootFit,Math.abs(dz-.067));
  const ps=n.geometry.getAttribute('position');let radius=0;
  for(let i=0;i<ps.count;i++){T.fromBufferAttribute(ps,i).applyMatrix4(n.matrixWorld);radius=Math.max(radius,Math.hypot(T.x-p.x,T.z-p.z)*1000)}
  clearance=Math.min(clearance,dist(ways,p.x*1000,-p.z*1000)-radius);
  for(const [, {Near:other}] of placed)if(other!==n){const d=p.distanceTo(other.getWorldPosition(new Vector3()))*1000;minGap=Math.min(minGap,d)}
 }
 let grassGroundFit=0,grassCount=0;
 model.traverse(m=>{
  if(!m.isMesh||!m.name.startsWith('DanseokRealGrass_'))return;
  const v=m.geometry.attributes.position,ii=m.geometry.index;
  for(let k=0;k<ii.count;k+=31*3){
   for(let j=0;j<2;j++){
    T.fromBufferAttribute(v,ii.getX(k+j)).applyMatrix4(m.matrixWorld);
    const ground=new Raycaster(new Vector3(T.x,1.5,T.z),down).intersectObjects(terrain,false)[0];assert.ok(ground);
    const dz=(ground.point.y-T.y)*1000;
    grassGroundFit=Math.max(grassGroundFit,Math.abs(dz-.008));grassCount++;
   }
  }
 });
 assert.ok(grassCount>900&&grassGroundFit<.014,`grass ${grassCount}: ${grassGroundFit}`);
 console.log('paired blade feet=',grassCount,'max ground discrepancy m=',grassGroundFit);
 assert.ok(rootFit<.003,rootFit);assert.ok(clearance>=.6,clearance);assert.ok(minGap>3.1,minGap);
 console.log('paired DSM root delta m=',rootFit,'nearest mapped route after full crown radius m=',clearance,'minimum root spacing m=',minGap);
});
test('only small dry root footprints, no clearance drawn across paths, and separate cameras',()=>{
 assert.equal(footprints.length,15);assert.equal(meta.length,2);
 assert.match(meta[0].source,/gyeongju\.go\.kr/);
 for(const p of footprints){
  assert.equal(p.outer.length,16);assert.deepEqual(p.holes,[]);
  for(const [x,y]of p.outer)assert.ok(dist(provenance.guard.flatMap(n=>n.lines),x,y)>.52);
  const x=p.outer.reduce((s,q)=>s+q[0],0)/16,y=p.outer.reduce((s,q)=>s+q[1],0)/16;
  assert.ok(Math.max(...p.outer.map(([u,v])=>Math.hypot(x-u,y-v)))<8.4);
 }
 assert.ok(meta[0].eyeOffsetMetres[1]>80&&meta[1].eyeOffsetMetres[1]<10);
});
