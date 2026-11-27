import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
const root=(process.env.HW_ROOT??process.cwd())+'/',three=root+'node_modules/three/';
const {GLTFLoader}=await import(three+'examples/jsm/loaders/GLTFLoader.js') as typeof import('three/addons/loaders/GLTFLoader.js'),{MeshoptDecoder}=await import(three+'examples/jsm/libs/meshopt_decoder.module.js') as typeof import('three/addons/libs/meshopt_decoder.module.js'),{Mesh,Vector3,Raycaster}=await import(three+'build/three.module.js') as typeof import('three');
const [asset=root+'assets/silla-science-museum-exterior-city.glb',meta=root+'data/silla-science-museum-placement.json']=process.argv.slice(2);
async function open(p:string|URL){const b=await readFile(p),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length}}
const [{scene,parser,bytes},{scene:previous},{scene:t},{scene:g},p]=await Promise.all([open(asset),open(root+'assets/gyeongju.glb'),open(root+'assets/bulguksa.glb'),open(root+'assets/seokguram-exterior.glb'),readFile(meta,'utf8').then(parseFixture<typeof import('../data/silla-science-museum-placement.json')>)]);
const land=previous.getObjectByName('경주시_전역_·_Copernicus_DSM');
assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
assert(Math.abs(p.yaw*180/Math.PI+36.8320373693)<1e-8);
assert(!p.interiorAdded&&!p.routeAdded&&!p.groundCuts.length&&!p.otherHeritageOverlap);
const ap=scene.getObjectByName('SillaScience_ExistingGradeOvalPublicStoneForecourt'),back=scene.getObjectByName('SillaScience_OpaqueArchedDoorBackNoInterior');
assert(land&&ap&&back instanceof Mesh&&!Array.isArray(back.material)&&!back.material.transparent);
const [E,N,Z]=p.anchorMeters,c=Math.cos(p.yaw),s=Math.sin(p.yaw),D=new Vector3(0,-1,0),R=new Raycaster();
const w=(x: number,y: number,h: number)=>new Vector3((E+c*x-s*y)/1000,(Z+h)/1000,-(N+s*x+c*y)/1000),forward=w(0,1,0).sub(w(0,0,0)).normalize();
const foundations=[],elev=[];let overlap=0;
for(const [x,y,z] of p.foundationSamples){
 R.set(w(x,y,70),D);const hit=R.intersectObject(land,false)[0];assert(hit);
 const d=w(x,y,z).y*1000-hit.point.y*1000;assert(d>-.183&&d<-.145);foundations.push(d);
 if(R.intersectObject(t,true).length||R.intersectObject(g,true).length)overlap++;
}
for(const [x,y,z,lift] of p.forecourtSamples.filter((_,i)=>i%3===0)){
 R.set(w(x,y,50),D);const hit=R.intersectObject(land,false)[0];assert(hit);assert(Math.abs(hit.point.y*1000-(Z+z))<.006);
 const H=R.intersectObject(ap,false)[0];if(H){const delta=(H.point.y-hit.point.y)*1000;assert(delta>-.035&&delta<.060);elev.push(delta)}
}
const blocks=[];
for(const x of [-1.04,-.77,-.4,0,.40,.77,1.04])for(const z of [1.05,1.61,2.12,2.72,3.14]){
 R.set(w(x,-3.2,z),forward);R.far=.007;const r=R.intersectObject(scene,true)[0];assert(r&&/^SillaScience_(Opaque|VisibleDoorMullions)/.test(r.object.name),r?.object.name);
 blocks.push(r.distance*1000-3.2);
}
R.far=.006;
const arch=[];
for(const x of [-.67,-.39,0,.39,.67]){
 R.set(w(x,-3.2,3.88),forward);const hit=R.intersectObject(scene,true)[0];assert(hit&&hit.object.name==='SillaScience_OpaqueArchedDoorBackNoInterior',hit?.object.name);arch.push(hit.distance*1000-3.2);
}
let meshes=0,tri=0,maxBack=-1e9;
scene.traverse(o=>{if(!(o instanceof Mesh))return;assert(o.name.startsWith('SillaScience_'));meshes++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;
 const v=new Vector3(),a=o.geometry.attributes.position;
 for(let i=0;i<a.count;i++){v.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);maxBack=Math.max(maxBack,-s*(v.x*1000-E)+c*(-v.z*1000-N));}
});
assert.equal(overlap,0);assert(elev.length>=280);assert(maxBack<1.62);
console.log(JSON.stringify({bytes,meshes,triangles:tri,foundationSamples:foundations.length,burialM:[Math.min(...foundations),Math.max(...foundations)],plazaSurfacePairs:elev.length,plazaRangeM:[Math.min(...elev),Math.max(...elev)],shallowDoorFaceHits:blocks.length,arcBackHits:arch.length,archBackDepthM:[Math.min(...arch),Math.max(...arch)],maximumModelDepthBehindFacadeM:maxBack,existingTempleOverlap:overlap,noTerrainCut:true}));
const places=JSON.parse(await readFile(root+'src/silla-science-museum-places.json','utf8'));
const source=JSON.parse(await readFile(meta,'utf8'));
for(const [i,point] of source.shots.entries()){
 const place=places[i],target=new Vector3(place.xy[0]*.001,place.elevation*.002,-place.xy[1]*.001);
 assert(target.distanceTo(new Vector3(point.target[0],point.target[1],point.target[2]))<1e-10);
 assert(target.add(new Vector3(place.eyeOffsetMetres[0],place.eyeOffsetMetres[1],place.eyeOffsetMetres[2]).multiplyScalar(.001)).distanceTo(new Vector3(point.camera[0],point.camera[1],point.camera[2]))<1e-10);
}
