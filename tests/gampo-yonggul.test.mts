import type {GlbFixture} from './glb-fixture.mts';
import type {Object3D} from 'three';
import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const threeRoot=resolve(process.env.YONGGUL_REPO??process.cwd(),'node_modules/three');
const threeURL=(file:string)=>pathToFileURL(resolve(threeRoot,file)).href;
const {Box3,Raycaster,Vector3}:typeof import('three')=await import(threeURL('build/three.module.js'));
const {GLTFLoader}:typeof import('three/addons/loaders/GLTFLoader.js')=await import(threeURL('examples/jsm/loaders/GLTFLoader.js'));
const {MeshoptDecoder}:typeof import('three/addons/libs/meshopt_decoder.module.js')=await import(threeURL('examples/jsm/libs/meshopt_decoder.module.js'));
const path=process.argv[2]??'assets/gampo-yonggul-exterior-city.glb';
const json=parseFixture<typeof import('../data/gampo-yonggul-exterior-placement.json')>(await readFile('data/gampo-yonggul-exterior-placement.json','utf8'));
const base=process.argv[3]??resolve(process.env.YONGGUL_REPO??process.cwd(),'assets/gampo-nature-coast.glb');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function read(file:string){
 const raw=await readFile(file);
 const out=await loader.parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
 out.scene.updateMatrixWorld(true); return [out,raw.byteLength] as const;
}
const [asset,bytes]=await read(path),[old]=await read(base);
const box=new Box3().setFromObject(asset.scene,true);
const oldR=old.scene.getObjectByName(json.cutTerrainOnlyNode);
let newR:Object3D|undefined,water:Object3D|undefined;
asset.scene.traverse(x=>{if(x.name.startsWith('YonggulTerrainPatch'))newR=x;if(x.name.startsWith('동해_수평면_전촌용굴'))water=x;});
assert.ok(newR && oldR && water);
for (const x of json.legacyHideOnlyWhenReady)assert.ok(old.scene.getObjectByName(x),x);
for (const n of ['BeachDry_Jeonchon','BeachWet_Jeonchon'])assert.ok(old.scene.getObjectByName(n),n);
const header=asset.parser.json as GlbFixture;
assert.ok(!header.images?.length);
assert.ok(header.extensionsUsed.includes('EXT_meshopt_compression'));
assert.ok(bytes<2900000,String(bytes));
const errors=[];const rays=new Raycaster();
function h(o:Object3D,x:number,z:number){
 rays.set(new Vector3(x,1,z),new Vector3(0,-1,0));return rays.intersectObject(o,true)[0]?.point.y;
}
let gaps=0, paired=0;
const [x0,z0,x1,z1]=json.terrainCutWorldXZ;
// 1.2 mm just inside the cut avoids float-level differences and tests actual deployed layers.
for(let i=1;i<30;i++){
  const x=x0+(x1-x0)*i/30,z=z0+(z1-z0)*i/30;
  for(const [xx,zz] of [[x0+.0000012,z],[x1-.0000012,z],[x,z0+.0000012],[x,z1-.0000012]]){
    const a=h(oldR,xx,zz),b=h(newR,xx,zz);
    if(a===undefined||a<.0006)continue;
    if(b===undefined){gaps++;continue;}
    paired++;errors.push(Math.abs(a-b)*1000);
  }
}
assert.ok(paired>55 && gaps===0,JSON.stringify({paired,gaps}));
const max=Math.max(...errors);
assert.ok(max<.18,String(max));
for(const name of ['saryong','danyong'] as const){
 const [x,,z]=json[name].anchorWorld;
 assert.ok((h(oldR,x,z)??-Infinity)>.007,name);assert.ok((h(newR,x,z)??Infinity)<.0008,name);
}
console.log(JSON.stringify({sizeBytes:bytes,encoding:'EXT_meshopt_compression',bounds:[box.min.toArray(),box.max.toArray()],
 pairedRimRays:paired,piercedRimGaps:gaps,maxPackedRimErrorM:max,legacyOnly:json.legacyHideOnlyWhenReady,unchangedNamedBeach:['BeachDry_Jeonchon','BeachWet_Jeonchon']}));
