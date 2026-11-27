import type {Object3D,Mesh,Color,Material} from 'three';
import {isMesh,type Point2,type Point3} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
const D=JSON.parse(await readFile('ref/plan.json','utf8')),A=D.anchor,a=D.yaw,C=Math.cos(a),S=Math.sin(a);
const base=(process.env.HW_ROOT??process.cwd())+'/',root=base+'node_modules/three/';
const {GLTFLoader}=(await import(root+'examples/jsm/loaders/GLTFLoader.js')) as typeof import('three/addons/loaders/GLTFLoader.js'),{MeshoptDecoder}=(await import(root+'examples/jsm/libs/meshopt_decoder.module.js')) as typeof import('three/addons/libs/meshopt_decoder.module.js'),{Vector3,Raycaster}=(await import(root+'build/three.module.js')) as typeof import('three');
async function open(path:string){const b=await readFile(base+'assets/'+path),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene}
const [src,tomb,temple]=await Promise.all(['gyeongju.glb','seocheon-left-bank.glb','city-detail.glb'].map(open));
const land=src.getObjectByName('경주시_전역_·_Copernicus_DSM'),sea=src.getObjectByName('동해_수평면');
const R=new Raycaster(),d=new Vector3(0,-1,0),stage:{name:string;kind?:string;v:number[][];f:number[][];cols?:number[][];c?:number[][];C?:number[][];normals?:number[][]}[]=[];
const v=new Vector3();
function to(u:number,v:number,h:number){return new Vector3((A[0]+C*u-S*v)/1000,h/1000,-(A[1]+S*u+C*v)/1000)}
function sample(u:number,v:number){R.set(to(u,v,200),d);const [t]=R.intersectObject(land!,false);return (t?.point.y??NaN)*1000;}
const Z=sample(0,0);console.log('base',Z,[sample(-10,-6),sample(-10,6),sample(10,-6),sample(10,6),sample(0,17)]);
function extract(o:Object3D|undefined,kind:string,mn=[-630,-1100],mx=[990,360]){
 if(!o||!isMesh(o))return;
 const g=o.geometry,p=g.attributes.position,cols=g.attributes.color,idx=g.index?.array??Array.from({length:p.count},(_,i)=>i);
 const vv=Array.from({length:p.count},(_,i)=>{v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);const east=v.x*1000-A[0],north=-v.z*1000-A[1];return [C*east+S*north,-S*east+C*north,v.y*1000-Z]});
 const seen=new Map<number,number>(),f=[];
 for(let i=0;i<idx.length;i+=3){
  const r=[idx[i],idx[i+1],idx[i+2]],c=r.map(k=>vv[k]);
  if(Math.min(...c.map(k=>k[0]))>mx[0]||Math.max(...c.map(k=>k[0]))<mn[0]||Math.min(...c.map(k=>k[1]))>mx[1]||Math.max(...c.map(k=>k[1]))<mn[1])continue;
  f.push(r.map(k=>{if(!seen.has(k))seen.set(k,seen.size);return seen.get(k)!}));
 }
 const K=[...seen.keys()];if(!f.length)return;
 stage.push({name:o.name,kind,v:K.map(k=>vv[k]),f,cols:K.map(k=>cols?[cols.getX(k),cols.getY(k),cols.getZ(k)]:[.24,.22,.18])});
}
extract(land,'ground',[-450,-735],[650,480]);for(const name of ['primary','trunk','secondary','rail'])extract(src.getObjectByName(name),'road',[-420,-730],[590,420]);
tomb.traverse(o=>{if(/water|물|수면/i.test(o.name))extract(o,"existing distant seocheon",[-1800,-2400],[1500,1100]);});
let testOther=Array.from({length:5},(_,j)=>Array.from({length:5},(_,i)=>[i*4-8,j*3-6])).flat().map(([u,v])=>{
  R.set(to(u,v,200),d);
  return [u,v,R.intersectObject(tomb,true).length,R.intersectObject(temple,true).length];
});
const samples=Array.from({length:31},(_,j)=>Array.from({length:40},(_,i)=>[i-20,j-15,sample(i-20,j-15)-Z]));
console.log({stage:stage.map(t=>[t.name,t.f.length]),otherHits:testOther.reduce((p,t)=>p+t[2]+t[3],0)});
await writeFile('ref/existing.json',JSON.stringify({...D,Z,stage,samples,otherHits:testOther.reduce((p,t)=>p+t[2]+t[3],0)}));
