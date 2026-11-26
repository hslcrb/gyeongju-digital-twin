import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=p=>readFileSync(new URL('../'+p,import.meta.url));
const source=JSON.parse(read('data/gyeongju-civic-stadium-exterior.json'));
const [place]=JSON.parse(read('src/gyeongju-civic-stadium-exterior-place.json'));
test('Hwangseong stadium perimeter, not indoor gym, operates on exact mapped location',()=>{
  assert.equal(source.source.way,640767501);
  assert.equal(source.source.licence,'ODbL-1.0');
  assert.equal(source.stadium.ring.length,18);
  assert.ok(source.stadium.width>147&&source.stadium.width<148);
  assert.ok(source.stadium.length>206&&source.stadium.length<207);
  assert.deepEqual(place.xy,source.stadium.center);
  assert.ok(Math.abs(source.stadium.datum-place.elevation*2)<.00001);
});
test('actual Meshopt exterior contains curved envelope with no operational or interior mesh',async()=>{
  const glb=read('assets/gyeongju-civic-stadium-exterior.glb');
  assert.equal(glb.readUInt32LE(0),0x46546c67);
  assert.ok(glb.length<550000,glb.length+' bytes');
  const data=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
  assert.equal(data.images,undefined);
  assert.ok(data.extensionsUsed.includes('EXT_meshopt_compression'));
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
  const names=[];scene.traverse(o=>{if(o.isMesh)names.push(o.name);});
  for(const name of ['WorldAlignedOuterShell','WhiteUpperRibbon','TopSilhouette','ExteriorVerticalRibs',
    'WestGrandstandFacade','WestCanopy','FloodlightSkyline','FloodlightOpaquePanel']){
    assert.ok(names.some(n=>n.includes(name)),name);
  }
  assert.ok(names.every(n=>!(/gates|stairs|routes|pitch|track|seat|preview|interior|parking|security|systems/i.test(n))));
  const B=new Box3().setFromObject(scene);
  assert.ok(Math.abs(B.min.x-(place.xy[0]-source.stadium.width/2)/1000)<.005);
  assert.ok(Math.abs(B.max.z-(-place.xy[1]+source.stadium.length/2)/1000)<.005);
  assert.ok(B.max.y>source.stadium.datum/1000+.021&&B.max.y<source.stadium.datum/1000+.035);
});
