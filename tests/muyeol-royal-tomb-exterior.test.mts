import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster, type Object3DEventMap, Object3D} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='muyeol-royal-tomb-exterior',get=(p:string)=>readFile(new URL('../'+p,import.meta.url));
const d=parseFixture<typeof import('../data/muyeol-royal-tomb-exterior.json')>((await get('data/'+A+'.json')).toString('utf8')),m=parseFixture<typeof import('../data/muyeol-royal-tomb-exterior-metrics.json')>((await get('data/'+A+'-metrics.json')).toString('utf8'));
const b=await get('assets/'+A+'.glb'),g=glbFixture(b);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const parse=async (raw:Buffer<ArrayBuffer>)=>{const {scene}=await loader.parseAsync(Uint8Array.from(raw).buffer,'');scene.updateMatrixWorld(true);return scene;};
const p=await parse(b),anchor=p.getObjectByName(m.focusNode);assert.ok(anchor);
const getN=(s:string)=>{const a=p.getObjectByName('Muyeol_'+s);assert.ok(a,s);return a;};
const ray=(scene:Object3D|undefined,e:number,n:number)=>{assert.ok(scene);return new Raycaster(new Vector3(e*.001,.4,-n*.001),new Vector3(0,-1,0)).intersectObject(scene,true);};
const mound=getN('Royal_Mound_GrassExterior');
test('Present exterior: independently positioned mound, sparse rough stones, sculptural ends of stele and no missing shaft',()=>{
 assert.equal(anchor.children.length,m.meshCount);
 const c=anchor.getWorldPosition(new Vector3());
 assert.ok(Math.abs(c.x*1000-m.centerXYM[0])<.01&&Math.abs(-c.z*1000-m.centerXYM[1])<.015&&Math.abs(c.y*1000-m.visualBaseM)<.02);
 assert.equal(String(anchor.userData.osm_parcel),d.osmSiteWay);
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!g.images?.length);assert.ok(b.length<550000);
 const bb=new Box3().setFromObject(mound);assert.ok(bb.max.x-bb.min.x>.035&&bb.max.x-bb.min.x<.038);
 assert.ok(Math.abs((bb.max.y-c.y)*1000-13)<.16);
 assert.equal(mound.userData.published_circumference_m,112);
 for(const n of ['scattered_rough_stones_visible_only','short_visible_paving_apron','turtle_shallow_shell_and_neck_relief','open_public_shelter_columns_and_beams','open_shelter_roof_silhouette'])
  assert.ok(getN(n),n);
 const stone=getN('stele_turtle_pale_granite_exterior');
 const sb=new Box3().setFromObject(stone);
 assert.ok(Math.abs((sb.min.x+sb.max.x)*500-m.steleXYM[0])<.35);
 assert.ok(Math.abs(-(sb.min.z+sb.max.z)*500-m.steleXYM[1])<.35);
 assert.equal(stone.userData.heritage_length_m,3.8);
 const crown=getN('surviving_crown_with_unmarked_face');
 assert.equal(crown.userData.inscription_reproduced,false);
 assert.equal(crown.userData.missing_shaft_reconstructed,false);
});
test('Vegetated skirt on 10 sampled points and pavilion platform for open protection stand in actual regional DSM',async()=>{
 const path=process.env.MUYEOL_PROJECT_TERRAIN;
 const dsm=await parse(path?await readFile(path):await get('assets/gyeongju.glb'));
 const terrain=(e: number,n: number)=>(ray(dsm,e,n).find(a=>a.object.name.includes('DSM'))?.point.y??NaN)*1000;
 for(const [e,n,z] of m.moundPerimeterProbeM){
  assert.ok(Math.abs(terrain(e,n)-z)<.06);
  const mp=ray(mound,e,n)[0];assert.ok(mp);assert.ok(Math.abs(mp.point.y*1000-z)<.19);
 }
 for(const [e,n,z,deck] of m.shelterGroundProbeM){
  assert.ok(Math.abs(terrain(e,n)-z)<.06);
  const pp=ray(getN('open_shelter_visible_platform'),e,n)[0];assert.ok(pp);assert.ok(Math.abs(pp.point.y*1000-deck)<.07);
 }
});
