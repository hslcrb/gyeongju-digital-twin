import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
/* Read actual transformed triangles near the mapped footprint, rather than using coarse boxes as collision proof. */
import {readFile,writeFile,readdir} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector3} from 'three';
const [assetRoot,planPath,out]=process.argv.slice(2);
const D=JSON.parse(await readFile(planPath,'utf8')) as {anchor:Point2};const A=D.anchor;
const R=[-138,-95,135,132],fxy=new Box3(new Vector3((A[0]+R[0])/1000,-2,-(A[1]+R[3])/1000),new Vector3((A[0]+R[2])/1000,3,-(A[1]+R[1])/1000));
const forced=new Set(['gyeongju.glb','city-detail.glb','road-detail.glb','road-streetscape.glb','gyeongju-expressways.glb','oedong-market-exterior-city.glb',...['central','northeast','northwest','southeast','southwest'].map(p=>'road-network-'+p+'.glb')]);
const names=(await readdir(assetRoot)).filter(n=>n.endsWith('.glb')&&!/^(?:forest-|city-trees|ktx-|draken-|oedong-seongu)/.test(n)).sort();
const V=new Vector3(),actual:{name:string;sha256:string;near:boolean}[]=[],unsupported:[string,string][]=[],geometry:{asset:string;node:string;kind:string;v:number[][];f:number[][]}[]=[];
for(const name of names){
 const b=await readFile(join(assetRoot,name));
 // Specialized visual assets with external images cannot be read by the Node
 // loader; they must not be counted as cleared if this happens.
 let data;try{data=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');}
 catch(e){unsupported.push([name,String(e).split('\n')[0]]);continue;}
 const s=data.scene;s.updateMatrixWorld(true);
 const near=new Box3().setFromObject(s).intersectsBox(fxy);
 if(!forced.has(name)&&!near)continue;
 actual.push({name,sha256:createHash('sha256').update(b).digest('hex'),near});
 if(!near)continue;
 s.traverse(o=>{
  if(!isMesh(o)||!new Box3().setFromObject(o).intersectsBox(fxy))return;
  const g=o.geometry,p=g.getAttribute('position');if(!p)return;
  const xyz:number[][]=[],newI=new Map<number,number>(),polys=[];
  const verts=Array.from({length:p.count},(_,i)=>{
   V.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);
   return [V.x*1000-A[0],-V.z*1000-A[1],V.y*1000];
  });
  const to=(i:number)=>{if(!newI.has(i)){newI.set(i,xyz.length);xyz.push(verts[i]);}return newI.get(i)!;};
  const index=g.index?.array??Array.from({length:p.count},(_,k)=>k);
  for(let i=0;i<index.length;i+=3){
   const ids=[index[i],index[i+1],index[i+2]],q=ids.map(j=>verts[j]);
   if(q.every(v=>v[0]<R[0])||q.every(v=>v[0]>R[2])||q.every(v=>v[1]<R[1])||q.every(v=>v[1]>R[3]))continue;
   polys.push(ids.map(to));
  }
  if(!polys.length)return;
  const ground=/DSM/.test(o.name);
  const road=/road|motorway|trunk|primary|secondary|tertiary|residential|service|track|pedestrian|unclassified|asphalt|intersection|expressway/i.test(name.startsWith('road-network-')?name:o.name);
  geometry.push({asset:name,node:o.name,kind:ground?'terrain':road?'road':'other',v:xyz,f:polys});
 });
}
const missing=[...forced].filter(n=>!actual.some(v=>v.name===n));
if(missing.length)throw new Error('Missing critical assets: '+missing.join(', '));
console.log(geometry.map(g=>[g.asset,g.node,g.kind,g.f.length]));
console.log({names:names.length,unsupported});
await writeFile(out,JSON.stringify({actual,scanned:names.length,unsupported,geometry}));
