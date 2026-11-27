import {parseFixture} from './fixture-json.mts';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Mesh,Vector3,Raycaster,Box3} from 'three';

const root=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const [asset=new URL('../assets/gyeongju-sports-center-exterior-city.glb',import.meta.url),meta=new URL('../data/gyeongju-sports-center-placement.json',import.meta.url)]=process.argv.slice(2);
async function open(p:string|URL){const b=await readFile(p),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length}}
const [{scene,parser,bytes},{scene:old},{scene:green},{scene:wolji},p]=await Promise.all([open(asset),open(root+'gyeongju.glb'),open(root+'gyeongju-civic-stadium-exterior.glb'),open(root+'hwangseong-park-woodland.glb'),readFile(meta,'utf8').then(parseFixture<typeof import('../data/gyeongju-sports-center-placement.json')>)]);
const land=old.getObjectByName('경주시_전역_·_Copernicus_DSM');assert(land);
const apron=scene.getObjectByName('SportsCivic_ExistingGradeSmallBrickForeground');assert(apron);
assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
assert(!p.interiorAdded&&!p.routeAdded&&!p.groundCuts.length&&!p.existingHits.length);
assert.deepEqual(p.osmContextNodes,[13173458300]);
const [E,N,Z]=p.anchorMeters,a=p.yaw,c=Math.cos(a),s=Math.sin(a),D=new Vector3(0,-1,0),ray=new Raycaster(),side=new Vector3(-s,0,-c);
const w=(x: number,y: number,h: number)=>new Vector3((E+c*x-s*y)/1000,(Z+h)/1000,-(N+s*x+c*y)/1000);
const foundations=[],terrain=[],foreign=[],roof=[],closure=[],steps=[];
for(const [x,y,z] of p.foundationSamples){
 ray.set(w(x,y,48),D);const h=ray.intersectObject(land,false)[0];assert(h);
 const t=(w(x,y,z).y-h.point.y)*1000;assert(t>-.163&&t<-.122); foundations.push(t);
}
for(const [x,y,z] of p.apronSamples.filter((_,i)=>i%3===0)){
 ray.set(w(x,y,46),D);const oldp=ray.intersectObject(land,false)[0],q=ray.intersectObject(apron,false)[0];assert(oldp);
 assert(Math.abs(oldp.point.y*1000-(Z+z))<.002);
 if(q){const t=(q.point.y-oldp.point.y)*1000;assert(t>=-.030&&t<.053);terrain.push(t)}
}
for(const [x,y,z] of p.stairsSamples){
 ray.set(w(x,y,41),D);const h=ray.intersectObject(land,false)[0];assert(h);let e=(w(x,y,z).y-h.point.y)*1000;assert(e<-.101&&e>-.109);steps.push(e);
}
for(const [x,y] of [[7,3],[4,11],[20,10],[-24,14],[-15,14],[-8,20]]){
 ray.set(w(x,y,34),D);const h=ray.intersectObject(scene,true)[0];assert(h&&/Roof/.test(h.object.name),h?.object.name);
 assert(h.object instanceof Mesh&&!Array.isArray(h.object.material)&&!h.object.material.transparent);roof.push((h.point.y*1000)-Z)
}
for(const [x,z] of [[3.5,1.9],[4.63,1.7],[5.5,2.0],[6.5,1.35],[7.8,2.1],[8.18,1.9],[10.7,2.0],[12.5,1.8]]){
 ray.set(w(x,-11,p.visualBase+z),side);ray.far=.025;const h=ray.intersectObject(scene,true)[0];assert(h&&h.object instanceof Mesh&&!Array.isArray(h.object.material)&&!h.object.material.transparent&&/Entry|Entrance|StreetDoor/.test(h.object.name),h?.object.name);closure.push(h.object.name);
}
ray.far=Infinity;
for(let x=-35;x<=24;x+=2.75)for(let y=-10;y<=31;y+=2.75){
 ray.set(w(x,y,52),D);
 if(!ray.intersectObject(scene,true).length)continue;
 if(ray.intersectObjects([green,wolji],true).length)foreign.push([x,y]);
}
assert(!foreign.length);
let meshes=0,tri=0,all: string[]=[];scene.traverse(o=>{if(!(o instanceof Mesh))return;assert(o.name.startsWith('SportsCivic_'));meshes++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;all.push(o.name)});
assert(all.includes('SportsCivic_PublicNameSolidType'));
assert(tri<65000);
assert(terrain.length>80);
console.log(JSON.stringify({bytes,meshes,triangles:tri,foundationSamples:foundations.length,burialM:[Math.min(...foundations),Math.max(...foundations)],frontBrickSurfacePairs:terrain.length,brickLiftM:[Math.min(...terrain),Math.max(...terrain)],stepsCount:steps.length,roofHeightsM:roof,closedEntranceRays:closure.length,existingStadiumAndWoodlandOverlap:foreign.length,noTerrainCut:true}));
