import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Raycaster,Box3} from 'three';
import {deriveLifelongCurrentProxy} from '../scripts/derive-lifelong-current-proxy.mjs';
const root=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const [asset=new URL('../assets/gyeongju-lifelong-family-exterior-city.glb',import.meta.url),meta=new URL('../data/gyeongju-lifelong-family-placement.json',import.meta.url)]=process.argv.slice(2);
async function open(p){const b=await readFile(p),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length}}
const [{scene,parser,bytes},{scene:previous},p,...rr]=await Promise.all([open(asset),open(root+'city-detail.glb'),readFile(meta,'utf8').then(JSON.parse),...['central','southwest'].map(x=>open(root+'road-network-'+x+'.glb'))]);
const land=previous.getObjectByName('terrainland'),ap=scene.getObjectByName('LifelongFamily_PhotoGroundedBrickForecourt');assert(land&&ap);
assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
assert(!p.interiorAdded&&!p.routeAdded&&!p.groundCuts.length&&p.replaceProxies&&p.onlyOwner.length===1&&p.onlyOwner[0]===1167508592);
const check=await deriveLifelongCurrentProxy(await readFile(root+'city-detail.glb'));assert(check);
const E=p.anchorMeters[0],N=p.anchorMeters[1],Z=p.anchorMeters[2],a=p.yaw,c=Math.cos(a),s=Math.sin(a),D=new Vector3(0,-1,0),ray=new Raycaster(),side=new Vector3(-s,0,-c),w=(x,y,h)=>new Vector3((E+c*x-s*y)/1000,(Z+h)/1000,-(N+s*x+c*y)/1000);
const foundations=[],terrain=[];
for(const [x,y,z] of p.foundationSamples){
 ray.set(w(x,y,70),D);const hit=ray.intersectObject(land,false)[0];assert(hit);const d=w(x,y,z).y*1000-hit.point.y*1000;assert(Math.abs(d+.16)<.002||Math.abs(d+.08)<.002);foundations.push(d);
}
for(const [x,y,z] of p.forecourtSamples.filter((_,i)=>i%4===0)){
 ray.set(w(x,y,50),D);const hit=ray.intersectObject(land,false)[0],H=ray.intersectObject(ap,false)[0];assert(hit);assert(Math.abs(hit.point.y*1000-(Z+z))<.003);
 if(H){const delta=(H.point.y-hit.point.y)*1000;assert(delta>-.032&&delta<.051);terrain.push(delta)}
}
let meshes=0,tri=0,maxY=-1e9;
const box=new Box3().setFromObject(scene);
const roof=[],closed=[],rs=[],foreign=[],matched=[];
const RoadMeshes=rr.flatMap(({scene})=>{const a=[];scene.traverse(o=>{if(o.isMesh&&/^Surface_/.test(o.name))a.push(o)});return a});
for(const [name,x,y,z] of p.roofSamples){
 ray.set(w(x,y,45),D);const H=ray.intersectObject(scene,true)[0];assert(H?.object.name.includes(name),H?.object.name);const e=H.point.y*1000-Z;assert(e>=z-.04&&e<z+.28);roof.push([name,e]);
}
for(const [x,z] of [[-2.9,1.48],[-1.8,1.48],[-.65,1.56],[.5,1.64],[1.5,1.7],[2.9,1.9],[4.3,1.85],[5.6,1.6]]){
 ray.set(w(x,-8,z),side);const H=ray.intersectObject(scene,true)[0];assert(H&&!H.object.material.transparent&&(/Opaque|ClosedPhotoEntranceGlass/.test(H.object.name)),H?.object.name);closed.push(H.object.name)
}
for(let i=0;i<p.forecourtSamples.length;i+=9){
 const [x,y]=p.forecourtSamples[i];ray.set(w(x,y,62),D);const H=ray.intersectObjects(RoadMeshes,false)[0];if(H)rs.push([x,y,H.object.name]);
}
assert(!rs.length,JSON.stringify(rs.slice(0,10)));
const oldMeshes=previous.children.filter(x=>/building-facades|flat-roofs|mapped-or-inferred-pitch/.test(x.name)), others=await Promise.all(['gyeongju-eupseong-exterior.glb','gyeongju-central-market-city.glb','gyeongju-post-office-exterior.glb','sorabol-cultural-hall-exterior.glb'].map(x=>open(root+x)));
for(let x=-27;x<=32;x+=1.5)for(let y=-27;y<=26;y+=1.5){
 ray.set(w(x,y,62),D);
 if(!ray.intersectObject(scene,true).length)continue;
 const hist=ray.intersectObjects(oldMeshes,false);
 for(const h of hist){
   (check.trianglesByMesh[h.object.name]?.includes(h.faceIndex)?matched:foreign).push([x,y,h.object.name,h.faceIndex]);
 }
 assert(!ray.intersectObjects(others.map(o=>o.scene),true).length);
}
assert(!foreign.length,JSON.stringify(foreign.slice(0,10)));assert(matched.length>200);
scene.traverse(o=>{if(!o.isMesh)return;assert(o.name.startsWith('LifelongFamily_'));meshes++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});
assert(terrain.length>=310);assert(tri<260000);assert(box.min.x>-.058&&box.max.x<.012&&box.min.z>-1.81&&box.max.z<-1.74);
console.log(JSON.stringify({bytes,meshes,triangles:tri,foundationSamples:foundations.length,burialM:[Math.min(...foundations),Math.max(...foundations)],forecourtSurfacePairs:terrain.length,forecourtLiftM:[Math.min(...terrain),Math.max(...terrain)],roofRidgeHits:roof,southExteriorOpaqueHits:closed.length,existingRoadOverlap:rs.length,matchedExactProxyHits:matched.length,unchangedForeignProxyHits:foreign.length,noTerrainCut:true}));
