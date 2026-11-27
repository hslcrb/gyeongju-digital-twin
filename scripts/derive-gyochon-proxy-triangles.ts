/** Exact triangle ownership for the released, immutable city-detail mesh.
    Derives masks; this tool never modifies/suppresses the input mesh. */
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {Vector3,type BufferAttribute} from 'three';
import {isMesh,type Point2,type Point3} from './build-geometry-types.ts';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

import {pathToFileURL} from 'node:url';

type Candidate={way:number;wallBase:Point3[];ring:Point2[];facade:string;roof:string;roofZ:number};
type FacadeData={candidates:Candidate[];owners:number[];focuses:Point2[]};
export async function deriveExactFacadeProxy(city:Buffer,candidates:Candidate[],owned:number[],{focuses=[[481,-124]],radius=52}:{focuses?:readonly Point2[];radius?:number}={}){
  const sha256=createHash('sha256').update(city).digest('hex');
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(city).buffer,'');
  scene.updateMatrixWorld(true);
  const edges=<T>(vs:T[])=>vs.map((p,i)=>[p,vs[(i+1)%vs.length]] as const);
  const inside=(q:Point2,vs:Point2[])=>edges(vs).reduce((s,[[a,b],[c,d]])=>s^Number((b>q[1])!==(d>q[1])&&q[0]<(c-a)*(q[1]-b)/(d-b)+a),0)===1;
  const center=(t:Point3[])=>t.reduce<Point2>((s,q)=>[s[0]+q[0]/3,s[1]+q[1]/3],[0,0]);
  // The locked asset packs the coordinates with exponential Meshopt mantissa.
  // Use conservative 15cm XY / 2cm vertical caps and the exact source Z formulas
  // to separate shared walls, not guessed rectangle/centroid hits.
  const posEps=.15, zEps=.020;
  const xyNear=(a:Point2|Point3,b:Point2|Point3)=>Math.hypot(a[0]-b[0],a[1]-b[1])<=posEps;
  const zNear=(a:Point3,b:number)=>Math.abs(a[2]-b)<=zEps;
  const selected:Record<number,Record<string,number[]>>=Object.fromEntries(owned.map(i=>[i,{}]));
  const neighbors=new Set<number>();
  const ambiguous:[string,number,number[]][]=[];
  const stats:Record<string,{triangleCount:number;vertexCount:number}>={};
  scene.traverse(o=>{
   if(!isMesh(o))return;
   const m=/^(building-facades|flat-roofs|mapped-or-inferred-pitch)(.*)$/.exec(o.name);if(!m)return;
   const g=o.geometry,a=g.getAttribute('position'),ix=g.index;
   assert.ok(ix, 'current baseline city-detail proxy geometry is indexed');
   const v=new Vector3(),pts:Point3[]=[];
   for(let i=0;i<a.count;i++){
    v.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);pts.push([v.x*1000,-v.z*1000,v.y*1000]);
   }
   stats[o.name]={triangleCount:ix.count/3,vertexCount:a.count};
   for(let k=0;k<ix.count;k+=3){
    const q=[pts[ix.getX(k)],pts[ix.getX(k+1)],pts[ix.getX(k+2)]];
    const mid=center(q);
    if(focuses.every(f=>Math.hypot(mid[0]-f[0],mid[1]-f[1])>radius))continue;
    const plausible=candidates.filter(c=>{
     if(m[1]==='building-facades'){
      if(c.facade!==m[2])return false;
      return edges(c.wallBase).some(([a,b])=>{
       const at=(v:Point3,p:Point3)=>xyNear(v,p)&&(zNear(v,p[2])||zNear(v,c.roofZ));
       return q.some(v=>at(v,a))&&q.some(v=>at(v,b))&&q.every(v=>at(v,a)||at(v,b))
        &&q.some(v=>zNear(v,c.roofZ))&&q.some(v=>!zNear(v,c.roofZ));
      });
     }
     if(c.roof!==m[2]||m[1]==='mapped-or-inferred-pitch')return false;
     return inside(mid,c.ring)&&q.every(v=>zNear(v,c.roofZ)&&c.ring.some(p=>xyNear(v,p)));
    });
    const target=plausible.filter(p=>owned.includes(p.way));
    if(target.length&&plausible.length!==1){ambiguous.push([o.name,k/3,plausible.map(c=>c.way)]);continue;}
    if(target.length){
     const d=selected[target[0].way];
     (d[o.name]??=[]).push(k/3);
    } else if(plausible.length){
     neighbors.add(plausible[0].way);
    }
   }
  });
  assert.deepEqual(ambiguous,[],'never choose a triangle with multiple source owners');
  const check:Record<number,{sourceVertices:number;wallTriangles:number;roofTriangles:number}>={};
  for(const id of owned){
   const li=selected[id];
   const owner=candidates.find(p=>p.way===id);assert.ok(owner);const expected=owner.ring.length;
   const a=Object.entries(li).filter(([m])=>m.startsWith('building-facades')).flatMap(([,indices])=>indices);
   const b=Object.entries(li).filter(([m])=>m.startsWith('flat-roofs')).flatMap(([,indices])=>indices);
   assert.equal(a.length,2*expected,`owner ${id}: two triangles per wall edge`);
   assert.equal(b.length,expected-2,`owner ${id}: proven triangulated flat roof`);
   check[id]={sourceVertices:expected,wallTriangles:a.length,roofTriangles:b.length};
  }
  const merged:Record<string,number[]>={};for(const row of Object.values(selected))for(const [mesh,indices] of Object.entries(row))(merged[mesh]??=[]).push(...indices);
  for(const [mesh,ix] of Object.entries(merged)){
   assert.equal(new Set(ix).size,ix.length);ix.sort((a,b)=>a-b);
   assert.ok(ix.every(k=>k>=0&&k<stats[mesh].triangleCount));
  }
  function indexHash(index:BufferAttribute,omit=new Set<number>()){
   const b=Buffer.alloc((index.count-omit.size*3)*4);let j=0;
   for(let i=0;i<index.count;i++){
    if(omit.has(Math.floor(i/3)))continue;
    b.writeUInt32LE(index.getX(i),j*4);j++;
   }
   return createHash('sha256').update(b).digest('hex');
  }
  const counts=Object.fromEntries(Object.entries(merged).map(([k,drop])=>{
   const mesh=scene.getObjectByName(k);assert.ok(mesh&&isMesh(mesh));const index=mesh.geometry.index;assert.ok(index);
   return [k,{...stats[k],originalIndexSha256LE:indexHash(index),
                         retainedIndexSha256LE:indexHash(index,new Set(drop))}];
  }));
  return {algorithm:'material seed + all three recorded XY(Z) vertices + owner elevation disambiguation + counts',positionToleranceMetres:posEps,heightToleranceMetres:zEps,cityDetailSha256:sha256,sequenceBasis:'Three.js GLTFLoader resolved index, 0-based triangle ordinal = index array offset / 3',modelBasename:'city-detail.glb',check,neighborSourcesObservedButUnchanged:[...neighbors].sort((a,b)=>a-b),ownerTriangles:selected,meshCounts:counts,trianglesByMesh:merged};
}

