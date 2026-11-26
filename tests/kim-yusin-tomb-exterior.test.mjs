import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Triangle,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='kim-yusin-tomb-exterior',get=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));
const b=await get('assets/'+A+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(raw){const {scene}=await loader.parseAsync(Uint8Array.from(raw).buffer,'');scene.updateMatrixWorld(true);return scene;}
const p=await parse(b);
const anchor=p.getObjectByName(m.focusNode),getN=s=>p.getObjectByName('Yusin_'+s),grass=getN('GrassMound_Exterior'),
    geo=getN('DSM_PhysicalInset');
const ray=(scene,e,n)=>new Raycaster(new Vector3(e*.001,1,-n*.001),new Vector3(0,-1,0)).intersectObject(scene,true);
const pt=new Vector3();
test('World focus, compressed mesh only and correct published mound height',()=>{
 assert.equal(anchor.children.length,m.meshCount);
 const v=anchor.getWorldPosition(new Vector3());
 assert.ok(Math.abs(v.x*1000-m.centerXYM[0])<.009&&Math.abs(-v.z*1000-m.centerXYM[1])<.009&&Math.abs(v.y*1000-m.visualBaseM)<.009);
 assert.equal(anchor.userData.osm_node,String(d.osmCenterNode));assert.equal(m.placeElevation*2,m.visualBaseM);
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!g.images?.length);assert.ok(b.length<600_000);
 const bb=new Box3().setFromObject(grass);
 assert.ok(Math.abs((bb.max.y-v.y)*1000-d.nrichMoundHeightM)<.015);
 assert.ok(Math.abs((bb.max.x-bb.min.x)*1000-d.nrichMoundDiameterM)<.25);
 assert.equal(getN('Stone_Rail_Posts').userData.post_count,d.railPostCount);
 assert.equal(getN('Two_Rails_and_Visible_Ring_Sill').userData.visible_rails,2);
 assert.equal(getN('Hoseok_Face_and_Support_Stones').userData.face_count,24);
 assert.equal(getN('Hoseok_Face_and_Support_Stones').userData.support_count,24);
 assert.ok(getN('Annular_Exterior_Flagstones'));
});
test('All 12 separate outward-facing shallow relief meshes at 30° intervals',()=>{
 const names=['Rat','Ox','Tiger','Rabbit','Dragon','Snake','Horse','Goat','Monkey','Rooster','Dog','Pig'];
 const c=anchor.getWorldPosition(new Vector3()),maxes=[];
 names.forEach((n,i)=>{
   const node=getN('Zodiac_Exterior_Relief_'+n);assert.ok(node?.isMesh,n);
   assert.equal(node.userData.animal,n);
   assert.equal(node.userData.azimuth_deg_from_north,i*30);
   assert.equal(node.userData.sourced_photo,n==='Dragon');
   const e=Math.sin(i*Math.PI/6),nr=Math.cos(i*Math.PI/6),radius=m.wallRadiusM;
   let min=Infinity,max=-Infinity;
   for(let j=0;j<node.geometry.attributes.position.count;j++){
     pt.fromBufferAttribute(node.geometry.attributes.position,j).applyMatrix4(node.matrixWorld).sub(c).multiplyScalar(1000);
     const r=pt.x*e-pt.z*nr;
     const t=pt.x*nr+pt.z*e;
     assert.ok(Math.abs(t)<.34);min=Math.min(min,r);max=Math.max(max,r);
   }
   assert.ok(min>radius+.06&&min<radius+.073, n);
   assert.ok(max-min>.050&&max-min<.087,n);
   const aim=new Vector3(c.x+e*radius*.001,c.y+.00066,c.z-nr*radius*.001);
   const hit=new Raycaster(aim.clone().add(new Vector3(e,0,-nr).multiplyScalar(.002)),new Vector3(-e,0,nr)).intersectObject(node)[0];
   assert.ok(hit, n+' facing an exterior ray');
   maxes.push(max);
 });
 assert.ok(new Set(maxes.map(x=>x.toFixed(6))).size>=10);
});
test('Inset meets actual packed regional DSM at 16 boundaries, no accidental broad overlap',async()=>{
 const path=process.env.YUSIN_PROJECT_TERRAIN||new URL('../assets/gyeongju.glb', import.meta.url);
 const base=await parse(await readFile(path));
 const [x,y]=m.centerXYM;
 const bb=new Box3().setFromObject(geo),span=2*d.visibleGradeInlayHalfExtentM;
 assert.ok(Math.abs((bb.max.x-bb.min.x)*1000-span)<.002);
 assert.ok(Math.abs((bb.max.z-bb.min.z)*1000-span)<.002);
 for(const [e,n,z] of m.dsmBoundaryProbeM){
  const sampled=ray(base,e,n).find(v=>v.object.name.includes('DSM'));
  assert.ok(sampled&&Math.abs(sampled.point.y*1000-z)<.04);
  const bound=ray(geo,e+(x-e)*.001,n+(y-n)*.001)[0];
  assert.ok(bound&&Math.abs(bound.point.y*1000-z)<.04);
  let legacy=ray(base,e,n).filter(v=>!/DSM|landuse|natural|woods|landcover/i.test(v.object.name)&&v.point.y*1000>z+.1);
  assert.equal(legacy.length,0,legacy.map(v=>v.object.name));
 }
 const apex=ray(grass,x,y)[0],pad=ray(geo,x,y)[0];assert.ok(apex&&pad);
 assert.ok(Math.abs((apex.point.y-pad.point.y)*1000-d.nrichMoundHeightM)<.02);
 const R=d.visibleGradeInlayHalfExtentM;
 for(const [e,n] of [[x+R+.02,y],[x-R-.02,y],[x,y-R-.02],[x,y+R+.02]])assert.equal(ray(geo,e,n).length,0);
});

