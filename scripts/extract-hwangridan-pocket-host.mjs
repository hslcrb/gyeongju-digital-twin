import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {Vector3,Box3,Color} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [assetDir,outFile]=process.argv.slice(2);
const assets=['gyeongju.glb','city-detail.glb','road-network-central.glb','road-streetscape.glb','daereungwon-stonewall-city.glb','hwangnam-bread-main-exterior.glb','hwangridan-streetfronts.glb'];
const B=new Box3(new Vector3(.125,-1,-.32),new Vector3(.225,2,-.23)),v=new Vector3(),B2=new Box3(),all={};
for(const n of assets){
 const b=await readFile(join(assetDir,n));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 scene.updateMatrixWorld(true);
 const meshes=[];
 scene.traverse(o=>{
   if(!o.isMesh||!B2.setFromObject(o).intersectsBox(B))return;
   const a=o.geometry.attributes.position,ix=o.geometry.index;
   const w=k=>{v.fromBufferAttribute(a,ix?.getX(k)??k).applyMatrix4(o.matrixWorld);return [v.x*1e3,-v.z*1e3,v.y*1e3].map(x=>+x.toFixed(5));};
   const tt=[];
   for(let j=0;j<(ix?.count??a.count);j+=3){
     const t=[w(j),w(j+1),w(j+2)];
     if(Math.min(...t.map(p=>p[0]))>225||Math.max(...t.map(p=>p[0]))<125||Math.min(...t.map(p=>p[1]))>320||Math.max(...t.map(p=>p[1]))<230)continue;
     tt.push(t);
   }
   if(tt.length)meshes.push({o:o.name,m:o.material?.name,c:(o.material?.color??new Color(.28,.28,.28)).toArray(),t:tt});
 });
 all[n]={hash:createHash('sha256').update(b).digest('hex'),meshes};
 console.log(n,meshes.map(m=>[m.o,m.t.length]).slice(0,150));
}
await writeFile(outFile,JSON.stringify(all));
