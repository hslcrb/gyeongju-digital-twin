import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {readFile,access} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Raycaster,Vector3,Box3,Mesh,BufferGeometry,BufferAttribute} from 'three';
const [asset=new URL('../assets/yangnam-residents-hall-exterior-city.glb',import.meta.url),geo=new URL('../data/yangnam-residents-hall-placement.json',import.meta.url),roadSrc]=process.argv.slice(2);
const dir=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
async function open(path){const b=await readFile(path),o=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');o.scene.updateMatrixWorld(true);return {...o,bytes:b.length}}
const roadTiles=(await Promise.all(['central','southwest','southeast','northwest','northeast'].map(n=>{const f='road-network-'+n+'.glb';return access(dir+f).then(()=>f,()=>null)}))).filter(Boolean);
const [{scene,parser,bytes},{scene:old},...roads]=await Promise.all([open(asset),...['gyeongju.glb',...roadTiles].map(x=>open(dir+x))]);
const P=JSON.parse(await readFile(geo,'utf8')),[E,N,Z]=P.anchorMeters,c=Math.cos(P.yaw),s=Math.sin(P.yaw);
const pos=(x,y,z)=>new Vector3((E+c*x-s*y)/1000,(Z+z)/1000,-(N+s*x+c*y)/1000);
const local=(lat,lon)=>{const e=(lon-129.211)*111320*Math.cos(35.832*Math.PI/180)-E,n=(lat-35.832)*111132-N;return [c*e+s*n,-s*e+c*n]};
const downward=new Vector3(0,-1,0),inward=new Vector3(-s,0,-c),r=new Raycaster();
const rawLand=old.getObjectByName('경주시_전역_·_Copernicus_DSM');assert(rawLand);
const sourceGeometry=rawLand.geometry,pv=sourceGeometry.attributes.position,ip=sourceGeometry.index;
const srcVertices=Array.from({length:pv.count},(_,i)=>new Vector3().fromBufferAttribute(pv,i).applyMatrix4(rawLand.matrixWorld));
const region=new Box3().setFromPoints([pos(-55,-25,-10),pos(-55,55,70),pos(55,-25,-10),pos(55,55,70)]);const VERTS=[];
for(let i=0;i<(ip?.count??pv.count);i+=3){
 const pts=[i,i+1,i+2].map(k=>srcVertices[ip?ip.getX(k):k]);
 if((pts.every(v=>v.x<region.min.x)||pts.every(v=>v.x>region.max.x)||pts.every(v=>v.z<region.min.z)||pts.every(v=>v.z>region.max.z)))continue;
 for(const v of pts)VERTS.push(v.x,v.y,v.z);
}
const cut=new BufferGeometry();cut.setAttribute('position',new BufferAttribute(new Float64Array(VERTS),3));
const land=new Mesh(cut,rawLand.material);
r.set(pos(4,-.65,35),downward);const originalH=r.intersectObject(rawLand,false)[0],sampleH=r.intersectObject(land,false)[0];
assert(originalH&&sampleH&&Math.abs(originalH.point.y-sampleH.point.y)<1e-10);
const get=n=>scene.getObjectByName('YangnamResidentsHall_'+n);
const structure=get('ExistingGradeExteriorFoundationFollowsDSM'),treads=get('FirstFacadeActualStairTreads'),roof=get('PlainRoofTopFace');
const glyph=get('ObservedFacadePlaqueGlyphs'),shield=get('OpaqueWallBehindAllPublicGlazing'),balustrade=get('FrostedOuterBalustradeSealed');
assert(structure&&treads&&roof&&glyph&&shield&&balustrade);
assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));assert.equal(parser.json.images?.length??0,0);
assert(!P.interiorAdded&&!P.routeAdded&&!P.groundCuts.length&&!P.existingHits.length);
assert.equal(P.osmWay,null);
const foot=[];
for(const [x,y,z] of P.foundationSamples){
 r.set(pos(x,y,35),downward);
 const old=r.intersectObject(land,false)[0];assert(old);
 const buried=(pos(x,y,z).y-old.point.y)*1000;
 assert(buried>-.164&&buried<-.156);
 foot.push(buried);
}
const footChecked=[];const foundations=[];scene.traverse(o=>{if(o.isMesh&&o.name.endsWith('FoundationFollowsDSM'))foundations.push(o)});
for(const o of foundations){
 const a=o.geometry.attributes.position;
 let n=0;
 for(let i=0;i<a.count;i++){
  const v=new Vector3().fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);
  r.set(new Vector3(v.x,.18,v.z),downward);
  const h=r.intersectObject(land,false)[0];assert(h);
  const delta=(v.y-h.point.y)*1000;
  if(delta<-.15){assert(delta>-.164&&delta<-.155,delta);footChecked.push(delta);n++}
 }
 assert(n>=30,JSON.stringify([o.name,n]));
}
const step=[];
for(const [x,y,z] of P.stepSamples){
 r.set(pos(x,y,25),downward);
 const h=r.intersectObject(treads,false)[0],old=r.intersectObject(land,false)[0];
 assert(h&&old);assert(Math.abs((h.point.y-pos(x,y,z).y)*1000)<.0022);
 const clearance=(h.point.y-old.point.y)*1000;assert(clearance>.01,JSON.stringify({x,y,z,clearance}));step.push(clearance);
}
const roofHeights=[];
for(const [x,y] of [[1,.67],[10,1.3],[4,10],[0,18],[5,22],[2,31]]){
 r.set(pos(x,y,30),downward);const h=r.intersectObject(roof,false)[0];assert(h);
 const z=h.point.y*1000-Z;assert(Math.abs(z-8.773)<.0025,z);roofHeights.push(z);
}
const closure=[];
for(const [x,z] of P.wallSections){
 r.set(pos(x,-4,z),inward);r.far=.005;
 const h=r.intersectObject(scene,true)[0];
 assert(h&&h.object.material.transparent===false,JSON.stringify({x,z,name:h?.object.name}));
 closure.push(h.object.name);
}
r.far=Infinity;
const bRibs=[];scene.traverse(o=>{if(o.isMesh&&/CedarToneExtrudedPublicRibs/.test(o.name))bRibs.push(o)});
assert.equal(bRibs.length,5); const projection=[];
for(let x=1;x<12;x+=.013){
 r.set(pos(x,-2,5.65),inward);
 const h=r.intersectObjects(bRibs,false)[0];if(h)projection.push((h.point.distanceTo(r.ray.origin))*1000);
}
assert(projection.length>150);assert(Math.max(...projection)-Math.min(...projection)>.014); 
const focus=new Box3().setFromObject(scene).expandByScalar(.004);focus.min.y=0;focus.max.y=.04;
const drawnRoad=[];for(const {scene:o} of roads)o.traverse(n=>{if(n.isMesh&&/^Surface_/.test(n.name))drawnRoad.push(n)});
old.traverse(o=>{if(o.isMesh&&/^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|service|pedestrian|living_street)$/.test(o.name))drawnRoad.push(o)});
const near=drawnRoad.filter(o=>new Box3().setFromObject(o).intersectsBox(focus));
let roadActual=[];
for(let x=-6;x<=13.2;x+=.83)for(let y=-1.8;y<=37.8;y+=.83){
 r.set(pos(x,y,27),downward);if(!r.intersectObjects([roof,treads],false).length)continue;
 const h=r.intersectObjects(near,false)[0];if(h)roadActual.push([x,y,h.object.name]);
}
assert(!roadActual.length,JSON.stringify(roadActual));
const roadJson=JSON.parse(await readFile(roadSrc??new URL('../data/yangnam-hall-public-osm-context.json',import.meta.url),'utf8'));
let rayCount=0,min=Infinity;
for(const p of Object.values(roadJson)){
 const v=p.map(w=>local(...w));
 for(let j=1;j<v.length;j++){
  const [a,b]=v[j-1],[c,d]=v[j];let n=Math.ceil(Math.hypot(c-a,d-b)/.40);
  for(let i=0;i<=n;i++){
   const x=a+(c-a)*i/n,y=b+(d-b)*i/n;
   if(x< -95||x>90||y< -55||y>105)continue;
   r.set(pos(x,y,30),downward);assert.equal(r.intersectObjects([roof,treads],false).length,0,JSON.stringify([x,y]));rayCount++;
   const ring=[...P.outlineLocal,P.outlineLocal[0]];
   for(let p=1;p<ring.length;p++){const [s,t]=ring[p-1],[u,v]=ring[p];const a=u-s,b=v-t,k=Math.max(0,Math.min(1,((x-s)*a+(y-t)*b)/(a*a+b*b)));min=Math.min(min,Math.hypot(x-s-k*a,y-t-k*b))}
  }
 }
}
assert(rayCount>500&&min>2);
const siblings=(await Promise.all(['haseo-jinri-shingle.glb','yangnam-columnar-fan-city.glb'].map(f=>access(dir+f).then(()=>open(dir+f),()=>null)))).filter(Boolean);
const ownBounds=new Box3().setFromObject(scene);
for(const coast of siblings)assert(!ownBounds.intersectsBox(new Box3().setFromObject(coast.scene)));
let meshes=0,triangles=0;scene.traverse(o=>{if(!o.isMesh)return;assert(o.name.startsWith('YangnamResidentsHall_'));meshes++;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});
assert(triangles<33000);
console.log(JSON.stringify({bytes,meshes,triangles,documentedFootPoints:foot.length,glbFoundationVertices:footChecked.length,footingBurialM:[Math.min(...footChecked),Math.max(...footChecked)],stepTreadRays:step.length,stepClearanceM:[Math.min(...step),Math.max(...step)],opaqueFacadeRays:closure.length,roofRays:roofHeights.length,ribSurfaceRays:projection.length,observedPlaqueMesh:true,existingCoastLayersChecked:siblings.length,oldRoadSurfaceOverlap:roadActual.length,roadTiles,osmRoadRays:rayCount,osmRoadMinClearanceM:min,noTerrainCut:true}));
