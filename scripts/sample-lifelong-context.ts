import type {Object3D,Mesh,Color,Material} from 'three';
import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
const D=JSON.parse(await readFile(process.argv[2]??new URL('./lifelong-plan.json',import.meta.url),'utf8')),A=D.anchor,a=D.yaw,C=Math.cos(a),S=Math.sin(a);
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Vector3, Raycaster } from 'three';
import { deriveLifelongCurrentProxy } from '../scripts/derive-lifelong-current-proxy.ts';
const base=process.env.WORLD_ASSETS??new URL('../assets/',import.meta.url).pathname;
async function open(path:string){const b=await readFile(base+path),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene}
const owner=await deriveLifelongCurrentProxy(await readFile(base+'city-detail.glb'));
if(!owner)throw Error('Unproved exact source owner; refusing to render proxy replacement');
const [src,...tiles]=await Promise.all(['city-detail.glb',...['central','southwest'].map(x=>'road-network-'+x+'.glb')].map(open));
const others=await Promise.all(['gyeongju-eupseong-exterior.glb','gyeongju-central-market-city.glb','gyeongju-post-office-exterior.glb','sorabol-cultural-hall-exterior.glb'].map(open));
const proxy=src.children.filter(x=>/building-facades|flat-roofs|mapped-or-inferred-pitch/.test(x.name));
const land=src.getObjectByName('terrainland');
const R=new Raycaster(),d=new Vector3(0,-1,0),stage:{name:string;kind?:string;v:number[][];f:number[][];cols?:number[][];c?:number[][];C?:number[][];normals?:number[][]}[]=[];
const v=new Vector3();
function to(u:number,v:number,h:number){return new Vector3((A[0]+C*u-S*v)/1000,h/1000,-(A[1]+S*u+C*v)/1000)}
function sample(u:number,v:number){R.set(to(u,v,900),d);const [t]=R.intersectObject(land!,false);return (t?.point.y??NaN)*1000;}
const Z=sample(0,0);console.log('base',Z,[sample(-10,-6),sample(-10,6),sample(10,-6),sample(10,6),sample(0,17)]);
function extract(o:Object3D|undefined,kind:string,mn=[-630,-1100],mx=[990,360]){
 if(!o||!isMesh(o))return;
 const g=o.geometry,p=g.attributes.position,cols=g.attributes.color,idx=g.index?.array??Array.from({length:p.count},(_,i)=>i);
 const vv=Array.from({length:p.count},(_,i)=>{v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);const east=v.x*1000-A[0],north=-v.z*1000-A[1];return [C*east+S*north,-S*east+C*north,v.y*1000-Z]});
 const seen=new Map<number,number>(),f=[];
 const omit=new Set(owner!.trianglesByMesh[o.name]??[]);
 for(let i=0;i<idx.length;i+=3){
  if(omit.has(i/3))continue;
  const r=[idx[i],idx[i+1],idx[i+2]],c=r.map(k=>vv[k]);
  if(Math.min(...c.map(k=>k[0]))>mx[0]||Math.max(...c.map(k=>k[0]))<mn[0]||Math.min(...c.map(k=>k[1]))>mx[1]||Math.max(...c.map(k=>k[1]))<mn[1])continue;
  f.push(r.map(k=>{if(!seen.has(k))seen.set(k,seen.size);return seen.get(k)!}));
 }
 const K=[...seen.keys()];if(!f.length)return;
 stage.push({name:o.name,kind,v:K.map(k=>vv[k]),f,cols:K.map(k=>cols?[cols.getX(k),cols.getY(k),cols.getZ(k)]:[.24,.22,.18])});
}
extract(land,'ground',[-105,-125],[115,105]);for(const t of tiles)t.traverse(o=>{if(isMesh(o)&&/^Surface_/.test(o.name))extract(o,'road',[-82,-95],[83,73])});for(const o of proxy)extract(o,'proxy',[-75,-69],[76,63]);
const samples=Array.from({length:45},(_,j)=>Array.from({length:41},(_,i)=>[i-20,j-22,sample(i-20,j-22)-Z]));
const area=[]; for(let x=-32;x<38;x+=2)for(let y=-32;y<34;y+=2){
 R.set(to(x,y,900),d);const claims=[...proxy,...others.flatMap(m=>m.children)];const hits=R.intersectObjects(claims,true);
 if(hits.length)area.push([x,y,hits[0].object.name,hits[0].point.y*1000]);
}
console.log('hits',area.slice(0,30),area.length,'surfaces',stage.map(x=>[x.name,x.f.length]));
await writeFile(process.argv[3]??'lifelong-existing.json',JSON.stringify({...D,Z,stage,samples,otherHits:area}));
