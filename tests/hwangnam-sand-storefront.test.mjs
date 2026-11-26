import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='hwangnam-sand-storefront',get=p=>readFile(new URL('../'+p,import.meta.url));
const b=await get('assets/'+A+'.glb'),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));
const l=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b){const {scene}=await l.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const asset=await parse(b),root=asset.getObjectByName(m.focusNode),[X,Y]=m.hostWallCenterXYM,[[uE,uN],[vE,vN]]=m.localAxes;
const input=process.env.HWANGNAM_SAND_PROJECT_ASSETS??new URL('../assets/',import.meta.url);
const path=f=>typeof input==='string'?input+'/'+f:new URL(f,input);
const city=await parse(await readFile(path('city-detail.glb')));
const frame=(u,v)=>[X+u*uE+v*vE,Y+u*uN+v*vN];
function localRay(u,v,y,horizontal=false){
 const [E,N]=frame(u,v);
 return new Raycaster(new Vector3(E*.001,y*.001,-N*.001),horizontal?new Vector3(vE,0,-vN):new Vector3(0,-1,0),0,.020);
}
test('Public sign letters are real Meshopt geometry and the asset is one facade without an interior',()=>{
 assert.ok(j.extensionsUsed?.includes('EXT_meshopt_compression'));assert.ok(!j.images?.length&&b.length<340000);
 const p=root.getWorldPosition(new Vector3());assert.ok(Math.abs(p.x*1000-X)<.006&&Math.abs(-p.z*1000-Y)<.006&&Math.abs(p.y*1000-m.visualBaseM)<.006);
 assert.equal(root.children.length,m.meshCount);
 assert.equal(root.userData.public_address,d.publicAddress);assert.equal(root.userData.host_wall_retained,true);assert.equal(root.userData.host_roof_retained,true);
 const letters=root.getObjectByName('HwangnamSand_Heading_Glyphs_황남샌드');
 assert.ok(letters.isMesh&&letters.geometry.attributes.position.count>45);assert.equal(letters.userData.surface_text,d.publicHeading);
 const size=new Box3().setFromObject(letters).getSize(new Vector3());assert.ok(size.z>.00095&&size.z<.00118);
 for(let i=1;i<=4;i++){
  const glyph=root.getObjectByName('HwangnamSand_Window_Lettering_'+i);
  assert.equal(glyph.userData.surface_text,d.publicWindowLettering);
  const w=new Box3().setFromObject(glyph).getSize(new Vector3()).z;
  assert.ok(w>.00155&&w<.00205);
 }
 for(const id of ['HwangnamSand_Left_Reflective_Window_Skin','HwangnamSand_Door_Reflective_Glass']){
  const pane=root.getObjectByName(id);assert.equal(pane.userData.opaque,true);
  pane.traverse(o=>{if(o.isMesh)assert.equal(o.material.transparent,false);});
 }
 assert.equal(root.getObjectByName('HwangnamSand_Right_Public_Door_And_Reveal').userData.interior_beyond_skin,false);
 assert.ok(!root.children.some(o=>/road|path|roofmesh|interior|storefront_neighbor/i.test(o.name)));
});
test('Detailed facade sits in front of the actual original generic host without a wall or roof cut',()=>{
 for(const u of [-3.3,-2,0,2,3.4])for(const h of [.27,1.1,2.6,3.4]){
  const ray=localRay(u,-4,m.visualBaseM+h,true);
  const authored=ray.intersectObject(asset,true)[0];
  const base=ray.intersectObject(city,true).find(h=>h.distance>.0035&&/^building-facades|^mapped-or-inferred-pitch/.test(h.object.name));
  assert.ok(authored&&base);
  assert.ok(base.distance-authored.distance>.00012&&base.distance-authored.distance<.00040);
 }
 assert.equal(m.cityProxyCut,null);assert.equal(m.terrainCut,null);
});
test('City threshold matches local DSM; current primary road and previous storefronts stay outside the authored strip',async()=>{
 const [roads,previous]=await Promise.all(['road-network-central.glb','hwangridan-streetfronts.glb'].map(async f=>parse(await readFile(path(f)))));
 const threshold=root.getObjectByName('HwangnamSand_DSM_Attached_Threshold');
 for(const [e,n,z] of m.thresholdGroundProbesM){
  const r=new Raycaster(new Vector3(e*.001,(z+10)*.001,-n*.001),new Vector3(0,-1,0));
  const hit=r.intersectObject(city,true).find(h=>h.object.name.startsWith('terrain'));
  assert.ok(hit&&Math.abs(hit.point.y*1000-z)<.025);
  assert.ok(Math.abs(r.intersectObject(threshold,true)[0].point.y*1000-z)<.07);
 }
 for(let u=-3.66;u<=3.68;u+=.26)for(const v of [-.46,-.32,-.18,-.06]){
  const r=localRay(u,v,m.visualBaseM+9);
  const hits=r.intersectObject(city,true).filter(x=>/^streets|^street-joints/.test(x.object.name));
  assert.equal(hits.length,0);
  assert.equal(r.intersectObject(roads,true).length,0);
 }
 const newB=new Box3().setFromObject(root),over=[];
 previous.traverse(o=>{if(o.isMesh&&newB.intersectsBox(new Box3().setFromObject(o)))over.push(o.name);});
 assert.deepEqual(over,[]);
});
