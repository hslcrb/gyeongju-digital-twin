/** Export only existing asphalt triangles whose extents touch the city-hall public foreground. */
import {readFile,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';import {pathToFileURL} from 'node:url';
const [target,...sources]=process.argv.slice(2);
if(!target||sources.length!==2)throw Error('usage: out.json road-network-central.glb road-network-northeast.glb');
const src=resolve(process.env.CITYHALL_REPO??'.');
const p=(f:string)=>pathToFileURL(join(src,'node_modules/three',f)).href;
const {Vector3,Mesh}=await import(p('build/three.module.js')) as typeof import('three');
const {GLTFLoader}=await import(p('examples/jsm/loaders/GLTFLoader.js')) as typeof import('three/addons/loaders/GLTFLoader.js');
const {MeshoptDecoder}=await import(p('examples/jsm/libs/meshopt_decoder.module.js')) as typeof import('three/addons/libs/meshopt_decoder.module.js');
const E=1249.4177,N=2693.1673,H=96.24335,A=-.01140869,C=Math.cos(A),S=Math.sin(A);
const triangles:number[][][]=[],v=new Vector3();
for(const file of sources){
 const b=await readFile(file),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateMatrixWorld(true);
 scene.traverse(o=>{
  if(!(o instanceof Mesh)||!/^Surface_Public_Asphalt/.test(o.name))return;
  const {position:pos}=o.geometry.attributes,index=o.geometry.index;
  for(let i=0;i<(index?.count??pos.count);i+=3){
   const t=Array.from({length:3},(_,j)=>{
    v.fromBufferAttribute(pos,index?.getX(i+j)??i+j).applyMatrix4(o.matrixWorld);
    const dx=v.x*1000-E,dy=-v.z*1000-N;
    return [C*dx+S*dy,-S*dx+C*dy,v.y*1000-H];
   });
   const X=t.map(q=>q[0]),Y=t.map(q=>q[1]);
   if(Math.min(...X)>35||Math.max(...X)<-45||Math.min(...Y)>-25||Math.max(...Y)<-69)continue;
   const area=t.reduce((a,[x,y],k)=>a+x*t[(k+1)%3][1]-y*t[(k+1)%3][0],0);
   if(Math.abs(area)<1e-6)continue;
   triangles.push(area>0?t:t.reverse());
  }
 });
}
if(!triangles.length)throw Error('No local asphalt geometry');
await writeFile(target,JSON.stringify({source:'Existing central/northeast public asphalt geometry, converted into campus local metres',triangles})+'\n');
console.log({count:triangles.length});
