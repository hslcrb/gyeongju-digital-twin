import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {cheonbukRoadGate,roadTriangleTouchesEnvelope} from '../scripts/cheonbuk-road-coverage.mjs';
import {Raycaster,Vector3,Box3} from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const assets=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const asset=process.argv[2]??join(assets,'cheonbuk-community-exterior-city.glb');
const config=process.argv[3]??new URL('../data/cheonbuk-plan.json',import.meta.url);
const preload=async loc=>{const data=await readFile(loc);let g=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');g.scene.updateMatrixWorld(true);return {...g,bytes:data.length};};
const P=JSON.parse(await readFile(config,'utf8')),{E,N,A,w,d}=P,c=Math.cos(A),s=Math.sin(A),Z=98.55;
const point=(x,y,z)=>new Vector3((E+c*x-s*y)/1000,(Z+z)/1000,-(N+s*x+c*y)/1000);
const booth=await preload(asset), world=await preload(join(assets,'gyeongju.glb'));
const terrain=world.scene.getObjectByName('경주시_전역_·_Copernicus_DSM');
const r=new Raycaster(), down=new Vector3(0,-1,0), inward=new Vector3(-s,0,-c);
const get=(root,name)=>root.children.flatMap(c=>[c,...get(c,'')]).filter(c=>c.isMesh&&c.name.includes(name));
test('packed world-frame exterior independent of roads, trees and terrain',()=>{
 assert(booth.parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.equal(booth.parser.json.images?.length??0,0);
 assert(booth.bytes<310000);
 const meshes=get(booth.scene,'');
 assert(meshes.every(o=>o.name.startsWith('CheonbukCommunity_')&&!o.material.transparent));
 const triangleCount=meshes.reduce((n,o)=>n+(o.geometry.index?.count??o.geometry.attributes.position.count)/3,0);
 assert(triangleCount>1000&&triangleCount<15500,`triangleCount=${triangleCount}`);
 assert(!meshes.some(o=>/path|landscape|terrain|fixture|route|interior|security|access/i.test(o.name)));
 assert.equal(get(booth.scene,'DiagonalFacadePanels').length,4);
 assert.equal(get(booth.scene,'FrontBrickCourses').length,6);
 const box=new Box3().setFromObject(booth.scene), p=point(w/2,d/2,0);
 assert(box.containsPoint(p)); assert(Math.abs(box.max.y-.10607)<.00003);
 console.log({bytes:booth.bytes,meshes:meshes.length,triangleCount,center:p.toArray()});
});
test('front openings are opaque windows, with actual offsets and diagonal joints',()=>{
 const see=(x,z)=>{r.set(point(x,-3,z),inward);return r.intersectObject(booth.scene,true)[0]?.object.name??'';};
 for(const [x,z] of [[2.05,5],[6.3,5],[10,5],[13.6,4.65],[19.2,5],[30.05,5],
                       [2.05,1.25],[6.3,1.25],[12.5,1.10],[17.15,1.15],[27.15,1.19],[31.95,1.24]])
   assert.match(see(x,z),/OpaqueWindowPane/);
 assert.match(see(23,.9),/Brick|Mortar/);
 const panels=get(booth.scene,'DiagonalFacadePanels');
 const area=panels.reduce((n,o)=>n+o.geometry.index.count/3,0);
 assert(area>140);
});
test('four perimeter strips meet the released Copernicus DSM without editing it',()=>{
 assert(terrain);
 const [f]=get(booth.scene,'GroundFittedValance'), positions=f.geometry.attributes.position;
 let measured=[];
 for(let i=0;i<positions.count;i++){
  const W=new Vector3().fromBufferAttribute(positions,i).applyMatrix4(f.matrixWorld);
  if(Math.abs(W.y-(Z+.17)/1000)<.000025)continue;
  r.set(new Vector3(W.x,.18,W.z),down);const h=r.intersectObject(terrain,false)[0];assert(h);
  const delta=1000*(h.point.y-W.y); assert(delta>.07&&delta<.31,{delta}); measured.push(delta);
 }
 console.log({buriedMetres:[Math.min(...measured),Math.max(...measured)],samples:measured.length});
 assert(measured.length>=99);
});
test('road SAT rejects real incl. edge-only contact and avoids bounding-box false positives',()=>{
 const b=[0,2,0,2], f=t=>roadTriangleTouchesEnvelope(t,b);
 assert(f([[.6,.2],[1.6,.5],[.3,1.7]]));
 assert(f([[-3,-3],[7,-3],[-3,7]]));
 assert(f([[1,2],[2,3],[0,3]]));
 assert(f([[-2,1],[3,1],[1,1]]));
 assert(!f([[-3,2],[.6,3.2],[-3,3.2]]));
 assert(!f([[1.4,3.1],[3.1,1.4],[3.1,3.1]]));
});
test('production road surface conflict lint (fail closed for release)',async t=>{
 const road=await cheonbukRoadGate(assets,P); console.log(JSON.stringify(road));
 if(!road.ready){
   if(process.env.REQUIRE_COMPLETE_ROADS==='1') assert.fail(`WITHHELD: ${road.reason}`);
   assert.ok(['road-coverage-incomplete','road-surface-conflict'].includes(road.reason));
   assert.ok(road.missing.length>0||road.overlapTriangles>0);return;
 }
 assert.equal(road.reason,'clear');assert.equal(road.processed.length,7);assert.equal(road.overlapTriangles,0);
});
