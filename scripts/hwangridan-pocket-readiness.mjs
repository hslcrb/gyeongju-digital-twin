import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Box3} from 'three';
globalThis.self??=globalThis;
globalThis.createImageBitmap??=async()=>({width:512,height:512,close(){}});
const p3=new Vector3();
const overlapBox=([a,b,c,d],[e,f,g,h])=>a<=f&&b>=e&&c<=h&&d>=g;
export const bounds=t=>[Math.min(...t.map(p=>p[0])),Math.max(...t.map(p=>p[0])),Math.min(...t.map(p=>p[1])),Math.max(...t.map(p=>p[1]))];
const cross=(m,n,p)=>(n[0]-m[0])*(p[1]-m[1])-(n[1]-m[1])*(p[0]-m[0]);
const area=p=>p.reduce((v,a,j)=>{const b=p[(j+1)%p.length];return v+a[0]*b[1]-a[1]*b[0];},0)/2;
function clip(p,q){
 if(area(q)<0)q=[...q].reverse();
 for(let i=0;i<q.length;i++){
  const a=q[i],b=q[(i+1)%q.length],out=[];
  for(let j=0;j<p.length;j++){
   const m=p[j],n=p[(j+1)%p.length],c=cross(a,b,m),d=cross(a,b,n);
   if(c>=0)out.push(m);
   if((c>=0)!=(d>=0))out.push(m.map((v,k)=>v+(n[k]-v)*c/(c-d)));
  }
  p=out;
 }
 return p;
}
export async function load(path){
 const b=await readFile(path);const mdl=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 mdl.scene.updateMatrixWorld(true);return [mdl.scene,createHash('sha256').update(b).digest('hex')];
}
export function geoms(o,visit){
 const a=o.geometry.attributes.position,ix=o.geometry.index;
 const w=k=>{p3.fromBufferAttribute(a,ix?.getX(k)??k).applyMatrix4(o.matrixWorld);return [p3.x*1000,-p3.z*1000,p3.y*1000];};
 for(let j=0;j<(ix?.count??a.count);j+=3)visit([w(j),w(j+1),w(j+2)]);
}
export async function proveHwangridanPocket(assetDir,plan,asset=join(assetDir,'hwangridan-pocket-streetscape.glb')){
 const region=[125,225,230,320],host=[],changedHostHashes={};
 const B=new Box3(new Vector3(.125,-1,-.32),new Vector3(.225,2,-.23));
 for(const [n,hash] of Object.entries(plan.revisions)){
  const [scene,h]=await load(join(assetDir,n));if(h!==hash)changedHostHashes[n]=h;
  scene.traverse(o=>{
   if(!o.isMesh||/DSM|^terrainland$/.test(o.name)||!new Box3().setFromObject(o).intersectsBox(B))return;
   geoms(o,t=>{
    const box=bounds(t);if(!overlapBox(box,region)||Math.abs(area(t))<1e-7)return;
    host.push([t,box,n,o.name]);
   });
  });
 }
 assert(host.length>500&&host.some(h=>h[3]==='Surface_Public_Asphalt_0_0'));
 // Negative control: known road triangle clipped against itself must produce positive area.
 const mask=host.find(h=>h[3]==='Surface_Public_Asphalt_0_0')[0];assert(Math.abs(area(clip(mask,mask)))>.01);
 const [scene]=await load(asset);const box=bounds(plan.footprint);
 const nearby=host.filter(h=>overlapBox([box[0]-.5,box[1]+.5,box[2]-.5,box[3]+.5],h[1]));
 let comparisons=0;
 scene.traverse(o=>{if(o.isMesh)geoms(o,t=>{
  const b=bounds(t);if(Math.abs(area(t))<1e-8)return;
  for(const [h,b2,n,layer] of nearby){
   if(!overlapBox(b,b2))continue;
   comparisons++;
   const A=Math.abs(area(clip(t,h)));
   assert(A<1e-7,JSON.stringify([o.name,n,layer,A,t]));
  }
 });});
 return {ready:true,hostTriangles:host.length,closestBoxCandidates:nearby.length,narrowPhaseComparisons:comparisons,positiveAreaOverlaps:0,changedHostHashes};
}
