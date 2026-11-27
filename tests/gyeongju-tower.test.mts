import type {GlbFixture} from './glb-fixture.mts';
import { type FileHandle } from 'fs/promises';
import { type PathLike } from 'fs';
import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';import {resolve} from 'node:path';import {pathToFileURL} from 'node:url';
import { Object3D,type Object3DEventMap } from 'three';
const repo=process.env.TOWER_REPO??process.cwd(),T=(file: string)=>pathToFileURL(resolve(repo,'node_modules/three',file)).href;
const {Vector3,Raycaster,Box3}:typeof import('three')=await import(T('build/three.module.js'));
const {GLTFLoader}:typeof import('three/addons/loaders/GLTFLoader.js')=await import(T('examples/jsm/loaders/GLTFLoader.js'));
const {MeshoptDecoder}:typeof import('three/addons/libs/meshopt_decoder.module.js')=await import(T('examples/jsm/libs/meshopt_decoder.module.js'));
const [p='assets/gyeongju-tower-city.glb',baseline=resolve(repo,'assets/gyeongju.glb')]=process.argv.slice(2);
const note=parseFixture<typeof import('../data/gyeongju-tower-placement.json')>(await readFile('data/gyeongju-tower-placement.json','utf8'));const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function open(path: PathLike|FileHandle){const b=await readFile(path);const v=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');v.scene.updateMatrixWorld(true);return [v,b.byteLength] as const;}
const [[m,bytes],[base]]=await Promise.all([open(p),open(baseline)]);
assert.ok(bytes<1900000,String(bytes));
const header=m.parser.json as GlbFixture;
assert.ok(header.extensionsUsed.includes('EXT_meshopt_compression'));
assert.ok(!header.images?.length);
assert.ok(!header.nodes.some((n)=>/렌더 전용|이동|엘리베이터/.test(n.name??'')));
const old=base.scene.getObjectByName(note.terrainCutNode);const candidates:Object3D[]=[];
m.scene.traverse((o)=>{if(o.name.startsWith('GyeongjuTower_terrain_fitted_pad'))candidates.push(o)});const fresh=candidates.at(-1);assert.ok(old&&fresh);
const [x0,z0,x1,z1]=note.terrainCutWorldXZ, ray=new Raycaster();
function h(o: Object3D<Object3DEventMap>,x: number|undefined,z: number|undefined){ray.set(new Vector3(x,1,z),new Vector3(0,-1,0));return ray.intersectObject(o,true)[0]?.point.y;}
let rr=[];
for(let i=1;i<21;i++){
 const f=i/21,x=x0+(x1-x0)*f,z=z0+(z1-z0)*f;
 for(const [xx,zz] of [[x0+.000002,z],[x1-.000002,z],[x,z0+.000002],[x,z1-.000002]]){
  const a=h(old,xx,zz),b=h(fresh,xx,zz);assert.ok(a!==undefined&&b!==undefined&&Number.isFinite(a)&&Number.isFinite(b),JSON.stringify([xx,zz]));rr.push(Math.abs(a-b)*1000);
 }
}
const [e,y,n]=note.worldAnchor, ang=note.footprintModelYawDeg*Math.PI/180;
function wp(x: number,y0: number,z: number){return new Vector3(e+.001*(Math.cos(ang)*x-Math.sin(ang)*y0),y+.001*z,n-.001*(Math.sin(ang)*x+Math.cos(ang)*y0));}
function nsHit(x: number,z: number,north: number){
 const a=wp(x,north*24,z),b=wp(x,-north*24,z);
 const d=b.clone().sub(a).normalize();
 ray.set(a,d);ray.far=.052;
 return ray.intersectObject(m.scene,true).length;
}
for(const n of [-1,1]){
 for(const alt of [6.15,14.17,22.28,29.82,36.1,42,47.2,51.87,56.18,61,63.6,68.2])assert.equal(nsHit(0,alt,n),0,String(alt));
 assert.ok(nsHit(0,73.6,n)>0);
 for(const [z,w,u] of note.nineEaveProfile){
  const x=(w+u)/2;assert.equal(nsHit(x,z+.11,n),0,String(z));assert.ok(nsHit(x,z-1.26,n)>0,String(z));
 }
}
const bb=new Box3().setFromObject(m.scene,true), max=Math.max(...rr);
assert.ok(Math.abs((bb.max.y-y)*1000-82)<.006);
assert.ok(max<.0035,String(max));
console.log(JSON.stringify({sizeBytes:bytes,heightM:(bb.max.y-y)*1000,topOpeningGeometryPass:true,allNineEavesDistinguishedInBothDirections:true,pairedTerrainRays:rr.length,maxPackedRimToDsmM:max,scope:'No optical occluder, no interior geometry.'}));
