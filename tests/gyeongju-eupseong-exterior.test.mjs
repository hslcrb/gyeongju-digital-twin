import {test} from 'node:test';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {deriveBusCurrentProxy,deriveEupseongCurrentProxy,deriveGyochonCurrentProxy} from '../scripts/derive-gyochon-proxy-triangles.mjs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='gyeongju-eupseong-exterior',get=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));
const originalProof=JSON.parse(await get('data/eupseong-proxy-triangles.json'));
const raw=await get('assets/'+A+'.glb');
const hdr=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const p=await parse(raw),a=p.getObjectByName(m.focusNode);
const v=new Vector3(),down=new Vector3(0,-1,0);
const h=(scene,e,n)=>new Raycaster(new Vector3(e*.001,.2,-n*.001),down).intersectObject(scene,true);
const cityPath=process.env.EUPSEONG_PROJECT_CITY;
const cityRaw=cityPath?await readFile(cityPath):await get('assets/city-detail.glb');
const city=await parse(cityRaw);

test('Current Hyangilmun public gate, opaque behind arch, and only three recorded wall excerpts',()=>{
 assert.ok(hdr.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!hdr.images?.length);assert.ok(raw.length<750000);
 assert.equal(d.mainGateOSMWay,'1136622202');assert.deepEqual(d.gateOutlineLonLat[0],d.gateOutlineLonLat.at(-1));
 assert.equal(a.children.length,m.meshCount);
 const pos=a.getWorldPosition(v);assert.ok(Math.abs(pos.x*1000-m.centerXYM[0])<.01&&Math.abs(-pos.z*1000-m.centerXYM[1])<.01&&Math.abs(pos.y*1000-m.visualBaseM)<.01);
 for(const name of ['red_columns_and_dancheong_geometry','roof_raised_tile_rows','charcoal_brick_front_parapet','opaque_arch_exterior_backing','coping_and_signboard'])
  assert.ok(p.getObjectByName('Hyangilmun_'+name),name);
 const ray=new Raycaster(new Vector3((m.centerXYM[0]+20)*.001,(m.visualBaseM+1.5)*.001,-m.centerXYM[1]*.001),new Vector3(-1,0,0));
 assert.ok(ray.intersectObject(p.getObjectByName('Hyangilmun_opaque_arch_exterior_backing'),true).length>0,'gate is not an entrance for the viewer');
 const b=new Box3().setFromObject(a);
 assert.ok(b.min.z> -1.752&&b.max.z< -1.662&&b.max.x<.258,'model ends away from traffic and excavation');
});
test('All three wall slices sit on the actual packed urban terrain at 24 probes',()=>{
 for(const [e,n,z,name] of m.wallGroundProbesM){
  const dsm=h(city,e,n).find(t=>t.object.name.startsWith('terrain')||t.object.parent?.name.startsWith('terrain'));
  assert.ok(dsm&&Math.abs(dsm.point.y*1000-z)<.045);
  const crown=h(p.getObjectByName('Hyangilmun_'+name+'_mass'),e,n)[0];
  assert.ok(crown, name); const rise=(crown.point.y-dsm.point.y)*1000;
  assert.ok(rise>2.70&&rise<4.07);
 }
});
test('only the 22 existing Hyangilmun facade and roof indices are verified from the checked-out city layer',async()=>{
 const [mask,choi,bus]=await Promise.all([deriveEupseongCurrentProxy(cityRaw),deriveGyochonCurrentProxy(cityRaw),deriveBusCurrentProxy(cityRaw)]);
 assert.equal(createHash('sha256').update(cityRaw).digest('hex'),mask.cityDetailSha256);
 assert.ok(originalProof.validatedIsolatedCutKm.every((v,i)=>Math.abs(v-m.candidateProxyCutKm[i])<1e-12));
 assert.deepEqual(mask.check['1136622202'],{sourceVertices:8,wallTriangles:16,roofTriangles:6});
 assert.deepEqual(originalProof.bboxPartial,[]);
 assert.equal(originalProof.bboxHits.length,22);
 assert.ok(originalProof.bboxHits.every(r=>r[2].length===1&&r[2][0]===1136622202));
 const indexHash=(index,skip=new Set())=>{
  const arr=Buffer.alloc((index.count-skip.size*3)*4);let j=0;
  for(let i=0;i<index.count;i++)if(!skip.has(Math.floor(i/3)))arr.writeUInt32LE(index.getX(i),j++*4);
  return createHash('sha256').update(arr).digest('hex');
 };
 for(const [name,ordinal] of Object.entries(mask.trianglesByMesh)){
  const mesh=city.getObjectByName(name);const index=mesh.geometry.index;const info=mask.meshCounts[name];
  assert.equal(index.count/3,info.triangleCount);assert.equal(indexHash(index),info.originalIndexSha256LE);
  assert.equal(indexHash(index,new Set(ordinal)),info.retainedIndexSha256LE);
  const other=new Set([...(choi.trianglesByMesh[name]??[]),...(bus.trianglesByMesh[name]??[])]);
  assert.ok(ordinal.every(i=>!other.has(i)));
 }
});
