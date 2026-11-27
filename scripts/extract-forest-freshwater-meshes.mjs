/** Project explicitly approved freshwater Blender surfaces into forest grid (metres east,north). */
import {readFile,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const [assetRoot,out]=process.argv.slice(2);
if(!assetRoot||!out)throw Error('Usage: extract-forest-freshwater-meshes.mjs assets out.json');
const root=resolve(process.env.FOREST_REPO??'.');
const link=p=>pathToFileURL(join(root,'node_modules/three',p)).href;
const {Vector3}=await import(link('build/three.module.js'));
const {GLTFLoader}=await import(link('examples/jsm/loaders/GLTFLoader.js'));
const {MeshoptDecoder}=await import(link('examples/jsm/libs/meshopt_decoder.module.js'));
const specs=[
 ['bomun','gyeongju.glb',/^수역_28419792$/],
 ['seocheon','seocheon-left-bank.glb',/^Seocheon_Local_Water_Visible_Only(?:_SouthJoin)?$/],
 ['wolji','donggung-wolji.glb',/^Wolji_Pond_OSM10997588$/]
];
const v=new Vector3(),exported=[];
for(const [id,file,accept] of specs){
 const b=await readFile(join(assetRoot,file));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 scene.updateMatrixWorld(true);
 const tri=[],names=[],dry=[],dryNodes=[];
 scene.traverse(o=>{
  if(!o.isMesh)return;
  const island=id==='wolji'&&/^Wolji_Island_[12]$/.test(o.name);
  if(!island&&!accept.test(o.name))return;
  (island?dryNodes:names).push(o.name);
  const g=o.geometry,p=g.attributes.position,index=g.index;
  for(let i=0;i<(index?.count??p.count);i+=3){
   const points=Array.from({length:3},(_,j)=>{
    v.fromBufferAttribute(p,index?.getX(i+j)??i+j).applyMatrix4(o.matrixWorld);
    return [v.x*1000,-v.z*1000];
   });
   const [a,b,c]=points;
   if(Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))>1e-7)(island?dry:tri).push(points);
  }
 });
 if(names.length!==(id==='seocheon'?2:1)||!tri.length)throw Error('Unrecognized freshwater surface: '+file);
 exported.push({id,file,sha256:createHash('sha256').update(b).digest('hex'),nodes:names,dryNodes,tri,dry});
}
await writeFile(out,JSON.stringify(exported));
