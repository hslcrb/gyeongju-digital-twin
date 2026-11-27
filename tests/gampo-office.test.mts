import {parseFixture} from './fixture-json.mts';
import type {ProxyFaceSpec} from '../src/proxy-triangles.ts';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Mesh,Box3,DoubleSide,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const json=async <T,>(path:string)=>parseFixture<T>(await readFile(path,'utf8'));
const ref=await json<typeof import('../data/gampo-office-footing.json')>('data/gampo-office-footing.json'),mask=await json<ProxyFaceSpec>('src/gampo-office-proxy.json');
const [place]=await json<typeof import('../src/gampo-office-place.json')>('src/gampo-office-place.json');
const asset=async (name: string)=>{
 const b=await readFile('assets/'+name),array=Uint8Array.from(b).buffer;
 const header=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)).toString());
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(array,'');scene.updateMatrixWorld(true);
 return {b,scene,header};
};
const C=Math.cos(ref.yaw),S=Math.sin(ref.yaw);
const world=(x: number,y: number,z: number)=>new Vector3((ref.center[0]+C*x-S*y)*.001,z*.001,-(ref.center[1]+S*x+C*y)*.001);
const local=(v: Vector3)=>{const x=v.x*1000-ref.center[0],y=-v.z*1000-ref.center[1];return [C*x+S*y,-S*x+C*y,v.y*1000]};
test('public edition, local DTM ray/road sep, and exact signed proxy owner',async()=>{
 const {b,scene}=await asset('gampo.glb');
 assert.equal(createHash('sha256').update(b).digest('hex'),mask.cityDetailSha256);
 assert.equal(ref.owner,1499891752);
 assert.equal(place.id,'gampo-office');assert.equal(place.source,'https://www.gyeongju.go.kr/village/gampo/page.do?mnu_uid=352');
 const ray=new Raycaster(),terrain=scene.getObjectByName('감포_일대_·_해안선_따라_절단한_DSM');
 assert(terrain);
 for(const [x,y,z] of [[0,0,ref.focus],...ref.footing,...ref.front]){
  assert(x!==null&&y!==null&&z!==null);
  ray.set(world(x,y,110),new Vector3(0,-1,0));
  const [g]=ray.intersectObject(terrain,false);assert.ok(g);
  assert.ok(Math.abs(g.point.y*1000-z)<.002);
 }
 assert.ok(ref.front.every((r)=>r[3]===null),'no shared road occupies the shallow façade footprint');
 for(const [name,faces] of Object.entries(mask.trianglesByMesh)){
  const mesh=scene.getObjectByName(name);assert(mesh instanceof Mesh);
  const g=mesh.geometry,index=g.index;assert(index);
  assert.equal(g.groups.length,0);
  assert.equal(index.count/3,mask.meshCounts[name].triangleCount);
  assert.equal(g.attributes.position.count,mask.meshCounts[name].vertexCount);
  const corners=new Set();const verified=[];
  for(let i=0;i<index.count;i+=3){
   const points=Array.from({length:3},(_,j)=>local(new Vector3().fromBufferAttribute(g.attributes.position,index.getX(i+j)).applyMatrix4(mesh.matrixWorld)));
   const owners=points.map(p=>ref.localRing.findIndex((q: number[])=>Math.hypot(p[0]-q[0],p[1]-q[1])<.89));
   if(owners.some(x=>x<0))continue;
   verified.push(i/3);owners.forEach(x=>corners.add(x));
   assert.ok(points.every(p=>p[2]>=39 && p[2]<=43.458));
   assert.ok(points.some(p=>Math.abs(p[2]-43.45703125)<1e-4));
  }
  assert.deepEqual(verified,faces);assert.equal(corners.size,4);
 }
});
test('dedicated Meshopt model dimensions, blue arch, local anchors, and no close overlaps',async()=>{
 const {b,scene,header}=await asset('gampo-office.glb');
 assert.ok(b.length<210_000);assert.ok(header.extensionsUsed.some((x: string|string[])=>x.includes('meshopt')));
 const materials=new Set(),positions: number[][]=[];
 scene.traverse(v=>{
  if(!(v instanceof Mesh))return;
  for(const m of [v.material].flat()){
   assert.equal(m.transparent,false);assert.equal(m.side===DoubleSide,true);
   materials.add(m.name);
  }
  for(let i=0;i<v.geometry.attributes.position.count;i++)
   positions.push(local(new Vector3().fromBufferAttribute(v.geometry.attributes.position,i).applyMatrix4(v.matrixWorld)));
 });
 const span=(b: number)=>Math.max(...positions.map(v=>v[b]))-Math.min(...positions.map(v=>v[b]));
 assert.ok(span(0)>43&&span(0)<45);assert.ok(span(1)>17&&span(1)<18);
 assert.ok(positions.every(p=>p[2]>38.3&&p[2]<52.75));
 assert.ok(materials.has('dark-blue')&&materials.has('sky-blue')&&materials.has('canopy'));
 const ray=new Raycaster(world(-.8,-19,40.94+9.15),new Vector3(-S,0,-C));
 const glass=ray.intersectObject(scene,true)[0];
 assert.ok(glass?.object instanceof Mesh&&!Array.isArray(glass.object.material)&&/^(?:blue|sky-blue|dark-blue)$/.test(glass.object.material.name));
 assert.ok(Math.abs(local(glass.point)[1]+6.607)<.09);
 const bbox=new Box3().setFromObject(scene),other=['gampo-public-market-exterior-city.glb','gampo-yonggul-exterior-city.glb','gampo-yongoreum-plaza.glb','gampo-south-breakwater-lighthouse-city.glb'];
 for(const name of other){
  const {scene}=await asset(name);assert.ok(!bbox.intersectsBox(new Box3().setFromObject(scene)),name);
 }
});
