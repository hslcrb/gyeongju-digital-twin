import {readFile,writeFile} from 'node:fs/promises';
import {Vector3,Matrix3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [, ,src,dest]=process.argv,raw=await readFile(src);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
scene.updateMatrixWorld(true);
const out={};
for(const match of ['Copernicus_DSM','수역_28419792']){
 scene.traverse(o=>{
  if(!o.isMesh||!o.name.includes(match))return;
  const g=o.geometry,p=g.attributes.position,tmp=new Vector3(),v=[],rgb=[],normals=[],f=[],vi=new Map();
  for(let i=0;i<p.count;i++){tmp.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);v.push([tmp.x*1000,-tmp.z*1000,tmp.y*1000]);}
  const C=g.attributes.color;for(let i=0;i<p.count;i++)rgb.push(C?[C.getX(i),C.getY(i),C.getZ(i)]:[.18,.24,.075]);
  const N=g.attributes.normal,NM=new Matrix3().getNormalMatrix(o.matrixWorld);for(let i=0;i<p.count;i++){if(!N){normals.push([0,0,1]);continue;}tmp.fromBufferAttribute(N,i).applyNormalMatrix(NM);normals.push([tmp.x,-tmp.z,tmp.y]);}
  const indices=g.index?.array??Int32Array.from({length:p.count},(_,i)=>i);
  for(let k=0;k<indices.length;k+=3){
   const ii=[indices[k],indices[k+1],indices[k+2]],q=ii.map(i=>v[i]);
   if(q.every(a=>a[0]<5810)||q.every(a=>a[0]>6250)||q.every(a=>a[1]<1590)||q.every(a=>a[1]>1960))continue;
   f.push(ii.map(i=>{if(!vi.has(i))vi.set(i,vi.size);return vi.get(i);}));
  }
  out[o.name]={v:[...vi.keys()].map(i=>v[i]), rgb:[...vi.keys()].map(i=>rgb[i]), normals:[...vi.keys()].map(i=>normals[i]),f};
 });
}
await writeFile(dest,JSON.stringify(out));
console.log(Object.entries(out).map(([k,v])=>[k,v.v.length,v.f.length]));
