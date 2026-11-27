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
 for(let j=0;j<(ix?.count??a.count);j+=3)visit([w(j),w(j+1),w(j+2)],j/3);
}
export async function proveSkunkworksSpacing(assetDir,modelPath,ownership){
 const region=[-107,-77,388,426],hosts=[];
 const B=new Box3(new Vector3(-.107,-1,-.426),new Vector3(-.077,2,-.388));
 for(const n of ['road-network-central.glb','city-detail.glb','ryomi-hanok-front.glb']){
  const [scene,h]=await load(join(assetDir,n));
  if(n==='city-detail.glb')assert.equal(h,ownership.cityDetailSha256,'mask hash');
  scene.traverse(o=>{
   if(!o.isMesh||!new Box3().setFromObject(o).intersectsBox(B))return;
   if(n==='city-detail.glb'&&!/^(building-facades|flat-roofs|mapped-or-inferred-pitch|mapped-walls)/.test(o.name))return;
   if(n==='road-network-central.glb'&&!/^Surface_/.test(o.name))return;
   const masked=new Set(n==='city-detail.glb'?ownership.trianglesByMesh[o.name]??[]:[]);
   geoms(o,(t,j)=>{
    const b=bounds(t);if(masked.has(j)||!overlapBox(b,region)||Math.abs(area(t))<1e-8)return;
    hosts.push([t,b,n,o.name,j]);
   });
  });
 }
 const buckets=new Map(),step=1.7;
 const cells=(b,f)=>{
  for(let x=Math.floor(b[0]/step);x<=Math.floor(b[1]/step);x++)
   for(let y=Math.floor(b[2]/step);y<=Math.floor(b[3]/step);y++)f(x+':'+y);
 };
 const road=hosts.find(h=>h[2]==='road-network-central.glb');assert(road&&Math.abs(area(clip(road[0],road[0])))>.01);
 for(let i=0;i<hosts.length;i++)cells(hosts[i][1],k=>{if(!buckets.has(k))buckets.set(k,[]);buckets.get(k).push(i);});
 const [s]=await load(modelPath),overlaps={};let triangles=0,tests=0,triangleMax=0;
 s.traverse(o=>{
  if(!o.isMesh)return;
  geoms(o,t=>{
   triangles++; const b=bounds(t);
   assert(b[0]>=region[0]&&b[1]<=region[1]&&b[2]>=region[2]&&b[3]<=region[3],JSON.stringify(b));
   if(Math.abs(area(t))<1e-8)return;
   const ids=new Set();cells(b,k=>{for(const i of buckets.get(k)??[])ids.add(i);});
   for(const i of ids){
    const [q,B,n,name,j]=hosts[i];if(!overlapBox(b,B))continue;
    tests++;
    const A=Math.abs(area(clip(t,q)));
    if(A<1e-7)continue;
    triangleMax=Math.max(triangleMax,A);
    const key=[n,name,j].join(':');
    overlaps[key]=(overlaps[key]??0)+1;
   }
  });
 });
 const result={triangles,hostTriangles:hosts.length,narrowPhaseComparisons:tests,uniqueOverlappingTriangleHosts:Object.keys(overlaps).length,overlaps,maxOverlapSqM:triangleMax};
 return {...result,ready:!Object.keys(overlaps).length};
}
