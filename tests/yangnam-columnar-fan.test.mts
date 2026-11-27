import type {GlbFixture} from './glb-fixture.mts';
import type {Object3D} from 'three';
import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {readFile} from 'node:fs/promises';
const repo=process.env.YANGNAM_REPO??process.cwd(),T=(file:string)=>pathToFileURL(resolve(repo,'node_modules/three',file)).href;
const {Vector3,Raycaster,Box3}:typeof import('three')=await import(T('build/three.module.js'));
const {GLTFLoader}:typeof import('three/addons/loaders/GLTFLoader.js')=await import(T('examples/jsm/loaders/GLTFLoader.js'));
const {MeshoptDecoder}:typeof import('three/addons/libs/meshopt_decoder.module.js')=await import(T('examples/jsm/libs/meshopt_decoder.module.js'));
const [p='assets/yangnam-columnar-fan-city.glb',baseline=resolve(repo,'assets/gyeongju.glb')]=process.argv.slice(2);
const note=parseFixture<typeof import('../data/yangnam-columnar-fan-placement.json')>(await readFile('data/yangnam-columnar-fan-placement.json','utf8'));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function open(file:string){
 const data=await readFile(file);
 const res=await loader.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
 res.scene.updateMatrixWorld(true);return [res,data.byteLength] as const;
}
const [[fresh,bytes],[old]]=await Promise.all([open(p),open(baseline)]);
assert.ok(bytes<2550000,String(bytes));
const header=fresh.parser.json as GlbFixture;
assert.ok(header.extensionsUsed.includes('EXT_meshopt_compression'));
assert.ok(!header.images?.length);
assert.ok(!header.nodes.some(n=>n.name?.includes('렌더용')||n.name?.includes('렌더 전용')));
const b=old.scene.getObjectByName(note.terrainCutOnly),nodes:Object3D[]=[];
fresh.scene.traverse(o=>{if(o.name.startsWith('Yangnam_regional_coastline_fitted_DSM_rim'))nodes.push(o)});
const a=nodes.at(-1);assert.ok(a&&b);
const sea=old.scene.getObjectByName('동해_수평면');
assert.ok(sea);
const [x0,z0,x1,z1]=note.terrainCutWorldXZ;
const ray=new Raycaster();
const h=(m:Object3D,x:number,z:number)=>{ray.set(new Vector3(x,1,z),new Vector3(0,-1,0));return ray.intersectObject(m,true)[0]?.point.y};
const err=[];
for (let i=1;i<50;i++){
  let x=x0+(x1-x0)*i/50,z=z0+(z1-z0)*i/50;
  for(const [X,Z] of [[x0+.000002,z],[x1-.000002,z],[x,z0+.000002],[x,z1-.000002]]){
    const A=h(a,X,Z),B=h(b,X,Z);
    assert.ok(A!==undefined&&B!==undefined&&Number.isFinite(A)&&Number.isFinite(B),JSON.stringify([X,Z,A,B]));
    err.push(Math.abs(B-A)*1000);
  }
}
const max=Math.max(...err);
assert.ok(max<.004,String(max));
const [x,,z]=note.fanPivotWorld;
const offshoreOld=h(b,x,z),offshoreNew=h(a,x,z),existingSea=h(sea,x,z);
assert.ok(offshoreOld!==undefined&&offshoreNew!==undefined&&existingSea!==undefined);
assert.ok(offshoreOld>.007 && offshoreNew<existingSea && existingSea<0,JSON.stringify({offshoreOld,offshoreNew,existingSea}));
const bb=new Box3().setFromObject(fresh.scene,true);
console.log(JSON.stringify({sizeBytes:bytes,oldDsmObstructionM:offshoreOld*1000,replacementOpticalSubstrateM:offshoreNew*1000,existingSeaSurfaceM:existingSea*1000,
 testedBoundaryRays:err.length,maxPackedRimErrorM:max,bounds:[bb.min.toArray(),bb.max.toArray()],pngTextures:0,waterMeshesAdded:0}));
