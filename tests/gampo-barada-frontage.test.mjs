import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='gampo-barada-frontage',get=p=>readFile(new URL('../'+p,import.meta.url));
const m=JSON.parse(await get('data/'+A+'-metrics.json')),d=JSON.parse(await get('data/'+A+'.json'));
const b=await get('assets/'+A+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const a=await parse(b),root=a.getObjectByName(m.focusNode),[X,Y]=m.frontNodeXYM,[[ue,un],[ve,vn]]=m.localAxes;
const input=process.env.GAMPO_PROJECT_ASSETS??new URL('../assets/',import.meta.url);
const p=f=>typeof input==='string'?input+'/'+f:new URL(f,input);
const base=await parse(await readFile(p('gampo.glb')));
const ground=base.children.find(o=>o.name.includes('DSM'));
const baseRoad=base.children.find(o=>o.name.includes('아스팔트'));
const baseWalls=base.children.find(o=>o.name.includes('근사_벽체'));
const baseRoofs=base.children.find(o=>o.name.includes('근사_지붕'));
const en=(u,v)=>[X+ue*u+ve*v,Y+un*u+vn*v];
const ray=(e,n)=>new Raycaster(new Vector3(e*.001,.060,-n*.001),new Vector3(0,-1,0));
const nodes=(re)=>root.children.filter(o=>re.test(o.name));

test('Exact municipal address and Aerial + OSM adjacent ways; closed photographed white exterior and original phrase in plain mesh letters',()=>{
 const pos=root.getWorldPosition(new Vector3());assert.ok(Math.abs(pos.x*1000-X)<.007&&Math.abs(-pos.z*1000-Y)<.007&&Math.abs(pos.y*1000-m.visualBaseM)<.007);
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression')&&!g.images?.length&&b.length<170_000);
 assert.equal(root.userData.public_address,d.publicAddress);
 assert.equal(root.userData.osm_gampo_ro,String(d.adjacentMappedWays[0]));
 assert.equal(root.userData.original_gampo_preserved,true);
 assert.equal(root.children.length,m.meshCount);assert.equal(m.photoAerialInferred,true);
 assert.equal(m.terrainCut,null);assert.equal(m.cityProxyCut,null);
 assert.equal(nodes(/Shop_Name/)[0].userData.plain_scene_label,'BARADA');
 assert.equal(nodes(/Side_Words/)[0].userData.plain_scene_label,'Coffee & Bakery');
 const [glass]=nodes(/Opaque_Exterior_Blue/);assert.equal(glass.userData.no_interiors,true);
 glass.traverse(o=>{if(o.isMesh)assert.equal(o.material.transparent,false);});
 assert.equal(nodes(/Asymmetric_Sloped_Parapet/)[0].userData.photo_shape,true);
 assert.ok(!root.children.some(o=>/bath|shop_layout|interior|logos|mural|deck|back_sea/i.test(o.name)));
 assert.ok(m.facadeWidthM>8&&m.facadeWidthM<10&&m.reviewedDepthM<3);
 const hood=nodes(/Gable_Entrance_Hood/)[0];assert.ok(hood.userData.verified_later_reference&&hood.userData.public_exterior_only);
 assert.equal(m.canopyPresentInLaterExterior,true);
});
test('9 original DSM contact levels, no buried glazed door or ungrounded exterior',()=>{
 const ft=nodes(/Threshold/)[0];assert.ok(ground&&baseRoad&&baseWalls&&baseRoofs);
 assert.equal(m.foundationGroundProbesM.length,9);
 for(const [e,n,z] of m.foundationGroundProbesM){
  const r=ray(e,n),old=r.intersectObject(ground,true)[0],added=r.intersectObject(ft,true)[0];
  assert.ok(old&&Math.abs(old.point.y*1000-z)<.026,JSON.stringify([e,n,z,old?.point.y*1000]));
  assert.ok(added&&Math.abs(added.point.y*1000-m.thresholdTopWorldM)<.018,JSON.stringify([e,n,z,added?.point.y*1000]));
  assert.ok(m.thresholdTopWorldM-z>.055&&m.thresholdTopWorldM-z<.86);
 }
 const returns=nodes(/Returns_Foundation/)[0];assert.ok(returns.userData.physical_contact);
 for(const [e,n,z] of m.sideFootGroundProbesM){
   const r=ray(e,n),e0=r.intersectObject(ground,true)[0],f0=r.intersectObject(returns,true)[0];
   assert.ok(e0&&Math.abs(e0.point.y*1000-z)<.026);
   assert.ok(f0&&Math.abs(f0.point.y*1000-m.thresholdTopWorldM)<.020);
 }
 const apron=nodes(/Mineral_Forecourt/)[0];assert.ok(apron.userData.road_preserved);
 for(const [e,n,z] of m.forecourtGroundProbesM){
  const r=ray(e,n),baseHeight=r.intersectObject(ground,true)[0],actual=r.intersectObject(apron,true)[0];
  assert.ok(baseHeight&&Math.abs(baseHeight.point.y*1000-z)<.028);
  assert.ok(actual&&actual.point.y*1000-z>.014&&actual.point.y*1000-z<.059,JSON.stringify([e,n,z,actual?.point.y*1000]));
 }
 const r=ray(...en(.2,-.09)),land=r.intersectObject(ground,true)[0];assert.ok(land.point.y*1000<m.thresholdTopWorldM-.10);
 const oldDifference=Math.max(...m.foundationGroundProbesM.map(p=>p[2]))-Math.min(...m.foundationGroundProbesM.map(p=>p[2]));assert.ok(oldDifference>.2&&oldDifference<.9);
});
test('Prior Gampo pieces remain spatially independent; no masks or duplicate roofs',async()=>{
 const files=['gampo-public-market-exterior-city.glb','gampo-yongoreum-plaza.glb','gampo-yonggul-exterior-city.glb','gampo-south-breakwater-lighthouse-city.glb','songdaemal-lighthouse-exterior.glb'];
 const past=await Promise.all(files.map(f=>readFile(p(f)).then(parse)));
 const box=new Box3().setFromObject(root),over=[];
 for(const scene of past)scene.traverse(o=>{if(o.isMesh&&box.intersectsBox(new Box3().setFromObject(o)))over.push(o.name);});
 assert.deepEqual(over,[]);
 for(const u of [-3.7,-2.45,-.8,.7,2.20,3.66])for(const v of [-.24,.16,.63]){
  const r=ray(...en(u,v));
  assert.equal(r.intersectObject(baseWalls,true).length,0);
  assert.equal(r.intersectObject(baseRoofs,true).length,0);
 }
 for(const u of [-3.2,0,3.2])assert.equal(ray(...en(u,3.15)).intersectObject(root,true).length,0);
});

test('Exact 2D triangle projection confirms no existing asphalt or building footprint beneath the new exterior',async()=>{
 const road=await parse(await readFile(p('gampo-corridor.glb')));
 const bounds=new Box3().setFromObject(root).expandByScalar(.11);
 // Project world triangles to east/north plane. Use a same-world prefilter only for performance.
 function project(scene,select){
  const out=[],pt=new Vector3();
  scene.traverse(o=>{
   if(!o.isMesh||!select(o.name))return;
   const g=o.geometry,ps=g.attributes.position,ix=g.index;
   const pts=Array.from({length:ps.count},(_,k)=>{
    pt.fromBufferAttribute(ps,k).applyMatrix4(o.matrixWorld);return [pt.x*1000,-pt.z*1000];
   });
   for(let k=0;k<(ix?.count??ps.count);k+=3){
    const t=[0,1,2].map(d=>pts[ix?ix.getX(k+d):k+d]);
    const x=t.map(v=>v[0]),y=t.map(v=>v[1]),X0=Math.min(...x),X1=Math.max(...x),Y0=Math.min(...y),Y1=Math.max(...y);
    if(X0>bounds.max.x*1000||X1<bounds.min.x*1000||Y0>-bounds.min.z*1000||Y1<-bounds.max.z*1000)continue;
    const [v,w,r]=t,area=Math.abs((w[0]-v[0])*(r[1]-v[1])-(r[0]-v[0])*(w[1]-v[1]));
    if(area>3e-7)out.push({name:o.parent.name+":"+o.name,t,X0,X1,Y0,Y1});
   }
  });
  return out;
 }
 function axis(t,a,b){
   const x=b[1]-a[1],y=a[0]-b[0],q=t.map(v=>x*v[0]+y*v[1]);
   return [Math.min(...q),Math.max(...q)];
 }
 const roadFaces=[...project(road,n=>n.includes('메시')),...project(base,n=>n.includes('아스팔트')||n.includes('근사_지붕'))];
 assert.ok(roadFaces.length>0,'Neighboring road or approximate roof is geometrically present; not a vacuous test');
 for(const e of project(a,()=>true))for(const f of roadFaces){
  if(e.X1<=f.X0||f.X1<=e.X0||e.Y1<=f.Y0||f.Y1<=e.Y0)continue;
  const contact=[e.t,f.t].every(t=>t.every((v,i)=>{
   const w=t[(i+1)%3],r=axis(e.t,v,w),s=axis(f.t,v,w);
   return r[1]-s[0]>1e-7&&s[1]-r[0]>1e-7;
  }));
  assert.equal(contact,false,e.name+' overlaps '+f.name);
 }
});


test('Authored Gampo-ro public camera has open rays to door, glazed bays, canopy shape and name',async()=>{
 const [pl]=JSON.parse(await get('src/gampo-barada-places.json'));
 const eye=new Vector3(pl.xy[0],pl.elevation*2,-pl.xy[1]).add(new Vector3(...pl.eyeOffsetMetres)).multiplyScalar(.001);
 const world=(u,v,z)=>{const [e,n]=en(u,v);return new Vector3(e*.001,(m.visualBaseM+z)*.001,-n*.001)};
 const target=[world(.2,-.19,1.92),world(.35,-1.25,3.51),world(-2.1,-.17,8.31),world(2.73,-.168,8.42),
   world(.45,-.09,14.26),world(-3.35,-.09,11.75),nodes(/Shop_Name/)[0].getWorldPosition(new Vector3())];
 for(const t of target){
  const r=new Raycaster(eye,t.clone().sub(eye).normalize(),.00013,t.distanceTo(eye)-.000034);
  assert.equal(r.intersectObjects([ground,baseWalls,baseRoad],true).length,0);
 }
 assert.equal(nodes(/Short_Opaque/)[0].userData.pictured_side_reveals,2);
});
