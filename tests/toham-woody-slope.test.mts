import {glbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import {Mesh, type Object3DEventMap, Object3D} from 'three';
import test from 'node:test';
import a from 'node:assert/strict';
import fs from 'node:fs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Matrix4,Raycaster} from 'three';
const bytes=fs.readFileSync('assets/toham-woody-slope.glb');
const j=glbFixture(bytes);
const D=parseFixture<typeof import('../data/toham-woody-slope.odbl.json')>(fs.readFileSync('data/toham-woody-slope.odbl.json','utf8'));
const F=parseFixture<typeof import('../src/toham-woody-forest-footprints.json')>(fs.readFileSync('src/toham-woody-forest-footprints.json','utf8'));
const M=parseFixture<typeof import('../src/toham-woody-places.json')>(fs.readFileSync('src/toham-woody-places.json','utf8'));
const dsm=process.env.TOHAM_DSM??'assets/gyeongju.glb';
async function load(b: NonSharedBuffer){
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 scene.updateMatrixWorld(true);return scene;
}
const model=await load(bytes),pairs=new Map(),meta=new Map();
const rg=/^TohamCover(Near|Far)_((?:single_)?([0-3])_.*)$/;
for(const n of j.nodes){const m=n.name?.match(rg);if(!m)continue;if(!meta.has(m[2]))meta.set(m[2],{});meta.get(m[2])[m[1]]=n}
model.traverse(o=>{if((o instanceof Mesh)){const m=o.name.match(rg);if(!m)return;if(!pairs.has(m[2]))pairs.set(m[2],{k:Number(m[3])});pairs.get(m[2])[m[1]]=o;}});
function bd(l:number[][],x: number,y: number,closed=false){
 let z=Infinity;for(let i=0;i<l.length-(closed?0:1);i++){
  const [a,b]=l[i],[u,v]=l[(i+1)%l.length],k=u-a,d=v-b,s=Math.max(0,Math.min(1,((x-a)*k+(y-b)*d)/(k*k+d*d)));
  z=Math.min(z,Math.hypot(x-a-s*k,y-b-s*d));
 }return z;
}
function ring(P:number[][],x: number,y: number){
 let hit=false;
 for(let i=0,k=P.length-1;i<P.length;k=i++){
  const [a,b]=P[i],[u,v]=P[k];
  if((b>y)!==(v>y)&&x<(u-a)*(y-b)/(v-b)+a)hit=!hit;
 }return hit;
}
test('mesh-only edit, no surface, signage, inferred trails or baked photo',()=>{
 a.ok(bytes.length<1_300_000);
 a.ok(j.extensionsRequired?.includes('EXT_meshopt_compression')&&j.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 a.ok(!j.images?.length&&!j.textures?.length&&!j.animations?.length);
 model.traverse(o=>{if((o instanceof Mesh))a.match(o.name,rg)});
 a.equal(M.length,2);a.match(M[0].detail,/2023년/);
 a.equal(D.sourcePaths.length,3);
});
test('actual shape tiers have the identical transform, plant and grass roots',()=>{
 a.ok(pairs.size>38&&pairs.size<74,String(pairs.size));a.equal(pairs.size,meta.size);
 const counts=[0,0,0,0];
 for(const [id,{k,Near:n,Far:f}]of pairs){
  a.ok(n&&f&&n.matrixWorld.equals(f.matrixWorld),id);
  a.deepEqual(meta.get(id).Near.extensions?.EXT_mesh_gpu_instancing,meta.get(id).Far.extensions?.EXT_mesh_gpu_instancing);
  const count=n.count??1;counts[k]+=count;a.equal(f.count??1,count);a.ok(n.geometry.index.count>f.geometry.index.count*1.70,id);
  n.geometry.computeBoundingBox();f.geometry.computeBoundingBox();
  a.ok(Math.abs(n.geometry.boundingBox.max.y-f.geometry.boundingBox.max.y)<.00010,id);
 }
 a.ok(counts[0]>=10&&counts[1]>=17&&counts[2]>=4);
 a.ok(counts[3]>2000&&counts[3]<2800);
 a.equal(counts.slice(0,3).reduce((a,b)=>a+b,0),F.length);
 console.log('LOD pairs=',pairs.size,'plant roots by class=',counts);
});
test('authored root and planted canopy stay inside local dry area, untouched mapped trail',async()=>{
 const g=await load(fs.readFileSync(dsm)),terrain: Object3D<Object3DEventMap>[]=[];
 g.traverse(o=>{if((o instanceof Mesh)&&o.name.includes('Copernicus_DSM'))terrain.push(o)});
 a.equal(terrain.length,1);
 const down=new Vector3(0,-1,0),W=new Vector3(),T=new Vector3(),mat=new Matrix4(),m0=new Matrix4();
 let min=Infinity,minMask=Infinity,err=0,samples=0,gc=0;
 for(const {k,Near:n} of pairs.values())for(let i=0;i<(n.count??1);i++){
  if(n.isInstancedMesh){n.getMatrixAt(i,mat);m0.multiplyMatrices(n.matrixWorld,mat);}else m0.copy(n.matrixWorld);
  W.setFromMatrixPosition(m0);const x=W.x*1e3,y=-W.z*1e3;
  a.ok(ring(D.patch.outer,x,y));
  const guard=Math.min(...D.sourcePaths.map(l=>bd(l.coords,x,y)-l.buffer));
  if(k<3){
   const p=n.geometry.attributes.position;let r=0;
   for(let q=0;q<p.count;q++){T.fromBufferAttribute(p,q).applyMatrix4(m0);r=Math.max(r,Math.hypot(W.x-T.x,W.z-T.z)*1e3);}
   min=Math.min(min,guard-r);
   a.ok(bd(D.patch.outer,x,y,true)-r>.08);
  }else if(gc++%13)continue;
  const ray=new Raycaster(new Vector3(W.x,1.4,W.z),down),h=ray.intersectObjects(terrain,false)[0];a.ok(h);
  err=Math.max(err,Math.abs((h.point.y-W.y)*1e3-.022));samples++;
 }
 for(const p of F){
  a.equal(p.outer.length,12);a.equal(p.holes.length,0);
  for(const [x,y] of p.outer)minMask=Math.min(minMask,...D.sourcePaths.map(l=>bd(l.coords,x,y)-l.buffer));
 }
 a.ok(err<.003,String(err));a.ok(samples>190,String(samples));a.ok(min>.40,String(min));a.ok(minMask>.29,String(minMask));
 console.log('paired terrain contacts=',samples,'max error m=',err,'min clearance beyond trail guards=',min,'mask clearance=',minMask);
});
