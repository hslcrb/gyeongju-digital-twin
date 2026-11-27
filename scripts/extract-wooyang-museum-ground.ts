import {isMesh,type Point3} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Vector3,Box3,type Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [, ,fp,out]=process.argv;
if(!fp||!out)throw Error('arguments: path/to/gyeongju.glb data/wooyang-museum-ground.json');
const d=JSON.parse(await readFile(new URL('../data/wooyang-museum-exterior.odbl.json',import.meta.url),'utf8')) as {centre:Point3};
const b=await readFile(fp),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
scene.updateMatrixWorld(true);
const E=d.centre[0],N=d.centre[1],r=[E-80,N-145,E+145,N+80],triangles:number[][][]=[],overlap:string[]=[];
const p=new Vector3(),v=(o:Mesh,i:number)=>p.fromBufferAttribute(o.geometry.attributes.position,i).applyMatrix4(o.matrixWorld).toArray().map(x=>1000*x);
scene.traverse(o=>{
 if(!isMesh(o))return;
 const B=new Box3().setFromObject(o);
 if(B.max.x*1000<r[0]||B.min.x*1000>r[2]||-B.min.z*1000<r[1]||-B.max.z*1000>r[3])return;
 if(!/Copernicus_DSM/.test(o.name)){overlap.push(o.name);return;}
 const a=o.geometry.attributes.position,i=o.geometry.index;
 for(let j=0;j<(i?.count??a.count);j+=3){
  const t=[0,1,2].map(k=>{const [x,y,z]=v(o,i?.getX(j+k)??j+k);return [x,-z,y]});
  if(t.every(p=>p[0]<r[0])||t.every(p=>p[0]>r[2])||t.every(p=>p[1]<r[1])||t.every(p=>p[1]>r[3]))continue;
  triangles.push(t.map(q=>q.map(k=>+k.toFixed(6))));
 }
});
if(!triangles.length)throw Error('Copernicus source not found');
await writeFile(out,JSON.stringify({source:'gyeongju.glb',sha256:createHash('sha256').update(b).digest('hex'),coordinates:'x easting, northing, world visual metres',r,triangles,nearbyRegionalNames:overlap},null,2)+'\n');
console.log('DSM regions',triangles.length,overlap);
