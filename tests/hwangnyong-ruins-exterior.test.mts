import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {Vector3,Box3,Raycaster, type Object3DEventMap, Object3D} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='hwangnyong-ruins-exterior',get=(p:string)=>readFile(new URL('../'+p,import.meta.url));
const conf=parseFixture<typeof import('../data/hwangnyong-ruins-exterior.json')>((await get('data/'+A+'.json')).toString('utf8')),metrics=parseFixture<typeof import('../data/hwangnyong-ruins-exterior-metrics.json')>((await get('data/'+A+'-metrics.json')).toString('utf8'));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b: Iterable<number>){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const raw=await get('assets/'+A+'.glb'),model=await parse(raw),focus=model.getObjectByName(metrics.focusNode);
const down=new Vector3(0,-1,0);
const rayAt=(search:Object3D|undefined,x:number,n:number,predicate:(o:Object3D)=>boolean=()=>true)=>{assert.ok(search);return new Raycaster(new Vector3(x*.001,.200,-n*.001),down).intersectObject(search,true).find(hit=>predicate(hit.object));};

test('Georeferenced present-day surface only; material and node groups survive Meshopt',()=>{
 assert.deepEqual(conf.visibleGroups.map(x=>x.id),['pagoda-site','central-hall-site']);
 assert.equal(conf.osmSiteWay,'477218487');assert.equal(conf.excludedMuseumWay,'1421035189');
 const j=glbFixture(raw);
 assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!j.images?.length);
 assert.ok(raw.length<240000);assert.ok(focus);
 const p=focus.getWorldPosition(new Vector3());
 assert.ok(Math.abs(p.x*1000-metrics.centerXYM[0])<.007&&Math.abs(-p.z*1000-metrics.centerXYM[1])<.007);
 assert.ok(Math.abs(p.y*1000-metrics.visualBaseM)<.007);
 assert.deepEqual(focus.children.map(x=>x.name).filter(n=>n.startsWith('public-lawn')).sort(),['public-lawn-surface-1','public-lawn-surface-2','public-lawn-surface-3']);
 assert.equal(focus.children.length,9);
 for(const {id} of conf.visibleGroups){
  for(const n of ['ground-and-worn-top','visible-irregular-basestones','discontinuous-edge-stones']){
   const found=focus.getObjectByName(id+'-'+n);assert.ok(found&&found.userData.public_surface_group);
  }
 }
 const bounds=new Box3().setFromObject(focus);assert.ok(bounds.min.x>1.950&&bounds.max.x<2.040);
 assert.ok(bounds.min.z>=-.632&&bounds.max.z<=-.533);
 assert.ok(bounds.max.y-bounds.min.y<.012);
});

test('Actual regional packed DSM contact for both surface groups, no floating/far footprint',async()=>{
 const path=process.env.HWANGNYONG_PROJECT_TERRAIN;
 const dsm=await parse(path?await readFile(path):await get('assets/gyeongju.glb'));
 for(const sect of metrics.visibleGroups){
  const [x,y]=sect.xy;
  const terrain=rayAt(dsm,x,y,(o)=>o.name.includes('DSM'));assert.ok(terrain);
  assert.ok(Math.abs(terrain.point.y*1000-sect.visualBaseM)<.028);
  const upper=rayAt(focus,x,y,(o)=>o.parent?.name===sect.id+'-ground-and-worn-top'||o.name.startsWith(sect.id+'-ground-and-worn-top'));assert.ok(upper);
  assert.ok(Math.abs(upper.point.y*1000-sect.surfaceCenterM)<.08);
  for(const [dx,dy] of [[-sect.widthM*.5+.6,0],[sect.widthM*.5-.6,0],[0,-sect.lengthM*.5+.6],[0,sect.lengthM*.5-.6]]){
   const base=rayAt(dsm,x+dx,y+dy,(o)=>o.name.includes('DSM'));
   const edge=rayAt(focus,x+dx,y+dy,(o)=>o.parent?.name===sect.id+'-ground-and-worn-top'||o.name.startsWith(sect.id+'-ground-and-worn-top'));
   assert.ok(base&&edge,'ray intersects both layers'); const dh=(edge.point.y-base.point.y)*1000;
   assert.ok(dh>=-.08&&dh<=.21,`outer grade difference ${dh}`);
  }
 }
});
