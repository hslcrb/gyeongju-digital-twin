/** Compare the actual surfaces at exact pinned route points, not broad box overlap. */
import {createHash} from 'node:crypto';
import {existsSync,readFileSync} from 'node:fs';
import {join} from 'node:path';
import {gunzipSync} from 'node:zlib';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const root=process.argv[2]||new URL('../',import.meta.url).pathname;
const src=JSON.parse(gunzipSync(readFileSync(join(root,'data/gampo-corridor-osm.odbl.json.gz'))));
const route=src.links.find(s=>s.id===1200047854);
if(route?.kind!=='primary'||route.classification!=='surface')throw Error('Pinned route changed');
const region=[4150,1600,5100,2420];
const sample=[];
for(let i=1;i<route.points.length;i++){
 const [ax,ay]=route.points[i-1],[bx,by]=route.points[i],dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy);
 const n=Math.ceil(d/5);
 for(let j=0;j<n;j++){
  const x=ax+j*dx/n,y=ay+j*dy/n;
  if(x>=region[0]&&x<=region[2]&&y>=region[1]&&y<=region[3])sample.push({x,y,nx:-dy/d,ny:dx/d});
 }
}
const layers=[
 ['regional','gyeongju.glb',/^primary(?:$|_)/],
 ['route','gampo-corridor.glb',/^국도4호선_포장_메시$/],
 ['northeast','road-network-northeast.glb',/^Surface_Public_Asphalt_/],
];
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const base=new Vector3(),owners=new Map();
for(const [tag,file,pattern] of layers){
 const p=join(root,'assets',file);
 if(!existsSync(p))continue;
 const bytes=readFileSync(p),{scene}=await loader.parseAsync(Uint8Array.from(bytes).buffer,'');
 scene.updateMatrixWorld(true);
 const top=[];
 scene.traverse(o=>{
  if(!o.isMesh||!pattern.test(o.name))return;
  const pos=o.geometry.getAttribute('position'),idx=o.geometry.index;
  const n=idx?.count??pos.count;
  const point=i=>{
   base.fromBufferAttribute(pos,idx?idx.getX(i):i).applyMatrix4(o.matrixWorld);
   return [base.x*1000,-base.z*1000,base.y*1000];
  };
  for(let i=0;i+2<n;i+=3){
   const a=point(i),b=point(i+1),c=point(i+2);
   const xmin=Math.min(a[0],b[0],c[0]),ymin=Math.min(a[1],b[1],c[1]);
   const xmax=Math.max(a[0],b[0],c[0]),ymax=Math.max(a[1],b[1],c[1]);
   if(xmax<region[0]-5||ymax<region[1]-5||xmin>region[2]+5||ymin>region[3]+5)continue;
   const normal=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
   if(normal>.001)top.push({a,b,c,normal,xmin,ymin,xmax,ymax});
  }
 });
 owners.set(tag,{sha:createHash('sha256').update(bytes).digest('hex'),top});
}
function ray(top,x,y){
 let best;
 for(const {a,b,c,normal,xmin,ymin,xmax,ymax} of top){
  if(x<xmin||x>xmax||y<ymin||y>ymax)continue;
  const px=x-a[0],py=y-a[1];
  const u=((c[1]-a[1])*px-(c[0]-a[0])*py)/normal;
  const v=((b[0]-a[0])*py-(b[1]-a[1])*px)/normal;
  if(u<0||v<0||u+v>1)continue;
  const height=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
  if(best===undefined||height>best)best=height;
 }
 return best;
}
const sampledOffsets=[-3,0,3];
const rows=sample.flatMap(({x,y,nx,ny})=>sampledOffsets.map(d=>{
 const e=x+d*nx,n=y+d*ny;
 const heights=Object.fromEntries([...owners].map(([tag,o])=>{
   const z=ray(o.top,e,n);return [tag,z!==undefined?+z.toFixed(3):null];
 }));
 return {xy:[+e.toFixed(3),+n.toFixed(3)],offset:d,heights};
}));
const summary={};
for(const other of ['regional','northeast']){
 const on=rows.filter(r=>r.heights.route!=null&&r.heights[other]!=null);
 const diffs=on.map(r=>+Math.abs(r.heights.route-r.heights[other]).toFixed(3)).sort((a,b)=>a-b);
 summary[other]={coincidingSamples:on.length,gapMetres:diffs.length?[diffs[0],diffs[diffs.length>>1],diffs.at(-1)]:null,
  aboveOneMetre:diffs.filter(x=>x>1).length};
}
console.log(JSON.stringify({way:route.id,route:route.name,sourceRegionE_N:region,missing:layers.filter(([tag])=>!owners.has(tag)).map(([,name])=>name),
 samples:rows.length,summary,owners:Object.fromEntries([...owners].map(([tag,{sha,top}])=>[tag,{sha,nearTriangles:top.length}])),rows},null,2));
