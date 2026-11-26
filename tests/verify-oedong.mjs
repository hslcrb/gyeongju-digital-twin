import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {readFile,access} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Raycaster,Vector3,Box3} from 'three';
const [asset=new URL('../assets/oedong-market-exterior-city.glb',import.meta.url),meta=new URL('../data/oedong-market-placement.json',import.meta.url)]=process.argv.slice(2);
const assets=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
async function open(path){
 const b=await readFile(path),o=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 o.scene.updateMatrixWorld(true);return {...o,bytes:b.length};
}
const roadTiles=(await Promise.all(["central","southwest","southeast","northwest","northeast"].map(name=>{const file="road-network-"+name+".glb";return access(assets+file).then(()=>file,()=>null)}))).filter(Boolean);
const [{scene,parser,bytes},{scene:old},...roads]=await Promise.all([open(asset),...["gyeongju.glb",...roadTiles].map(x=>open(assets+x))]);
const P=JSON.parse(await readFile(meta,'utf8')),[E,N,Z]=P.anchorMeters,c=Math.cos(P.yaw),s=Math.sin(P.yaw);
const pos=(x,y,z)=>new Vector3((E+c*x-s*y)/1000,(Z+z)/1000,-(N+s*x+c*y)/1000);
const d=new Vector3(0,-1,0),r=new Raycaster(),land=old.getObjectByName('경주시_전역_·_Copernicus_DSM');
const get=n=>scene.getObjectByName('OedongMarket_'+n);
const roof=get('WhiteNotchedOuterMembrane'),pads=get('GroundedExteriorVisiblePostPads'),soffit=get('OpaqueShadowSoffit'),dome=get('RaisedCircularClerestoryCap');
assert(roof&&soffit&&dome&&pads);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));assert.equal(parser.json.images?.length??0,0);
assert.equal(P.osmWay,null);assert(!P.existingHits.length&&!P.interiorAdded&&!P.routeAdded&&!P.groundCuts.length);
const allRoad=[];for(const {scene:x} of roads)x.traverse(o=>{if(o.isMesh&&/^Surface_/.test(o.name))allRoad.push(o)});
old.traverse(o=>{if(o.isMesh&&/^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|service|pedestrian|living_street)$/.test(o.name))allRoad.push(o)});
const focus=new Box3().setFromObject(roof).expandByScalar(.004);focus.min.y=.13;focus.max.y=.26;
const nearbyRoad=allRoad.filter(q=>new Box3().setFromObject(q).intersectsBox(focus));
const hits=P.postRoofContacts.map(([x,y,z])=>{
 r.set(pos(x,y,z-.95),d.clone().negate()); const a=r.intersectObject(soffit,false)[0];
 // Upward sees bearing caps before soffit. From above, a cap penetrates the hidden sheet by less than 8 cm.
 r.set(pos(x,y,z+1),d); const h=r.intersectObject(get('VisibleColumnCaps'),false)[0];
 assert(a&&h); const dz=(h.point.y-a.point.y)*1000; assert(dz>.035&&dz<.074,dz);return dz;
});
const foot=[];const padV=pads.geometry.attributes.position;
for(let i=0;i<padV.count;i++){
 const v=new Vector3().fromBufferAttribute(padV,i).applyMatrix4(pads.matrixWorld);r.set(new Vector3(v.x,.45,v.z),d);const h=r.intersectObject(land,false)[0];assert(h);
 const dz=(v.y-h.point.y)*1000;if(dz<0){assert(dz>-.164&&dz<-.155,dz);foot.push(dz)}
}
assert(foot.length>=192);
const small=P.surfaceSamples.map(([x,y,z])=>{
 r.set(pos(x,y,42),d);const h=r.intersectObject(roof,false)[0];assert(h);const err=(h.point.y-pos(x,y,z).y)*1000;assert(Math.abs(err)<.015,err);assert.equal(h.object.material.transparent,false);
 r.set(pos(x,y,3),d.clone().negate());const q=r.intersectObject(soffit,false)[0];assert(q);
 assert(Math.abs((h.point.y-q.point.y)*1000-.18)<.01);return err;
});
const raised=P.lanternSamples.map(([x,y,z])=>{
 r.set(pos(x,y,42),d);const q=r.intersectObject(roof,false)[0],h=r.intersectObject(dome,false)[0];assert(h&&q);const rise=(h.point.y-q.point.y)*1000;assert(rise>1.15&&rise<2.14,rise);return rise;
});
const notch=[];
for(const [x,y] of [[3,-1.2],[8,-1.7],[16,-1.9],[19,0],[22,3.2],[27,5],[35,7],[40,7]]){
 r.set(pos(x,y,42),d);const h=r.intersectObject(roof,false);assert.equal(h.length,0,JSON.stringify([x,y]));notch.push([x,y]);
}
const osm=JSON.parse(await readFile(process.argv[4]??new URL('../data/oedong-public-osm-context.json',import.meta.url),'utf8'));
let osmClearances=[];
for(const [id,points] of Object.entries(osm)){
 let min=Infinity, count=0;
 const q=points.map(([lat,lon])=>{const e=(lon-129.211)*111320*Math.cos(35.832*Math.PI/180)-E,n=(lat-35.832)*111132-N;return [c*e+s*n,-s*e+c*n]});
 for(let j=1;j<q.length;j++){
  const a=q[j-1],b=q[j],m=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.25);
  for(let k=0;k<=m;k++){
   const x=a[0]+(b[0]-a[0])*k/m,y=a[1]+(b[1]-a[1])*k/m;
   if(x < -50||x > 95||y<-50||y>85) continue;
   r.set(pos(x,y,45),d);
   assert.equal(r.intersectObject(roof,false).length,0, JSON.stringify({id,x,y}));
   count++;
   const ring=[[0,0],[14.19,-1.52],[17.45,-1.18],[22.68,7.16],[32.54,8.57],[42.07,9.09],[38.56,31.15],[5.51,28.72]];
   min=Math.min(min,...ring.map(([u,v],i)=>{
    const [p,q]=ring[(i+1)%ring.length],ex=p-u,ey=q-v;
    const t=Math.max(0,Math.min(1,((x-u)*ex+(y-v)*ey)/(ex*ex+ey*ey)));
    return Math.hypot(x-u-t*ex,y-v-t*ey);
   }));
  }
 }
 assert(count>75);osmClearances.push({id,samples:count,minDistanceM:min});
}
let roadHits=[];
for(let x=.2;x<42;x+=1.05)for(let y=-1.7;y<31.25;y+=1.05){
 r.set(pos(x,y,48),d);if(!r.intersectObject(roof,false).length) continue;
 const h=r.intersectObjects(nearbyRoad,false);if(h.length)roadHits.push([x,y,h[0].object.name]);
}
assert.equal(roadHits.length,0,JSON.stringify(roadHits));
let meshes=0,triangles=0;scene.traverse(o=>{if(!o.isMesh)return;assert(o.name.startsWith('OedongMarket_'));meshes++;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});
assert(triangles<24000);
console.log(JSON.stringify({bytes,meshes,triangles,glbFoundationVertices:foot.length,burialM:[Math.min(...foot),Math.max(...foot)],skinRays:small.length,membraneThicknessM:.18,clerestoryRiseM:raised,nonFilledNotchRays:notch.length,supportCapSoffitRays:hits.length,buriedCapIntoRoofM:[Math.min(...hits),Math.max(...hits)],osmClearances,roadTiles,oldRoadSurfaceOverlap:roadHits.length,noTerrainCut:true,osmWay:null,externalOnly:true}));