test('the inset rim inherits original DSM vertex tint instead of leaving a colored rectangle',async()=>{
 const original=await parse(await get('assets/gyeongju.glb'));
 const terrain=original.getObjectByName('경주시_전역_·_Copernicus_DSM');assert(terrain?.isMesh);
 const [cx,cy]=m.centerXYM;
 const sampler=(mesh,e,n)=>{
  const h=ray(mesh,e,n)[0];assert(h);
  const p=h.object.worldToLocal(h.point.clone()),g=h.object.geometry,a=g.attributes.position,c=g.attributes.color;assert(c);
  const ids=[h.face.a,h.face.b,h.face.c],v=ids.map(i=>new Vector3().fromBufferAttribute(a,i)),w=Triangle.getBarycoord(p,...v,new Vector3());assert(w);
  return [0,1,2].reduce((out,i)=>out.addScaledVector(new Vector3().fromBufferAttribute(c,ids[i]),w.getComponent(i)),new Vector3());
 };
 let max=0;
 for(const [e,n] of m.dsmBoundaryProbeM){
  const x=cx+(e-cx)*.991,y=cy+(n-cy)*.991;
  max=Math.max(max,sampler(terrain,x,y).distanceTo(sampler(geo,x,y)));
 }
 console.log('max linear RGB difference at four sides and corners:',max);
 assert.ok(max<.035,'local inset tint must meet the actual clipped regional DSM at its rim: '+max);
});

test('the precinct rim retains the regional light-facing ground orientation',async()=>{
 const original=await parse(await get('assets/gyeongju.glb'));
 const terrain=original.getObjectByName('경주시_전역_·_Copernicus_DSM');assert(terrain?.isMesh);
 const [cx,cy]=m.centerXYM;
 const normalAt=(mesh,e,n)=>{
  const h=ray(mesh,e,n)[0];assert(h);
  const p=h.object.worldToLocal(h.point.clone()),g=h.object.geometry,a=g.attributes.position,norm=g.attributes.normal;assert(norm);
  const ids=[h.face.a,h.face.b,h.face.c],v=ids.map(i=>new Vector3().fromBufferAttribute(a,i)),w=Triangle.getBarycoord(p,...v,new Vector3());assert(w);
  return [0,1,2].reduce((out,i)=>out.addScaledVector(new Vector3().fromBufferAttribute(norm,ids[i]),w.getComponent(i)),new Vector3()).transformDirection(h.object.matrixWorld);
 };
 let max=0;
 for(const [e,n] of m.dsmBoundaryProbeM){
  const x=cx+(e-cx)*.991,y=cy+(n-cy)*.991;
  max=Math.max(max,normalAt(terrain,x,y).angleTo(normalAt(geo,x,y)));
 }
 const degrees=max*180/Math.PI;
 console.log('max terrain rim normal angular difference:',degrees);
 assert.ok(degrees<=3,'inset normal must follow existing DSM lighting at its rim: '+degrees);
});
