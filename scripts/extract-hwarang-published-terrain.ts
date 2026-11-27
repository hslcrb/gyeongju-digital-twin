import {isMesh,type Point3} from './build-geometry-types.ts';
/** Read source terrain and roadway triangles from the actual working renderer. */
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [regional,central,out]=process.argv.slice(2);
if(!out)throw Error('regional.glb central.glb output json');
const hash=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const rect=[-3110,3000,-2715,3405],V=new Vector3();
async function read(file:string,pattern:RegExp,colour:boolean){
 const bin=await readFile(file);
 const {scene}=await loader.parseAsync(Uint8Array.from(bin).buffer,'');
 scene.updateMatrixWorld(true);
 const triangles:number[][][]=[];
 scene.traverse(o=>{
  if(!isMesh(o)||!pattern.test(o.name))return;
  const g=o.geometry,p=g.getAttribute('position'),ix=g.index,col=g.getAttribute('color');
  const read=(i:number)=>{i=ix?.getX(i)??i;V.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);
   return [V.x*1000,-V.z*1000,V.y*1000,...(colour&&col?[col.getX(i),col.getY(i),col.getZ(i)]:[])].map(x=>+x.toFixed(6));};
  for(let i=0,n=ix?.count??p.count;i<n;i+=3){
   const f=[read(i),read(i+1),read(i+2)];
   const [a,b,c]=f;
   if(Math.min(...f.map(p=>p[0]))>rect[2]+20||Math.max(...f.map(p=>p[0]))<rect[0]-20||
      Math.min(...f.map(p=>p[1]))>rect[3]+20||Math.max(...f.map(p=>p[1]))<rect[1]-20)continue;
   if(Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-8)continue;
   triangles.push(f);
  }
 });
 return {sha256:hash(bin),triangles};
}
const [terrain,road]=await Promise.all([read(regional,/Copernicus.?DSM/i,true),read(central,/^Surface_Public_Asphalt_-1_0$/,false)]);
if(terrain.triangles.length<4||road.triangles.length<14)throw Error('Missing actual road/terrain evidence');
await writeFile(out,JSON.stringify({rect,terrain,road})+'\n');
console.log(terrain.sha256,terrain.triangles.length,road.sha256,road.triangles.length);
