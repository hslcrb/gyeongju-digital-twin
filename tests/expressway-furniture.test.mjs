import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {verifiedExpresswayFurniture} from '../scripts/expressway-furniture-readiness.mjs';
import {expresswayHostMark,expresswayFurnitureReady,expresswayFurnitureFeature,route65Furniture} from '../src/expressway-furniture-binding.ts';
const d=resolve(process.env.EXPRESSWAY_FIXTURE_ASSETS||'assets');
const proof=JSON.parse(await readFile('data/gyeongju-expressway-furniture-proof.json'));
const [host,terrain,asset]=await Promise.all([d+'/gyeongju-expressways.glb',d+'/gyeongju.glb','assets/gyeongju-expressway-furniture.glb'].map(p=>readFile(p)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const get=async b=>{const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;};
const [model,overlay]=await Promise.all([host,asset].map(get));
test('host hash pinned and synchronized fail-open all three original route markings',()=>{
 assert.equal(verifiedExpresswayFurniture(proof,host,terrain,asset),true);
 assert.equal(verifiedExpresswayFurniture(proof,null,terrain,asset),false);
 assert.equal(verifiedExpresswayFurniture(proof,Buffer.from('changed host'),terrain,asset),false);
 const assets=new Map([['gyeongju-expressways.glb',model],['gyeongju-expressway-furniture.glb',overlay]]);
 assert.equal(expresswayFurnitureReady(assets,true),true);
 assert.equal(expresswayFurnitureReady(assets,false),false);
 assert.equal(expresswayFurnitureReady(new Map([['gyeongju-expressways.glb',model]]),true),false);
 assert.equal(expresswayHostMark('mesh_4','Expressway_Marking_1'),true);
 assert.equal(expresswayHostMark('mesh_4','Expressway_Ramp_1'),false);
});
test('precise packing leaves at most eleven projected marking degeneracies instead of tens of thousands',()=>{
 const a=new Vector3(),b=new Vector3(),c=new Vector3();
 let sum=0,good=0;const actual={};
 overlay.traverse(o=>{
  if(!o.isMesh||!/^Expressway · (?:matte white edge paint|aged lane white)$/.test(o.material.name))return;
  const name=expresswayFurnitureFeature(o.name,o.parent?.name),geo=o.geometry,idx=geo.getIndex(),pos=geo.getAttribute('position');
  const get=(i,v)=>v.fromBufferAttribute(pos,idx?idx.getX(i):i).applyMatrix4(o.matrixWorld);
  const u=actual[name]??{count:0,valid:0};
  for(let i=0;i<(idx?.count??pos.count);i+=3){
   get(i,a);get(i+1,b);get(i+2,c);u.count++;
   if(Math.abs((b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x))*1e6>1e-6)u.valid++;
  }
  sum+=u.count-(actual[name]?.count??0);good+=u.valid-(actual[name]?.valid??0);actual[name]=u;
 });
 const stats=Object.values(actual);const n=stats.reduce((a,b)=>a+b.count,0),v=stats.reduce((a,b)=>a+b.valid,0);
 console.log('actual packed marking triangles count/visible by route/marking',actual,n,v);
 assert.equal(n,68390);
 assert.ok(v>=n-11);
 assert.equal(Object.keys(actual).length,6);
});
test('all three source networks, structural guard beams, and protected 65 masks are represented',()=>{
 assert.deepEqual(new Set(Object.keys(proof.routes)),new Set(['1','20','65']));
 let count=0;
 for(const route of ['1','20','65']){
  assert.ok(overlay.getObjectByName('Expressway_Guard_Bridge_'+route+'_metal'));
  assert.ok(proof.routes[route].anchorPoints>0);
  count+=proof.routes[route].ways_tunnel;
 }
 assert.equal(count,22);
 for(const kind of ['Expressway_Marking_65_edge','Expressway_Guard_Ramp_65_metal']){
  assert.equal(route65Furniture.test(expresswayFurnitureFeature('mesh_22',kind+'_tile_230210')),true);
 }
 assert.equal(route65Furniture.test(expresswayFurnitureFeature('mesh_2','Expressway_Marking_20_lane_tile_163207')),false);
});

test('actual world compositor restores legacy paint until verification and only hides markings',async()=>{
 const {loadSource}=await import('./load-source.mjs');
 const {applyWorldComposition}=await loadSource('../src/continuous-world.ts');
 const assets=new Map([['gyeongju-expressways.glb',model],['gyeongju-expressway-furniture.glb',overlay]]);
 const old=model.getObjectByName('Expressway_Marking_1');
 const pavement=model.getObjectByName('Expressway_Main_1');
 function meshes(o){const a=[];o.traverse(n=>{if(n.isMesh)a.push(n)});return a;}
 applyWorldComposition(assets,[],null,false);
 assert.equal(overlay.visible,false);assert.ok(meshes(old).every(x=>x.visible));
 applyWorldComposition(assets,[],null,true);
 assert.equal(overlay.visible,true);assert.ok(meshes(old).every(x=>!x.visible));assert.ok(meshes(pavement).every(x=>x.visible));
 applyWorldComposition(assets,[],null,false);
 assert.equal(overlay.visible,false);assert.ok(meshes(old).every(x=>x.visible));
 const {isFlightSolid}=await import('../src/flight-solids.ts');
 const part=meshes(overlay.getObjectByName('Expressway_Guard_Bridge_1_metal'))[0];
 assert.ok(isFlightSolid(part));assert.ok(!isFlightSolid(meshes(overlay.getObjectByName('Expressway_Marking_1_edge'))[0]));
});
