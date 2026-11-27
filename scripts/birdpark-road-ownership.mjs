import {createHash} from 'node:crypto';
import {existsSync,readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const rect=[4600,1600,5100,2420]; // candidate near Birdpark, never a boardwide cut
const names={route:'gampo-corridor.glb',owner:'road-network-northeast.glb',mesh:'국도4호선_포장_메시'};
const tiles=['central','northeast','northwest','southeast','southwest'].map(k=>'road-network-'+k+'.glb');
const join=(p,q)=>[Math.min(p[0],q[0]),Math.min(p[1],q[1]),Math.max(p[0],q[0]),Math.max(p[1],q[1])];
const bounds=vs=>vs.reduce((r,p)=>[Math.min(r[0],p[0]),Math.min(r[1],p[1]),Math.max(r[2],p[0]),Math.max(r[3],p[1])],[Infinity,Infinity,-Infinity,-Infinity]);
const inside=(pt,bb)=>pt[0]>=bb[0]&&pt[0]<=bb[2]&&pt[1]>=bb[1]&&pt[1]<=bb[3];
const overlaps=(a,b)=>a[2]>=b[0]&&b[2]>=a[0]&&a[3]>=b[1]&&b[3]>=a[1];
const span=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
function distanceSq(a,b,c){
 const x=b[0]-a[0],y=b[1]-a[1],q=x*x+y*y;
 const t=q>1e-12?Math.min(1,Math.max(0,((c[0]-a[0])*x+(c[1]-a[1])*y)/q)):0;
 return (a[0]+t*x-c[0])**2+(a[1]+t*y-c[1])**2;
}
const around=(a,r)=>[a[0]-r,a[1]-r,a[2]+r,a[3]+r];
const segments=route=>route.slice(1).map((p,i)=>[route[i],p]);
const nearLine=(segments,pt,r)=>segments.some(([a,b])=>inside(pt,around(join(a,b),r))&&distanceSq(a,b,pt)<=r*r);
function triangles(mesh,scope){
 const v=new Vector3(),p=mesh.geometry.getAttribute('position'),i=mesh.geometry.index, n=i?.count??p.count;
 const at=k=>{v.fromBufferAttribute(p,i?i.getX(k):k).applyMatrix4(mesh.matrixWorld);return [v.x*1e3,-v.z*1e3,v.y*1e3];};
 const out=[];
 for(let k=0;k<n;k+=3){
  const vs=[at(k),at(k+1),at(k+2)],bb=bounds(vs);
  if(overlaps(bb,scope))out.push({vs,bb,area:span(...vs)/2,index:k/3});
 }
 return out;
}
function height(t,p){
 const [a,b,c]=t.vs, total=2*t.area,u=span(a,p,c)/total,v=span(a,b,p)/total;
 return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
}
const inTriangle=(t,p)=>inside(p,t.bb)&&t.vs.every((a,i)=>span(a,t.vs[(i+1)%3],p)>=-1e-7);
const area=p=>Math.abs(p.reduce((a,c,i)=>a+c[0]*p[(i+1)%p.length][1]-c[1]*p[(i+1)%p.length][0],0))/2;
function split(poly,a,b){
 const inward=[],outward=[];
 for(let i=0;i<poly.length;i++){
  const c=poly[i],d=poly[(i+1)%poly.length],x=span(a,b,c),y=span(a,b,d);
  (x>=0?inward:outward).push(c);
  if((x>=0)!==(y>=0)){
   const t=x/(x-y),p=[c[0]+(d[0]-c[0])*t,c[1]+(d[1]-c[1])*t];
   inward.push(p);outward.push(p);
  }
 }
 return [inward,outward];
}
export function fullyCovered(vs,owners){
 // Partition the uncovered set at each owner edge, so overlapping owner
 // triangles can never be double-counted as complete support.
 let missing=[vs];
 for(const own of owners){
  const next=[];
  for(let poly of missing){
   if(!overlaps(bounds(poly),own.bb)){next.push(poly);continue;}
   for(let i=0;i<3&&poly.length>=3;i++){
    const [remain,out]=split(poly,own.vs[i],own.vs[(i+1)%3]);
    if(out.length>=3&&area(out)>1e-7)next.push(out);
    poly=remain;
   }
  }
  if(next.length>80)return false;
  missing=next;
  if(!missing.length)return true;
 }
 return missing.reduce((s,x)=>s+area(x),0)<1e-5;
}
const center=t=>[0,1].map(i=>t.vs.reduce((s,x)=>s+x[i]/3,0));
const sha=b=>createHash('sha256').update(b).digest('hex');

export async function proveBirdparkRoadOwnership(root,log=console.info){
 const file=n=>new URL(n,root);
 const status=(reason,stats={})=>{log('Birdpark road owner:',reason,JSON.stringify(stats));return null;};
 if(!tiles.every(n=>existsSync(file('assets/'+n))))return status('NE or whole network missing; preserve both existing representations');
 const owned=file('data/road-detail.osm.odbl.json.gz'),cov=file('data/road-mesh-coverage.json');
 if(!existsSync(owned)||!existsSync(cov))return status('Pinned source/coverage missing');
 try{
  const fallback=JSON.parse(gunzipSync(readFileSync(file('data/gampo-corridor-osm.odbl.json.gz'))));
  const main=JSON.parse(gunzipSync(readFileSync(owned))),coverage=JSON.parse(readFileSync(cov,'utf8'));
  if(!main.pbf_sha256||main.pbf_sha256!==coverage.pbf_sha256)return status('No matching pinned source to coverage');
  const route=fallback.links.find(x=>x.id===1200047854&&x.classification==='surface'&&x.national4);
  const verified=main.ways.find(([id])=>id===route?.id);
  const poses=coverage.ways.find(([id])=>id===route?.id)?.[1];
  if(!route||!verified||!poses?.length||!poses.every(([kind,count])=>kind==='surface'&&count>0))return status('Target way has no matching surface provenance');
  const tags=verified[1];
  if(tags.highway!=='primary'||(tags.bridge&&!['no','false','0'].includes(tags.bridge))||
     (tags.tunnel&&!['no','false','0'].includes(tags.tunnel))||(Number(tags.layer)||0)!==0)return status('Verified way is not ordinary surface');
  // Other source corridor ways must not enter the candidate window. If a
  // future snapshot changes nearby ownership, the old asset remains intact.
  const same=segments(route.points),current=verified[2].flatMap(segments);
  const near=same.filter(([a,b])=>overlaps(join(a,b),rect));
  if(!near.length||near.some(([a,b])=>[a,b,[(a[0]+b[0])/2,(a[1]+b[1])/2]].some(p=>inside(p,rect)&&!nearLine(current,p,1.25))))
    return status('Current way centreline diverges from referenced strip');
  if(fallback.links.some(o=>o.id!==route.id&&segments(o.points).some(([a,b])=>overlaps(around(join(a,b),9),rect))))
    return status('Localized candidate is not exclusive to one original route');
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const load=async n=>{
   const blob=readFileSync(file('assets/'+n));
   const {scene}=await loader.parseAsync(Uint8Array.from(blob).buffer,'');
   scene.updateMatrixWorld(true);return {scene,sha:sha(blob)};
  };
  const [old,actual]=await Promise.all([load(names.route),load(names.owner)]);
  const mesh=old.scene.getObjectByName(names.mesh);
  if(!mesh?.geometry?.index||mesh.isInstancedMesh)return status('Source primitive structure changed');
  const owners=[];
  actual.scene.traverse(o=>{
    if(o.isMesh&&/^Surface_Public_Asphalt_/.test(o.name))
      owners.push(...triangles(o,rect).filter(t=>t.area>1e-5&&nearLine(near,center(t),11)));
  });
  if(owners.length<12)return status('No verified physical NE pavement in candidate');
  const overlay=triangles(mesh,rect).filter(t=>t.vs.every(p=>inside(p,rect)&&nearLine(near,p,4.2*1.28+.10)));
  const top=overlay.filter(t=>t.area>1e-6);
  if(top.length<10)return status('No localized whole source triangle subset');
  const matches=[];
  for(const t of top){
   const xy=center(t),under=owners.filter(o=>inTriangle(o,xy));
   if(!under.length)continue;
   const gap=height(t,xy)-Math.max(...under.map(o=>height(o,xy)));
   if(Math.abs(gap)<.45||Math.abs(gap)>12)continue; // genuine grade-separated duplicate, on either side
   if(fullyCovered(t.vs,owners.filter(o=>overlaps(t.bb,o.bb))))matches.push({t,gap});
  }
  const upward=matches.filter(({gap})=>gap>0),downward=matches.filter(({gap})=>gap<0);
  // Mixed height ordering indicates crossing or conflicting ownership.
  const coherent=upward.length>downward.length?upward:downward;
  const good=coherent.map(({t})=>t);
  const areaFraction=good.reduce((n,t)=>n+t.area,0)/top.reduce((n,t)=>n+t.area,0);
  // Keep unchanged where proof covers only isolated fragments/small pieces.
  const stats={ownerTriangles:owners.length,sourceTop:top.length,verifiedTop:good.length,areaFraction,coherentClass:upward.length>downward.length?'route-higher':'route-lower',sourceSHA256:old.sha,ownerSHA256:actual.sha};
  if(good.length<Math.max(10,Math.ceil(top.length*.8))||areaFraction<.8)return status('NE coverage or vertical independence did not reach localized threshold',stats);
  // Do not remove the shell bottom or rims unless the very same projection
  // is supported by already selected top faces (not merely the road box).
  const removal=new Set(good.map(t=>t.index));
  for(const t of overlay)if(t.area< -1e-6&&fullyCovered(t.vs,good))removal.add(t.index);
  for(const t of overlay)if(Math.abs(t.area)<=1e-6&&t.vs.every(p=>good.some(o=>inTriangle(o,p)))){
   const threeEdgeMids=t.vs.map((a,i)=>a.slice(0,2).map((v,j)=>(v+t.vs[(i+1)%3][j])/2));
   if(threeEdgeMids.every(p=>good.some(o=>inTriangle(o,p))))removal.add(t.index);
  }
  // A closed duplicate should be removed as a shell, not leave its unhidden
  // bottom / rim flickering. Fail closed if the isolated region disagrees.
  if(removal.size<good.length*2.5)return status('Whole duplicate shell did not match verified support',stats);
  const proof={...names,ownerSHA256:actual.sha,sourceSHA256:old.sha,
    positionCount:mesh.geometry.getAttribute('position').count,
    indexCount:mesh.geometry.index.count, removeTriangles:[...removal].sort((a,b)=>a-b)};
  log('Birdpark road owner: exact conditional localized repair',JSON.stringify({...stats,removedTriangles:proof.removeTriangles.length}));
  return proof;
 }catch(e){return status('Unverified source, preserve road', {reason:String(e)});}
}

if(process.argv[1]&&fileURLToPath(import.meta.url)===resolve(process.argv[1])){
 const root=process.argv[2]?new URL('file://'+resolve(process.argv[2])+'/'):new URL('../',import.meta.url);
 const r=await proveBirdparkRoadOwnership(root,(...x)=>console.error(...x));
 console.log(JSON.stringify(r,null,2));
}
