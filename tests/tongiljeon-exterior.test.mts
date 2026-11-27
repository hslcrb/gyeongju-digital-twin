import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='tongiljeon-exterior',get=(p:string)=>readFile(new URL('../'+p,import.meta.url));
const d=parseFixture<typeof import('../data/tongiljeon-exterior.json')>((await get('data/'+A+'.json')).toString('utf8')),m=parseFixture<typeof import('../data/tongiljeon-exterior-metrics.json')>((await get('data/'+A+'-metrics.json')).toString('utf8'));
const b=await get('assets/'+A+'.glb'),g=glbFixture(b);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const parse=async (raw:Buffer<ArrayBuffer>)=>{const {scene}=await loader.parseAsync(Uint8Array.from(raw).buffer,'');scene.updateMatrixWorld(true);return scene;};
const model=await parse(b),anchor=model.getObjectByName(m.focusNode);assert.ok(anchor);
const z=(e: number,n: number)=>new Raycaster(new Vector3(e*.001,.6,-n*.001),new Vector3(0,-1,0));
const node=(name:string)=>{const o=model.getObjectByName(name);assert.ok(o,name);return o;};
const hit=(name:string,e:number,n:number)=>z(e,n).intersectObject(node(name),true)[0]?.point.y*1000;
test('Current Tongiljeon retained in correct regional location with named geometry and no image reuse',()=>{
 assert.deepEqual(d.hallOutlineLonLat[0],d.hallOutlineLonLat.at(-1));assert.equal(d.mapSources.mainHall,'712571649');
 assert.equal(d.mapSources.coveredGallery,'712571654');assert.equal(d.mapSources.shortOpenAxis,'712571648');
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression'));assert.equal(g.images?.length??0,0);assert.ok(b.length<1100000);
 assert.equal(anchor.children.length,m.meshCount);
 const p=anchor.getWorldPosition(new Vector3());assert.ok(Math.abs(p.x*1000-m.centerXYM[0])<.01&&Math.abs(-p.z*1000-m.centerXYM[1])<.01);
 assert.ok(Math.abs(p.y*1000-m.visualBaseM)<.015);
 const names=anchor.children.map(n=>n.name);
 for(const name of [m.insetNode,'Tongiljeon_main_curved_hall_roof_skin','Tongiljeon_main_individual_tile_ribs','Tongiljeon_main_granite_terrace_steps','Tongiljeon_six_forecourt_columns_and_brackets','Tongiljeon_exterior_name_board','Tongiljeon_forecourt_granite_paving'])
  assert.ok(names.includes(name),name);
 assert.ok(names.includes('統一殿')||names.includes('Tongiljeon_board_relief_glyphs'));
 const roof=new Box3().setFromObject(node('Tongiljeon_main_curved_hall_roof_skin'));
 assert.ok(roof.max.y-roof.min.y>.0029);assert.ok(roof.max.z-roof.min.z>.022);
 assert.ok(Math.abs(roof.max.y*1000-m.roofCrestM)<.8);
});
test('Terrace overrides the regional slope only inside its cut, with smooth contact at all four edges',async()=>{
 const path=process.env.TONGILJEON_PROJECT_TERRAIN;
 const dsm=await parse(path?await readFile(path):await get('assets/gyeongju.glb'));
 const [x0,z0,x1,z1]=m.terrainCutKm,[e,n]=m.centerXYM;
 assert.ok(x0<e*.001&&e*.001<x1&&z0<-n*.001&&-n*.001<z1);
 for(const [x,y,v] of m.perimeterProbeM){
   const source=z(x,y).intersectObject(dsm,true).find(p=>p.object.name.includes('DSM'));
   const dx=x<e?.13:x>e?-.13:0,dy=y<n?.13:y>n?-.13:0;
   assert.ok(source&&Math.abs(source.point.y*1000-v)<.045);
   assert.ok(Math.abs(hit(m.insetNode,x+dx,y+dy)-v)<.17,`edge ${x}, ${y}`);
 }
 for(const [x,y,h] of m.samplesInside)assert.ok(Math.abs(hit(m.insetNode,x,y)-h)<.075);
 const floor=hit('Tongiljeon_main_granite_terrace_steps',e,n);
 assert.ok(Math.abs(floor-m.stereobateTopM)<.025);
 assert.ok(Math.abs(hit(m.insetNode,e,n)-m.terraceGradeM)<.035);
 assert.ok(m.samplesInside[0][2]-m.samplesInside[2][2]<.4,'local front terrace stays gently graded');
});
