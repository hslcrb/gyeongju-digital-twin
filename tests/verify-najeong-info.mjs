import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {readFile,access} from 'node:fs/promises';
import {Vector3,Raycaster,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {inspectCampRoads} from '../scripts/najeong-camp-road-projection.mjs';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const dir=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const [asset=new URL('../assets/najeong-camp-info-exterior-city.glb',import.meta.url),config=new URL('../data/najeong-camp-info-placement.json',import.meta.url),roadSrc]=process.argv.slice(2);
async function open(name){
 const b=await readFile(name),o=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 o.scene.updateMatrixWorld(true);return {...o,bytes:b.length};
}
const required=['gampo-nature-coast.glb','gyeongju.glb','najeong-sand-fringe-city.glb'];
const roadFiles=(await Promise.all(['gampo-corridor.glb','road-detail.glb',...['central','southwest','southeast','northwest','northeast'].map(n=>'road-network-'+n+'.glb')].map(f=>access(dir+f).then(()=>f,()=>null)))).filter(Boolean);
const [{scene,parser,bytes},{scene:coastal},{scene:general},{scene:najeongFringe},...roads]=await Promise.all([open(asset),...[...required,...roadFiles].map(x=>open(dir+x))]);
const M=JSON.parse(await readFile(config,'utf8')),[E,N,Z]=M.anchorMeters,c=Math.cos(M.yaw),s=Math.sin(M.yaw);
assert.equal(M.campSiteWay,1507441182);assert.equal(M.osmWay,null);assert.equal(M.terrainLayer,'gampo-nature-coast.glb');
assert(!M.interiorAdded&&!M.routeAdded&&!M.groundCuts.length);
assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));assert.equal(parser.json.images?.length??0,0);
const to=(x,y,z)=>new Vector3((E+c*x-s*y)/1000,(Z+z)/1000,-(N+s*x+c*y)/1000);
const from=(lat,lon)=>{const x=(lon-129.211)*111320*Math.cos(35.832*Math.PI/180)-E,y=(lat-35.832)*111132-N;return [c*x+s*y,-s*x+c*y]};
const down=new Vector3(0,-1,0),inward=new Vector3(-s,0,-c),r=new Raycaster();
const land=coastal.getObjectByName('Terrain_GampoNature_남부');assert(land);
const shore=['BeachDry_Najeong','BeachWet_Najeong'].map(n=>coastal.getObjectByName(n));assert(shore.every(Boolean));
const get=n=>scene.getObjectByName('NajeongCampInfo_'+n);
const pad=get('GroundedThinPlinthBottom'),hood=get('BowedRedFacadeCanopy'),roof=get('WeatherproofThinRoofCap');
assert(pad&&hood&&roof&&get('ObservedFrontKoreanLetters')&&get('ObservedSideKoreanLetters'));
const src=pad.geometry.attributes.position,foot=[];
for(let i=0;i<src.count;i++){
 const v=new Vector3().fromBufferAttribute(src,i).applyMatrix4(pad.matrixWorld);
 r.set(new Vector3(v.x,.04,v.z),down);const h=r.intersectObject(land,false)[0];assert(h);
 const dv=(v.y-h.point.y)*1000;
 if(dv<-.088){assert(dv>-.137&&dv<-.132,JSON.stringify({i,dv}));foot.push(dv)}
}
assert(foot.length>=80);
const outdoors=[];
for(const [x,z] of M.windowSamples){
 r.set(to(x,-1,z),inward);r.far=.0015;const h=r.intersectObject(scene,true)[0];r.far=Infinity;
 assert(h&&h.object.material.transparent===false);outdoors.push(h.object.name);
}
assert(outdoors.filter(n=>n.includes('Pane')).length>=6,JSON.stringify(outdoors));
const arc=[];
for(const [x,y] of M.casingSamples){
 r.set(to(x,y,9),down);const h=r.intersectObject(hood,false)[0];assert(h);
 let t=(y+.131)/(-.58+.131),z=2.58-.165*t-.032*Math.sin(Math.PI*t);
 const dz=h.point.y*1000-Z-z;assert(Math.abs(dz)<.0022,dz);arc.push(dz);
}
const tops=[];for(const [x,y] of [[.5,.5],[2.1,1],[3.8,1.3],[5.3,2.7],[3.4,4.0],[.7,3.8]]){
 r.set(to(x,y,9),down);const h=r.intersectObject(roof,false)[0];assert(h&&Math.abs(h.point.y*1000-Z-2.855)<.001);tops.push(h.point.y*1000-Z);
}
const drawRoad=[];
for(const scene of [general,...roads.map(o=>o.scene)])scene.traverse(o=>{if(o.isMesh&&/^Surface_|Road|도로|^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|service|living_street)$/.test(o.name))drawRoad.push(o)});
const bounds=new Box3().setFromObject(scene).expandByScalar(.001);bounds.min.y=0;bounds.max.y=.04;
const roadInRange=drawRoad.filter(o=>new Box3().setFromObject(o).intersectsBox(bounds));
let floorPairs=0,shoreHits=0,roadHits=0;
const roadMeshes=new Set();
for(let x=-.05;x<5.85;x+=.15)for(let y=-.61;y<4.64;y+=.15){
 r.set(to(x,y,11),down);if(!r.intersectObjects([roof,hood],false).length)continue;
 const h=r.intersectObject(land,false)[0];assert(h);floorPairs++;
 if(r.intersectObjects(shore,false).length||r.intersectObject(najeongFringe,true).length)shoreHits++;
 const streets=r.intersectObjects(roadInRange,false);
 if(streets.length){roadHits++;for(const h of streets)roadMeshes.add(h.object.name);}
}
assert(floorPairs>1200&&shoreHits===0,JSON.stringify({floorPairs,shoreHits}));
const refs=new URL('../',import.meta.url);
const publicPlaces=JSON.parse(await readFile(new URL('src/najeong-camp-info-places.json',refs),'utf8'));
const manifest=JSON.parse(await readFile(new URL('data/najeong-camp-publication.json',refs),'utf8'));
const editorial=JSON.parse(await readFile(new URL('data/najeong-camp-info-preview-places.json',refs),'utf8'));
assert.ok(Array.isArray(publicPlaces)&&editorial.length===2);
assert.equal(publicPlaces.length,2);
assert.equal(manifest.defaultCity,'certification-gated');
assert.equal(manifest.revisedRoadOrGround,false);
const roadProof=await inspectCampRoads(dir,M);
const roadCoverageComplete=roadProof.missing.length===0;
assert.equal(roadProof.overlaps,0,JSON.stringify(roadProof.reports.filter(r=>r.hits.length)));
assert.equal(roadHits,0,JSON.stringify({floorPairs,shoreHits,roadHits,roadCoverageComplete}));
if(roadCoverageComplete)assert.ok(roadProof.certified);
const osm=JSON.parse(await readFile(roadSrc??new URL('../data/najeong-camp-public-osm-context.json',import.meta.url),'utf8'));
const ring=[...M.outlineLocal,M.outlineLocal[0]];let roadProbes=0,osmMin=Infinity;
for(const [id,pts] of Object.entries(osm)){
 if(id==='1507441182'||id==='564995118')continue;
 const V=pts.map(p=>from(...p));
 for(let j=1;j<V.length;j++){
  const a=V[j-1],b=V[j],L=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.32);
  for(let k=0;k<=L;k++){
   const t=k/L,x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t;
   if(x < -80||x>80||y<-80||y>80)continue;
   r.set(to(x,y,9),down);assert(!r.intersectObjects([roof,hood],false).length,JSON.stringify({id,x,y}));
   roadProbes++;
   for(let i=1;i<ring.length;i++){
    const [x0,y0]=ring[i-1],[x1,y1]=ring[i],w=x1-x0,h=y1-y0,u=Math.max(0,Math.min(1,((x-x0)*w+(y-y0)*h)/(w*w+h*h)));
    osmMin=Math.min(osmMin,Math.hypot(x-x0-u*w,y-y0-u*h));
   }
  }
 }
}
assert(roadProbes>300&&osmMin>1.1,JSON.stringify({roadProbes,osmMin}));
assert(Math.max(...M.footingRangeMetres)-Math.min(...M.footingRangeMetres)<.30);
let meshes=0,triangles=0;scene.traverse(o=>{if(!o.isMesh)return;assert(o.name.startsWith('NajeongCampInfo_'));meshes++;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});
assert(triangles<14500);
console.log(JSON.stringify({bytes,meshes,triangles,foundationGeometrySamples:foot.length,foundationBurialM:[Math.min(...foot),Math.max(...foot)],originalGradeSpanM:Math.max(...M.footingRangeMetres)-Math.min(...M.footingRangeMetres),realExteriorOpaqueRays:outdoors.length,canopyCurvatureRays:arc.length,roofRays:tops.length,terrainProbePairs:floorPairs,shoreAndFringeOverlaps:shoreHits,roadCoverageComplete,roadFootprintRayHits:roadHits,roadHitMeshes:[...roadMeshes],publication:manifest.defaultCity,osmRoadProbes:roadProbes,osmRoadMinClearanceM:osmMin,noTerrainCut:true}));
