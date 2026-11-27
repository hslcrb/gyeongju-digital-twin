import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {transform} from 'esbuild';
import {Box3,BufferGeometry,Float32BufferAttribute,Group,Mesh,MeshBasicMaterial,Raycaster,Vector3} from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {fitRoadFeatures,hasMarkedNodeNear} from '../scripts/fit-wonhwa-tagged-road-features.mjs';
const AS=process.env.TAGGED_ROAD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const src=JSON.parse(await readFile(new URL('../data/tagged-road-features.osm.odbl.json',import.meta.url)));
const meta=JSON.parse(await readFile(new URL('../data/tagged-road-features.fit.json',import.meta.url)));
const bytes=await readFile(join(AS,'road-network-central.glb'));
const content=await readFile(new URL('../assets/tagged-road-features.glb',import.meta.url));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const load=async b=>{const g=await loader.parseAsync(Uint8Array.from(b).buffer,'');g.scene.updateMatrixWorld(true);return g;};
const [{scene:roads},{scene:patch,parser}]=await Promise.all([load(bytes),load(content)]);
const road=roads.children.filter(n=>/^Surface_Public_/.test(n.name));
const isdrive=road.filter(n=>/Asphalt|Concrete/.test(n.name));
const down=new Vector3(0,-1,0),ray=new Raycaster(),v=new Vector3();
const renderRoot=patch.getObjectByName('TaggedRoadFeatures_RoadAnchor');

test('public way-level zebra omission is deterministic and unknown/conflicting/unsupported tagged markings are excluded',async()=>{
 const got=await fitRoadFeatures(src,bytes);
 assert.deepEqual(got,meta);
 assert.equal(src.streetCrossingWays.length,13);
 assert.deepEqual(meta.crossings.map(x=>[x.id,x.strips.length]),[[539994236,11],[539994237,7],[539994240,14]]);
 assert.deepEqual(meta.bollards.map(n=>n.id),[903876985]);
 for(const w of src.streetCrossingWays.filter(q=>q.id===539994242||q.id===539994243)){
  assert(hasMarkedNodeNear(w,src.crossingNodes).length>=1);
 }
 assert(meta.withheldCrossings.filter(q=>q.reason==='not-explicit-public-zebra').length===6);
 assert(meta.withheldCrossings.some(q=>q.id===539994238&&q.reason==='curved-or-long-divided-footway'));
 assert(meta.withheldCrossings.some(q=>q.id===539994241&&q.reason==='strip-corners-not-fitted-to-pavement'));
});
test('all actual emitted stripe vertices fit the exact current asphalt surface, bollard stays at fixed public path datum',()=>{
 assert.equal(createHash('sha256').update(bytes).digest('hex'),meta.provenance.roadSHA256);
 assert.equal(renderRoot.userData.authoritative_road_sha256,meta.provenance.roadSHA256);
 assert.equal(renderRoot.userData.source_snapshot_sha256,src.rawSha256);
 assert.equal(parser.json.images?.length??0,0);
 assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert(content.length<45000);
 const lifts=[];
 for(const w of meta.crossings){
  const o=renderRoot.getObjectByName('Tagged_Zebra_'+w.id);
  assert(o?.isMesh&&o?.userData?.crossing_markings==='zebra');
  assert.equal(o.userData.stripe_count,w.strips.length);
  const pos=o.geometry.getAttribute('position');
  for(let j=0;j<pos.count;j++){
   v.fromBufferAttribute(pos,j).applyMatrix4(o.matrixWorld);ray.set(new Vector3(v.x,1.9,v.z),down);
   const p=ray.intersectObjects(road,false)[0];
   assert(p);
   assert(ray.intersectObjects(isdrive,false).length);
   const dz=(v.y-p.point.y)*1000;
   assert(dz>-.007&&dz<.013,'paint-host lift '+dz);
   lifts.push(dz);
  }
 }
 assert(lifts.length>=1500&&Math.min(...lifts)<-.002&&Math.max(...lifts)>.008);
 const bollard=renderRoot.getObjectByName('Tagged_Bollard_903876985_Post');
 const box=new Box3().setFromObject(bollard),center=box.getCenter(new Vector3());
 assert.equal(bollard.userData.osm_node,'903876985');
 ray.set(new Vector3(center.x,1.9,center.z),down);
 assert(!ray.intersectObjects(isdrive,false).length);
 const h=ray.intersectObjects(road,false)[0];
 assert.equal(h.object.name,meta.bollards[0].host);
 assert(Math.abs((box.min.y-h.point.y)*1000+.035)<.003);
 assert(Math.abs((box.max.y-h.point.y)*1000-.77)<.003);
 console.log({paintVertices:lifts.length,actualPaintLift:[Math.min(...lifts),Math.max(...lifts)],postBaseM:(box.min.y-h.point.y)*1000,bytes:content.length});
});
const esm=await readFile(new URL('../src/tagged-road-features.ts',import.meta.url),'utf8');
const packages=import.meta.resolve('three');
const {code}=await transform(esm.replace("from 'three'","from "+JSON.stringify(packages)),{loader:'ts',format:'esm'});
const {syncTaggedRoadFeatures,legacyCrossingAabbTouches,TAGGED_ROAD_CONTEXT}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const fixture=(x,z)=>{const geo=new BufferGeometry();
 geo.setAttribute('position',new Float32BufferAttribute([x,0.1,z,x+.00018,0.1,z,x,0.1,z+.00019],3));
 const o=new Mesh(geo,new MeshBasicMaterial());o.name='Marking_MappedZebra_White_test';const g=new Group();g.add(o);return g;};
