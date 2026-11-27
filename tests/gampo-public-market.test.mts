import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Mesh,Raycaster,Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
test('public Gampo market is grounded without covering the actual asphalt; opaque exterior only',async()=>{
 const asset=new URL('../assets/gampo-public-market-exterior-city.glb',import.meta.url);
 const old=new URL('../assets/gampo.glb',import.meta.url);
 const metadata=new URL('../data/gampo-public-market-placement.json',import.meta.url);
async function load(path:string|URL){const raw=await readFile(path),x=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(raw).buffer,'');x.scene.updateMatrixWorld(true);return [x,raw.length] as const}
const [[model,bytes],[prior],p]=await Promise.all([load(asset),load(old),readFile(metadata,'utf8').then(parseFixture<typeof import('../data/gampo-public-market-placement.json')>)]);
const scene=model.scene,land=prior.scene.getObjectByName('감포_일대_·_해안선_따라_절단한_DSM'),road=prior.scene.getObjectByName('감포_도로_아스팔트_폐합_볼륨');
assert(land&&road&&!p.cutWorldXZ.length&&!p.hasInterior);
assert.equal(model.parser.json.images?.length??0,0);assert(model.parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
const c=Math.cos(p.yaw),s=Math.sin(p.yaw),[x,y,h]=p.anchorMeters;
const w=(u: number,v: number,z: number)=>new Vector3((x+c*u-s*v)/1e3,(h+z)/1e3,-(y+s*u+c*v)/1e3);
const Q=new Raycaster(),down=new Vector3(0,-1,0),forward=w(0,1,0).sub(w(0,0,0)).normalize(),M=scene.getObjectByName('Market_OpaqueExteriorImplantedShell');
assert(M instanceof Mesh);
const heights=[],foundations=[],floors=[],proof=[],ap=scene.getObjectByName('Market_PublicApron_DSMAnchored');
const bp=new Box3().setFromObject(scene);
assert(ap);
assert(bp.max.y-p.anchorWorld[1]>.0074&&bp.max.y-p.anchorWorld[1]<.0087);
assert(bp.min.y-p.anchorWorld[1]>-.004);let trimPaint=0,howFar=Infinity;
for(const [u,v,z,lift] of p.apronChecks){
 Q.set(w(u,v,18),down);const t=Q.intersectObject(land,false)[0];assert(t);const q=Q.intersectObject(road,false)[0];
 const ad=Q.intersectObject(ap,false)[0];
 if(!ad)continue;
 const change=(ad.point.y-t.point.y)*1000;assert(change>-.09&&change<.106);
 floors.push(change);
 if(q){const cover=(ad.point.y-q.point.y)*1000;if(cover>.004)trimPaint++;howFar=Math.min(howFar,cover);}
}
assert(floors.length>240&&trimPaint===0,JSON.stringify([floors.length,trimPaint]));
for(const [u,v,z] of p.footChecks){
 Q.set(w(u,v,19),down);const o=Q.intersectObject(land,false)[0];assert(o);
 const dz=(w(u,v,z).y-o.point.y)*1000;foundations.push(dz);assert(dz<-.13&&dz>-.32,String(dz));
}
for(const u of [-4,-2.6,-.8,0,.8,2.6,4])for(const z of [.4,1.4,2.2,3.05]){
 Q.set(w(u,-4,z),forward);const ray=Q.intersectObject(scene,true)[0];assert(ray&&/Market_(ExtOnlyShadeBacking|ExteriorCanopyFrameAndPosts)/.test(ray.object.name),ray?.object.name);
 proof.push(ray.object.name);
}
for(let i=1;i<=6;i++) assert(scene.getObjectByName('Market_NameLetter_'+i) instanceof Mesh);
let count=0,tri=0;scene.traverse(o=>{if((o instanceof Mesh)){assert(o.name.startsWith('Market_'));count++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3}});
assert(count>=23&&tri<45000);});
