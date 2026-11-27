import type {Object3D,Mesh,Color,Material} from 'three';
import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
const D=JSON.parse(await readFile(process.argv[2]??new URL('./songhwa-plan.json',import.meta.url),'utf8')),A=D.anchor,a=D.yaw,C=Math.cos(a),S=Math.sin(a);
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Vector3, Raycaster } from 'three';
const base=process.env.WORLD_ASSETS??new URL('../assets/',import.meta.url).pathname;
async function open(path:string){const b=await readFile(base+path),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene}
const [src,museum,bank]=await Promise.all(['gyeongju.glb','gyeongju-city-library-exterior.glb','seocheon-left-bank.glb'].map(open));
const land=src.getObjectByName('경주시_전역_·_Copernicus_DSM'),sea=src.getObjectByName('동해_수평면');
const R=new Raycaster(),d=new Vector3(0,-1,0),stage:{name:string;kind?:string;v:number[][];f:number[][];cols?:number[][];c?:number[][];C?:number[][];normals?:number[][]}[]=[];
const v=new Vector3();
function to(u:number,v:number,h:number){return new Vector3((A[0]+C*u-S*v)/1000,h/1000,-(A[1]+S*u+C*v)/1000)}
function sample(u:number,v:number){R.set(to(u,v,900),d);const [t]=R.intersectObject(land!,false);return (t?.point.y??NaN)*1000;}
const Z=sample(0,0);console.log('base',Z,[sample(-10,-6),sample(-10,6),sample(10,-6),sample(10,6),sample(0,17)]);
function extract(o:Object3D|undefined,kind:string,mn=[-630,-1100],mx=[990,360]){
 if(!o||!isMesh(o))return;
 const g=o.geometry,p=g.attributes.position,cols=g.attributes.color,norms=g.attributes.normal,idx=g.index?.array??Array.from({length:p.count},(_,i)=>i);
 const vv=Array.from({length:p.count},(_,i)=>{v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);const east=v.x*1000-A[0],north=-v.z*1000-A[1];return [C*east+S*north,-S*east+C*north,v.y*1000-Z]});
 const seen=new Map<number,number>(),f=[];
 for(let i=0;i<idx.length;i+=3){
  const r=[idx[i],idx[i+1],idx[i+2]],c=r.map(k=>vv[k]);
  if(Math.min(...c.map(k=>k[0]))>mx[0]||Math.max(...c.map(k=>k[0]))<mn[0]||Math.min(...c.map(k=>k[1]))>mx[1]||Math.max(...c.map(k=>k[1]))<mn[1])continue;
  f.push(r.map(k=>{if(!seen.has(k))seen.set(k,seen.size);return seen.get(k)!}));
 }
 const K=[...seen.keys()];if(!f.length)return;
 const normals=K.map(k=>{v.fromBufferAttribute(norms,k).transformDirection(o.matrixWorld);return [C*v.x-S*v.z,-S*v.x-C*v.z,v.y]});
 stage.push({name:o.name,kind,v:K.map(k=>vv[k]),f,normals,cols:K.map(k=>cols?[cols.getX(k),cols.getY(k),cols.getZ(k)]:[.24,.22,.18])});
}
extract(land,'ground',[-140,-120],[140,190]);for(const name of ['primary','trunk','secondary','rail'])extract(src.getObjectByName(name),'road',[-145,-120],[155,190]);
const raw=src.children.filter(x=>isMesh(x)&&!x.name.includes('DSM'));
const testOther=[]; const r=[];
for(let x=-39;x<=39;x+=3)for(let y=-31;y<=35;y+=3){
 R.set(to(x,y,450),d);
 const a=R.intersectObject(museum,true),b=R.intersectObject(bank,true);
 const ground=sample(x,y); const hit=R.intersectObjects(raw,false).filter(h=>h.point.y>ground/1000-.002);
 if(a.length||b.length||hit.length)testOther.push([x,y,a.length,b.length,hit.map(h=>h.object.name)]);
 r.push([x,y,ground]);
}
console.log('stats',Math.min(...r.map(v=>v[2])),Math.max(...r.map(v=>v[2])),'hits',testOther.slice(0,20),testOther.length);
console.log('scene nodes',src.children.filter(x=>isMesh(x)).map(m=>m.name));
await writeFile(process.argv[3]??'songhwa-existing.json',JSON.stringify({...D,Z,stage,samples:r,otherHits:testOther}));
