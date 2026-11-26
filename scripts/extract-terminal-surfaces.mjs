import {readFile,writeFile} from 'node:fs/promises';
import {Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [src,out]=process.argv.slice(2), raw=await readFile(src);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
scene.updateMatrixWorld(true);
const o={},tmp=new Vector3();
const ax=-850,bx=-717,ay=740,by=890;
scene.traverse(n=>{
 if(!n.isMesh)return;
 const box=new Box3().setFromObject(n);
 if(box.max.x*1000<ax||box.min.x*1000>bx||-box.min.z*1000<ay||-box.max.z*1000>by)return;
 const g=n.geometry,p=g.attributes.position,c=g.attributes.color;
 const v=Array.from({length:p.count},(_,i)=>{tmp.fromBufferAttribute(p,i).applyMatrix4(n.matrixWorld);return [tmp.x*1000,-tmp.z*1000,tmp.y*1000]});
 const indices=g.index?.array??Int32Array.from({length:p.count},(_,i)=>i);
 const f=[],map=new Map();
 for(let i=0;i<indices.length;i+=3){
  const q=[indices[i],indices[i+1],indices[i+2]],z=q.map(t=>v[t]);
  if(z.every(t=>t[0]<ax)||z.every(t=>t[0]>bx)||z.every(t=>t[1]<ay)||z.every(t=>t[1]>by))continue;
  f.push(q.map(p=>{if(!map.has(p))map.set(p,map.size);return map.get(p)}));
 }
 if(!f.length)return;
 const m=Array.isArray(n.material)?n.material[0]:n.material;
 o[n.name]={v:[...map.keys()].map(i=>v[i]),f,
   color:[m.color?.r??.12,m.color?.g??.122,m.color?.b??.127],
   rgb:c?[...map.keys()].map(i=>[c.getX(i),c.getY(i),c.getZ(i)]):null};
});
await writeFile(out,JSON.stringify(o));console.log(src,Object.entries(o).map(([k,v])=>[k,v.f.length]));
