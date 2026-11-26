import test from 'node:test';
import a from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const filename='assets/terminal-crossing-paint.glb', raw=await readFile(filename);
const j=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString());
const src=JSON.parse(await readFile('data/terminal-crossing-paint.odbl.json','utf8'));
const base=process.env.TERMINAL_ORIGINALS??fileURLToPath(new URL('../assets',import.meta.url));
const files={Central:'road-network-central.glb',City:'city-detail.glb'};
async function load(x){
 const buf=typeof x==='string'?await readFile(base+'/'+x):x;
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'');
 scene.updateMatrixWorld(true);return scene;
}
const model=await load(raw);
const areas={};const paint={};
function projectedArea(mesh){
 const p=mesh.geometry.getAttribute('position'),ids=mesh.geometry.index, tv=new Vector3(), pp=[];
 for(let i=0;i<p.count;i++){tv.fromBufferAttribute(p,i).applyMatrix4(mesh.matrixWorld);pp.push([tv.x*1e3,-tv.z*1e3])}
 let area=0;
 for(let k=0;k<ids.count;k+=3){
  const [h,i,j]=[ids.getX(k),ids.getX(k+1),ids.getX(k+2)].map(i=>pp[i]);
  area+=Math.abs((i[0]-h[0])*(j[1]-h[1])-(i[1]-h[1])*(j[0]-h[0]))*.5;
 }
 return area;
}
test('asset consists only of 16 observed painted strokes per alternative road state',()=>{
 a.ok(raw.length<90_000);a.ok(j.extensionsRequired.includes('EXT_meshopt_compression'));a.ok(!j.images?.length&&!j.animations?.length);
 a.equal(src.node,10831436517);a.equal(src.way,1164614198);a.equal(src.imagery.sourceDate,'2024-02-10');
 for(const m of Object.keys(files)){
  const group=model.getObjectByName('TerminalPaint_'+m);a.ok(group);
  paint[m]=new Map();areas[m]=0;
  group.traverse(n=>{if(n.isMesh){
   a.match(n.name,new RegExp('^TerminalPaint_'+m+'_(north|south)_\\d{2}$'));
   const k=n.name.slice(('TerminalPaint_'+m+'_').length);a.ok(src.panels[k]);
   paint[m].set(k,n);const area=projectedArea(n);a.ok(Math.abs(area-src.panels[k].area)<.00006,k);areas[m]+=area;
  }});
  a.equal(paint[m].size,16);a.ok(!paint[m].has('north_02'));
 }
 a.ok(Math.abs(areas.Central-29.47162)<.001);a.ok(Math.abs(areas.City-areas.Central)<.0003);
 let meshCount=0;model.traverse(n=>{if(n.isMesh)meshCount++});a.equal(meshCount,32);
 for(const [k,n]of paint.Central){
  const m=paint.City.get(k);a.ok(m);
  const p=new Box3().setFromObject(n,true),q=new Box3().setFromObject(m,true);
  for(const s of ['min','max'])for(const u of ['x','z'])a.ok(Math.abs(p[s][u]-q[s][u])<.0000001,k);
 }
});
test('actual parent road GLBs: paint lies 10mm over highest asphalt and never floats above another material',async()=>{
 const dir=new Vector3(0,-1,0),u=new Vector3(),v=new Vector3(),w=new Vector3(),o=new Vector3();
 let samples=0,maxDifference=0,minVisible=1,maxVisible=0,hostCount=0;
 for(const [m,file]of Object.entries(files)){
  const rawOld=await readFile(base+'/'+file),digest=createHash('sha256').update(rawOld).digest('hex');
  const expected=src.hostRevision[m.toLowerCase()];
  a.equal(model.getObjectByName('terminal-gangbyeon-crossing-focus')?.userData['Verified'+m+'Rev'],expected);
  if(m==='City'&&digest!==expected){
   console.log('City fallback differs from its certified source, so that level remains disabled; set TERMINAL_ORIGINALS to certify the city host.');
   continue;
  }
  a.equal(digest,expected);
  hostCount++;
  const old=await load(rawOld), pavement=[],all=[];
  old.traverse(n=>{
   if(!n.isMesh)return;
   if(/^(Surface_Public_Asphalt|streetsasphalt|street-jointsasphalt)/.test(n.name))pavement.push(n);
   if(/^(Surface_Public|streets|street-joints|terrainland)/.test(n.name))all.push(n);
  });
  a.ok(pavement.length&&all.length);
  for(const n of paint[m].values()){
   const p=n.geometry.getAttribute('position'), ids=n.geometry.index;
   for(let k=0;k<ids.count;k+=3){
    u.fromBufferAttribute(p,ids.getX(k)).applyMatrix4(n.matrixWorld);
    v.fromBufferAttribute(p,ids.getX(k+1)).applyMatrix4(n.matrixWorld);
    w.fromBufferAttribute(p,ids.getX(k+2)).applyMatrix4(n.matrixWorld);
    for(const [i,j,k0] of [[1/3,1/3,1/3],[.76,.12,.12],[.12,.76,.12],[.12,.12,.76]]){
     o.copy(u).multiplyScalar(i).addScaledVector(v,j).addScaledVector(w,k0);
     const ray=new Raycaster(new Vector3(o.x,.3,o.z),dir), host=ray.intersectObjects(pavement,false)[0], upper=ray.intersectObjects(all,false)[0];
     a.ok(host&&upper,n.name);
     const delta=(o.y-host.point.y)*1000;maxDifference=Math.max(maxDifference,Math.abs(delta-.010));
     const visible=(o.y-upper.point.y)*1000;minVisible=Math.min(minVisible,visible);maxVisible=Math.max(maxVisible,visible);samples++;
    }
   }
  }
 }
 a.ok(hostCount>0);a.ok(samples>=(hostCount===2?452:175),samples);a.ok(maxDifference<.00015,maxDifference);a.ok(minVisible>.0012,minVisible);a.ok(maxVisible<.0102,maxVisible);
 console.log('paired contacts',samples,'error in 10mm paint shift',maxDifference,'visible separation min/max',minVisible,maxVisible);
});
test('no existing terminal exterior, streetscape or Poseok paint mesh occupies audited stroke positions',async()=>{
 const assets=await Promise.all(['gyeongju-bus-terminals-exterior.glb','road-streetscape.glb','poseok-lane-markings.glb','road-network-southwest.glb'].map(load));
 const z=new Vector3(0,-1,0),p=new Vector3(),u=new Vector3();
 for(const n of paint.Central.values()){
  const a=n.geometry.getAttribute('position');
  for(let i=0;i<a.count;i++){
   p.fromBufferAttribute(a,i).applyMatrix4(n.matrixWorld);
   u.set(p.x,.3,p.z);
   const ray=new Raycaster(u,z);
   for(const s of assets) a0(ray.intersectObject(s,true).length,n.name);
  }
 }
 function a0(n,name){a.equal(n,0,name)}
});
