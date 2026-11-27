import {isMesh,type Point3} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const threeRoot=resolve(process.env.YONGGUL_REPO??process.cwd(),'node_modules/three');
const threeURL=(file:string)=>pathToFileURL(resolve(threeRoot,file)).href;
const {Vector3}=await import(threeURL('build/three.module.js')) as typeof import('three');
const {GLTFLoader}=await import(threeURL('examples/jsm/loaders/GLTFLoader.js')) as typeof import('three/addons/loaders/GLTFLoader.js');
const {MeshoptDecoder}=await import(threeURL('examples/jsm/libs/meshopt_decoder.module.js')) as typeof import('three/addons/libs/meshopt_decoder.module.js');
const [src,dest='packed-rim.json']=process.argv.slice(2);
const raw=await readFile(src),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
 .parseAsync(Uint8Array.from(raw).buffer,'');
scene.updateMatrixWorld(true);
const terrain=scene.getObjectByName('Terrain_GampoNature_암벽');
if(!terrain||!isMesh(terrain))throw Error("Expected source mesh");
const {geometry:g}=terrain, p=g.getAttribute('position'), C=g.getAttribute('color'), ix=g.index?.array;
const v:Point3[]=[],f:number[][]=[],c:Point3[]=[];
const E=25872.74766300386, N=-4436.522798400221;
const temp=new Vector3();
for(let i=0;i<p.count;i++){
 temp.fromBufferAttribute(p,i).applyMatrix4(terrain.matrixWorld);
 v.push([1000*temp.x-E,-1000*temp.z-N,1000*temp.y]);
 c.push(C?[C.getX(i),C.getY(i),C.getZ(i)]:[.23,.30,.145]);
}
const cells=ix??Array.from({length:p.count},(_,i)=>i);
for(let i=0;i<cells.length;i+=3){
 const t=Array.from(cells.slice(i,i+3));
 const u=t.map(j=>v[j]);
 if(Math.min(...u.map(p=>p[0]))>115||Math.max(...u.map(p=>p[0]))<-60|| Math.min(...u.map(p=>p[1]))>70||Math.max(...u.map(p=>p[1]))<-80)continue;
 f.push(t);
}
await writeFile(dest,JSON.stringify({v,c,f,source:'gampo-nature-coast.glb · Terrain_GampoNature_암벽 native world sampling'}));
console.log(v.length,f.length);