export async function deriveGyochonCurrentProxy(city:Buffer){
  const data=JSON.parse(await readFile(new URL('../data/gyochon-proxy-source.json',import.meta.url),'utf8')) as FacadeData;
  return deriveExactFacadeProxy(city,data.candidates,data.owners);
}

export async function deriveBusCurrentProxy(city:Buffer){
  const data=JSON.parse(await readFile(new URL('../data/bus-terminal-proxy-source.json',import.meta.url),'utf8')) as FacadeData;
  return deriveExactFacadeProxy(city,data.candidates,data.owners,{focuses:data.focuses,radius:85});
}

export async function deriveEupseongCurrentProxy(city:Buffer){
  const data=JSON.parse(await readFile(new URL('../data/eupseong-proxy-source.json',import.meta.url),'utf8')) as FacadeData;
  return deriveExactFacadeProxy(city,data.candidates,data.owners,{focuses:data.focuses,radius:85});
}

if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
  const [, , cityGLB,candidatesJSON,output]=process.argv;
  const city=await readFile(cityGLB);
  const candidates=JSON.parse(await readFile(candidatesJSON,'utf8'));
  const ref=JSON.parse(await readFile(new URL('../data/gyochon-choi-exterior.json',import.meta.url),'utf8')) as {buildings:Record<string,{way:number}>};
  const owned=Object.values(ref.buildings).map(v=>v.way);
  const manifest=await deriveExactFacadeProxy(city,candidates,owned);
  await writeFile(output,JSON.stringify(manifest,null,2)+'\n');
  console.log(JSON.stringify({sha256:manifest.cityDetailSha256,counts:manifest.meshCounts,total:Object.values(manifest.trianglesByMesh).reduce((n,row)=>n+row.length,0)},null,2));
}
