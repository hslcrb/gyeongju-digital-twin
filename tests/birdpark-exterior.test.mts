import {parseFixture} from './fixture-json.mts';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Mesh,Vector3,Raycaster,Box3} from 'three';

const root=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const [asset=new URL('../assets/gyeongju-birdpark-exterior-city.glb',import.meta.url),meta=new URL('../data/gyeongju-birdpark-placement.json',import.meta.url)]=process.argv.slice(2);
async function open(p:string|URL){const b=await readFile(p),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length}}
const [{scene,parser,bytes},{scene:old},{scene:green},{scene:wolji},p]=await Promise.all([open(asset),open(root+'gyeongju.glb'),open(root+'bomun-donggungwon-exterior.glb'),open(root+'donggung-wolji.glb'),readFile(meta,'utf8').then(parseFixture<typeof import('../data/gyeongju-birdpark-placement.json')>)]);
const land=old.getObjectByName('경주시_전역_·_Copernicus_DSM');assert(land);
const apron=scene.getObjectByName('BirdPark_RealTerrainLocalBrickApron');assert(apron);
assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
assert(!p.interiorAdded&&!p.routeAdded&&!p.animalModeled&&!p.groundCuts.length&&!p.existingHits.length);
assert.equal(p.osmWay,1005942361);assert.deepEqual(p.differentConservatoryOsm,[1005942367,1005942369]);
const [E,N,Z]=p.anchorMeters,a=p.yaw,c=Math.cos(a),s=Math.sin(a),D=new Vector3(0,-1,0),ray=new Raycaster(),side=new Vector3(-s,0,-c);
const w=(x: number,y: number,h: number)=>new Vector3((E+c*x-s*y)/1000,(Z+h)/1000,-(N+s*x+c*y)/1000);
const foundations=[],terrain=[],foreign=[],roof=[],closure=[];
for(const [x,y,z] of p.foundationSamples){
 ray.set(w(x,y,48),D);const h=ray.intersectObject(land,false)[0];assert(h);
 const t=(w(x,y,z).y-h.point.y)*1000;assert(t>-.163&&t<-.122); foundations.push(t);
}
for(const [x,y,z] of p.forecourtSamples.filter((_,i)=>i%3===0)){
 ray.set(w(x,y,46),D);const oldp=ray.intersectObject(land,false)[0],q=ray.intersectObject(apron,false)[0];assert(oldp);
 assert(Math.abs(oldp.point.y*1000-(Z+z))<.002);
 if(q){const t=(q.point.y-oldp.point.y)*1000;assert(t>=-.030&&t<.053);terrain.push(t)}
}
for(const [x,y] of [[3,17],[8,45],[0,74],[-7,40],[14,77],[-10,80]]){
 ray.set(w(x,y,34),D);const h=ray.intersectObject(scene,true)[0];assert(h&&/Roof/.test(h.object.name),h?.object.name);
 assert(h.object instanceof Mesh&&!Array.isArray(h.object.material)&&!h.object.material.transparent);roof.push((h.point.y*1000)-Z)
}
for(const [x,z] of [[0,1.9],[1.63,1.7],[3.5,2.0],[5.5,1.35],[6.8,2.1],[8.18,1.9],[10.7,2.0],[12.5,1.8]]){
 ray.set(w(x,-11,z),side);ray.far=.025;const h=ray.intersectObject(scene,true)[0];assert(h&&h.object instanceof Mesh&&!Array.isArray(h.object.material)&&!h.object.material.transparent&&/Entry|Entrance/.test(h.object.name),h?.object.name);closure.push(h.object.name);
}
ray.far=Infinity;
for(let x=-19;x<=27;x+=2.75)for(let y=-12;y<=94;y+=2.75){
 ray.set(w(x,y,52),D);
 if(!ray.intersectObject(scene,true).length)continue;
 if(ray.intersectObjects([green,wolji],true).length)foreign.push([x,y]);
}
assert(!foreign.length);
let meshes=0,tri=0,all:string[]=[];scene.traverse(o=>{if(!(o instanceof Mesh))return;assert(o.name.startsWith('BirdPark_'));meshes++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;all.push(o.name)});
assert(all.filter(n=>/FeatherExteriorCurvedVanes/.test(n)).length===2);
assert(tri<65000);
assert(terrain.length>200);
console.log(JSON.stringify({bytes,meshes,triangles:tri,foundationSamples:foundations.length,burialM:[Math.min(...foundations),Math.max(...foundations)],frontBrickSurfacePairs:terrain.length,brickLiftM:[Math.min(...terrain),Math.max(...terrain)],roofHeightsM:roof,closedEntranceRays:closure.length,existingPlantOrWoljiOverlap:foreign.length,noTerrainCut:true}));
