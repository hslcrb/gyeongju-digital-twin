import type {Object3D,Mesh,Color,Material} from 'three';
import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const output=process.argv[2]??'out/jeonchon-pine-ground.json';
const {anchor:A,candidates,sections,referenceRoad,blockerPolys}=JSON.parse(await readFile(new URL('../data/jeonchon-pine-stand.json',import.meta.url),'utf8')) as {anchor:Point2;candidates:[number,number,number,number][];sections:unknown;referenceRoad:unknown;blockerPolys:unknown};
const raw=await readFile(new URL('../assets/gampo-nature-coast.glb',import.meta.url));
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(raw).buffer,'');scene.updateMatrixWorld(true);
const stage:{name:string;kind?:string;v:number[][];f:number[][];cols?:number[][];c?:number[][];C?:number[][];normals?:number[][]}[]=[],v=new Vector3(),ray=new Raycaster(),land:Mesh[]=[];
scene.traverse(o=>{
 if(!isMesh(o)||!/(남부|_Jeonchon)/.test(o.name))return;
 console.log(o.name);
 const g=o.geometry,p=g.attributes.position,c=g.attributes.color,idx=g.index?.array??Array.from({length:p.count},(_,i)=>i);
 const coords=Array.from({length:p.count},(_,i)=>{
  v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);return [1000*v.x-A[0],-1000*v.z-A[1],1000*v.y]
 });
 const f=[],m=new Map<number,number>();
 for(let i=0;i<idx.length;i+=3){
  const r=[idx[i],idx[i+1],idx[i+2]], t=r.map(k=>coords[k]);
  if(Math.min(...t.map(q=>q[0]))>180||Math.max(...t.map(q=>q[0]))<-130||Math.min(...t.map(q=>q[1]))>150||Math.max(...t.map(q=>q[1]))<-140)continue;
  f.push(r.map(k=>{if(!m.has(k))m.set(k,m.size);return m.get(k)!}))
 }
 if(/Terrain/.test(o.name))land.push(o);
 const vtx=[...m.keys()];if(f.length)stage.push({name:o.name,v:vtx.map(k=>coords[k]),f,c:vtx.map(k=>c?[c.getX(k),c.getY(k),c.getZ(k)]:[.25,.4,.17])});
});
const trees=candidates.map(([i,x,y,h])=>{
 ray.set(new Vector3(x/1000,.12,-y/1000),new Vector3(0,-1,0));const hits=ray.intersectObjects(land,false); if(!hits.length)throw Error('off real land '+[x,y]); return [i,x-A[0],y-A[1],hits[0].point.y*1000,h];
});
await writeFile(output,JSON.stringify({anchor:A,trees,stage,sections,referenceRoad,blockerPolys}));
console.log(trees.length,stage.map(t=>[t.name,t.f.length]),Math.min(...trees.map(t=>t[3])),Math.max(...trees.map(t=>t[3])));
