import type {GlbFixture} from './glb-fixture.mts';
import type {Object3D} from 'three';
import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const repo=resolve(process.env.DAL_REPO??'.'),t=(f:string)=>pathToFileURL(join(repo,'node_modules/three',f)).href;
const {Vector3,Box3,Raycaster}:typeof import('three')=await import(t('build/three.module.js'));
const {GLTFLoader}:typeof import('three/addons/loaders/GLTFLoader.js')=await import(t('examples/jsm/loaders/GLTFLoader.js'));
const {MeshoptDecoder}:typeof import('three/addons/libs/meshopt_decoder.module.js')=await import(t('examples/jsm/libs/meshopt_decoder.module.js'));
const local=new URL('../',import.meta.url), read=(p:string)=>readFile(new URL(p,local));
const placement=parseFixture<typeof import('../data/daldongnae-placement.json')>((await read('data/daldongnae-placement.json')).toString('utf8'));
const [E,Y,N]=placement.anchorWorld,w=placement.orientationDeg*Math.PI/180;
const project=(x:number,z:number,y=0)=>new Vector3(E+.001*(x*Math.cos(w)-z*Math.sin(w)),Y+y*.001,N-.001*(x*Math.sin(w)+z*Math.cos(w)));
const ray=new Raycaster();
function down(o:Object3D,x:number,z:number){
 ray.set(new Vector3(x,1,z),new Vector3(0,-1,0));
 return ray.intersectObject(o,true)[0]?.point.y;
}
async function load(blob:Buffer<ArrayBuffer>){
 const r=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(blob.buffer.slice(blob.byteOffset,blob.byteOffset+blob.byteLength),'');
 r.scene.updateMatrixWorld(true);return r;
}
test('Hadong exact marker with compact mesh-only executable exterior, no photos or interior data',async()=>{
 const [p]=parseFixture<typeof import('../src/daldongnae-place.json')>((await read('src/daldongnae-place.json')).toString('utf8'));
 assert.equal(p.name,'추억의 달동네');assert.deepEqual([p.lat,p.lon],placement.latLon);
 assert.ok(Math.abs(p.elevation*2-Y*1000-2.28)<.001,"renderer doubles stored elevation");
 assert.ok(Math.abs((p.lon-129.211)*111320*Math.cos(35.832*Math.PI/180)-p.xy[0])<.005);
 assert.ok(Math.abs((p.lat-35.832)*111132-p.xy[1])<.005);
 const bytes=await read('assets/daldongnae-exterior.glb');
 assert.ok(bytes.length<210_000);
 const {scene,parser}=await load(bytes),g=parser.json as GlbFixture;
 assert.ok(g.extensionsRequired?.includes('EXT_meshopt_compression'));
 assert.equal(g.images?.length??0,0);assert.equal(g.cameras?.length??0,0);
 for(const name of [/태극기_직사각형/,/녹색_새마을/,/장수약국_황토색/,/글자.*장수약국/,/경사_골목_포장/,/광장_옹기/,/거리_처진_전화선/]){
  let exists=false;scene.traverse(o=>{exists||=(o instanceof Mesh)&&name.test(o.name)});
  assert.ok(exists,'missing '+name);
 }
 const bb=new Box3().setFromObject(scene,true);
 const size=bb.getSize(new Vector3()).multiplyScalar(1000);
 assert.ok(size.x>27&&size.x<37&&size.y>7&&size.y<20&&size.z>21&&size.z<29,JSON.stringify(size.toArray()));
});
test('export layer sits just above exact base DSM and leaves public road/proxy mesh unmasked',async()=>{
 const [m,base,road]=await Promise.all([load(await read('assets/daldongnae-exterior.glb')),
  load(await readFile(join(repo,'assets/gyeongju.glb'))),load(await readFile(join(repo,'assets/road-network-southeast.glb')))]);
 const terrain=base.scene.getObjectByName('경주시_전역_·_Copernicus_DSM');
 assert.ok(terrain);
 const lanes:Object3D[]=[],courts:Object3D[]=[];
 m.scene.traverse(o=>{if(o.name.startsWith('경사_골목_포장'))lanes.push(o);if(o.name.startsWith('마당_자갈_격자'))courts.push(o);});
 const lane=lanes.at(-1),court=courts.at(-1);assert.ok(lane&&court);
 const gaps=[];let roadHits=0,probes=0;
 for(const [o,xs,ys] of [[lane,[6.55,7.50,8.18,9.20],[-8.4,-6.2,-3.35,-.65,1.85,3.92,6.2,8.2]],[court,[-11.2,-8.4,-4.2,.24,2.14],[-15.12,-13.23,-11.44,-9.71,-7.71,-5.71]]] as const){
  for(const x of xs)for(const y of ys){
   const v=project(x,y);const t=down(terrain,v.x,v.z),l=down(o,v.x,v.z);
   assert.ok(t!==undefined&&l!==undefined&&Number.isFinite(t)&&Number.isFinite(l),JSON.stringify([x,y,l,t]));
   gaps.push((l-t)*1000);roadHits+=+(down(road.scene,v.x,v.z)!==undefined);probes++;
  }
 }
 assert.ok(Math.min(...gaps)>.009&&Math.max(...gaps)<.072,JSON.stringify([Math.min(...gaps),Math.max(...gaps)]));
 assert.equal(roadHits,0);
 console.log({probes,roadHits,minAboveDsmM:Math.min(...gaps),maxAboveDsmM:Math.max(...gaps)});
});
