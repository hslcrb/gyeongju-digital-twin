import type {Object3D,Mesh,Color,Material} from 'three';
import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
/** Clip a read-only copy of actual city/road triangles for rendering in Blender. */
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [assetDir,spec,out]=process.argv.slice(2),d=JSON.parse((await readFile(spec)).toString('utf8')) as {originENZMetres:Point3;localYawRadians:number};
const [E,N,Z]=d.originENZMetres,c=Math.cos(d.localYawRadians),s=Math.sin(d.localYawRadians);
const layer={city:{file:'city-detail.glb',name:/^terrainland$|^building-facades|^flat-roofs|^mapped-or-inferred-pitch/},road:{file:'road-network-central.glb',name:/^Surface_/}};
const result={spec:d,models:{} as Record<string,{name:string;tris:number[][][]}[]>,sha:{} as Record<string,string>};
for(const [tag,L] of Object.entries(layer)){
 const b=await readFile(join(assetDir,L.file));result.sha[L.file]=createHash('sha256').update(b).digest('hex');
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);
 const models:{name:string;tris:number[][][]}[]=[];
 scene.traverse(o=>{
  if(!isMesh(o)||!L.name.test(o.name))return;
  const p=o.geometry.attributes.position,idx=o.geometry.index,vec=new Vector3(),tris=[];
  for(let j=0; j<(idx?.count??p.count);j+=3){
   const q=[0,1,2].map(k=>{
    vec.fromBufferAttribute(p,idx?.getX(j+k)??j+k).applyMatrix4(o.matrixWorld);
    const x=vec.x*1e3-E,y=-vec.z*1e3-N;
    return [c*x+s*y,-s*x+c*y,vec.y*1e3-Z];
   });
   if(q.every(([x])=>x<-23)||q.every(([x])=>x>23)||q.every(([,y])=>y<-24)||q.every(([,y])=>y>20))continue;
   tris.push(q);
  }
  if(tris.length)models.push({name:o.name,tris});
 });
 result.models[tag]=models;
}
await writeFile(out,JSON.stringify(result));
