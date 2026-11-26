import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=p=>readFileSync(new URL('../'+p,import.meta.url));
const meta=JSON.parse(read('data/bunhwangsa-exterior.json'));
const [place]=JSON.parse(read('src/bunhwangsa-place.json'));
test('source named precinct, documented surviving height and actual pagoda pin agree',()=>{
  assert.equal(meta.precinct.way,479216009);
  assert.equal(meta.pagoda.way,1421237327);
  assert.equal(meta.pagoda.stories,3);
  assert.equal(meta.pagoda.documentedHeight,9.3);
  assert.deepEqual(place.xy,meta.pagoda.center);
  assert.ok(Math.abs(place.elevation/500-meta.pagoda.surfaceWorldY)<1e-6);
  assert.equal(meta.pagoda.mapFootprint.length,4);
  assert.equal(meta.precinct.ring.length,7);
});
test('actual Meshopt GLB preserves modeled masonry, niches, lions and heights',async()=>{
  const glb=read('assets/bunhwangsa.glb');
  assert.equal(glb.readUInt32LE(0),0x46546c67);
  assert.ok(glb.byteLength<2400000);
  const j=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
  assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
  assert.equal(j.images,undefined,'no source photographs included');
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
  let triangles=0;
  scene.traverse(o=>{if(o.isMesh)triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;});
  assert.ok(triangles>17000&&triangles<240000,triangles+' triangles');
  for(const token of ['NaturalFoundation','RecessedNiches','PortalStoneFrames','GuardianRelief',
    'FirstStoreyAndesite','Storey2_SteppedEaves','Storey3_UpturnedCornice','GraniteLotus','FourGraniteLions','Bunhwangsa_Courtyard','ContextCurvedRoof']){
    let found=0;scene.traverse(o=>{if(o.isMesh&&o.name.includes(token))found++;});
    assert.ok(found,token);
  }
  let h=-Infinity;
  scene.traverse(o=>{if(o.isMesh&&o.name.includes('GraniteLotus'))h=Math.max(h,new Box3().setFromObject(o).max.y);});
  assert.ok(Math.abs(h-meta.pagoda.surfaceWorldY-.0093)<.00001,'canopy height uses true local metres');
});
