/** Public hall's isolated gabled owner. Defer to the generic fallback if ambiguous. */
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const hash=b=>createHash('sha256').update(b).digest('hex');
function hashIndex(i,skip=new Set()){
 const b=Buffer.alloc((i.count-skip.size*3)*4);let j=0;
 for(let k=0;k<i.count;k++)if(!skip.has(Math.floor(k/3)))b.writeUInt32LE(i.getX(k),4*j++);
 return hash(b);
}
export async function deriveHyanggyoCurrentProxy(city,claimed=[],warn=()=>{}){
 try{
  const d=JSON.parse(await readFile(new URL('../data/hyanggyo-proxy-source.json',import.meta.url)));
  const cityDetailSha256=hash(city);
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const {scene}=await loader.parseAsync(Uint8Array.from(city).buffer,'');scene.updateMatrixWorld(true);
  const owner=d.candidates.find(c=>c.way===d.owner);assert.equal(owner.walls.length,5);assert.equal(owner.pitch.length,4);
  const trianglesByMesh={},meshCounts={};const check={sourceVertices:5,wallTriangles:0,roofTriangles:0};
  const near=(x,y)=>Math.hypot(x[0]-y[0],x[1]-y[1])<.15&&Math.abs(x[2]-y[2])<.025;
  const matches=(cat,q,c)=>{
   if(cat[1]==='building-facades'){
    if(c.facade!==cat[2])return false;
    return c.walls.some((a,j)=>{
     const b=c.walls[(j+1)%c.walls.length];const A=[...a.slice(0,2),c.roofZ],B=[...b.slice(0,2),c.roofZ];
     return q.every(p=>[a,b,A,B].some(t=>near(p,t)))&&q.some(p=>near(p,a)||near(p,b))&&q.some(p=>near(p,A)||near(p,B));
    });
   }
   if(c.roof!==cat[2])return false;
   return c.pitch.some(f=>q.every(p=>f.some(t=>near(p,t))));
  };
  scene.traverse(o=>{
   if(!o.isMesh)return;
   const scope=/^(building-facades|mapped-or-inferred-pitch)(.*)$/.exec(o.name);
   if(!scope)return;
   const pos=o.geometry.attributes.position,index=o.geometry.index;assert.ok(index);
   const pts=Array.from({length:pos.count},(_,k)=>{const v=new Vector3().fromBufferAttribute(pos,k).applyMatrix4(o.matrixWorld);return [v.x*1000,-v.z*1000,v.y*1000];});
   const found=[];
   for(let i=0;i<index.count;i+=3){
    const q=[pts[index.getX(i)],pts[index.getX(i+1)],pts[index.getX(i+2)]];
    if(!q.some(p=>Math.hypot(p[0]-d.focus[0],p[1]-d.focus[1])<27))continue;
    if(!matches(scope,q,owner))continue;
    assert.deepEqual(d.candidates.filter(c=>matches(scope,q,c)).map(c=>c.way),[d.owner]);
    found.push(i/3);
   }
   if(found.length){
    trianglesByMesh[o.name]=found;
    meshCounts[o.name]={triangleCount:index.count/3,vertexCount:pos.count,originalIndexSha256LE:hashIndex(index),retainedIndexSha256LE:hashIndex(index,new Set(found))};
    check[scope[1]==='building-facades'?'wallTriangles':'roofTriangles']+=found.length;
   }
  });
  assert.equal(check.wallTriangles,10);assert.equal(check.roofTriangles,6);
  for(const m of claimed){
    if(!m)continue;
    assert.equal(m.cityDetailSha256,cityDetailSha256);
    for(const [key,value] of Object.entries(trianglesByMesh)){
     const set=new Set(value);assert.ok(!(m.trianglesByMesh[key]??[]).some(i=>set.has(i)));
    }
  }
  return {cityDetailSha256,trianglesByMesh,meshCounts,check:{[d.owner]:check}};
 }catch(error){warn('Daeseongjeon exact source owner was not proven: '+(error?.message??error));return null;}
}
