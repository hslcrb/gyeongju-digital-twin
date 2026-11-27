import assert from 'node:assert/strict';
import type {PackDocument} from './glb-pack-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Vector3} from 'three';
import {decode,subset,names,buildSampler,distances,seamRect,clamp,seamMesh,type SurfaceSample} from './bulguk-seam-geometry.mts';
import {patchBulgukSeam,baselineTempleSHA,baselineRegionalSHA} from './patch-bulguk-seam.mts';
const [f0,fr,f1,outReport,renderInput]=process.argv.slice(2);
const [b0,br,b1]=await Promise.all([f0,fr,f1].map(f=>readFile(f)));
const sha=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
assert.equal(sha(b0),baselineTempleSHA);assert.equal(sha(br),baselineRegionalSHA);
const mutate=Buffer.from(b0);mutate[mutate.length-1]^=1;
await assert.rejects(patchBulgukSeam(mutate,br),/Unchecked temple bytes/);
const broken=Buffer.from(br);broken[broken.length-1]^=1;
await assert.rejects(patchBulgukSeam(b0,broken),/Unchecked regional terrain/);
const origBIN=b0.subarray(28+b0.readUInt32LE(12));
const revisedBIN=b1.subarray(28+b1.readUInt32LE(12));
assert(origBIN.equals(revisedBIN.subarray(0,origBIN.length)),'all original packed buffers are byte-identical');
const [p0,pr,p1]=await Promise.all([b0,br,b1].map(decode));
const d0=p0.parser.json as PackDocument,d1=p1.parser.json as PackDocument,old=seamMesh(p0.scene.getObjectByName(names.temple)),fresh=seamMesh(p1.scene.getObjectByName(names.temple));
const tag=p0.parser.associations.get(old) as {meshes?:number;primitives?:number}|undefined;
assert(tag?.meshes!==undefined&&tag.primitives!==undefined);
assert.equal(tag.meshes,p1.parser.associations.get(fresh)?.meshes);
const m0=d0.meshes[tag.meshes].primitives[tag.primitives],m1=d1.meshes[tag.meshes].primitives[tag.primitives];
assert.equal(m0.indices,m1.indices);assert.equal(m0.material,m1.material);
assert.equal(m0.attributes.POSITION,m1.attributes.POSITION);
assert.notEqual(m0.attributes.NORMAL,m1.attributes.NORMAL);assert.notEqual(m0.attributes.COLOR_0,m1.attributes.COLOR_0);
const rec=structuredClone(d1);rec.meshes[tag.meshes].primitives[tag.primitives].attributes=m0.attributes;
rec.bufferViews=rec.bufferViews.slice(0,d0.bufferViews.length);rec.accessors=rec.accessors.slice(0,d0.accessors.length);rec.buffers=d0.buffers;
assert.deepEqual(rec,d0,'no node/mesh/material/index/asset/scene modification besides that single primitive');
assert.deepEqual(old.matrixWorld.elements,fresh.matrixWorld.elements);
assert(old.geometry.index&&fresh.geometry.index);
assert.deepEqual(old.geometry.index.array,fresh.geometry.index.array);
assert.deepEqual(old.geometry.attributes.position.array,fresh.geometry.attributes.position.array);
const c0=old.geometry.attributes.color,c1=fresh.geometry.attributes.color,n0=old.geometry.attributes.normal,n1=fresh.geometry.attributes.normal;
const U=old.geometry.attributes.position,v=new Vector3();
let changed=0,protectedRows=0,dMax=0,diffNormalOutside=0,deltaMax=0;
for(let i=0;i<U.count;i++){
 v.fromBufferAttribute(U,i).applyMatrix4(old.matrixWorld);
 const dep=Math.min(...distances(v.x,v.z));
 const colA=[c0.getX(i),c0.getY(i),c0.getZ(i),c0.getW(i)],colB=[c1.getX(i),c1.getY(i),c1.getZ(i),c1.getW(i)];
 const norA=[n0.getX(i),n0.getY(i),n0.getZ(i)],norB=[n1.getX(i),n1.getY(i),n1.getZ(i)];
 const cd=Math.hypot(...colA.map((q,k)=>q-colB[k])),nd=Math.hypot(...norA.map((q,k)=>q-norB[k]));
 assert.equal(colA[3],colB[3]); 
 if(dep>=9){assert.equal(cd,0);assert(nd<5e-8);diffNormalOutside=Math.max(diffNormalOutside,nd);protectedRows++}
 else{if(cd>1e-7||nd>5e-8){changed++;dMax=Math.max(dep,dMax)}deltaMax=Math.max(deltaMax,cd);assert(cd<.0056)}
}
assert(changed>4500&&protectedRows>30000&&dMax<=9);
const terrain0=subset(old),terrain1=subset(fresh),regional=subset(seamMesh(pr.scene.getObjectByName(names.region)));
const S0=buildSampler(terrain0),S1=buildSampler(terrain1),R=buildSampler(regional);
const [w,n,e,s]=seamRect,depths=[.05,.25,1.,3.,6.,8.6,12.];
const sizes:Record<number,Record<string,StatsRow>>={};
type StatsRow={angleOld:ReturnType<typeof stats>;angleNew:ReturnType<typeof stats>;colorOld:ReturnType<typeof stats>;colorNew:ReturnType<typeof stats>;heightUnchangedM:ReturnType<typeof stats>};
const p03=(x:number)=>Math.round(x*1e6)/1e6;
function stats(A:number[]){const a=A.slice().sort((u,v)=>u-v);return {median:p03(a[Math.floor(a.length/2)]),p95:p03(a[Math.floor(.95*a.length)]),max:p03(a.at(-1)!)}}
for(const depth of depths){
 const rows:Record<string,StatsRow>={};
 const transects:[string,(t:number)=>[number,number]][]=[['West',t=>[w+depth/1000,n+(s-n)*t]],['East',t=>[e-depth/1000,n+(s-n)*t]],['North',t=>[w+(e-w)*t,n+depth/1000]],['South',t=>[w+(e-w)*t,s-depth/1000]]];
 for(const [side,sample] of transects){
  const ang0=[],ang1=[],col0=[],col1=[],heights=[];
  for(let i=0;i<=80;i++){
   const [x,z]=sample(.024+.952*i/80),A=S0(x,z),B=S1(x,z),C=R(x,z);assert(A&&B&&C);
   assert.equal(A.y,B.y);
   const norm=(A:SurfaceSample,C:SurfaceSample)=>Math.acos(clamp(A.n.reduce((u,a,j)=>u+a*C.n[j],0),-1,1))*180/Math.PI;
   const cc=(A:SurfaceSample,C:SurfaceSample)=>Math.hypot(...A.c.map((u,j)=>u-C.c[j]));
   ang0.push(norm(A,C));ang1.push(norm(B,C));col0.push(cc(A,C));col1.push(cc(B,C));heights.push(Math.abs(A.y-C.y)*1000);
  }
  rows[side]={angleOld:stats(ang0),angleNew:stats(ang1),colorOld:stats(col0),colorNew:stats(col1),heightUnchangedM:stats(heights)};
  if(depth<=.25){
   assert(rows[side].angleNew.max<.38,JSON.stringify({side,depth:depth,record:rows[side]}));
   assert(rows[side].angleNew.median<.09);
   assert(rows[side].colorNew.max<.0035);
  }
 }
 sizes[depth]=rows;
}
const report={originalTempleSHA:sha(b0),regionalSHA:sha(br),candidateSHA:sha(b1),addedBytes:b1.length-b0.length,
   targetVertices:U.count,changedWithinNineM:changed,protectedRows,maxActualBandM:dMax,deltaLinearRGBMax:deltaMax,representationalNormChangeOutsideMax:diffNormalOutside,
   originalPackedDataPreserved:true,positionAndTopologyIdentical:true,samplesPerDepthSide:81,size:sizes};
if(outReport)await writeFile(outReport,JSON.stringify(report,null,2)+'\n');
if(renderInput)await writeFile(renderInput,JSON.stringify({old:terrain0,new:terrain1,rg:regional,rect:seamRect,report}));
console.log(report);
