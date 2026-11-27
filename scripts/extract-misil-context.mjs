import { readFile,writeFile } from 'node:fs/promises';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const b=await readFile(process.argv[2]);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
scene.updateMatrixWorld(true);const out=[];
scene.traverse(o=>{
 if(!o.isMesh||!(/^(building-facades|mapped-or-inferred-pitch|flat-roofs|terrain)/.test(o.name)))return;
 const p=o.geometry.getAttribute('position'),ix=o.geometry.index;
 for(let j=0;j<(ix?.count??p.count);j+=3) {
  const t=[j,j+1,j+2].map(i=>new Vector3().fromBufferAttribute(p,ix?ix.getX(i):i).applyMatrix4(o.matrixWorld));
  if(Math.max(...t.map(q=>q.x))<-.177||Math.min(...t.map(q=>q.x))>-.148||Math.max(...t.map(q=>-q.z))<.678||Math.min(...t.map(q=>-q.z))>.701) continue;
  out.push({id:o.name,rgb:o.material.color?.toArray(),t:t.map(q=>[q.x,-q.z,q.y])});
 }
});
if(!out.length)throw new Error('No exact geometry in target window');
await writeFile(process.argv[3],JSON.stringify(out)); console.log('actual host tris',out.length);