test('runtime feature remains hidden on incomplete physical network and stale host, and hides only an overlapping crossing',()=>{
 const layers=new Map([['tagged-road-features.glb',patch],['road-network-central.glb',roads]]);
 assert.equal(syncTaggedRoadFeatures(layers),'pending');assert(!patch.visible);
 for(const tile of TAGGED_ROAD_CONTEXT.filter(n=>n!=='road-network-central.glb'))layers.set(tile,new Group());
 layers.set('road-detail.glb',fixture(.29,-.29));
 assert.equal(syncTaggedRoadFeatures(layers),'mismatch');assert(!patch.visible);
 roads.userData.terminalPaintHostSha256=meta.provenance.roadSHA256;
 assert.equal(syncTaggedRoadFeatures(layers),'verified');assert(patch.visible);
 const cap=renderRoot.getObjectByName('Tagged_Zebra_539994237');const p=new Box3().setFromObject(cap).getCenter(new Vector3());
 layers.set('road-detail.glb',fixture(p.x,p.z));
 assert.equal(syncTaggedRoadFeatures(layers),'partial');assert(patch.visible);assert(!cap.visible);
 assert(renderRoot.getObjectByName('Tagged_Zebra_539994236').visible);
 layers.delete('road-network-northeast.glb');
 assert.equal(syncTaggedRoadFeatures(layers),'pending');assert(!patch.visible);
 assert(!legacyCrossingAabbTouches([-5,2],[-2,3],[-1,4],[0,0,1,1]));
 assert(legacyCrossingAabbTouches([-.9,.5],[3,.5],[.5,3],[0,0,1,1]));
});
test('released context invokes the same legacy overlap guard whenever full assets are present',async()=>{
 const hostFiles=[...TAGGED_ROAD_CONTEXT.filter(n=>n!=='road-network-central.glb'),'road-detail.glb'];
 const actual=await Promise.all(hostFiles.map(async n=>{try{return await readFile(join(AS,n));}catch(e){if(e.code!=='ENOENT')throw e;return null;}}));
 const missing=hostFiles.filter((_,i)=>!actual[i]);
 if(missing.length){
  assert(process.env.TAGGED_ROAD_REQUIRE_FULL!=='1','full road context required; missing '+missing.join(', '));
  console.log({exactLegacyRoadProof:'not done with these local files',missing});
  return;
 }
 const contextLayers=new Map([['tagged-road-features.glb',patch],['road-network-central.glb',roads]]);
 const decoded=await Promise.all(actual.map(load));
 for(let k=0;k<decoded.length;k++)contextLayers.set(hostFiles[k],decoded[k].scene);
 roads.userData.terminalPaintHostSha256=meta.provenance.roadSHA256;
 const outcome=syncTaggedRoadFeatures(contextLayers);
 assert(['verified','partial','overlap'].includes(outcome),outcome);
 console.log({exactLegacyRoadProof:outcome,visibleWays:renderRoot.children.filter(z=>z.visible&&z.name.startsWith('Tagged_Zebra_')).map(z=>z.name)});
});
