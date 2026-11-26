import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Raycaster,Box3} from 'three';

const root=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const [asset=new URL('../assets/songhwa-library-exterior-city.glb',import.meta.url),meta=new URL('../data/songhwa-library-placement.json',import.meta.url)]=process.argv.slice(2);
async function open(p){const b=await readFile(p),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length}}
const [{scene,parser,bytes},{scene:old},{scene:green},{scene:wolji},p]=await Promise.all([open(asset),open(root+'gyeongju.glb'),open(root+'gyeongju-city-library-exterior.glb'),open(root+'seocheon-left-bank.glb'),readFile(meta,'utf8').then(JSON.parse)]);
const land=old.getObjectByName('경주시_전역_·_Copernicus_DSM');assert(land);
const apron=scene.getObjectByName('SonghwaLibrary_RealDSMEdgePublicPaving');assert(apron);
assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
assert(!p.interiorAdded&&!p.routeAdded&&!p.groundCuts.length&&!p.existingHits.length);
assert.equal(p.osmWay,892643377);
const [E,N,Z]=p.anchorMeters,a=p.yaw,c=Math.cos(a),s=Math.sin(a),D=new Vector3(0,-1,0),ray=new Raycaster(),side=new Vector3(-s,0,-c);
const w=(x,y,h)=>new Vector3((E+c*x-s*y)/1000,(Z+h)/1000,-(N+s*x+c*y)/1000);
const foundations=[],terrain=[],foreign=[],roof=[],closure=[],roadHits=[];
const roads=(await Promise.all(['road-network-central.glb','road-network-southwest.glb'].map(q=>open(root+q)))).flatMap(({scene})=>{const a=[];scene.traverse(m=>{if(m.isMesh&&/^Surface_/.test(m.name))a.push(m)});return a});
for(const [x,y,z] of p.foundationSamples){
 ray.set(w(x,y,48),D);const h=ray.intersectObject(land,false)[0];assert(h);
 const t=(w(x,y,z).y-h.point.y)*1000;assert(t>-.163&&t<-.122); foundations.push(t);
}
for(const [x,y,z] of p.apronSamples.filter((_,i)=>i%3===0)){
 ray.set(w(x,y,46),D);const oldp=ray.intersectObject(land,false)[0],q=ray.intersectObject(apron,false)[0];assert(oldp);
 assert(Math.abs(oldp.point.y*1000-(Z+z))<.002);
 if(q){const t=(q.point.y-oldp.point.y)*1000;assert(t>=-.030&&t<.053);terrain.push(t)}
}
for(const [x,y] of [[-12,5],[-3,5],[-14,-1.7],[4,-4],[7,4],[8,-11]]){
 ray.set(w(x,y,34),D);const h=ray.intersectObject(scene,true)[0];assert(h&&/Roof|TopLip/.test(h.object.name),h?.object.name);
 assert(!h.object.material.transparent);roof.push((h.point.y*1000)-Z)
}
for(const [x,z] of [[-4.75,1.88],[-4.07,1.7],[-3.45,2.0],[-2.80,1.35],[-2.18,2.1],[-1.35,1.9],[-.72,2.0],[.22,1.8]]){
 ray.set(w(x,-11,z),side);ray.far=.025;const h=ray.intersectObject(scene,true)[0];assert(h&&!h.object.material.transparent&&/Entry|Entrance|StreetDoor/.test(h.object.name),h?.object.name);closure.push(h.object.name);
}
ray.far=Infinity;
const panes=[],towardCurve=new Vector3(c,0,-s);
for(const y of [-4.8,-6.1,-7.3,-8.7,-10.3,-12.2,-14.2]){
 ray.set(w(-1,y,7.11),towardCurve);
 const h=ray.intersectObject(scene,true)[0];
 assert(h&&/RightCurvedOpaqueGlass|RightDarkCurved/.test(h.object.name),[y,h?.object.name]);
 panes.push(h.object.name);
}
for(let x=-22;x<=14;x+=2.2)for(let y=-17;y<=13;y+=2.2){
 ray.set(w(x,y,52),D);
 if(!ray.intersectObject(scene,true).length)continue;
 if(ray.intersectObjects([green,wolji],true).length)foreign.push([x,y]);
 if(ray.intersectObjects(roads,false).length)roadHits.push([x,y]);
}
assert(!foreign.length);assert(!roadHits.length,JSON.stringify(roadHits));
let meshes=0,tri=0,all=[];scene.traverse(o=>{if(!o.isMesh)return;assert(o.name.startsWith('SonghwaLibrary_'));meshes++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;all.push(o.name)});
assert(all.includes('SonghwaLibrary_PublicNameLetters'));assert(all.filter(n=>/RightCurvedOpaqueGlass/.test(n)).length===5);
assert(tri<65000);
assert(terrain.length>105);
console.log(JSON.stringify({bytes,meshes,triangles:tri,foundationSamples:foundations.length,burialM:[Math.min(...foundations),Math.max(...foundations)],frontBrickSurfacePairs:terrain.length,brickLiftM:[Math.min(...terrain),Math.max(...terrain)],roofHeightsM:roof,closedEntranceRays:closure.length,curvedGlassActualRays:panes.length,existingMainLibraryOrSeocheonOverlap:foreign.length,existingRoadNetworkOverlap:roadHits.length,noTerrainCut:true}));
