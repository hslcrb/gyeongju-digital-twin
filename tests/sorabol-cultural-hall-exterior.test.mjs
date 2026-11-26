import {test} from 'node:test';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {deriveSorabolCurrentProxy} from '../scripts/derive-sorabol-current-proxy.mjs';
import {deriveGyochonCurrentProxy, deriveBusCurrentProxy, deriveEupseongCurrentProxy} from '../scripts/derive-gyochon-proxy-triangles.mjs';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='sorabol-cultural-hall-exterior',get=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));

const b=await get('assets/'+A+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const l=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const parse=async bytes=>{const {scene}=await l.parseAsync(Uint8Array.from(bytes).buffer,'');scene.updateMatrixWorld(true);return scene;};
const p=await parse(b),anchor=p.getObjectByName(m.focusNode);
const cityPath=process.env.SORABOL_PROJECT_CITY;const cityB=cityPath?await readFile(cityPath):await get('assets/city-detail.glb');
const city=await parse(cityB);
const ray=(o,e,n)=>new Raycaster(new Vector3(e*.001,.25,-n*.001),new Vector3(0,-1,0)).intersectObject(o,true);
test('Mapped main exterior only, present physical sign and weatherproof roof/entrance form',()=>{
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!g.images?.length);assert.ok(b.length<800000);
 assert.equal(d.mainBuildingWay,'1167498411');assert.equal(d.osmPoi,'368874490');
 assert.deepEqual(d.mainOutlineLonLat[0],d.mainOutlineLonLat.at(-1));
 const center=anchor.getWorldPosition(new Vector3());
 assert.ok(Math.abs(center.x*1000-m.centerXYM[0])<.01&&Math.abs(-center.z*1000-m.centerXYM[1])<.01&&Math.abs(center.y*1000-m.visualBaseM)<.02);
 assert.equal(anchor.children.length,m.meshCount);
 for(const n of ['main_closed_exterior_shell','repeating_high_brick_panels','west_pillars_and_opaque_glazing','inclined_glazed_canopy_rhythm','hall_broad_hipped_roof_visible','short_forecourt_paving_at_ground'])
  assert.ok(p.getObjectByName('Sorabol_'+n),n);
 assert.ok(p.getObjectByName('서라벌문화회관')||p.getObjectByName('Sorabol_main_sign_letters'));
 const roof=p.getObjectByName('Sorabol_hall_broad_hipped_roof_visible'),bbox=new Box3().setFromObject(roof);
 assert.ok(Math.abs(bbox.max.y*1000-m.crestApproxM)<.39);
 assert.ok(bbox.max.z-bbox.min.z>.045);
});
test('Facade approach slab meets actual urban DSM without replacing road or terrain',()=>{
 const paving=p.getObjectByName('Sorabol_short_forecourt_paving_at_ground');
 for(const [e,n,z] of m.forecourtGroundProbesM){
  const exact=ray(city,e,n).find(t=>t.object.name.startsWith('terrain')||t.object.parent?.name.startsWith('terrain'));
  assert.ok(exact&&Math.abs(exact.point.y*1000-z)<.035);
  const hit=ray(paving,e,n)[0];assert.ok(hit);
  const rise=(hit.point.y-exact.point.y)*1000;assert.ok(rise>-.01&&rise<.16);
 }
});
test('Only building 1167498411 owns the 22 proxy faces suppressed while this overlay is loaded',async()=>{
 const others=await Promise.all([deriveGyochonCurrentProxy(cityB),deriveBusCurrentProxy(cityB),deriveEupseongCurrentProxy(cityB)]);
 const mask=await deriveSorabolCurrentProxy(cityB,others);assert.ok(mask);
 assert.equal(createHash('sha256').update(cityB).digest('hex'),mask.cityDetailSha256);
 assert.deepEqual(mask.check['1167498411'],{sourceVertices:8,wallTriangles:16,roofTriangles:6});
 for(const [name,ord] of Object.entries(mask.trianglesByMesh)){
  const index=city.getObjectByName(name).geometry.index,q=mask.meshCounts[name];
  const raw=Buffer.alloc(index.count*4);
  let j=0;const keep=Buffer.alloc((index.count-ord.length*3)*4),drop=new Set(ord);
  for(let i=0;i<index.count;i++){const v=index.getX(i);raw.writeUInt32LE(v,i*4);if(!drop.has(Math.floor(i/3)))keep.writeUInt32LE(v,(j++)*4);}
  assert.equal(index.count/3,q.triangleCount);assert.equal(createHash('sha256').update(raw).digest('hex'),q.originalIndexSha256LE);
  assert.equal(createHash('sha256').update(keep).digest('hex'),q.retainedIndexSha256LE);
 }
});

test('Order-independent ownership rejects overlap, malformed versions, and missing source geometry',async()=>{
 const good=await deriveSorabolCurrentProxy(cityB);assert.ok(good);
 const [mesh,faces]=Object.entries(good.trianglesByMesh)[0];
 const sameHash=good.cityDetailSha256;
 assert.equal(await deriveSorabolCurrentProxy(cityB,[{cityDetailSha256:sameHash,trianglesByMesh:{[mesh]:[faces[0]]}}]),null);
 assert.equal(await deriveSorabolCurrentProxy(cityB,[{cityDetailSha256:'outdated',trianglesByMesh:{}}]),null);
 assert.equal(await deriveSorabolCurrentProxy(Buffer.from('not a glb')),null);
 assert.equal(await deriveSorabolCurrentProxy(b),null);
 const alternative=process.env.SORABOL_REPACKED_CITY;
 if(alternative){
  const bytes=await readFile(alternative),alt=await deriveSorabolCurrentProxy(bytes);
  assert.ok(alt);assert.notEqual(alt.cityDetailSha256,good.cityDetailSha256);
  assert.deepEqual(alt.check,good.check);
 }
});

test('the selected camera frames the hall in front of its physical exterior, not the empty anchor',async()=>{
 const [place]=JSON.parse(await readFile(new URL('../src/sorabol-cultural-hall-places.json',import.meta.url),'utf8'));
 const metrics=JSON.parse(await readFile(new URL('../data/sorabol-cultural-hall-exterior-metrics.json',import.meta.url),'utf8'));
 const [fx,fy]=metrics.frontWorldUnit,[x,y,z]=place.eyeOffsetMetres;
 assert(Math.abs(place.elevation*2-metrics.visualBaseM-5.5)<1e-9);
 assert(Math.abs(x*fx-z*fy-67)<1e-8);
 assert.equal(y,20);
 assert(place.frameFovDegrees>=46&&place.frameFovDegrees<=55);
});
