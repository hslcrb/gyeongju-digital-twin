import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {Box3,Vector3,Raycaster} from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const assets=process.env.SIPWON_CONTEXT_ASSETS??fileURLToPath(new URL('../assets',import.meta.url));
const patch=process.env.SIPWON_PATCH_ASSET??new URL('../assets/gyeongju-sipwonppang-frontage.glb',import.meta.url);
const s=JSON.parse(await readFile(new URL('../data/gyeongju-sipwonppang-frontage.json',import.meta.url)));
const [E,N,H]=s.originENHMetres,rad=Math.PI*s.localYawDeg/180,C=Math.cos(rad),S=Math.sin(rad);
async function load(path){
 const b=await readFile(path);
 const {scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'');
 scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length};
}
const city=await load(join(assets,'city-detail.glb')),base=await load(join(assets,'hwangridan-streetfronts.glb')),ext=await load(patch);
const point=(x,y,z)=>new Vector3((E+C*x-S*y)/1000,(H+z)/1000,-(N+S*x+C*y)/1000);
const reverse=v=>{
 const e=v.x*1000-E,n=-v.z*1000-N;return [C*e+S*n,-S*e+C*n,v.y*1000-H];
};
const localBounds=new Box3();
function inspect(scene,f){
 const v=new Vector3();
 scene.traverse(o=>{
  if(!o.isMesh)return;
  const p=o.geometry.attributes.position;
  for(let j=0;j<p.count;j++)f(v.fromBufferAttribute(p,j).applyMatrix4(o.matrixWorld),o);
 });
}
const root=ext.scene.getObjectByName(s.replacementNode);
inspect(root,v=>localBounds.expandByPoint(new Vector3(...reverse(v))));
test('address / installation is local, reauthored solid storefront rather than the former polygon',()=>{
 assert.equal(s.address,'포석로 1083 (황남동 278-1)');
 assert.equal(root.userData.address,s.address);
 assert.equal(root.userData.paired_legacy,s.legacyNode);
 assert.match(root.userData.placement_confidence,/approximate/);
 assert.equal(ext.parser.json.images?.length??0,0);
 assert(ext.parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert(ext.bytes>55000&&ext.bytes<240000);
 const bs=localBounds;
 assert(bs.min.x> -2.50&&bs.max.x<2.50&&bs.min.y>=-.564&&bs.max.y<3.10&&bs.max.z<5.41);
 assert(bs.max.z>5.39&&bs.min.z<-.16);
 const legacy=base.scene.getObjectByName(s.legacyNode);
 assert(legacy);
 assert(legacy.position.distanceTo(root.position)>.014,'legacy point and current photo bay must not be conflated');
 const faces=Array.from({length:5},(_,i)=>root.getObjectByName('Sipwon_Letter_0'+i+'_Face'));
 assert.equal(faces.map(x=>x?.userData?.plain_text).join(''),'경주십원빵');
 for(const n of ['Sipwon_Right_Unbranded_Information_Panel','Sipwon_Sloped_Yellow_Awning_With_Warm_Underlight','Sipwon_Closed_Exterior_Shell','Sipwon_Roof_Blade_With_Abstract_Disc'])
   assert(root.getObjectByName(n));
 const beam=root.getObjectByName('Sipwon_Seven_Weathered_Timber_Fascia_Boards');
 assert.equal(beam.userData.boards,7);
 assert.equal(root.getObjectByName('Sipwon_Plain_Number_10').userData.plain_text,'10');
});
test('existing city terrain intersects the purpose-built plinth, without changing terrain',()=>{
 const ground=city.scene.getObjectByName('terrainland'),r=new Raycaster();
 assert(ground);
 const hits=[];
 for(const x of [-2.2,0,2.2])for(const y of [0,1.2,2.85]){
  r.set(point(x,y,10),new Vector3(0,-1,0));
  const [hit]=r.intersectObject(ground);
  assert(hit,'actual city terrain must cover the whole bay');
  const dz=1000*hit.point.y-H;
  assert(dz>localBounds.min.z+.04&&dz<.12,`ground vs plinth: ${dz}`);
  hits.push(+dz.toFixed(3));
 }
 console.log({samples:hits});
});
function hitsBox(t,[xmin,xmax,ymin,ymax]){
 const mn=(ar)=>Math.min(...ar),mx=(ar)=>Math.max(...ar);
 if(mx(t.map(u=>u[0]))<xmin||mn(t.map(u=>u[0]))>xmax||mx(t.map(u=>u[1]))<ymin||mn(t.map(u=>u[1]))>ymax)return false;
 return [0,1,2].every(i=>{
  const p=t[i],q=t[(i+1)%3],u=q[1]-p[1],v=p[0]-q[0];
  const a=t.map(k=>u*k[0]+v*k[1]);
  const lo=u*(u<0?xmax:xmin)+v*(v<0?ymax:ymin);
  const hi=u*(u<0?xmin:xmax)+v*(v<0?ymin:ymax);
  return hi>=mn(a)-1e-9&&lo<=mx(a)+1e-9;
 });
}
test('both authored local street surfaces and fallback city streets leave at least 0.45m of clearance',async()=>{
 const road=await load(join(assets,'road-network-central.glb'));
 for(const [id,sc,match] of [['fallback city',city.scene,/^streets/],['central road tile',road.scene,/^(Surface_|DeckEdge_|Marking_|Guard_)/]]){
  let nearby=0,total=0;const hit=[];const v=new Vector3();
  sc.traverse(o=>{
   if(!o.isMesh||!match.test(o.name))return;const p=o.geometry.attributes.position,I=o.geometry.index;
   for(let j=0;j<(I?.count??p.count);j+=3){
    const t=[0,1,2].map(i=>reverse(v.fromBufferAttribute(p,I?.getX(j+i)??j+i).applyMatrix4(o.matrixWorld)));total++;
    if(hitsBox(t,[-8,8,-11,9]))nearby++;
    if(hitsBox(t,[localBounds.min.x-.45,localBounds.max.x+.45,localBounds.min.y-.45,localBounds.max.y+.45]))hit.push(o.name);
   }
  });
  assert(nearby>=8,`${id}: fixture must intersect the control window around the shop`);
  assert.equal(hit.length,0,`${id}: ${hit.slice(0,8)}`);
  console.log({id,total,nearby,clearanceLowerBoundMetres:.45});
 }
});
test('no neighboring detailed roof or façade projects into the storefront',()=>{
 const v=new Vector3(),collision=[];let count=0;
 city.scene.traverse(o=>{
  if(!o.isMesh||!/^(building-facades|flat-roofs|mapped-or-inferred-pitch)/.test(o.name))return;
  const p=o.geometry.attributes.position,I=o.geometry.index;
  for(let j=0;j<(I?.count??p.count);j+=3){
   const t=[0,1,2].map(i=>reverse(v.fromBufferAttribute(p,I?.getX(j+i)??j+i).applyMatrix4(o.matrixWorld)));count++;
   if(hitsBox(t,[localBounds.min.x-.1,localBounds.max.x+.1,localBounds.min.y-.1,localBounds.max.y+.1]))collision.push(o.name);
  }
 });
 assert(count>10000);
 assert.deepEqual(collision,[]);
 console.log({checkedCityTriangles:count,clearanceLowerBoundMetres:.1});
});
