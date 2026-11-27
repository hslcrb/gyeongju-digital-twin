import {readFile,writeFile} from 'node:fs/promises';
import {Mesh,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createHash} from 'node:crypto';
const [regional,roadPath,data,out]=process.argv.slice(2);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
if(!regional||!roadPath||!data||!out)throw Error('usage: regional.glb central-road.glb nogok-extract.json out.json');
type Point=[number,number,number];
type RenderedMesh={triangles:Point[][];faceIds:number[];vertexCount:number;faceCount:number};
const d=JSON.parse(await readFile(data,'utf8')) as {bridge:{xy:[number,number][]}[]};
const [a,b]=[d.bridge[0].xy[0],d.bridge[0].xy.at(-1)!];
const rect=[Math.min(a[0],b[0])-130,Math.min(a[1],b[1])-130,Math.max(a[0],b[0])+130,Math.max(a[1],b[1])+130];
const memo:Record<string,{sha:string;objects:Record<string,RenderedMesh>}>={};
for(const [k,f] of Object.entries({regional,roadPath})){
 const raw=await readFile(f),s=(await loader.parseAsync(Uint8Array.from(raw).buffer,'')).scene;s.updateMatrixWorld(true);
 const sha=createHash('sha256').update(raw).digest('hex');
 const source={sha,objects:{} as Record<string,RenderedMesh>};
 s.traverse(o=>{
  if(!(o instanceof Mesh)||!(k==='regional'?/^(?:rail|경주시_전역_·_Copernicus_DSM)$/:/^Surface_Public_/).test(o.name))return;
  const p=o.geometry.getAttribute('position'),index=o.geometry.getIndex(),n=index?.count??p.count,v=new Vector3();const triangles:Point[][]=[];const faceIds:number[]=[];
  for(let i=0;i<n;i+=3){
   const t=[0,1,2].map(j=>{v.fromBufferAttribute(p,index?index.getX(i+j):i+j).applyMatrix4(o.matrixWorld);return [v.x*1000,-v.z*1000,v.y*1000] as Point});
   if(Math.max(...t.map(a=>a[0]))<rect[0]||Math.min(...t.map(a=>a[0]))>rect[2]||Math.max(...t.map(a=>a[1]))<rect[1]||Math.min(...t.map(a=>a[1]))>rect[3])continue;
   triangles.push(t);faceIds.push(i/3);
  }
  if(triangles.length)source.objects[o.name]={triangles,faceIds,vertexCount:p.count,faceCount:n/3};
 });
 console.log(k,sha,Object.entries(source.objects).map(([name,v])=>[name,v.triangles.length,v.faceCount]));memo[k]=source;
}
await writeFile(out,JSON.stringify({rect,...memo})+'\n');
