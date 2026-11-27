import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
type WallPlan={shapes:Point2[];baselineStationMetres:number;wallHalfWidthMaxM:number;baselineSafetyM:number;uncertainTrimEndsM:number;geomSetbackM:number};
type WallSpan={sourceEdge:number;start:Point2;end:Point2;lengthM:number;connector?:true};
export async function deriveDaereungwonWall(assetDir:string,p:WallPlan){
const targets={
  'daereungwon-exterior.glb':/solid.mound|north.and.south.mound|open-trail|Mapped.pond/i,
  'city-detail.glb':/street|building|roof|^footprints|^structures|^blocks/i,
  'road-network-central.glb':/^(Surface_|DeckEdge_|Marking_|Guard_)/,
  'road-streetscape.glb':/./
};
const X=p.shapes.flatMap(v=>v.slice(0,1)),Y=p.shapes.map(v=>v[1]);
const B=new Box3(new Vector3((Math.min(...X)-9)/1000,-1,-(Math.max(...Y)+9)/1000),new Vector3((Math.max(...X)+9)/1000,1,-(Math.min(...Y)-9)/1000));
const tri:[number,number,number,number,Point2[],string,string][]=[],revisions:Record<string,string>={},v=new Vector3();
for(const [n,r] of Object.entries(targets)){
 const b=await readFile(join(assetDir,n));revisions[n]=createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);
 let meshes=0;
 scene.traverse(o=>{
   if(!isMesh(o)||!r.test(o.name)||!new Box3().setFromObject(o).intersectsBox(B))return;
   meshes++;
   const a=o.geometry.attributes.position,ix=o.geometry.index;
   const w=(k:number):Point2=>{v.fromBufferAttribute(a,ix?.getX(k)??k).applyMatrix4(o.matrixWorld);return [v.x*1e3,-v.z*1e3];};
   for(let j=0;j<(ix?.count??a.count);j+=3){
     const t=[w(j),w(j+1),w(j+2)];if(Math.abs((t[0][0]-t[1][0])*(t[0][1]-t[2][1])-(t[0][1]-t[1][1])*(t[0][0]-t[2][0]))<1e-10)continue;
     tri.push([Math.min(...t.map(p=>p[0])),Math.max(...t.map(p=>p[0])),Math.min(...t.map(p=>p[1])),Math.max(...t.map(p=>p[1])),t,n,o.name]);
   }
 });

 assert(meshes>0||n==='road-streetscape.glb','required local client geometry '+n);
}
const cross=([a,b]:Point2,[x,y]:Point2,[u,v]:Point2)=>(x-a)*(v-b)-(y-b)*(u-a);
const edges=(p:Point2[])=>p.map((v,i)=>[v,p[(i+1)%p.length]] as const);
const pointInside=(q:Point2,p:Point2[])=>{const k=edges(p).map(([a,b])=>cross(a,b,q));return k.every(x=>x>=-1e-10)||k.every(x=>x<=1e-10);};
const overlap=(p:Point2[],q:Point2[])=>p.some(x=>pointInside(x,q))||q.some(x=>pointInside(x,p))||edges(p).some(([a,b])=>edges(q).some(([c,d])=>cross(a,b,c)*cross(a,b,d)<0&&cross(c,d,a)*cross(c,d,b)<0));
const floorpoints=p.shapes;
const len=(a:Point2,b:Point2)=>Math.hypot(b[0]-a[0],b[1]-a[1]);
const L=p.baselineStationMetres,used:WallSpan[]=[],sample4=([x,y]:Point2,[n,m]:Point2,D:number):Point2=>[x+n*D,y+m*D];
const blocked:Record<string,number>={},w=p.wallHalfWidthMaxM+p.baselineSafetyM;let omitted=0;
for(let j=1;j<floorpoints.length;j++){
 const a=floorpoints[j-1],b=floorpoints[j],d=len(a,b),[u,v]=b.map((x,k)=>(x-a[k])/d),n:Point2=[-v,u];
 const lo=j===1?p.uncertainTrimEndsM:.8, hi=d-(j===floorpoints.length-1?p.uncertainTrimEndsM:.8);
 const point=(t:number)=>sample4([a[0]+u*t,a[1]+v*t],n,p.geomSetbackM);
 let start:number|null=null;
 const save=(t:number)=>{if(start!==null&&t-start>=2.1)used.push({sourceEdge:j-1,start:point(start),end:point(t),lengthM:t-start});start=null;};
 for(let t=lo;t<hi-1e-9;t+=L){
   const e=Math.min(t+L,hi),A=point(t),Z=point(e);
   let q=[sample4(A,n,w),sample4(Z,n,w),sample4(Z,n,-w),sample4(A,n,-w)];
   let x0=Math.min(...q.map(p=>p[0])),x1=Math.max(...q.map(p=>p[0])),y0=Math.min(...q.map(p=>p[1])),y1=Math.max(...q.map(p=>p[1]));
   const hit=tri.find(([a,b,c,d,P])=>!(a>x1||b<x0||c>y1||d<y0)&&overlap(q,P));
   if(hit){if(start!==null)save(t);omitted++;blocked[hit[5]]=(blocked[hit[5]]??0)+1;}
   else if(start===null)start=t;
 }
 if(start!==null)save(hi);
}
const bridged:WallSpan[]=[];
for(const span of used){
 const prior=bridged.at(-1);
 if(prior&&span.sourceEdge===prior.sourceEdge+1&&len(prior.end,span.start)<2.4){
  const d=len(prior.end,span.start),nx=-(span.start[1]-prior.end[1])/d,ny=(span.start[0]-prior.end[0])/d;
  const q=[sample4(prior.end,[nx,ny],w),sample4(span.start,[nx,ny],w),sample4(span.start,[nx,ny],-w),sample4(prior.end,[nx,ny],-w)];
  const x0=Math.min(...q.map(p=>p[0])),x1=Math.max(...q.map(p=>p[0])),y0=Math.min(...q.map(p=>p[1])),y1=Math.max(...q.map(p=>p[1]));
  if(!tri.some(([a,b,c,d,P])=>!(a>x1||b<x0||c>y1||d<y0)&&overlap(q,P)))
   bridged.push({sourceEdge:prior.sourceEdge,connector:true,start:prior.end,end:span.start,lengthM:d});
 }
 bridged.push(span);
}
used.splice(0,used.length,...bridged);
const result={...p,resolvedSpans:used,roadOrTrailBoxesRejected:omitted,geometryBlockers:blocked,checkedTriangles:tri.length,revisions,totalLengthM:used.reduce((a,b)=>a+b.lengthM,0)};
assert(result.totalLengthM>80&&used.length<55);
return result;
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [assetDir,planFile,outFile]=process.argv.slice(2);
 const result=await deriveDaereungwonWall(assetDir,JSON.parse(await readFile(planFile,'utf8')));
 await writeFile(outFile,JSON.stringify(result,null,2)+'\n');
 console.log({checkedTriangles:result.checkedTriangles,total:result.totalLengthM,blocked:result.geometryBlockers});
}
export const sameVerifiedWall=(actual:{roadOrTrailBoxesRejected:number;resolvedSpans:WallSpan[]},planned:{resolvedSpans:WallSpan[]})=>actual.roadOrTrailBoxesRejected===0&&
 JSON.stringify(actual.resolvedSpans)===JSON.stringify(planned.resolvedSpans);
