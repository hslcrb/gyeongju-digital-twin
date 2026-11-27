import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {Mesh,Vector3,Box3,Color} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [assetDir,outFile]=process.argv.slice(2);
if(!assetDir||!outFile)throw Error('usage: asset-directory out.json');
type Facet=number[][];
type LocalMesh={o:string;m?:string;j0?:string;c:number[];t:Facet[];ordinal?:number[]};
const assets=['gyeongju.glb','city-detail.glb','road-network-central.glb','road-streetscape.glb','daereungwon-stonewall-city.glb','hwangnam-bread-main-exterior.glb','hwangridan-streetfronts.glb'];
const B=new Box3(new Vector3(.125,-1,-.32),new Vector3(.225,2,-.23)),v=new Vector3(),B2=new Box3(),all:Record<string,{hash:string;meshes:LocalMesh[]}>={};
for(const n of assets){
 const b=await readFile(join(assetDir,n));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);
 const meshes:LocalMesh[]=[];
 scene.traverse(o=>{
   if(!(o instanceof Mesh)||!B2.setFromObject(o).intersectsBox(B))return;
   const a=o.geometry.attributes.position,ix=o.geometry.index;
   const w=(k:number)=>{v.fromBufferAttribute(a,ix?.getX(k)??k).applyMatrix4(o.matrixWorld);return [v.x*1e3,-v.z*1e3,v.y*1e3].map(x=>+x.toFixed(5));};
   const tt:Facet[]=[];
   for(let j=0;j<(ix?.count??a.count);j+=3){
     const t=[w(j),w(j+1),w(j+2)];
     if(Math.min(...t.map(p=>p[0]))>225||Math.max(...t.map(p=>p[0]))<125||Math.min(...t.map(p=>p[1]))>320||Math.max(...t.map(p=>p[1]))<230)continue;
     tt.push(t);
   }
   const mat=Array.isArray(o.material)?undefined:o.material;
   const color=mat&&'color' in mat&&mat.color instanceof Color?mat.color:new Color(.28,.28,.28);
   if(tt.length)meshes.push({o:o.name,m:mat?.name,c:color.toArray(),t:tt});
 });
 all[n]={hash:createHash('sha256').update(b).digest('hex'),meshes};
 console.log(n,meshes.map(m=>[m.o,m.t.length]).slice(0,150));
}
await writeFile(outFile,JSON.stringify(all));
