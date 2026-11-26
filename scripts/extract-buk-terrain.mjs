import {readFile,writeFile} from 'node:fs/promises';
import {Vector3,Matrix3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [, ,src,dest]=process.argv,raw=await readFile(src);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
scene.updateMatrixWorld(true);
const out={};
for(const match of ['Copernicus_DSM','수역_361265541','Terrain','DSM','아스팔트','보행로','tertiary','footway','terrainland','terrain_land','land','Surface_Public']){
 scene.traverse(o=>{
  if(!o.isMesh||!o.name.includes(match))return;
  const g=o.geometry,p=g.attributes.position,tmp=new Vector3(),v=[],f=[],vi=new Map();
  for(let i=0;i<p.count;i++){tmp.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);v.push([tmp.x*1000,-tmp.z*1000,tmp.y*1000]);}
  const indices=g.index?.array??Int32Array.from({length:p.count},(_,i)=>i);
  for(let k=0;k<indices.length;k+=3){
   const ii=[indices[k],indices[k+1],indices[k+2]],q=ii.map(i=>v[i]);
   if(q.every(a=>a[0]<2570)||q.every(a=>a[0]>2860)||q.every(a=>a[1]<965)||q.every(a=>a[1]>1190))continue;
   f.push(ii.map(i=>{if(!vi.has(i))vi.set(i,vi.size);return vi.get(i);}));
  }
  const n=g.getAttribute('normal'),nm=new Matrix3().getNormalMatrix(o.matrixWorld);const normals=[...vi.keys()].map(i=>{if(!n)return [0,0,1];tmp.fromBufferAttribute(n,i).applyNormalMatrix(nm);return [tmp.x,-tmp.z,tmp.y]});
  const c=g.getAttribute('color'); const rgb=[...vi.keys()].map(i=>c?[c.getX(i),c.getY(i),c.getZ(i)]:[.035,.145,.20]);
  out[o.name]={v:[...vi.keys()].map(i=>v[i]), f,rgb,normals};
 });
}
await writeFile(dest,JSON.stringify(out));
console.log(Object.entries(out).map(([k,v])=>[k,v.v.length,v.f.length]));
