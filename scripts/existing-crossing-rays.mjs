import {readFile,writeFile} from 'node:fs/promises';
import {Vector3,Raycaster,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [root,out]=process.argv.slice(2);
function ortho(x,y){
 const n=2**26,u=(225153*256+x)/n,v=(103083*256+y)/n;
 const lon=u*360-180,lat=Math.atan(Math.sinh(Math.PI*(1-2*v)))*180/Math.PI;
 return [(lon-129.211)*111320*Math.cos(35.832*Math.PI/180),(lat-35.832)*111132];
}
const list=['gyeongju.glb','city-detail.glb','gyeongju-bus-terminals-exterior.glb','road-network-central.glb','road-network-southwest.glb','road-network-northwest.glb','road-network-northeast.glb','road-network-southeast.glb','road-detail.glb','road-below-grade.glb','road-streetscape.glb','poseok-lane-markings.glb','seocheon-left-bank.glb'];
export async function assets(){
 const scenes={}, missing=[];
 for(const f of list){
   try{
    const raw=await readFile(root+'/assets/'+f);const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
    scene.updateMatrixWorld(true);scenes[f]=scene;
   }catch(e){if(e.code!=='ENOENT')throw e;missing.push(f)}
 }
 return {scenes,missing};
}
const {scenes,missing}=await assets();
const map={};
for(const [f,g]of Object.entries(scenes)){
 const range = new Box3().setFromObject(g);map[f]={bounds:[range.min.toArray(),range.max.toArray()],count:{}};
}
const samples=[];const dir=new Vector3(0,-1,0);
for(const [name,rect]of Object.entries({bus:[264,422,316,458],south:[357,671,435,708],bridge:[319,641,356,690]})){
 for(let px=rect[0];px<=rect[2];px+=2)for(let py=rect[1];py<=rect[3];py+=2){
  const xy=ortho(px,py),ray=new Raycaster(new Vector3(xy[0]/1000,.5,-xy[1]/1000),dir);
  const rec={};for(const [f,scene] of Object.entries(scenes)){
   const xs=ray.intersectObject(scene,true);
   for(const h of xs.filter((a,i)=>xs.findIndex(b=>b.object===a.object)===i)){
    const k=h.object.name;map[f].count[k]=(map[f].count[k]??0)+1;
    rec[f]??=[];rec[f].push([k,h.point.y*1000]);
   }
  }
  samples.push({zone:name,px:[px,py],xy,hit:rec});
 }
}
await writeFile(out,JSON.stringify({map,missing,samples}));console.log('missing',missing,'summary',JSON.stringify(map,null,2));
