import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import { type PathLike } from 'fs';
import { type FileHandle } from 'fs/promises';
const root=(process.env.HW_ROOT??process.cwd())+'/',three=root+'node_modules/three/';
const {GLTFLoader}:typeof import('three/addons/loaders/GLTFLoader.js')=await import(three+'examples/jsm/loaders/GLTFLoader.js'),{MeshoptDecoder}:typeof import('three/addons/libs/meshopt_decoder.module.js')=await import(three+'examples/jsm/libs/meshopt_decoder.module.js'),{Vector3,Raycaster,Box3}:typeof import('three')=await import(three+'build/three.module.js');
const asset=process.argv[2]??root+'assets/geumjangdae-pavilion-exterior-city.glb',meta=process.argv[3]??root+'data/geumjangdae-pavilion-placement.json';
async function open(path: PathLike|FileHandle){const raw=await readFile(path),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');scene.updateMatrixWorld(true);return {scene,parser,bytes:raw.length}}
const [{scene,bytes,parser},{scene:reg},{scene:tomb},{scene:temple},p]=await Promise.all([open(asset),open(root+'assets/gyeongju.glb'),open(root+'assets/seocheon-left-bank.glb'),open(root+'assets/city-detail.glb'),readFile(meta,'utf8').then(parseFixture<Omit<typeof import('../data/geumjangdae-pavilion-placement.json'),'viewpoints'>&{viewpoints:{id:string;camera:[number,number,number];target:[number,number,number]}[]}>)]);
const L=reg.getObjectByName('경주시_전역_·_Copernicus_DSM'),B=scene.getObjectByName('Geumjangdae_ExistingGradeFoundationUnderside'),roof=scene.getObjectByName('Geumjangdae_GenuineCurvedHippedGableTileSurfaces');
assert(L&&B&&roof);assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
const [A,N,Z]=p.anchorMeters,c=Math.cos(p.yaw),s=Math.sin(p.yaw);
const w=(x: number,y: number,z: number)=>new Vector3((A+c*x-s*y)/1000,(z+Z)/1000,-(N+s*x+c*y)/1000),R=new Raycaster(),down=new Vector3(0,-1,0),forward=w(0,-1,0).sub(w(0,0,0)).normalize();
assert(Math.abs(p.yaw*180/Math.PI-53.414874461)<1e-7);const fits=[];let overlapping=0;
for(const [x,y,z] of p.foot){
 R.set(w(x,y,80),down);const h=R.intersectObject(L,false)[0];assert(h);
 fits.push((w(x,y,z).y-h.point.y)*1000);
 assert((p.floorOffsetM+Z)/1000>h.point.y+.00010);
 if(R.intersectObject(tomb,true).length||R.intersectObject(temple,true).length)overlapping++;
}
assert(fits.length>=72&&Math.min(...fits)>-.203&&Math.max(...fits)<-.197);assert.equal(overlapping,0);
const openRays=[];
for(const x of [-6.00,-3.00,0,3.00,6.00])for(const z of [3.85,4.20,4.65]){
 R.set(w(x,7,z),forward);R.far=.017;const H=R.intersectObject(scene,true)[0];assert(!H,H?.object.name);openRays.push([x,z]);
}
R.far=Infinity;
const crownH:number[]=[],rimH:number[]=[];
for(const x of [-3.32,0,3.32])for(const y of [-.78,.78,-5.9,5.9]){
 R.set(w(x,y,13),down);const G=R.intersectObject(roof,false)[0];assert(G);
 (Math.abs(y)<1?crownH:rimH).push(G.point.y*1000-Z);
}
assert(Math.min(...crownH)-Math.max(...rimH)>1.50);
const shot=p.viewpoints.find((a)=>a.id==='vista');assert.ok(shot);const origin=new Vector3(...shot.camera),target=new Vector3(...shot.target),intended=target.clone().sub(origin).normalize();
const lat=35.8605068,lon=129.2026588,X=(lon-129.211)*(111320*Math.cos(Math.PI*35.832/180))/1000,Nn=-(lat-35.832)*111132/1000;
const exact=new Vector3(X,target.y,Nn).sub(origin),sightAngle=intended.angleTo(exact)*180/Math.PI;
assert(sightAngle<.1&&exact.length()>.13&&exact.length()<.20);
R.set(origin,intended);R.far=.013;assert(!R.intersectObject(scene,true).length,'model vista obstructed');R.far=Infinity;
assert(!p.groundCuts.length&&!p.routeAdded&&!p.replaceShore);
let count=0,tri=0;scene.traverse(o=>{if((o instanceof Mesh)){assert(o.name.startsWith('Geumjangdae_'));count++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3}});
assert(count>20&&tri<83000);
console.log(JSON.stringify({bytes,meshes:count,triangles:tri,footSamples:fits.length,footGapM:[Math.min(...fits),Math.max(...fits)],roofRidgeM:[Math.min(...crownH),Math.max(...crownH)],roofOverhangM:[Math.min(...rimH),Math.max(...rimH)],actualOpenSightRays:openRays.length,existingOsmRiverDirectionTargetM:exact.length()*1000,riverDirectionAngleDeg:sightAngle,overlapOtherHeritage:overlapping,terrainCuts:0,waterRoadChanged:false}));
// Place elevations are unexaggerated, unlike the fixed camera coordinates in the authored scene.
const views=parseFixture<typeof import('../src/geumjangdae-pavilion-places.json')>(await readFile(root+'src/geumjangdae-pavilion-places.json','utf8'));
for(const point of p.viewpoints){
 const place=views.find((v)=>v.id==='geumjangdae-'+point.id);assert.ok(place);
 assert(place);
 const target=[place.xy[0]/1000,place.elevation*2/1000,-place.xy[1]/1000];
 assert(new Vector3(...target).distanceTo(new Vector3(...point.target))<1e-9);
 assert(new Vector3(...target).add(new Vector3(...place.eyeOffsetMetres).multiplyScalar(.001)).distanceTo(new Vector3(...point.camera))<1e-9);
}
