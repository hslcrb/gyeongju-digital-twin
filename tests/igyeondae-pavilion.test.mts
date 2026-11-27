import type {GlbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Raycaster,Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
test('the existing Igyeondae pavilion has grounded external columns and unobstructed Daewangam sight lines',async()=>{
const asset=new URL('../assets/igyeondae-pavilion-exterior-city.glb',import.meta.url);
const meta=new URL('../data/igyeondae-pavilion-placement.json',import.meta.url);
async function open(path:URL){const raw=await readFile(path),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');scene.updateMatrixWorld(true);return {scene,parser,bytes:raw.length}}
const [{scene,bytes,parser},{scene:reg},{scene:tomb},{scene:temple},p]=await Promise.all([open(asset),open(new URL('../assets/gyeongju.glb',import.meta.url)),open(new URL('../assets/munmu-daewangam.glb',import.meta.url)),open(new URL('../assets/gameunsa-pagodas.glb',import.meta.url)),readFile(meta,'utf8').then(parseFixture<Omit<typeof import('../data/igyeondae-pavilion-placement.json'),'viewpoints'>&{viewpoints:{id:string;camera:[number,number,number];target:[number,number,number]}[]}>)]);
const L=reg.getObjectByName('경주시_전역_·_Copernicus_DSM'),B=scene.getObjectByName('Igyeondae_ExistingGradeFoundationUnderside'),roof=scene.getObjectByName('Igyeondae_GenuineCurvedHippedGableTileSurfaces');
const header=parser.json as GlbFixture;
assert(L&&B&&roof);assert.equal(header.images?.length??0,0);assert(header.extensionsUsed.includes('EXT_meshopt_compression'));
const [A,N,Z]=p.anchorMeters,c=Math.cos(p.yaw),s=Math.sin(p.yaw);
const w=(x:number,y:number,z:number)=>new Vector3((A+c*x-s*y)/1000,(z+Z)/1000,-(N+s*x+c*y)/1000),R=new Raycaster(),down=new Vector3(0,-1,0),forward=w(0,-1,0).sub(w(0,0,0)).normalize();
const fits=[];let overlapping=0;
for(const [x,y,z] of p.foot){
 R.set(w(x,y,80),down);const h=R.intersectObject(L,false)[0];assert(h);
 fits.push((w(x,y,z).y-h.point.y)*1000);
 assert((p.floorOffsetM+Z)/1000>h.point.y+.00010);
 if(R.intersectObject(tomb,true).length||R.intersectObject(temple,true).length)overlapping++;
}
assert(fits.length>=72&&Math.min(...fits)>-.221&&Math.max(...fits)<-.175);assert.equal(overlapping,0);
const openRays=[];
for(const x of [-2.75,0,2.75])for(const z of [2.56,2.77,3.12]){
 R.set(w(x,7,z),forward);R.far=.015;const H=R.intersectObject(scene,true)[0];assert(!H,H?.object.name);openRays.push([x,z]);
}
R.far=Infinity;
const crownH:number[]=[],rimH:number[]=[];
for(const x of [-1.70,0,1.70])for(const y of [-.55,.55,-3.7,3.7]){
 R.set(w(x,y,13),down);const G=R.intersectObject(roof,false)[0];assert(G);
 (Math.abs(y)<1?crownH:rimH).push(G.point.y*1000-Z);
}
assert(Math.min(...crownH)-Math.max(...rimH)>1.40);
const bound=new Box3();const objects=[];tomb.traverse(o=>{if(/^Daewangam_/.test(o.name)&&(o instanceof Mesh)){bound.union(new Box3().setFromObject(o));objects.push(o)}});
const shot=p.viewpoints.find(a=>a.id==='vista');assert.ok(shot);
const origin=new Vector3(...shot.camera),target=new Vector3(...shot.target),intended=target.clone().sub(origin).normalize(),offshore=bound.getCenter(new Vector3()).sub(origin);
const sightAngle=intended.angleTo(offshore)*180/Math.PI;
R.set(origin,offshore.clone().normalize());R.far=offshore.length()-.009;
const hill=R.intersectObject(L,false)[0];assert(sightAngle<4&&offshore.length()>.65&&offshore.length()<.80);assert(!hill,'regional scene line-of-sight terrain blocks offshore context');R.far=Infinity;
assert(!p.groundCuts.length&&!p.routeAdded&&!p.replaceShore);
let count=0,tri=0;scene.traverse(o=>{if((o instanceof Mesh)){assert(o.name.startsWith('Igyeondae_'));count++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3}});
assert(count>20&&tri<60000);
});
