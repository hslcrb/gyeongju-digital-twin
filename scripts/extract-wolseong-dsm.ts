import {isMesh,type Point3} from './build-geometry-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [asset,out]=process.argv.slice(2);
const raw=await readFile(asset),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
 .parseAsync(Uint8Array.from(raw).buffer,'');
scene.updateMatrixWorld(true);
const o=scene.getObjectByName('경주시_전역_·_Copernicus_DSM');
if(!o||!isMesh(o))throw Error("Expected source mesh");
const g=o.geometry,p=g.attributes.position,C=g.attributes.color;
const EN=[1168.64,117.99];
const v:Point3[]=[],f:number[][]=[],c:Point3[]=[],tmp=new Vector3();
for(let i=0;i<p.count;i++){
 tmp.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);
 v.push([1000*tmp.x-EN[0],-1000*tmp.z-EN[1],1000*tmp.y]);
 c.push(C?[C.getX(i),C.getY(i),C.getZ(i)]:[.23,.33,.19]);
}
const cells=g.index?.array??Array.from({length:p.count},(_,i)=>i), kept=new Map<number,number>();
for(let i=0;i<cells.length;i+=3){
 const t=Array.from(cells.slice(i,i+3));const P=t.map(k=>v[k]);
 if(Math.min(...P.map((q)=>q[0]))>190||Math.max(...P.map((q)=>q[0]))<-190||Math.min(...P.map((q)=>q[1]))>190||Math.max(...P.map((q)=>q[1]))<-190)continue;
 const ids=t.map(k=>{if(!kept.has(k))kept.set(k,kept.size);return kept.get(k)!});
 f.push(ids);
}
await writeFile(out,JSON.stringify({v:[...kept.keys()].map(k=>v[k]),c:[...kept.keys()].map(k=>c[k]),f}));
console.log({mesh:o.name,retainedVertices:kept.size,triangles:f.length});
