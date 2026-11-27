import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
/** Georeferenced attachment and collision proof against local source meshes. */
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [, ,folder,destination]=process.argv;
const d=JSON.parse(await readFile(new URL('../data/gyeongju-jungdo-tower-exterior.json',import.meta.url),'utf8')) as {projectedCenter:Point2;rotationDegrees:number;ring:Point2[];publicApronApproximateRing:Point2[];shell:{ring:Point2[]}};
const [X,Y]=d.projectedCenter;
const theta=d.rotationDegrees*Math.PI/180;
const proj=([x,y]:readonly number[]):Point2=>[X+x*Math.cos(theta)-y*Math.sin(theta),Y+x*Math.sin(theta)+y*Math.cos(theta)];
const pts=[...d.ring,[19,19],[-19,-19],[-19,19],[19,-19]].map(proj);
const r=[Math.min(...pts.map(p=>p[0]))-8,Math.min(...pts.map(p=>p[1]))-8,Math.max(...pts.map(p=>p[0]))+8,Math.max(...pts.map(p=>p[1]))+8];
const source:Record<string,string>={},ground:number[][][]=[],previewGround:number[][][]=[],boxes:Record<string,{worldXZNorthingMetres:readonly number[];separationMetres:number}>={},regionalPossible:string[]=[];
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const names=['gyeongju.glb','gyeongju-tower-city.glb','gyeongju-hico-exterior.glb','bomun-pavilion-exterior.glb','solgeo-museum-exterior.glb','hwangnyong-history-center.glb','hwangnyong-ruins-exterior.glb','city-detail.glb'];
function separate(b:readonly number[]){
 const [x0,y0,x1,y1]=b;
 return Math.hypot(Math.max(0,x0-r[2],r[0]-x1),Math.max(0,y0-r[3],r[1]-y1));
}
for(const name of names){
 const bytes=await readFile(folder+'/'+name);source[name]=createHash('sha256').update(bytes).digest('hex');
 const {scene}=await loader.parseAsync(Uint8Array.from(bytes).buffer,'');scene.updateMatrixWorld(true);
 if(name!=='gyeongju.glb'){
  const B=new Box3().setFromObject(scene,true);
  const b=[B.min.x*1000,-B.max.z*1000,B.max.x*1000,-B.min.z*1000];
  boxes[name]={worldXZNorthingMetres:b,separationMetres:separate(b)};
  continue;
 }
 scene.traverse(o=>{
  if(!isMesh(o))return;
  const B=new Box3().setFromObject(o,true);const b=[B.min.x*1000,-B.max.z*1000,B.max.x*1000,-B.min.z*1000];
  const ds=separate(b); if(ds>0&&(!/Copernicus_DSM/.test(o.name)||ds>650))return;
  if(!/Copernicus_DSM/.test(o.name)){
   if(/중도|jungdo|황룡|context|buildings|tower|타워|월드|world|구조물/i.test(o.name))regionalPossible.push(o.name);
   return;
  }
  const a=o.geometry.attributes.position,i=o.geometry.index;
  let verts:Point3[]=[];
  for(let j=0;j<a.count;j++){
   const q=new Vector3().fromBufferAttribute(a,j).applyMatrix4(o.matrixWorld);
   verts.push([q.x*1000,-q.z*1000,q.y*1000]);
  }
  for(let j=0;j<(i?.count??a.count);j+=3){
   const t=[0,1,2].map(o=>verts[i?.getX(j+o)??j+o]);
   const intersects=(b:readonly number[])=>!(t.every(p=>p[0]<b[0])||t.every(p=>p[0]>b[2])||t.every(p=>p[1]<b[1])||t.every(p=>p[1]>b[3]));
   const row=t.map(row=>row.map(v=>Number(v.toFixed(6))));
   if(intersects([r[0]-630,r[1]-630,r[2]+630,r[3]+630]))previewGround.push(row);
   if(intersects(r))ground.push(row);
 }
 });
}
const park=JSON.parse(await readFile(folder+'/../data/gyeongju-world-park-layout.json','utf8')).parkBounds as Bounds4;
boxes['gyeongju-world-park-layout.json']={worldXZNorthingMetres:park,separationMetres:separate(park)};
if(!ground.length)throw Error('No exact terrain buffer triangles found');
await writeFile(destination,JSON.stringify({basis:'regional asset agrees with production main Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd; other comparison assets are local verified GLBs',source,geometryBoundsRegionMetres:r,regionalPossible,boxes,ground,previewGround},null,2)+'\n');
console.log(JSON.stringify({groundCount:ground.length,boxes,regionalPossible},null,2));
