import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {Mesh,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [file,fitfile,out]=process.argv.slice(2);
type XYZ=[number,number,number];
type HostFit={provenance:{roadSHA256:string};crossings:{id:number;strips:{xyz:XYZ}[][];hostAxis:number[]}[]};
const f=JSON.parse(await readFile(fitfile,'utf8')) as HostFit, b=await readFile(file);
assert.equal(createHash('sha256').update(b).digest('hex'),f.provenance.roadSHA256);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
scene.updateMatrixWorld(true);
const e=f.crossings.find(c=>c.id===539994237);
assert(e,'Expected pinned crossing 539994237');
const m=e.strips[3][12].xyz;
const r={center:m,axis:e.hostAxis,data:[] as {name:string;v:XYZ[];f:number[][]}[]};
scene.traverse(o=>{
 if(!(o instanceof Mesh)||!/^Surface_Public_/.test(o.name))return;
 const p=o.geometry.getAttribute('position'),idx=o.geometry.getIndex(),vv=new Map<number,XYZ>();const V:XYZ[]=[],F:number[][]=[],vec=new Vector3();
 const coords=(i: number)=>{if(!vv.has(i)){vec.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);
  vv.set(i,[vec.x*1000-m[0],-vec.z*1000-m[1],vec.y*1000-m[2]]);}return vv.get(i)!;};
 for(let i=0;i<(idx?.count??p.count);i+=3){
  const vs=Array.from({length:3},(_,j)=>coords(idx?.getX(i+j)??i+j));
  if(vs.every(v=>v[0]<-53)||vs.every(v=>v[0]>53)||vs.every(v=>v[1]<-56)||vs.every(v=>v[1]>56))continue;
  F.push([V.length,V.length+1,V.length+2]);V.push(...vs);
 }
 if(F.length)r.data.push({name:o.name,v:V,f:F});
});
assert(r.data.some(d=>/Asphalt/.test(d.name))&&r.data.some(d=>/Pavers/.test(d.name)));
await writeFile(out,JSON.stringify(r)+'\n');
console.log({center:r.center,meshes:r.data.map(n=>[n.name,n.f.length])});
