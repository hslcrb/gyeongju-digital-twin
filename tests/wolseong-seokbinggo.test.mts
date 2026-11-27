import type {GlbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Vector3,Raycaster,Box3, type Object3DEventMap, Object3D} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import { type PathLike } from 'fs';
import { type FileHandle } from 'fs/promises';
test('the public Seokbinggo facade is closed and the forecourt follows the exact existing DSM', async()=>{
const p=new URL('../assets/wolseong-seokbinggo-exterior-city.glb',import.meta.url);
const baseline=new URL('../assets/gyeongju.glb',import.meta.url);
const a=parseFixture<typeof import('../data/wolseong-seokbinggo-placement.json')>(await readFile(new URL('../data/wolseong-seokbinggo-placement.json',import.meta.url),'utf8'));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function open(path: PathLike|FileHandle){const b=await readFile(path);const v=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');v.scene.updateMatrixWorld(true);return [v,b.byteLength] as const;}
const [[m,bytes],[old]]=await Promise.all([open(p),open(baseline)]);
assert.ok(bytes<1250000,String(bytes));
const header=m.parser.json as GlbFixture;
assert.ok(header.extensionsUsed.includes('EXT_meshopt_compression'));
assert.ok(!header.images?.length);
assert.ok(!header.nodes.some((n)=>/렌더 전용|계단|실내/.test(n.name??'')));
assert.deepEqual(a.cutWorldXZ,[]);
const [E,H,N]=a.modeledFacadeAnchorWorldXYZ,t=a.modelYawDeg*Math.PI/180,c=Math.cos(t),s=Math.sin(t);
function w(x: number,y: number,z: number){return new Vector3(E+.001*(x*c-y*s),H+.001*z,N-.001*(x*s+y*c));}
const cast=new Raycaster();
function h(obj: Object3D<Object3DEventMap>,x: number,y: number){const v=w(x,y,45);cast.set(v,new Vector3(0,-1,0));cast.far=.12;return cast.intersectObject(obj,true)[0]?.point.y;}
const yards:Object3D[]=[],mounds:Object3D[]=[];
m.scene.traverse((o)=>{if(o.name.startsWith('외관_앞_흙마당'))yards.push(o);if(o.name.startsWith('석빙고_잔디_봉토'))mounds.push(o)});
const P=yards.at(-1),D=mounds.at(-1);
const oldGround=old.scene.getObjectByName('경주시_전역_·_Copernicus_DSM');assert.ok(oldGround&&P&&D);
const differences=[];
for(const x of [-8,-6,-3,0,2.8]){
 for(const y of [-2.75,-2,-1.05,-.40]){
  const k0=h(oldGround,x,y),k1=h(P,x,y);assert.ok(k0!==undefined&&k1!==undefined&&k0>0&&k1>0);differences.push((k1-k0)*1000);
 }
}
assert.ok(differences.every(q=>q>.020&&q<.028),JSON.stringify(differences));
let count=0;
for(const x of [-.63,-.33,-.051,.04,.29,.53]){
 const from=w(x,-3,.96);cast.set(from,w(x,1,.96).sub(from).normalize());cast.far=.005;
 const out=cast.intersectObject(m.scene,true)[0];
 assert.ok(out&&/닫힌|문살|차폐/.test(out.object.name),out?.object.name);
 count++;
}
const bb=new Box3().setFromObject(m.scene,true);
assert.ok(bb.max.y-H<.0044 && bb.max.y-H>.0028,String(bb.max.y));
const moundHeight=h(D,-1,13),oldHeight=h(oldGround,-1,13);assert.ok(moundHeight!==undefined&&oldHeight!==undefined&&moundHeight-oldHeight>.003);
});
