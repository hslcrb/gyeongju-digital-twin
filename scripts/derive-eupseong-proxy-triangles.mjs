/** Exact triangle ownership for the released, immutable city-detail mesh.
    Derives masks; this tool never modifies/suppresses the input mesh. */
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const [, , cityGLB, candidatesJSON, output]=process.argv;
const owned=[1136622202], centerM=[236,1694], cut=[229.8,1683.5,242.6,1702.6];
const candidates=JSON.parse(await readFile(candidatesJSON,'utf8'));
const city=await readFile(cityGLB);
const sha256=createHash('sha256').update(city).digest('hex');
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(city.buffer.slice(city.byteOffset,city.byteOffset+city.byteLength),'');
scene.updateMatrixWorld(true);
const edges=vs=>vs.map((p,i)=>[p,vs[(i+1)%vs.length]]);
const inside=(q,vs)=>edges(vs).reduce((s,[[a,b],[c,d]])=>s^((b>q[1])!==(d>q[1])&&q[0]<(c-a)*(q[1]-b)/(d-b)+a),0)===1;
const center=t=>t.reduce((s,q)=>[s[0]+q[0]/3,s[1]+q[1]/3],[0,0]);
// The locked asset packs the coordinates with exponential Meshopt mantissa.
// Use conservative 15cm XY / 2cm vertical caps and the exact source Z formulas
// to separate shared walls, not guessed rectangle/centroid hits.
const posEps=.15, zEps=.020;
const xyNear=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])<=posEps;
const zNear=(a,b)=>Math.abs(a[2]-b)<=zEps;
const selected=Object.fromEntries(owned.map(i=>[i,{}]));
const neighbors=new Set();
const ambiguous=[], bboxHits=[], bboxPartial=[];
const insideCut=([x,y])=>x>=cut[0]&&x<=cut[2]&&y>=cut[1]&&y<=cut[3];
function overlapsCut(q){
 let poly=q;
 for(const [axis,bound,sg] of [[0,cut[0],1],[0,cut[2],-1],[1,cut[1],1],[1,cut[3],-1]]){
  const next=[];
  for(const [a,b] of edges(poly)){
   const aa=(a[axis]-bound)*sg>=0,bb=(b[axis]-bound)*sg>=0;
   if(aa)next.push(a);
   if(aa!==bb){const t=(bound-a[axis])/(b[axis]-a[axis]);next.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])]);}
  }
  poly=next;if(!poly.length)return false;
 }
 return poly.length>0;
}
const stats={};
scene.traverse(o=>{
 if(!o.isMesh)return;
 const m=/^(building-facades|flat-roofs|mapped-or-inferred-pitch)(.*)$/.exec(o.name);if(!m)return;
 const g=o.geometry,a=g.getAttribute('position'),ix=g.index;
 assert.ok(ix, 'current baseline city-detail proxy geometry is indexed');
 const v=new Vector3(),pts=[];
 for(let i=0;i<a.count;i++){
  v.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);pts.push([v.x*1000,-v.z*1000,v.y*1000]);
 }
 stats[o.name]={triangleCount:ix.count/3,vertexCount:a.count};
 for(let k=0;k<ix.count;k+=3){
  const q=[pts[ix.getX(k)],pts[ix.getX(k+1)],pts[ix.getX(k+2)]];
  const mid=center(q);
  if(Math.hypot(mid[0]-centerM[0],mid[1]-centerM[1])>85)continue;
  const plausible=candidates.filter(c=>{
   if(m[1]==='building-facades'){
    if(c.facade!==m[2])return false;
    return edges(c.wallBase).some(([a,b])=>{
     const at=(v,p)=>xyNear(v,p)&&(zNear(v,p[2])||zNear(v,c.roofZ));
     return q.some(v=>at(v,a))&&q.some(v=>at(v,b))&&q.every(v=>at(v,a)||at(v,b))
      &&q.some(v=>zNear(v,c.roofZ))&&q.some(v=>!zNear(v,c.roofZ));
    });
   }
   if(c.roof!==m[2]||m[1]==='mapped-or-inferred-pitch')return false;
   return inside(mid,c.ring)&&q.every(v=>zNear(v,c.roofZ)&&c.ring.some(p=>xyNear(v,p)));
  });
  if(overlapsCut(q)){bboxHits.push([o.name,k/3,plausible.map(c=>c.way)]);if(!q.every(insideCut))bboxPartial.push([o.name,k/3]);}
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
const check={};
for(const id of owned){
 const li=selected[id];
 const expected=candidates.find(p=>p.way===id).ring.length;
 const a=Object.entries(li).filter(([m])=>m.startsWith('building-facades')).flatMap(([,indices])=>indices);
 const b=Object.entries(li).filter(([m])=>m.startsWith('flat-roofs')).flatMap(([,indices])=>indices);
 assert.equal(a.length,2*expected,`owner ${id}: two triangles per wall edge`);
 assert.equal(b.length,expected-2,`owner ${id}: proven triangulated flat roof`);
 check[id]={sourceVertices:expected,wallTriangles:a.length,roofTriangles:b.length};
}
const merged={};for(const row of Object.values(selected))for(const [mesh,indices] of Object.entries(row))(merged[mesh]??=[]).push(...indices);
for(const [mesh,ix] of Object.entries(merged)){
 assert.equal(new Set(ix).size,ix.length);ix.sort((a,b)=>a-b);
 assert.ok(ix.every(k=>k>=0&&k<stats[mesh].triangleCount));
}
function indexHash(index,omit=new Set()){
 const b=Buffer.alloc((index.count-omit.size*3)*4);let j=0;
 for(let i=0;i<index.count;i++){
  if(omit.has(Math.floor(i/3)))continue;
  b.writeUInt32LE(index.getX(i),j*4);j++;
 }
 return createHash('sha256').update(b).digest('hex');
}
assert.deepEqual(bboxPartial,[],'no other geometry may straddle the mask');
assert.ok(bboxHits.length>0&&bboxHits.every(row=>row[2].length===1&&row[2][0]===owned[0]));
assert.equal(bboxHits.length,Object.values(merged).reduce((n,row)=>n+row.length,0),'all and only owned faces are covered');
const counts=Object.fromEntries(Object.entries(merged).map(([k,drop])=>{
 const index=scene.getObjectByName(k).geometry.index;
 return [k,{...stats[k],originalIndexSha256LE:indexHash(index),
                       retainedIndexSha256LE:indexHash(index,new Set(drop))}];
}));
await writeFile(output,JSON.stringify({algorithm:'material seed + all three recorded XY(Z) vertices + owner elevation disambiguation + counts',positionToleranceMetres:posEps,heightToleranceMetres:zEps,cityDetailSha256:sha256,sequenceBasis:'Three.js GLTFLoader resolved index, 0-based triangle ordinal = index array offset / 3',modelBasename:'city-detail.glb',check,validatedIsolatedCutKm:[cut[0]/1000,-cut[3]/1000,cut[2]/1000,-cut[1]/1000],bboxHits,bboxPartial,neighborSourcesObservedButUnchanged:[...neighbors].sort((a,b)=>a-b),ownerTriangles:selected,meshCounts:counts,trianglesByMesh:merged},null,2)+'\n');
console.log(JSON.stringify({check,counts,total:Object.values(merged).reduce((n,row)=>n+row.length,0)},null,2));
