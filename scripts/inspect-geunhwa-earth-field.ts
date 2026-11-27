import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector3} from 'three';
const [dir,out]=process.argv.slice(2);
const names=['gyeongju.glb','geunhwa-middle-exterior.glb','geunhwa-continuous-grade.glb','road-network-northeast.glb','education-exteriors.glb','city-detail.glb','road-detail.glb','road-streetscape.glb','gyeongju-expressways.glb'];
const region=[1370,4320,1530,4465],B=new Box3(new Vector3(region[0]/1000,-2,-region[3]/1000),new Vector3(region[2]/1000,2,-region[1]/1000));
const v=new Vector3(),result:{scanned:{name:string;sha:string}[];local:{asset:string;k:string;name:string;label:string;v:number[][];colors:Point3[];f:number[][]}[]}={scanned:[],local:[]};
for(const name of names){
 const b=await readFile(join(dir,name));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateWorldMatrix(true,true);result.scanned.push({name,sha:createHash('sha256').update(b).digest('hex')});
 scene.traverse(o=>{
  if(!isMesh(o)||!new Box3().setFromObject(o).intersectsBox(B))return;
  const label=o.name+' '+(o.parent?.name??''),g=o.geometry,p=g.getAttribute('position'),ind=g.index;
  if(!p)return;
  const xyz=Array.from({length:p.count},(_,i)=>{
   v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);return [v.x*1000,-v.z*1000,v.y*1000];
  }),f=[],verts:number[][]=[],colors:Point3[]=[],seen=new Map<number,number>();
  const col=g.getAttribute('color');
  const m=(i:number)=>{if(!seen.has(i)){seen.set(i,verts.length);verts.push(xyz[i]);colors.push(col?[col.getX(i),col.getY(i),col.getZ(i)]:[.26,.28,.20]);}return seen.get(i)!;};
  for(let i=0;i+2<(ind?.count??p.count);i+=3){
   const ids=[0,1,2].map(j=>ind?.getX(i+j)??i+j),q=ids.map(j=>xyz[j]);
   if(q.every(v=>v[0]<region[0])||q.every(v=>v[0]>region[2])||q.every(v=>v[1]<region[1])||q.every(v=>v[1]>region[3]))continue;
   f.push(ids.map(m));
  }
  if(!f.length)return;
  const k=name==='geunhwa-continuous-grade.glb'?'grade':/DSM|^terrain/i.test(label)?'base':
   name.startsWith('road-')||/primary|tertiary|motorway|service|asphalt|residential|rail|footway/i.test(label)?'road':'existing';
  result.local.push({asset:name,k,name:o.name,label,v:verts,colors,f});
 });
}
console.log(result.local.map(o=>[o.asset,o.k,o.name,o.f.length]));
await writeFile(out,JSON.stringify(result));
