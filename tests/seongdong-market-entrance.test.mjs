import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='seongdong-market-entrance',read=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await read('data/'+A+'.json')), m=JSON.parse(await read('data/'+A+'-metrics.json'));
const b=await read('assets/'+A+'.glb'),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(raw){const {scene}=await loader.parseAsync(Uint8Array.from(raw).buffer,'');scene.updateMatrixWorld(true);return scene;}
const stage=await parse(b),anchor=stage.getObjectByName(m.focusNode);
const [cx,cn]=m.centerXYM,[e,_,minusN]=m.frontThree,n=-minusN;
const r=(e,n)=>new Raycaster(new Vector3(e*.001,1,-n*.001),new Vector3(0,-1,0));
function move(u,v){return [cx-n*u-e*v,cn+e*u-n*v];}
test('Actual entrance label consists of six separate three-dimensional Korean glyphs',()=>{
 assert.ok(j.extensionsUsed?.includes('EXT_meshopt_compression'));assert.ok(!j.images?.length&&b.length<290_000);
 const wh=new Box3().setFromObject(anchor),root=anchor.getWorldPosition(new Vector3());
 assert.ok(Math.abs(root.x*1000-cx)<.007&&Math.abs(-root.z*1000-cn)<.007&&Math.abs(root.y*1000-m.visualBaseM)<.007);
 assert.ok(Math.abs((wh.max.y-root.y)*1000-d.portalHeightMEstimated)<.02);
 assert.equal(anchor.userData.public_arch_label,d.publicArchLabel);
 assert.equal(anchor.children.length,m.meshCount);
 const letters=anchor.children.filter(o=>Number.isInteger(o.userData.heading_index)).sort((a,b)=>a.userData.heading_index-b.userData.heading_index);
 assert.equal(letters.map(o=>o.name.replace(/^Seongdong_Glyph_/, '')).join(''),d.publicArchLabel);
 let previous=Infinity;
 for(const o of letters) {
  assert.ok(o.isMesh&&o.geometry.attributes.position.count>20);
  const box=new Box3().setFromObject(o),c=box.getCenter(new Vector3());
  assert.ok(c.x<previous);previous=c.x;
  assert.ok((box.max.z-box.min.z)*1000>.02);
 }
 for(const body of d.publicGreeting) assert.ok(anchor.children.some(o=>o.name.includes(body)&&o.isMesh));
 assert.equal(anchor.getObjectByName('Seongdong_Analog_Clock_Exterior').userData.fixed_visual_only,true);
 assert.ok(!anchor.children.some(o=>/interior|shop|road|terrain/i.test(o.name)));
 const canopy=anchor.getObjectByName('Seongdong_Public_Canopy_Lip_Only');
 assert.equal(canopy.userData.return_m,d.maxInteriorReturnM);
 // A sightline at floor-level from the public street does not meet any screen or fabricated wall.
 const origin=new Vector3((cx+e*6)*.001,(m.visualBaseM+1.65)*.001, -(cn+n*6)*.001);
 const fr=new Raycaster(origin,new Vector3(-e,0,n),0,.009);
 assert.equal(fr.intersectObject(anchor,true).length,0);
});
test('Post bases use the exact packed local DSM; road surfaces stay out of the model footprint',async()=>{
 const path=process.env.SEONGDONG_PROJECT_TERRAIN||new URL('../assets/city-detail.glb',import.meta.url);
 const terrain=await parse(await readFile(path));const posts=anchor.getObjectByName('Seongdong_Portal_Paired_Posts');
 for(const [e,n,y] of m.columnContactProbesM){
   const actual=r(e,n).intersectObject(terrain,true).find(h=>h.object.name.startsWith('terrain'));
   assert.ok(actual&&Math.abs(actual.point.y*1000-y)<.03);
   assert.ok(r(e,n).intersectObject(posts,true).length>0);
 }
 const hits=[];
 for(let u=-2.28;u<=2.282;u+=.285)for(let v=-.30;v<=.825;v+=.125){
  const en=move(u,v);
  for(const hit of r(...en).intersectObject(terrain,true)){
   if(/^streets|^street-joints|^building-facades|^mapped-or-inferred-pitch/i.test(hit.object.name)&&
      hit.point.y*1000>m.visualBaseM-.28&&hit.point.y*1000<m.visualBaseM+8)hits.push([u,v,hit.object.name]);
  }
 }
 assert.equal(hits.length,0, JSON.stringify(hits.slice(0,6)));
 assert.equal(m.genericProxyCut,null);assert.equal(m.terrainCut,null);
});
