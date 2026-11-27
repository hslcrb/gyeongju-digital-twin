import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {gunzipSync} from 'node:zlib';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Mesh} from 'three';

const bytes=(n:string)=>readFile(new URL('../'+n,import.meta.url));
const SHORE_SITES:Record<string,[number,number,number]>={Najeong:[564995118,25306,5419],Jeonchon:[564995119,25324,4935],Oryu:[569372453,26960,1151]};
test('all three actual OSM beach polygon identifiers and extents are preserved',async()=>{
 const d=parseFixture<{beachSites:Record<string,{osm:number;sandAreaM2:number;wetSandAreaM2:number}>;coast:unknown[];meshes:Record<string,[[number,number,number][],unknown[],unknown[]]>;stockPineCounts:Record<string,number>}>(gunzipSync(await bytes('data/gampo-nature-shore.json.gz')).toString());
 assert.equal(Object.keys(d.beachSites).length,3);
 assert.equal(d.coast.length,3);
 for(const [name,[id,x,z]] of Object.entries(SHORE_SITES)){
  const site=d.beachSites[name];
  assert.equal(site.osm,id);
  assert.ok(site.sandAreaM2>15000&&site.wetSandAreaM2>1400&&site.wetSandAreaM2/site.sandAreaM2<.25);
  for(const kind of ['BeachDry','BeachWet']){
   const [points,faces,colors]=d.meshes[kind+'_'+name];
   assert.ok(points.length>200&&faces.length>300);
   assert.equal(points.length,colors.length)
   assert.ok(points.every(([px,py,pz])=>Math.abs(px-x)<230&&Math.abs(-py-z)<440&&Number.isFinite(pz)));
  }
 }
 assert.equal(d.stockPineCounts.Oryu,90);
 assert.equal(d.stockPineCounts.Jeonchon,56);
});

test('actual Meshopt GLB carries land, beach bands, separate north/south ocean colours and rock meshes with no dummy trees or image calls',async()=>{
 const b=await bytes('assets/gampo-nature-coast.glb');
 const document=parseFixture<{extensionsUsed:string[];buffers:{uri?:string}[];images?:unknown[]}>(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(document.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(document.buffers.every(g=>!g.uri));
 assert.ok(!document.images?.length);
 assert.ok(b.length<300*1024);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 const found=new Map<string,Mesh>();scene.traverse(o=>{if(o instanceof Mesh)found.set(o.name,o)});
 assert.equal(found.size,15);assert.ok(![...found].some(([key])=>/Tree|Pine|Trunk/.test(key)));
 assert.ok(['남부','북부','암벽'].every(n=>found.has('Terrain_GampoNature_'+n)&&found.has('동해_수평면_자연해안_'+n)));
 for(const [name,[_,x,z]] of Object.entries(SHORE_SITES)){
  const beach=found.get('BeachDry_'+name);assert.ok(beach);
  const b=new Box3().setFromObject(beach);
  assert.ok(x>=b.min.x*1000&&x<=b.max.x*1000&&z>=b.min.z*1000&&z<=b.max.z*1000);
 }
 for(const [name,o] of found){
  const n=o.geometry.attributes.normal,c=o.geometry.attributes.color;
  assert.ok(n.count>100&&c.count===n.count,name);
  if(name.startsWith('동해_')){
   assert.ok(n.getY(0)>.98);
   const b=new Box3().setFromObject(o);
   assert.ok(b.min.y>=-.000801&&b.max.y<.00001);
   let g0=100,g1=-1;for(let i=0;i<c.count;i++){g0=Math.min(g0,c.getY(i));g1=Math.max(g1,c.getY(i))}
   assert.ok(g1-g0>.055,'shallow tint survives packing');
  }
 }
 for(const key of ['RockShelf_Songdaemal','RockGrotto_Saryong','RockGrotto_Danyong'])assert.ok(found.has(key));
});
