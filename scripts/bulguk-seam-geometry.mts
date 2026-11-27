import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import assert from 'node:assert/strict';
import type {Point3} from './build-geometry-types.ts';
import {Mesh,MeshStandardMaterial,type Object3D,type BufferGeometry,Vector3,Matrix3} from 'three';
export const seamRect:Rect=[10.792,4.522,11.026,4.746];
export const names={temple:'Terrain_Bulguksa_apron',region:'경주시_전역_·_Copernicus_DSM'};
type Rect=[number,number,number,number];
type Surface={vertices:Point3[];tri:number[][];norm:Point3[];color:Point3[];sourceIDs:number[];surfaceIdentity:string;material:number[];roughness:number};
export type SurfaceSample={y:number;n:Point3;c:number[];vs:number[]};
export function seamMesh(o:Object3D|undefined):Mesh<BufferGeometry,MeshStandardMaterial>{
 assert(o instanceof Mesh&&o.material instanceof MeshStandardMaterial);
 return o as Mesh<BufferGeometry,MeshStandardMaterial>;
}
export async function decode(b:Buffer){
 const P=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 P.scene.updateMatrixWorld(true);
 return P;
}
export function subset(o:Mesh<BufferGeometry,MeshStandardMaterial>,border=.021,focus=seamRect):Surface{
 const a=o.geometry.attributes.position,cv=o.geometry.attributes.color,no=o.geometry.attributes.normal,ix=o.geometry.index;
 const Nmat=new Matrix3().getNormalMatrix(o.matrixWorld),world=Array.from({length:a.count},(_,i)=>new Vector3().fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld));
 const vertices:Point3[]=[],color:Point3[]=[],norm:Point3[]=[],tri:number[][]=[],sourceIDs:number[]=[];
 const get=(j:number)=>ix?ix.getX(j):j,seen=new Map<number,number>();
 for(let i=0;i<(ix?.count??a.count);i+=3){
  const ids=[get(i),get(i+1),get(i+2)],ps=ids.map(j=>world[j]);
  if(ps.every(v=>v.x<focus[0]-border)||ps.every(v=>v.x>focus[2]+border)||ps.every(v=>v.z<focus[1]-border)||ps.every(v=>v.z>focus[3]+border))continue;
  tri.push(ids.map(k=>{
   if(seen.has(k))return seen.get(k)!;
   const p=world[k],n=new Vector3().fromBufferAttribute(no,k).applyMatrix3(Nmat).normalize(),j=vertices.length;
   seen.set(k,j);vertices.push(p.toArray());norm.push(n.toArray());
   color.push([cv.getX(k),cv.getY(k),cv.getZ(k)]);sourceIDs.push(k);return j;
  }));
 }
 return {vertices,tri,norm,color,sourceIDs,surfaceIdentity:o.name,material:o.material.color.toArray(),roughness:o.material.roughness};
}
export function buildSampler(D:Surface,bin=.009){
 const cells=new Map<string,number[][]>(),idx=(q:number)=>Math.floor(q/bin),key=(i:number,j:number)=>i+','+j,h=D.vertices;
 for(const tr of D.tri){
  const vs=tr.map(j=>h[j]),x=vs.map(a=>a[0]),z=vs.map(a=>a[2]);
  for(let i=idx(Math.min(...x));i<=idx(Math.max(...x));i++)for(let j=idx(Math.min(...z));j<=idx(Math.max(...z));j++){
   const k=key(i,j);if(!cells.has(k))cells.set(k,[]);cells.get(k)!.push(tr)
  }
 }
 return (x:number,z:number):SurfaceSample|null=>{
  let hit:SurfaceSample|null=null;
  for(const tr of cells.get(key(idx(x),idx(z)))??[]){
   const [A,B,C]=tr.map(j=>h[j]),ux=B[0]-A[0],uz=B[2]-A[2],vx=C[0]-A[0],vz=C[2]-A[2],dd=ux*vz-uz*vx;
   if(Math.abs(dd)<1e-15)continue;
   const u=((x-A[0])*vz-(z-A[2])*vx)/dd,v=((z-A[2])*ux-(x-A[0])*uz)/dd,w=1-u-v;
   if(Math.min(u,v,w)<-1e-7)continue;
   const interp=(buf:Point3[])=>buf[tr[0]].map((a,i)=>a*w+buf[tr[1]][i]*u+buf[tr[2]][i]*v);
   const y=A[1]*w+B[1]*u+C[1]*v;
   if(hit==null||y>hit.y)hit={y,n:new Vector3(...interp(D.norm)).normalize().toArray() as Point3,c:interp(D.color).map((v,i)=>v*D.material[i]),vs:tr};
  }
  return hit;
 };
}
export const distances=(x:number,z:number,rect=seamRect)=>[x-rect[0],z-rect[1],rect[2]-x,rect[3]-z].map(v=>v*1000);
export const clamp=(n:number,a=0,b=1)=>Math.max(a,Math.min(b,n));
export function newAttributes(local:Surface,regional:Surface,{span=9,rect=seamRect}={}){
 const L=buildSampler(local),R=buildSampler(regional),project=.035/1000;
 const norms:Point3[]=[],colors:(readonly number[])[]=[],mask:boolean[]=[];
 let computed=0,maxColor=0,maxNormal=0;
 const M=local.vertices.length;
 for(let j=0;j<M;j++){
  const [x,y,z]=local.vertices[j],oldC=local.color[j],oldN=local.norm[j];
  const D=distances(x,z,rect),d=Math.min(...D);
  if(d>=span){norms.push(oldN);colors.push(oldC);mask.push(false);continue}
  let i=D.indexOf(d);
  let pX=clamp(x,rect[0]+project,rect[2]-project),pZ=clamp(z,rect[1]+project,rect[3]-project);
  if(i==0)pX=rect[0]+project;
  if(i==1)pZ=rect[1]+project;
  if(i==2)pX=rect[2]-project;
  if(i==3)pZ=rect[3]-project;
  const localEdge=L(pX,pZ),regionalEdge=R(pX,pZ),regionUnder=R(x,z);
  if(!localEdge||!regionalEdge||!regionUnder)throw Error('Missing verified boundary/region at '+x+', '+z);
  const u=clamp(d/span),w=1-(u*u*(3-2*u));
  const n=new Vector3(...oldN).lerp(new Vector3(...regionUnder.n),w).normalize().toArray();
  const c=oldC.map((v,k)=>clamp(v+clamp(regionalEdge.c[k]-localEdge.c[k],-.008,.008)*w));
  maxColor=Math.max(maxColor,Math.hypot(...oldC.map((v,k)=>v-c[k])));
  const theta=Math.acos(clamp(oldN.reduce((s,v,k)=>s+v*n[k],0),-1,1))*180/Math.PI;
  maxNormal=Math.max(maxNormal,theta);computed++;mask.push(true);colors.push(c);norms.push(n);
 }
 return {norms,colors,mask,computed,maxColor,maxNormal,span};
}
