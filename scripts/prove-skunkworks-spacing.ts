import assert from 'node:assert/strict';
import {join} from 'node:path';
import {Vector3,Box3} from 'three';
import {isMesh,type Point3,type Bounds4,type Owner} from './build-geometry-types.ts';
import {load,geoms,bounds,area,clip,overlapBox} from './hwangridan-pocket-readiness.ts';
export {load,geoms,bounds};
export async function proveSkunkworksSpacing(assetDir:string,modelPath:string,ownership:Owner){
 const region:Bounds4=[-107,-77,388,426],hosts:[Point3[],Bounds4,string,string,number][]=[];
 const B=new Box3(new Vector3(-.107,-1,-.426),new Vector3(-.077,2,-.388));
 for(const n of ['road-network-central.glb','city-detail.glb','ryomi-hanok-front.glb']){
  const [scene,h]=await load(join(assetDir,n));
  if(n==='city-detail.glb')assert.equal(h,ownership.cityDetailSha256,'mask hash');
  scene.traverse(o=>{
   if(!isMesh(o)||!new Box3().setFromObject(o).intersectsBox(B))return;
   if(n==='city-detail.glb'&&!/^(building-facades|flat-roofs|mapped-or-inferred-pitch|mapped-walls)/.test(o.name))return;
   if(n==='road-network-central.glb'&&!/^Surface_/.test(o.name))return;
   const masked=new Set(n==='city-detail.glb'?ownership.trianglesByMesh[o.name]??[]:[]);
   geoms(o,(t,j)=>{
    const b=bounds(t);if(masked.has(j)||!overlapBox(b,region)||Math.abs(area(t))<1e-8)return;
    hosts.push([t,b,n,o.name,j]);
   });
  });
 }
 const buckets=new Map<string,number[]>(),step=1.7;
 const cells=(b:Bounds4,f:(cell:string)=>void)=>{
  for(let x=Math.floor(b[0]/step);x<=Math.floor(b[1]/step);x++)
   for(let y=Math.floor(b[2]/step);y<=Math.floor(b[3]/step);y++)f(x+':'+y);
 };
 const road=hosts.find(h=>h[2]==='road-network-central.glb');assert(road&&Math.abs(area(clip(road[0],road[0])))>.01);
 for(let i=0;i<hosts.length;i++)cells(hosts[i][1],k=>{if(!buckets.has(k))buckets.set(k,[]);buckets.get(k)!.push(i);});
 const [s]=await load(modelPath),overlaps:Record<string,number>={};let triangles=0,tests=0,triangleMax=0;
 s.traverse(o=>{
  if(!isMesh(o))return;
  geoms(o,t=>{
   triangles++; const b=bounds(t);
   assert(b[0]>=region[0]&&b[1]<=region[1]&&b[2]>=region[2]&&b[3]<=region[3],JSON.stringify(b));
   if(Math.abs(area(t))<1e-8)return;
   const ids=new Set<number>();cells(b,k=>{for(const i of buckets.get(k)??[])ids.add(i);});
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
