import test from 'node:test';
import a from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {Vector3,Raycaster,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=new URL('../',import.meta.url);
const readj=f=>JSON.parse(read(new URL(f,root)));
const d=readj('data/bomun-stage-exterior.odbl.json'),place=readj('src/bomun-stage-place.json')[0];
const b=read(new URL('assets/bomun-stage-exterior.glb',root));
const meta=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)).toString());
const parse=async bytes=>(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;
const scene=await parse(b);scene.updateMatrixWorld(true);
const node=(prefix,sc=scene)=>{let found;sc.traverse(o=>{if(o.name.startsWith(prefix)&&!found)found=o});return found;};
const names=new Set();scene.traverse(o=>{if(o.name)names.add(o.name);});
const bounds=o=>new Box3().setFromObject(o);
const ray=(p,o)=>new Raycaster(new Vector3(p[0]/1000,.5,-p[1]/1000),new Vector3(0,-1,0),0,1).intersectObject(o,true)[0]?.point.y*1000;
const close=(x,y,e=.08)=>a.ok(Math.abs(x-y)<e,`${x} is not near ${y}`);
test('OSM control and photo centre are explicitly distinct; mesh local dimensions and water clearance exist',()=>{
  a.equal(d.siteNode,4166641691);a.equal(d.lakeWay,28419792);a.equal(d.requiresTerrainOrWaterClip,false);
  a.deepEqual(place.xy,d.points.stageTarget);
  const [x,y]=d.points.stageTarget,pin=d.points.pin;
  a.ok(Math.hypot(x-pin[0],y-pin[1])>63&&Math.hypot(x-pin[0],y-pin[1])<70);
  const focus=node('bomun-stage-focus');
  close(focus.position.x*1000,x);close(-focus.position.z*1000,y);close(focus.position.y*1000,d.publishedProjectWaterPlaneM);
  const p=node('보문_무대_플랫폼'),t=node('공연장_서편_백색_첨탑');
  const p0=bounds(p),p1=bounds(t),W=d.publishedProjectWaterPlaneM;
  close(p0.max.y*1000,W+1.96);
  a.ok(p0.min.y*1000<W&&p1.max.y*1000>W+24);
  a.equal(meta.images?.length||0,0);a.ok(![...names].some(n=>/검수용|DSM|수역_28419792/.test(n)));
});
test('physical terraces, canopy, seat groups and ring plaza have separate geometry',()=>{
 const W=d.publishedProjectWaterPlaneM, roof=node('흰_캐노피'),terrace=node('보문_호반_계단식'),plaza=node('공연장_바로_뒤'),seats=node('색상_객석');
 a.ok(bounds(roof).min.y*1000>W+10);a.ok(bounds(terrace).max.y*1000>W+7.3);
 const names=[];seats.traverse(o=>{if(o.isMesh)names.push(o.material.name);});a.equal(new Set(names).size,5);
 const z=ray(d.points.PlazaRings,plaza);a.ok(z>W+.30&&z<W+8);
 a.ok(Number.isFinite(ray([5702,2039],node('보문_무대_플랫폼'))));
 a.ok(!Number.isFinite(ray([5647,2018],node('보문_무대_플랫폼'))));
});
test('original regional Bomun Lake plane remains the alignment datum',async()=>{
 const r=process.env.BOMUN_REPO ? new URL('file://'+process.env.BOMUN_REPO.replace(/\/$/,'')+'/assets/gyeongju.glb') : new URL('assets/gyeongju.glb',root);
 let bytes;try{bytes=read(r);}catch(err){if(err.code==='ENOENT')return;throw err;}
 const sc=await parse(bytes);sc.updateMatrixWorld(true);
 const lake=node('수역_28419792',sc),b=bounds(lake);
 close(b.min.y*1000,d.publishedProjectWaterPlaneM,.02);close(b.max.y*1000,d.publishedProjectWaterPlaneM,.02);
 a.ok((b.max.x-b.min.x)*1000>1650);
});
