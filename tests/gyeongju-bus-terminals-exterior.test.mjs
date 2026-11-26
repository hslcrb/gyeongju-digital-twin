import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {Raycaster,Vector3} from 'three';
import {deriveBusCurrentProxy,deriveGyochonCurrentProxy} from '../scripts/derive-gyochon-proxy-triangles.mjs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(x)=>readFileSync(new URL('../'+x,import.meta.url));
const data=JSON.parse(read('data/gyeongju-bus-terminals-exterior.json'));
const context=JSON.parse(read('data/gyeongju-bus-terminal-context.json'));
const localMask=JSON.parse(read('data/gyeongju-bus-terminal-proxy-triangles.json'));
const p=JSON.parse(read('src/gyeongju-bus-terminals-exterior-places.json'));
const Xfactor=111320*Math.cos(35.832*Math.PI/180);
const world=(q,[x,y])=>{
 const a=q.rotationDegrees*Math.PI/180,c=Math.cos(a),s=Math.sin(a);
 return [q.center[0]+c*x-s*y,q.center[1]+s*x+c*y];
};
const load=async (x)=>((await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(
 x.buffer.slice(x.byteOffset,x.byteOffset+x.byteLength),'')).scene);

test('distinct bus facilities, two map selection targets and matching posted addresses',()=>{
 const {express:a,intercity:b}=data.buildings;
 assert.deepEqual([a.way,b.way],[1334007334,1334007333]);
 assert.equal(a.address,'경주시 태종로685번길 2');assert.equal(b.address,'경주시 강변로 184');
 const d=Math.hypot(a.center[0]-b.center[0],a.center[1]-b.center[1]);
 assert.ok(d>155&&d<165);
 assert.deepEqual(p.map(k=>k.id),['busterminal','intercity-bus-terminal']);
 assert.deepEqual(p.map(k=>k.eyeOffsetMetres),[[27,15,46],[-46,14,31]]);
 for(const q of [a,b]){
  for(let i=0;i<q.wgs84.length;i++){
   const [x,y]=world(q,q.localMeters[i]),[lon,lat]=q.wgs84[i];
   assert.ok(Math.abs(x-(lon-129.211)*Xfactor)<.000001&&Math.abs(y-(lat-35.832)*111132)<.000001);
  }
 }
 assert.ok(context.ground.length>=20);
 assert.equal(Object.values(context.provenance)[0],localMask.cityDetailSha256,'snapshot used for both ground and proxy proof');
});

test('public exterior GLB owns exact footprint witnesses, two labels and separate photographed materials',async()=>{
 const bytes=read('assets/gyeongju-bus-terminals-exterior.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.equal(bytes.readUInt32LE(8),bytes.length);
 assert.ok(bytes.length<700_000);
 const root=await load(bytes);root.updateMatrixWorld(true);
 const n=(key)=>root.getObjectByName(key);
 assert.ok(n('Express_OSM1334007334_SouthPublicVolume')&&n('Express_OSM1334007334_LowRoofNorthReturn'));
 assert.ok(n('Intercity_OSM1334007333_PublicOpaqueEnvelope'));
 assert.ok(n('Intercity_PhotographedBluePublicCanopy')&&n('Intercity_Photographed_Concentric_Stone_Bands'));
 for(const [site,q] of Object.entries(data.buildings)){
  const key=site[0].toUpperCase()+site.slice(1);
  assert.ok(n(key+'_Own_Korean_Name_Mesh'));
  const pts=[];
  n(key+'_ExactMappedFoundationEdge').traverse(m=>{
   if(!m.isMesh)return;
   const po=m.geometry.attributes.position;
   for(let i=0;i<po.count;i++){
    const a=new Vector3().fromBufferAttribute(po,i).applyMatrix4(m.matrixWorld);
    pts.push([a.x*1000,-a.z*1000]);
   }
  });
  for(const v of q.localMeters){
   const [x,y]=world(q,v);assert.ok(pts.some(c=>Math.hypot(c[0]-x,c[1]-y)<.006),`source vertex ${site}`);
  }
 }
 root.traverse(o=>assert.ok(!/preview|schedule|security|cctv|operator|interior|trackbay|arrivalroute/i.test(o.name),o.name));
});
test('47 exactly source-owned baseline indices only, three node sequences and hash-locked fallback',async()=>{
 const bytes=process.env.BASE_CITY_GLTF?readFileSync(process.env.BASE_CITY_GLTF):read('assets/city-detail.glb');
 const mask=await deriveBusCurrentProxy(bytes);
 assert.equal(createHash('sha256').update(bytes).digest('hex'),mask.cityDetailSha256);
 assert.deepEqual(Object.keys(mask.ownerTriangles).map(Number),[1334007333,1334007334]);
 const root=await load(bytes);let dropped=0;
 for(const [key,ord] of Object.entries(mask.trianglesByMesh)){
  const o=root.getObjectByName(key);assert.ok(o?.isMesh&&o.geometry.index);
  const idx=o.geometry.index;assert.equal(idx.count/3,mask.meshCounts[key].triangleCount);
  assert.equal(o.geometry.attributes.position.count,mask.meshCounts[key].vertexCount);
  const omit=new Set(ord);assert.equal(omit.size,ord.length);
  assert.ok(ord.every(i=>Number.isInteger(i)&&i>=0&&i*3+2<idx.count));
  const hashes=new Map();
  for(const isOld of [true,false]){
   const b=Buffer.alloc((idx.count-(isOld?0:ord.length*3))*4);
   let write=0;
   for(let j=0;j<idx.count;j++){
    if(!isOld&&omit.has(Math.floor(j/3)))continue;
    b.writeUInt32LE(idx.getX(j),4*write++);
   }
   hashes.set(isOld,createHash('sha256').update(b).digest('hex'));
  }
  assert.equal(hashes.get(true),mask.meshCounts[key].originalIndexSha256LE);
  assert.equal(hashes.get(false),mask.meshCounts[key].retainedIndexSha256LE);
  dropped+=ord.length;
 }
 assert.equal(dropped,47);
 assert.equal(Object.keys(mask.trianglesByMesh).length,3);
});


test('both terminals keep exact nearby foundations on the active city asset and do not reuse Choi facade faces',async()=>{
 const bytes=read('assets/city-detail.glb');
 const [bus,choi,city]=await Promise.all([deriveBusCurrentProxy(bytes),deriveGyochonCurrentProxy(bytes),load(bytes)]);
 city.updateMatrixWorld(true);
 for(const [key,indices] of Object.entries(bus.trianglesByMesh)){
  const b=new Set(choi.trianglesByMesh[key]??[]);
  assert.ok(indices.every(i=>!b.has(i)));
 }
 const terrain=city.getObjectByName('terrainland');
 assert.ok(terrain?.isMesh);
 const ray=new Raycaster(),down=new Vector3(0,-1,0);
 for(const tri of context.ground){
   const [x,y,z]=tri[0].map((_,i)=>tri.reduce((n,v)=>n+v[i],0)/3);
   ray.set(new Vector3(x/1000,.35,-y/1000),down);
   const hit=ray.intersectObject(terrain,false)[0];
   assert.ok(hit&&Math.abs(hit.point.y*1000-z)<.025,`city grounding drift near ${x},${y}`);
 }
});
