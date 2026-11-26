import {readFile,writeFile} from 'node:fs/promises';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [, ,src,dest]=process.argv,raw=await readFile(src);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
scene.updateMatrixWorld(true);
const out={};
for(const match of ['terrain','mapped-tomb-relief','mapped-green','streets','mapped-trees']){
 scene.traverse(o=>{
  if(!o.isMesh||!o.name.startsWith(match))return;
  const g=o.geometry,p=g.attributes.position,tmp=new Vector3(),v=[],f=[],vi=new Map();
  for(let i=0;i<p.count;i++){tmp.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);v.push([tmp.x*1000,-tmp.z*1000,tmp.y*1000]);}
  const indices=g.index?.array??Int32Array.from({length:p.count},(_,i)=>i);
  for(let k=0;k<indices.length;k+=3){
   const ii=[indices[k],indices[k+1],indices[k+2]],q=ii.map(i=>v[i]);
   if(q.every(a=>a[0]<-240)||q.every(a=>a[0]>240)||q.every(a=>a[1]<820)||q.every(a=>a[1]>1220))continue;
   f.push(ii.map(i=>{if(!vi.has(i))vi.set(i,vi.size);return vi.get(i);}));
  }
  out[o.name]={v:[...vi.keys()].map(i=>v[i]), f};
 });
}
await writeFile(dest,JSON.stringify(out));
console.log(Object.entries(out).map(([k,v])=>[k,v.v.length,v.f.length]));
