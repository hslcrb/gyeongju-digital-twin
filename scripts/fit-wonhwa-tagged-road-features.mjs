import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const add=(a,b,f=1)=>a.map((u,i)=>u+b[i]*f);
const mul=(a,s)=>a.map(x=>x*s);
const sub=(a,b)=>add(a,b,-1);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
const len=a=>Math.hypot(...a);
const unit=a=>mul(a,1/len(a));
const distance=(p,a,b)=>{const d=sub(b,a),s=dot(d,d);const t=s>0?Math.max(0,Math.min(1,dot(sub(p,a),d)/s)):0;return len(sub(p,add(a,d,t)));};
const round=(n,k=6)=>+n.toFixed(k);
const decimals=p=>p.map(n=>round(n));
const SHA=b=>createHash('sha256').update(b).digest('hex');
const down=new Vector3(0,-1,0),flat=v=>[v.x*1e3,-v.z*1e3,v.y*1e3];
export function hasMarkedNodeNear(w,nodes){
 return nodes.filter(n=>/zebra|^yes$/.test(n.tags['crossing:markings']??'')||/marked|zebra|uncontrolled/.test(n.tags.crossing??''))
   .map(n=>[n.id,Math.min(...w.xy.slice(1).map((q,i)=>distance(n.xy,w.xy[i],q)))])
   .filter(([,d])=>d<9.5).sort((a,b)=>a[1]-b[1]);
}
export async function fitRoadFeatures(source,asset){
 assert.equal(source.license,'ODbL-1.0');
 assert.deepEqual(source.projectionOrigin,[129.211,35.832]);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(asset).buffer,'');
 scene.updateMatrixWorld(true);const surfaces=[],walk=[],drive=[];
 scene.traverse(o=>{
  if(!o.isMesh||!/^Surface_Public_/.test(o.name))return;
  surfaces.push(o);
  if(/Asphalt|Concrete/.test(o.name))drive.push(o);
  if(/Pavers|Gravel/.test(o.name))walk.push(o);
 });
 assert(drive.length>=5&&walk.length>=4,'central network layers unavailable');
 const r=new Raycaster();
 function hit(q,layer){
  r.set(new Vector3(q[0]*.001,2,-q[1]*.001),down);
  const h=r.intersectObjects(layer,false)[0];
  return h?{xyz:flat(h.point),mesh:h.object.name,triangle:h.faceIndex}:null;
 }
 const crossings=[],withheldCrossings=[],bollards=[],withheldBollards=[];
 function skip(w,reason,extra={}){
  withheldCrossings.push({id:w.id,reason,...extra});
 }
 for(const w of source.streetCrossingWays){
  if(!w.public||w.tags['crossing:markings']!=='zebra'){skip(w,'not-explicit-public-zebra');continue;}
  const near=hasMarkedNodeNear(w,source.crossingNodes);
  if(near.length){skip(w,'possible-existing-node-marking',{nearbyMarkedNodes:near.map(([id])=>id)});continue;}
  if(!w.hostOSMWays.length){skip(w,'no-public-vehicle-host-with-shared-node');continue;}
  const a=w.xy[0],b=w.xy.at(-1),cross=unit(sub(b,a));
  const stations=w.xy.reduce((arr,p,i)=>arr.concat(!i?0:arr.at(-1)+len(sub(p,w.xy[i-1]))),[]);
  const length=stations.at(-1);
  if(length<5||length>28||w.xy.some(q=>distance(q,a,b)>1.10)){skip(w,'curved-or-long-divided-footway');continue;}
  const at=t=>{
   const i=Math.max(1,stations.findIndex(v=>v>=t));
   return add(w.xy[i-1],unit(sub(w.xy[i],w.xy[i-1])),t-stations[i-1]);
  };
  const axes=w.hostOSMWays.map(h=>unit(sub(h.axisNeighbourXY[1],h.axisNeighbourXY[0])));
  if(axes.some(h=>Math.abs(dot(h,cross))>.45||Math.abs(dot(h,axes[0]))<.94)){skip(w,'ambiguous-same-level-heading');continue;}
  const right=[cross[1],-cross[0]];
  const along=dot(right,axes[0])<0?mul(axes[0],-1):axes[0];
  const run=[];
  for(let t=.30;t<length-.29;t+=.22){
   const q=at(t);const h=hit(q,drive);
   if(h)run.push(t);
  }
  if(!run.length){skip(w,'no-physical-asphalt');continue;}
  const ranges=[[run[0]]];
  for(let i=1;i<run.length;i++){
   const runLast=ranges.at(-1);
   if(run[i]-run[i-1]>.280)ranges.push([run[i]]);else runLast.push(run[i]);
  }
  // Do not bridge multiple disjoint pavement runs or assume an island is paved.
  if(ranges.length!==1){skip(w,'disconnected-pavement-evidence');continue;}
  const start=run[0]+.24,last=run.at(-1)-.24;
  const pitch=.86,stripeWidth=.40,width=3.05,s=8,rows=3;const strips=[];
  if(last-start<3.2){skip(w,'physical-span-short');continue;}
  const slots=1+Math.floor((last-start-stripeWidth)/pitch);
  const first=(start+last-(slots-1)*pitch-stripeWidth)/2;
  for(let i=0;i<slots;i++){
   const t=first+i*pitch;
   const grid=[];let flatten=true;
   for(let ii=0;ii<rows;ii++)for(let jj=0;jj<s;jj++){
    const q=add(at(t+stripeWidth*ii/(rows-1)),along,width*(jj/(s-1)-.5));
    const h=hit(q,drive),other=hit(q,surfaces);
    if(!h||other.xyz[2]-h.xyz[2]>.045||other.xyz[2]-h.xyz[2]<-.005){flatten=false;continue;}
    grid.push({host:other.mesh,triangle:other.triangle,xyz:decimals(other.xyz)});
   }
   if(flatten&&grid.length===rows*s)strips.push(grid);
  }
  if(strips.length<4||strips.length/slots<.78){skip(w,'strip-corners-not-fitted-to-pavement',{slots,passed:strips.length});continue;}
  crossings.push({id:w.id,highwayNames:[...new Set(w.hostOSMWays.map(q=>q.roadTags.name).filter(Boolean))],sourceTags:w.tags,sourceWays:w.hostOSMWays.map(x=>x.id),walkAxis:decimals(cross),hostAxis:decimals(along),crossingLengthM:round(length,3),pavementCentreRunM:[round(run[0],3),round(run.at(-1),3)],gridShape:[rows,s],strips,paintWidthM:stripeWidth,approxRunSpacingM:pitch,approxStripeLengthM:width});
 }
 for(const n of source.bollards){
  const skip=reason=>withheldBollards.push({id:n.id,reason});
  if(n.tags.bollard!=='fixed'||n.pedestrianHost.length!==1||n.motorOrUnclearHost.length){skip('no-unambiguous-fixed-public-pedestrian-host');continue;}
  const foot=hit(n.xy,walk);
  if(!foot||hit(n.xy,drive)){skip('no-unambiguous-path-surface');continue;}
  const ring=Array.from({length:8},(_,i)=>add(n.xy,[Math.cos(i*Math.PI/4),Math.sin(i*Math.PI/4)],.22));
  if(ring.some(q=>hit(q,drive)||hit(q,walk)?.mesh!==foot.mesh)){skip('foundation-reaches-road-or-uncertain-path');continue;}
  bollards.push({id:n.id,xy:n.xy,sourceTags:n.tags,sourceWay:n.pedestrianHost[0].id,host:foot.mesh,xyz:decimals(foot.xyz),triangle:foot.triangle});
 }
 return {provenance:{publicSnapshotSHA256:source.rawSha256,roadAsset:'road-network-central.glb',roadSHA256:SHA(asset),coordinateUnit:'metres in evidence; kilometres +Z up in Blender'},
  model:{visualOnly:true,offsetM:[-.004,.010],bollardStylesApproximate:true},
  crossings,bollards,withheldCrossings,withheldBollards};
}
if(process.argv[1]&&fileURLToPath(import.meta.url)===resolve(process.argv[1])){
 const [src,asset,out]=process.argv.slice(2);
 const s=await fitRoadFeatures(JSON.parse(await readFile(src)),await readFile(asset));
 await writeFile(out,JSON.stringify(s,null,2)+'\n');
 console.log({accepted:s.crossings.map(w=>[w.id,w.strips.length]),withheld:s.withheldCrossings,bol:s.bollards.map(n=>n.id)});
}
