import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {Vector3,Raycaster,DoubleSide} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {verifiedNogokRailBridge} from '../scripts/nogok-rail-bridge-readiness.mjs';
import {setNogokRailReplacement} from '../src/nogok-rail-ownership.ts';
const dir=resolve(process.env.NOGOK_FIXTURE_ASSETS||'assets');
const info=JSON.parse(await readFile('data/nogok-rail-bridge-metrics.json'));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const parse=async b=>{const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;};
const [region,roads,bridge]=await Promise.all([dir+'/gyeongju.glb',dir+'/road-network-southwest.glb','assets/nogok-rail-bridge.glb'].map(p=>readFile(p)));
const ready=verifiedNogokRailBridge(info,region,roads,bridge);
const [w,r,b]=await Promise.all([region,roads,bridge].map(parse));
test('exact current region, road and packed assets required',()=>{
 assert.ok(ready);assert.equal(verifiedNogokRailBridge(info,region,null,bridge),null);
 assert.equal(verifiedNogokRailBridge(info,Buffer.from('synthetic'),roads,bridge),null);
});
test('only 38 proved triangular faces are removed; original can be restored',()=>{
 const mesh=w.getObjectByName('rail'), original=mesh.geometry;
 const source=Array.from(original.index.array),changed={...ready,replacedIndices:[...ready.replacedIndices]};
 changed.replacedIndices[0]=-1;
 assert.equal(setNogokRailReplacement(w,changed,true),false);assert.strictEqual(mesh.geometry,original);
 assert.equal(setNogokRailReplacement(w,ready,true),true);
 assert.equal(mesh.geometry.index.count,source.length-114);
 const cut=new Set(info.replacedFaceIds);
 assert.deepEqual(Array.from(mesh.geometry.index.array),source.filter((_,i)=>!cut.has(Math.floor(i/3))));
 assert.equal(setNogokRailReplacement(w,ready,false),true);assert.strictEqual(mesh.geometry,original);
});
test('published rail bridge is mesh-native and four rails are retained after packing',()=>{
 const heads=[];let steel=false,piers=false; b.traverse(o=>{
 if(!o.isMesh)return;const name=o.parent?.name?.startsWith("Nokgok_")?o.parent.name:o.name;
 if(/^Nokgok_rail_head_/.test(name))heads.push(o);if(/steel_main_55m/.test(name))steel=true;if(/pier_stem/.test(name))piers=true;
 });
 assert.equal(heads.length,2);assert.ok(steel&&piers);
 assert.equal(info.railGaugeInnerM,1.435);assert.equal(info.endpointMaxDifferenceM<.08,true);
});
test('exact packed steel underside clears original highway in mapped crossing witnesses',()=>{
 const steel=b.getObjectByName('Nokgok_steel_main_55m_2')?.children[0];assert.ok(steel?.isMesh);
 steel.material.side=DoubleSide;
 const drive=[];
 r.traverse(o=>{if(o.isMesh&&/^Surface_Public_(?:Asphalt|Concrete)_/.test(o.name)){o.material.side=DoubleSide;drive.push(o)}});
 const [x,n]=info.start,[a,c]=info.axis;
 const down=new Vector3(0,-1,0),up=new Vector3(0,1,0);
 const ray=new Raycaster();
 const verts=steel.geometry.attributes.position;
 assert.ok(verts.count>40);
 let low=Infinity,hits=0;
 for(const chainage of info.crossingsStation)for(const s of [chainage-4,chainage-2,chainage,chainage+2,chainage+4])
  for(const d of [-4,-2,0,2,4]){
   const X=(x+a*s-c*d)/1000,Z=-(n+c*s+a*d)/1000;
   ray.set(new Vector3(X,.5,Z),down);
   const road=ray.intersectObjects(drive,false)[0];if(!road)continue;
   ray.set(new Vector3(X,road.point.y+.000001,Z),up);
   const girder=ray.intersectObject(steel,false)[0];if(!girder)continue;
   low=Math.min(low,(girder.point.y-road.point.y)*1000);hits++;
  }
 console.log('packed underside witness hits/lowest clearance',hits,low);
 assert.ok(hits>=30&&low>=5.4);
});
