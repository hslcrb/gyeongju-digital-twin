import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
test('Najeong fringe and rooted grass use only the existing dry land, never sea or wet beach',async()=>{
const a=new URL('../assets/najeong-sand-fringe-city.glb',import.meta.url);
const b=new URL('../assets/gampo-nature-coast.glb',import.meta.url);
const c=new URL('../data/najeong-sand-fringe-placement.json',import.meta.url);
async function decode(f:URL){const d=await readFile(f),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(d.buffer.slice(d.byteOffset,d.byteOffset+d.byteLength),'');scene.updateMatrixWorld(true);return {scene,bytes:d.length}}
const [{scene,bytes},{scene:prior},p]=await Promise.all([decode(a),decode(b),readFile(c,'utf8').then(parseFixture<{shoreChanged:boolean;wavesChanged:boolean;addedMasks:unknown[];anchorMeters:[number,number,number];testVertices:[number,number,number,number,boolean][];bladeSample:[number,number,number][]}>)]);
const strip=scene.getObjectByName('Najeong_LandwardSandFringe'),g=scene.getObjectByName('Najeong_SmallDryGrass');
assert((strip instanceof Mesh)&&(g instanceof Mesh));assert(!p.shoreChanged&&!p.wavesChanged&&!p.addedMasks.length);
const existing=(n:string)=>{const o=prior.getObjectByName(n);assert.ok(o);return o;};
const land=['Terrain_GampoNature_남부','BeachDry_Najeong'].map(existing),water=['BeachWet_Najeong','동해_수평면_자연해안_남부'].map(existing);
const ray=new Raycaster(),v=new Vector3(),down=new Vector3(0,-1,0);
let df=[],dryCross=0,filled=0;const [X,Y]=p.anchorMeters;
const bounds=[];
for(const [x,y,old,lift,found] of p.testVertices){
 const a=(X+x)/1000,b=-(Y+y)/1000;
 ray.set(new Vector3(a,.03,b),down);const oldHit=ray.intersectObjects(land,false)[0];
 assert.equal(!!oldHit,found);assert(!ray.intersectObjects(water,false).length,'touches wet or ocean mesh');
 assert(lift>=-.025&&lift<.155);
 if(oldHit)assert(Math.abs(oldHit.point.y*1000-old)<.001);else filled++;
 if(found&&oldHit?.object.name.startsWith('BeachDry'))dryCross++;
 bounds.push(new Vector3(a,(old+lift)/1000,b));
}
for(const o of [strip,g]){
 const pos=o.geometry.attributes.position;
 assert(o.geometry.attributes.color);assert([o.material].flat().every(m=>!m.transparent));
 const bounds=[];
 for(let i=0;i<pos.count;i++){
  v.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld);
  assert(v.x>25.269&&v.x<25.286&&v.z>5.425&&v.z<5.517);
  if(o===strip){
   ray.set(new Vector3(v.x,.03,v.z),down);const old=ray.intersectObjects(land,false)[0];if(old)df.push((v.y-old.point.y)*1000);
  }
 }
}

const bladeRoots=p.bladeSample.map(([x,y,z])=>{
  ray.set(new Vector3((X+x)/1000,.03,-(Y+y)/1000),down);
  const hit=ray.intersectObject(strip,false)[0];assert(hit,'blade outside modeled fringe');return z-hit.point.y*1000;
});
assert(bladeRoots.length>=54&&bladeRoots.every(x=>x>-.024&&x<-.020),'grass ribbon roots not on actual modeled fringe');
});
