import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {Raycaster,Vector3,type Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const owner=1499891752,osm=JSON.parse(gunzipSync(await readFile('data/gampo-osm.odbl.json.gz')).toString('utf8')) as {features:{buildings:[number,number,Point2[]][]}};
const [,sourceLevels,closed]=osm.features.buildings.find(([id])=>id===owner)!;
const ring=closed.slice(0,-1),center=ring.reduce<Point2>((a,p)=>[a[0]+p[0]/4,a[1]+p[1]/4],[0,0]);
const yaw=Math.atan2(ring[1][1]-ring[2][1],ring[1][0]-ring[2][0]),c=Math.cos(yaw),s=Math.sin(yaw);
const local=(e:number,n:number):Point2=>{e-=center[0];n-=center[1];return [c*e+s*n,-s*e+c*n]};
const source='assets/gampo.glb',buf=await readFile(source),sha=createHash('sha256').update(buf).digest('hex');
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(buf).buffer,'');scene.updateMatrixWorld(true);
const get=(key:string)=>{const m=scene.getObjectByName(key);if(!m||!isMesh(m))throw Error(key);return m};
const names=['감포_일대_·_해안선_따라_절단한_DSM','감포_도로_아스팔트_폐합_볼륨','감포_건물_·_OSM_외곽_기반_근사_벽체','감포_건물_·_근사_지붕'];
const [land,road,wall,roof]=names.map(get),ray=new Raycaster();
function hits(x:number,y:number,ob=land){
 const e=center[0]+c*x-s*y,n=center[1]+s*x+c*y;
 ray.set(new Vector3(e/1000,.15,-n/1000),new Vector3(0,-1,0));
 return ray.intersectObject(ob,false).map(hit=>hit.point.y*1000);
}
function geom(ob:Mesh){
 const v=new Vector3(),g=ob.geometry,p=g.attributes.position;
 const a=Array.from({length:p.count},(_,i)=>{
  v.fromBufferAttribute(p,i).applyMatrix4(ob.matrixWorld);
  return [...local(v.x*1000,-v.z*1000),v.y*1000];
 });
 return [a,g.index!.array] as const;
}
const focus=hits(0,0)[0],meshCounts:Record<string,{triangleCount:number;vertexCount:number}>={},trianglesByMesh:Record<string,number[]>={},reported=[];
const localRing=ring.map(p=>local(...p));
for(const ob of [wall,roof]){
 const [a,index]=geom(ob),own=[],p=localRing;
 for(let i=0;i<index.length;i+=3){
  const triangle=[...index.slice(i,i+3)].map(j=>a[j]);
  if(triangle.every(v=>p.some(r=>Math.hypot(v[0]-r[0],v[1]-r[1])<.89)))own.push(i/3);
 }
 meshCounts[ob.name]={triangleCount:index.length/3,vertexCount:a.length};trianglesByMesh[ob.name]=own;
 if(own.length!==(ob===wall?8:2)||ob.geometry.groups.length)throw Error('Proxy source no longer verified '+ob.name+': '+own.join(','));
 reported.push([ob.name,own.map(i=>[...index.slice(i*3,i*3+3)].map(j=>a[j]))]);
}
const terrain=[];
for(const ob of [land,road]){
 const [a,index]=geom(ob),v:number[][]=[],f:number[][]=[],oldToNew=new Map<number,number>();
 for(let i=0;i<index.length;i+=3){
  const ids=[...index.slice(i,i+3)],vv=ids.map(j=>a[j]);
  if([0,1].some((k)=>Math.min(...vv.map(t=>t[k]))>85||Math.max(...vv.map(t=>t[k]))<-85))continue;
  f.push(ids.map(j=>{if(!oldToNew.has(j)){oldToNew.set(j,v.length);v.push(a[j]);}return oldToNew.get(j)!}));
 }
 terrain.push({name:ob.name,v,f});
}
const footing=localRing.map(([x,y])=>[x,y,hits(x,y)[0]]),front=Array.from({length:19},(_,i)=>{
 const x=-22+2.5*i,y=-7.2;return [x,y,hits(x,y)[0],hits(x,y,road)[0]??null];
});
if(![focus,...footing.map(v=>v[2]),...front.map(v=>v[2])].every(Number.isFinite))throw Error('Not covered by gampo DSM.');
const projection={center,yaw,ring,localRing,focus,footing,front,sourceLevels,owner,sourceSha256:sha};
await writeFile('data/gampo-office-footing.json',JSON.stringify(projection,null,2)+'\n');
await writeFile('data/gampo-office-context.json',JSON.stringify(terrain)+'\n');
await writeFile('src/gampo-office-proxy.json',JSON.stringify({cityDetailSha256:sha,meshCounts,trianglesByMesh},null,2)+'\n');
console.log(JSON.stringify({projection,reported},null,2));
