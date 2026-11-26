import assert from 'node:assert/strict';import {fileURLToPath} from 'node:url';import {readFile} from 'node:fs/promises';
const root=process.env.HW_ROOT?process.env.HW_ROOT+'/':fileURLToPath(new URL('../',import.meta.url)),three=root+'node_modules/three/';
const {GLTFLoader}=await import(three+'examples/jsm/loaders/GLTFLoader.js'),{MeshoptDecoder}=await import(three+'examples/jsm/libs/meshopt_decoder.module.js'),{Vector3,Raycaster,Box3}=await import(three+'build/three.module.js');
const [asset=root+'assets/hwangnam-civic-exterior-city.glb',meta=root+'data/hwangnam-civic-placement.json']=process.argv.slice(2);
async function open(p){const b=await readFile(p),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length}}
const [{scene,parser,bytes},{scene:previous},p,...rr]=await Promise.all([open(asset),open(root+'assets/city-detail.glb'),readFile(meta,'utf8').then(JSON.parse),...['central','southwest'].map(x=>open(root+'assets/road-network-'+x+'.glb'))]);
const land=previous.getObjectByName('terrainland'),ap=scene.getObjectByName('PhotoGroundedBrickForecourtSheet');assert(land&&ap);
assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
assert(!p.interiorAdded&&!p.routeAdded&&!p.groundCuts.length&&!p.replaceProxies&&!p.existingIntersection.length);
const E=p.anchorMeters[0],N=p.anchorMeters[1],Z=p.anchorMeters[2],D=new Vector3(0,-1,0),ray=new Raycaster(),side=new Vector3(0,0,-1),w=(x,y,h)=>new Vector3((E+x)/1000,(Z+h)/1000,-(N+y)/1000);
const foundations=[],terrain=[];
for(const [x,y,z] of p.foundationSamples){
 ray.set(w(x,y,70),D);const hit=ray.intersectObject(land,false)[0];assert(hit);const d=w(x,y,z).y*1000-hit.point.y*1000;assert(d>-.162&&d<-.158);foundations.push(d);
}
for(const [x,y,z] of p.forecourtSamples.filter((_,i)=>i%4===0)){
 ray.set(w(x,y,50),D);const hit=ray.intersectObject(land,false)[0],H=ray.intersectObject(ap,false)[0];assert(hit);assert(Math.abs(hit.point.y*1000-(Z+z))<.003);
 if(H){const delta=(H.point.y-hit.point.y)*1000;assert(delta>-.032&&delta<.051);terrain.push(delta)}
}
let meshes=0,tri=0,maxY=-1e9;
const box=new Box3().setFromObject(scene);
const roof=[],closed=[],rs=[];
const RoadMeshes=rr.flatMap(({scene})=>{const a=[];scene.traverse(o=>{if(o.isMesh&&/^Surface_/.test(o.name))a.push(o)});return a});
for(const [name,x,y,z] of p.roofSamples){
 ray.set(w(x,y,45),D);const H=ray.intersectObject(scene,true)[0];assert(H?.object.name.includes(name),H?.object.name);const e=H.point.y*1000-Z;assert(e>=z-.04&&e<z+.28);roof.push([name,e]);
}
for(const [x,z] of [[3.1,1.6],[5.05,1.7],[8.5,1.6],[10.95,1.7],[13.45,1.8],[-10.6,1.7],[-7.55,1.8],[-4.65,1.65]]){
 ray.set(w(x,-13,z),side);const H=ray.intersectObject(scene,true)[0];assert(H&&!H.object.material.transparent&&(/Opaque|Mullions|Stone/.test(H.object.name)),H?.object.name);closed.push(H.object.name)
}
for(let i=0;i<p.forecourtSamples.length;i+=9){
 const [x,y]=p.forecourtSamples[i];ray.set(w(x,y,62),D);const H=ray.intersectObjects(RoadMeshes,false)[0];if(H)rs.push([x,y,H.object.name]);
}
assert(!rs.length,JSON.stringify(rs.slice(0,10)));
scene.traverse(o=>{if(!o.isMesh)return;assert(o.name.startsWith('HwangnamCivic_')||o.name==='PhotoGroundedBrickForecourtSheet');meshes++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});
assert(terrain.length>=280);assert(tri<145000);assert(box.min.x>-.52&&box.max.x<-.488&&box.min.z>-.157&&box.max.z<-.124);
console.log(JSON.stringify({bytes,meshes,triangles:tri,foundationSamples:foundations.length,burialM:[Math.min(...foundations),Math.max(...foundations)],forecourtSurfacePairs:terrain.length,forecourtLiftM:[Math.min(...terrain),Math.max(...terrain)],roofRidgeHits:roof,southExteriorOpaqueHits:closed.length,existingRoadOverlap:rs.length,existingOtherBuildingOverlap:p.existingIntersection.length,noTerrainCut:true}));
const places=JSON.parse(await readFile(root+'src/hwangnam-civic-places.json','utf8'));
const source=JSON.parse(await readFile(meta,'utf8'));
for(const [i,point] of source.shots.entries()){
 const place=places[i],target=new Vector3(place.xy[0]*.001,place.elevation*.002,-place.xy[1]*.001);
 assert(target.distanceTo(new Vector3(...point.target))<1e-10);
 assert(target.add(new Vector3(...place.eyeOffsetMetres).multiplyScalar(.001)).distanceTo(new Vector3(...point.camera))<1e-10);
}
