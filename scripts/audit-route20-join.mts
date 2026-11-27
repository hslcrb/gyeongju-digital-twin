import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Mesh,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [root,out]=process.argv.slice(2);
if(!out)throw Error('asset dir and output path required');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const rect=[4105,23960,4405,24290],w=new Vector3();
type Triangle=number[][];
interface AssetAudit {sha256:string;types:Record<string,Triangle[]>}
const all:{rect:number[]}&Record<string,number[]|AssetAudit>={rect};
const counts:Record<string,Record<string,number>>={};
for(const name of ['gyeongju','gyeongju-expressways',...['northeast','northwest','central','southeast','southwest'].map(p=>'road-network-'+p)]){
 const bytes=await readFile(root+'/'+name+'.glb');const hash=createHash('sha256').update(bytes).digest('hex');
 const {scene}=await loader.parseAsync(Uint8Array.from(bytes).buffer,'');scene.updateMatrixWorld(true);
 const types:AssetAudit['types']={};scene.traverse(o=>{
  if(!(o instanceof Mesh))return;
  const src=o.parent?.name?.startsWith('Expressway_')?o.parent.name:o.name;
  const material=Array.isArray(o.material)?'':o.material.name;
  const family=name==='gyeongju'?(/Copernicus.?DSM/.test(src)?src:''):name==='gyeongju-expressways'?
  (/^Expressway_(?:Main|Bridge)_20$/.test(src)&&/shoulder|rough asphalt|bridge asphalt/.test(material)?src:''):
  (/^Surface_Public_/.test(src)?src:'');
  if(!family)return;
  const p=o.geometry.getAttribute('position'),ix=o.geometry.index,col=o.geometry.getAttribute('color'),normal=o.geometry.getAttribute('normal');
  for(let a=0;a<(ix?.count??p.count);a+=3){
   const t:Triangle=[];
   for(let i=0;i<3;i++){
    const k=ix?ix.getX(a+i):a+i;
    w.fromBufferAttribute(p,k).applyMatrix4(o.matrixWorld);
    const v=[w.x*1000,-w.z*1000,w.y*1000];
    if(name==='gyeongju'&&col&&normal){
     w.fromBufferAttribute(normal,k).transformDirection(o.matrixWorld);
     v.push(col.getX(k),col.getY(k),col.getZ(k),w.x,-w.z,w.y);
    }
    t.push(v.map(n=>Math.round(n*100000)/100000));
   }
   if(Math.min(...t.map(v=>v[0]))>rect[2]||Math.max(...t.map(v=>v[0]))<rect[0]||
      Math.min(...t.map(v=>v[1]))>rect[3]||Math.max(...t.map(v=>v[1]))<rect[1])continue;
   const [x,y,z]=t;
   if(Math.abs((y[0]-x[0])*(z[1]-x[1])-(y[1]-x[1])*(z[0]-x[0]))<.00001)continue;
   (types[family]??=[]).push(t);
  }
 });
 all[name]={sha256:hash,types};
 counts[name]=Object.fromEntries(Object.entries(types).map(([tag,fs])=>[tag,fs.length]));
}
await writeFile(out,JSON.stringify(all));console.log(counts);
