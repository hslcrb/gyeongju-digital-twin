import type {Object3D,Mesh,Color,Material} from 'three';
import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const output=process.argv[2]??'out/gampo-market-terrain.json';
const buf=await readFile(new URL('../assets/gampo.glb',import.meta.url)),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(buf).buffer,'');scene.updateMatrixWorld(true);
const yaw=Math.atan2(.88,-.475),c=Math.cos(yaw),s=Math.sin(yaw);
const A=[26281.743253262415,-3088.86108490627], name='감포_일대_·_해안선_따라_절단한_DSM';
const land=scene.getObjectByName(name),roads=scene.getObjectByName('감포_도로_아스팔트_폐합_볼륨'),walls=scene.getObjectByName('감포_건물_·_OSM_외곽_기반_근사_벽체');const ray=new Raycaster();
function test(u:number,v:number){const e=A[0]+c*u-s*v,n=A[1]+s*u+c*v;ray.set(new Vector3(e/1000,.10,-n/1000),new Vector3(0,-1,0));const g=ray.intersectObject(land!,false)[0];if(!g)throw Error('Land missing');return [g.point.y*1000,(ray.intersectObject(roads!,false)[0]?.point.y??NaN)*1000||null,walls?(ray.intersectObject(walls,false)[0]?.point.y??NaN)*1000||null:null];}
const Z=test(0,0)[0]!,foot=[[-16.3,.1],[-13.4,.0],[14.5,.0],[18,6.0],[18.8,44.5],[17.8,51.5],[11.5,59.6],[5.4,62],[-11,61.2],[-17.6,55.8],[-19.9,49],[-19.4,12.8]];
const samples=Array.from({length:86},(_,j)=>Array.from({length:61},(_,i)=>[-30+i,-17+j,...test(-30+i,-17+j)]));
const stage:{name:string;kind?:string;v:number[][];f:number[][];cols?:number[][];c?:number[][];C?:number[][];normals?:number[][]}[]=[];
for(const o of [land,roads]){
 if(!o||!isMesh(o))continue;const g=o.geometry,p=g.attributes.position,col=g.attributes.color,idx=g.index?.array??Array.from({length:p.count},(_,i)=>i),vv=new Vector3();
 const C=Array.from({length:p.count},(_,i)=>{vv.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);const e=vv.x*1000-A[0],n=-vv.z*1000-A[1];return [c*e+s*n,-s*e+c*n,vv.y*1000-Z]});
 const m=new Map<number,number>(),f=[];
 for(let i=0;i<idx.length;i+=3){
  const r=[idx[i],idx[i+1],idx[i+2]],t=r.map(k=>C[k]);
  if(Math.min(...t.map(q=>q[0]))>56||Math.max(...t.map(q=>q[0]))<-55||Math.min(...t.map(q=>q[1]))>85||Math.max(...t.map(q=>q[1]))<-45)continue;
  f.push(r.map(k=>{if(!m.has(k))m.set(k,m.size);return m.get(k)!}));
 }
 const t=[...m.keys()];stage.push({name:o.name,v:t.map(k=>C[k]),f,C:t.map(k=>col?[col.getX(k),col.getY(k),col.getZ(k)]:[.075,.079,.076])});
}
const collision=foot.map(([x,y])=>[x,y,...test(x,y)]);
console.log({Z,A,yaw,levels:collision,roadCross:samples.slice(8,18).map(r=>[r[0][1],r.filter(p=>p[3]!=null).map(p=>p[0])]),stage:stage.map(a=>[a.name,a.f.length])});
await writeFile(output,JSON.stringify({A,Z,lat:35.80420547560643,lon:129.5022064447403,yaw,foot,samples,stage,collision}));
