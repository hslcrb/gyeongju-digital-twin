import assert from 'node:assert/strict';
import {mkdtemp,writeFile,rm,readFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {inspectCampRoads,pavilionEnvelopes} from './najeong-camp-road-projection.mjs';

const read=async p=>JSON.parse(await readFile(p,'utf8'));
const P=await read(process.argv[2]??new URL('../data/najeong-camp-info-placement.json',import.meta.url));
const Roads=await read(process.argv[3]??new URL('../data/najeong-camp-kiosk-road-control.json',import.meta.url));
const grounds=process.argv[4]??new URL('../assets/najeong-campgrounds-city.glb',import.meta.url);
const R=P.registrationCorrection;
assert.deepEqual(R.appliedLocalMetres,[-.36,0]);assert.deepEqual(Rs(R.appliedLocalMetres,R.appliedEastNorthMetres,Math.cos(P.yaw),Math.sin(P.yaw)),true);
assert.equal(Roads.gitBlob,'c2b25b84cbbd39ed035c57f5cb33c2c5c96ac697');
const [E,N]=R.observedImageControlLocal,C=Math.cos(P.yaw),S=Math.sin(P.yaw),old={...P,anchorMeters:[E,N,P.anchorMeters[2]]};
function Rs([x,y],[dx,dy],C,S){return Math.abs(dx-C*x+S*y)<1e-7&&Math.abs(dy-S*x-C*y)<1e-7;}
const world=(x,y,h)=>[(E+C*x-S*y)/1e3,h/1e3,-(N+S*x+C*y)/1e3];
const fixture=(pts,name)=>{
 const flat=pts.flat(), f=Float32Array.from(flat), n=f.length/3;
 const raw=Buffer.from(f.buffer), json=Buffer.from(JSON.stringify({
  asset:{version:'2.0'},scene:0,scenes:[{nodes:[0]}],nodes:[{name,mesh:0}],meshes:[{primitives:[{attributes:{POSITION:0}}]}],
  accessors:[{bufferView:0,componentType:5126,count:n,type:'VEC3',min:[0,1,2].map(k=>Math.min(...pts.map(p=>p[k]))),max:[0,1,2].map(k=>Math.max(...pts.map(p=>p[k])))}],
  buffers:[{byteLength:raw.length}],bufferViews:[{buffer:0,byteLength:raw.length,target:34962}]}));
 const b=Buffer.concat([json,Buffer.alloc((4-json.length%4)%4,0x20)]);
 const out=Buffer.alloc(28+b.length+raw.length);
 out.writeUInt32LE(0x46546c67);out.writeUInt32LE(2,4);out.writeUInt32LE(out.length,8);out.writeUInt32LE(b.length,12);out.writeUInt32LE(0x4e4f534a,16);b.copy(out,20);
 out.writeUInt32LE(raw.length,20+b.length);out.writeUInt32LE(0x004e4942,24+b.length);raw.copy(out,28+b.length);return out;
};
const roadFiles=['gyeongju.glb','gampo-corridor.glb','road-detail.glb',...['central','northwest','northeast','southwest','southeast'].map(x=>'road-network-'+x+'.glb')];
const confirmed=Roads.indices.flatMap(t=>t.map(k=>world(...Roads.vertices[k])));
const dir=await mkdtemp(join(tmpdir(),'najeong-kiosk-triangles-'));
let pre,post,partial;
try {
 const far=fixture([[30,0,0],[31,0,0],[31,0,1]],Roads.mesh);
 await Promise.all(roadFiles.map(name=>writeFile(join(dir,name),name===Roads.asset?fixture(confirmed,Roads.mesh):far)));
 pre=await inspectCampRoads(dir,old);post=await inspectCampRoads(dir,P);
 assert.equal(pre.certified,false);assert.equal(pre.overlaps,5);assert.equal(pre.missing.length,0);
 assert.equal(post.certified,true);assert.equal(post.overlaps,0);assert.equal(post.missing.length,0);
 await rm(join(dir,Roads.asset));partial=await inspectCampRoads(dir,P);
 assert.equal(partial.certified,false);assert.deepEqual(partial.missing,[Roads.asset]);
} finally {await rm(dir,{recursive:true,force:true});}

const cross=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
function pointSegmentSquared(q,a,b){
 const dx=b[0]-a[0],dy=b[1]-a[1],v=dx*dx+dy*dy;
 const s=v?Math.max(0,Math.min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/v)):0;
 return (q[0]-a[0]-s*dx)**2+(q[1]-a[1]-s*dy)**2;
}
const edges=p=>p.map((v,i)=>[v,p[(i+1)%p.length]]);
const inside=(q,p)=>{const k=edges(p).map(([a,b])=>cross(a,b,q));return k.every(x=>x>=-1e-12)||k.every(x=>x<=1e-12);};
function gap(p,q){
 if(p.some(x=>inside(x,q))||q.some(x=>inside(x,p)))return 0;
 let d=Infinity;
 for(const [a,b] of edges(p))for(const [c,e] of edges(q)){
  if(cross(a,b,c)*cross(a,b,e)<0&&cross(c,e,a)*cross(c,e,b)<0)return 0;
  d=Math.min(d,pointSegmentSquared(a,c,e),pointSegmentSquared(b,c,e),pointSegmentSquared(c,a,b),pointSegmentSquared(e,a,b));
 }
 return Math.sqrt(d);
}
const samples=Object.values(pavilionEnvelopes(P));
const translate=p=>[p[0]-R.appliedLocalMetres[0],p[1]-R.appliedLocalMetres[1]];
const roadGap=Math.min(...Roads.indices.flatMap(t=>samples.map(p=>gap(t.map(k=>translate(Roads.vertices[k])),p))));
assert(roadGap>.07&&roadGap<.2,roadGap);
const [ne,nn]=P.anchorMeters, v=new Vector3();
const b=await readFile(grounds);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
scene.updateMatrixWorld(true);
let campgroundGap=Infinity,groundTriangles=0;
scene.traverse(o=>{
 if(!o.isMesh)return;
 const A=o.geometry.attributes.position,I=o.geometry.index;
 for(let j=0;j<(I?.count??A.count);j+=3){
   const t=[j,j+1,j+2].map(k=>{
    v.fromBufferAttribute(A,I?.getX(k)??k).applyMatrix4(o.matrixWorld);
    const x=v.x*1e3-ne,y=-v.z*1e3-nn;return [C*x+S*y,-S*x+C*y];
   });
   if(Math.abs(cross(...t))<1e-10)continue;
   for(const p of samples)campgroundGap=Math.min(campgroundGap,gap(t,p));
   groundTriangles++;
 }
});
assert(groundTriangles>8000&&campgroundGap>.3,JSON.stringify({groundTriangles,campgroundGap}));
console.log(JSON.stringify({replayedRoadTriangleIndices:Roads.triangleIndices,originalIntersectionPairs:pre.overlaps,
 registeredIntersectionPairs:post.overlaps,missingExactTileClosesGate:!partial.certified,
 minimumReferenceRoadProjectionGapM:roadGap,campgroundGroundTriangles:groundTriangles,minimumCampgroundProjectionGapM:campgroundGap,
 offsetLocalMetres:R.appliedLocalMetres}));
