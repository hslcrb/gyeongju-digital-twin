import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {deriveHwangnamBreadCurrentProxy} from '../scripts/derive-hwangnam-bread-current-proxy.mjs';
const A='hwangnam-bread-main-exterior',load=s=>readFile(new URL('../'+s,import.meta.url));
const m=JSON.parse(await load('data/'+A+'-metrics.json')),d=JSON.parse(await load('data/'+A+'.json'));
const b=await load('assets/'+A+'.glb'),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const a=await parse(b),found=a.getObjectByName(m.focusNode);
const cityBytes=await readFile(process.env.HWANGNAM_BREAD_PROJECT_CITY||new URL('../assets/city-detail.glb',import.meta.url));
const city=await parse(cityBytes);
function ray(e,n){return new Raycaster(new Vector3(e*.001,1,-n*.001),new Vector3(0,-1,0));}
test('Only public exterior, names are real solid glyph meshes and glazing is opaque',()=>{
 assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!j.images?.length&&b.length<360000);
 const world=found.getWorldPosition(new Vector3());
 assert.ok(Math.abs(world.x*1000-m.frontXYM[0])<.006&&Math.abs(-world.z*1000-m.frontXYM[1])<.006&&Math.abs(world.y*1000-m.visualBaseM)<.006);
 assert.equal(found.children.length,m.meshCount);
 assert.equal(found.userData.existing_rear_volume_preserved,true);
 const names=found.children.filter(o=>o.userData.public_sign_group);
 for(const item of ['west-primary','east-primary','east-prefix']){
   const v=names.find(s=>s.userData.public_sign_group===item);
   assert.ok(v?.isMesh&&v.geometry.attributes.position.count>40,item);
   const bb=new Box3().setFromObject(v);assert.ok(bb.max.z-bb.min.z>.00002,item+' letter thickness');
 }
 for(const [item,text] of [['korean-vertical','천년약속경주의맛'],['hanja-vertical','千年約束慶州神味']]){
   const list=names.filter(o=>o.userData.public_sign_group===item).sort((a,b)=>a.userData.reading_sequence-b.userData.reading_sequence);
   assert.equal(list.map(v=>v.name.replace(/^HwangnamBread_Public_Letters_/,'').replace(/_\d+$/,'')).join(''),text);
   assert.ok(list.every(v=>v.isMesh));
 }
 const glass=found.getObjectByName('HwangnamBread_Opaque_Public_Glazing');
 assert.ok(glass.userData.no_view_into_interior);
 glass.traverse(o=>{if(o.isMesh)assert.ok(!o.material.transparent);});
 for(const id of d.frontOwnerWays)assert.equal(found.getObjectByName('HwangnamBread_Closed_Public_Wing_Shell_'+id).userData.osm_way,String(id));
 assert.ok(!found.getObjectByName('HwangnamBread_Closed_Public_Wing_Shell_'+d.rearRetainedWay));
 assert.equal(m.terrainCut,null);
});
test('Two exact independently-proven façade owners, rear retained and conflicting owner fails closed',async()=>{
 const manifest=await deriveHwangnamBreadCurrentProxy(cityBytes);
 assert.ok(manifest);
 assert.deepEqual(Object.keys(manifest.check).map(Number),d.frontOwnerWays);
 assert.ok(manifest.neighborSourcesObservedButUnchanged.includes(d.rearRetainedWay));
 assert.equal(Object.values(manifest.trianglesByMesh).flat().length,20);
 assert.equal(await deriveHwangnamBreadCurrentProxy(cityBytes,[manifest]),null);
 assert.equal(await deriveHwangnamBreadCurrentProxy(b),null);
 if(process.env.HWANGNAM_BREAD_ALTERNATE_CITY){
  const rebased=await deriveHwangnamBreadCurrentProxy(await readFile(process.env.HWANGNAM_BREAD_ALTERNATE_CITY));
  assert.ok(rebased&&rebased.cityDetailSha256!==manifest.cityDetailSha256);
  assert.deepEqual(rebased.check,manifest.check);
 }
});
test('Actual packed city DSM meets the plinth and no road lies beneath the public facade',()=>{
 const plinth=found.getObjectByName('HwangnamBread_DSM_Fitted_Exterior_Plinth');
 for(const [e,n,z] of m.plinthGroundProbesM){
  const fromCity=ray(e,n).intersectObject(city,true).find(h=>h.object.name.startsWith('terrain'));
  assert.ok(fromCity&&Math.abs(fromCity.point.y*1000-z)<.025);
  const top=ray(e,n+.03).intersectObject(plinth,true)[0];
  assert.ok(top&&Math.abs(top.point.y*1000-z)<.35);
 }
 for(let e=229.35;e<258.49;e+=.49)for(const n of [974.29,974.42,974.60,974.80,975.00]){
  assert.ok(!ray(e,n).intersectObject(city,true).some(h=>/^streets|^street-joints/i.test(h.object.name)));
 }
});

test('Existing finished Hwangridan storefronts are independent and stay visible',async()=>{
 const path=process.env.HWANGNAM_BREAD_PROJECT_STREETFRONTS||new URL('../assets/hwangridan-streetfronts.glb',import.meta.url);
 const prev=await parse(await readFile(path));
 const bb=new Box3().setFromObject(found),collisions=[];
 prev.traverse(o=>{if(o.isMesh&&new Box3().setFromObject(o).intersectsBox(bb))collisions.push(o.name);});
 assert.deepEqual(collisions,[]);
});
