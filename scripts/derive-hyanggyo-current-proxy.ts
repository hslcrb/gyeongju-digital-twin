/** Public hall's isolated gabled owner. Defer to the generic fallback if ambiguous. */
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {Vector3,type BufferAttribute} from 'three';
import {isMesh,message,type Point3,type Point2,type Logger,type OwnerSet,type MeshCounts} from './build-geometry-types.ts';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const hash=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
function hashIndex(i:BufferAttribute,skip=new Set<number>()){
 const b=Buffer.alloc((i.count-skip.size*3)*4);let j=0;
 for(let k=0;k<i.count;k++)if(!skip.has(Math.floor(k/3)))b.writeUInt32LE(i.getX(k),4*j++);
 return hash(b);
}
type Candidate={way:number;walls:Point3[];pitch:Point3[][];facade:string;roof:string;roofZ:number};
export async function deriveHyanggyoCurrentProxy(city:Buffer|undefined,claimed:OwnerSet=[],warn:Logger=()=>{}){
 try{
  if(!city)throw Error('missing packed city-detail bytes');
  const d=JSON.parse(await readFile(new URL('../data/hyanggyo-proxy-source.json',import.meta.url),'utf8')) as {candidates:Candidate[];owner:number;focus:Point2};
  const cityDetailSha256=hash(city);
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const {scene}=await loader.parseAsync(Uint8Array.from(city).buffer,'');scene.updateMatrixWorld(true);
  const owner=d.candidates.find(c=>c.way===d.owner);assert.ok(owner);assert.equal(owner.walls.length,5);assert.equal(owner.pitch.length,4);
  const trianglesByMesh:Record<string,number[]>={},meshCounts:Record<string,MeshCounts>={};const check={sourceVertices:5,wallTriangles:0,roofTriangles:0};
  const near=(x:Point3,y:Point3)=>Math.hypot(x[0]-y[0],x[1]-y[1])<.15&&Math.abs(x[2]-y[2])<.025;
  const matches=(cat:RegExpExecArray,q:Point3[],c:Candidate)=>{
   if(cat[1]==='building-facades'){
    if(c.facade!==cat[2])return false;
    return c.walls.some((a,j)=>{
     const b=c.walls[(j+1)%c.walls.length];const A:Point3=[a[0],a[1],c.roofZ],B:Point3=[b[0],b[1],c.roofZ];
     return q.every(p=>[a,b,A,B].some(t=>near(p,t)))&&q.some(p=>near(p,a)||near(p,b))&&q.some(p=>near(p,A)||near(p,B));
    });
   }
   if(c.roof!==cat[2])return false;
   return c.pitch.some(f=>q.every(p=>f.some(t=>near(p,t))));
  };
  scene.traverse(o=>{
   if(!isMesh(o))return;
   const scope=/^(building-facades|mapped-or-inferred-pitch)(.*)$/.exec(o.name);
   if(!scope)return;
   const pos=o.geometry.attributes.position,index=o.geometry.index;assert.ok(index);
   const pts=Array.from({length:pos.count},(_,k)=>{const v=new Vector3().fromBufferAttribute(pos,k).applyMatrix4(o.matrixWorld);return [v.x*1000,-v.z*1000,v.y*1000] as const;});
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
 }catch(error){warn('Daeseongjeon exact source owner was not proven: '+message(error));return null;}
}
