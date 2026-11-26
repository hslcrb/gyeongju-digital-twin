import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';import {resolve} from 'node:path';import {pathToFileURL} from 'node:url';
const repo=process.env.TOWER_REPO??process.cwd(),T=(file)=>pathToFileURL(resolve(repo,'node_modules/three',file)).href;
const {Vector3,Raycaster,Box3}=await import(T('build/three.module.js'));
const {GLTFLoader}=await import(T('examples/jsm/loaders/GLTFLoader.js'));
const {MeshoptDecoder}=await import(T('examples/jsm/libs/meshopt_decoder.module.js'));
const [p='assets/gyeongju-tower-city.glb',baseline=resolve(repo,'assets/gyeongju.glb')]=process.argv.slice(2);
const note=JSON.parse(await readFile('data/gyeongju-tower-placement.json','utf8'));const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function open(path){const b=await readFile(path);const v=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');v.scene.updateMatrixWorld(true);return [v,b.byteLength];}
const [[m,bytes],[base]]=await Promise.all([open(p),open(baseline)]);
assert.ok(bytes<1900000,bytes);
assert.ok(m.parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
assert.ok(!m.parser.json.images?.length);
assert.ok(!m.parser.json.nodes.some(n=>/렌더 전용|이동|엘리베이터/.test(n.name??'')));
const old=base.scene.getObjectByName(note.terrainCutNode);let fresh;
m.scene.traverse(o=>{if(o.name.startsWith('GyeongjuTower_terrain_fitted_pad'))fresh=o});assert.ok(old&&fresh);
const [x0,z0,x1,z1]=note.terrainCutWorldXZ, ray=new Raycaster();
function h(o,x,z){ray.set(new Vector3(x,1,z),new Vector3(0,-1,0));return ray.intersectObject(o,true)[0]?.point.y;}
let rr=[];
for(let i=1;i<21;i++){
 const f=i/21,x=x0+(x1-x0)*f,z=z0+(z1-z0)*f;
 for(const [xx,zz] of [[x0+.000002,z],[x1-.000002,z],[x,z0+.000002],[x,z1-.000002]]){
  const a=h(old,xx,zz),b=h(fresh,xx,zz);assert.ok(Number.isFinite(a)&&Number.isFinite(b),[xx,zz]);rr.push(Math.abs(a-b)*1000);
 }
}
const [e,y,n]=note.worldAnchor, ang=note.footprintModelYawDeg*Math.PI/180;
function wp(x,y0,z){return new Vector3(e+.001*(Math.cos(ang)*x-Math.sin(ang)*y0),y+.001*z,n-.001*(Math.sin(ang)*x+Math.cos(ang)*y0));}
function nsHit(x,z,north){
 const a=wp(x,north*24,z),b=wp(x,-north*24,z);
 const d=b.clone().sub(a).normalize();
 ray.set(a,d);ray.far=.052;
 return ray.intersectObject(m.scene,true).length;
}
for(const n of [-1,1]){
 for(const alt of [6.15,14.17,22.28,29.82,36.1,42,47.2,51.87,56.18,61,63.6,68.2])assert.equal(nsHit(0,alt,n),0,alt);
 assert.ok(nsHit(0,73.6,n)>0);
 for(const [z,w,u] of note.nineEaveProfile){
  const x=(w+u)/2;assert.equal(nsHit(x,z+.11,n),0,z);assert.ok(nsHit(x,z-1.26,n)>0,z);
 }
}
const bb=new Box3().setFromObject(m.scene,true), max=Math.max(...rr);
assert.ok(Math.abs((bb.max.y-y)*1000-82)<.006);
assert.ok(max<.0035,max);
console.log(JSON.stringify({sizeBytes:bytes,heightM:(bb.max.y-y)*1000,topOpeningGeometryPass:true,allNineEavesDistinguishedInBothDirections:true,pairedTerrainRays:rr.length,maxPackedRimToDsmM:max,scope:'No optical occluder, no interior geometry.'}));
