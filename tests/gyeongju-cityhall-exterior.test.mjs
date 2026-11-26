import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=p=>readFileSync(new URL('../'+p,import.meta.url));
const source=JSON.parse(read('data/gyeongju-cityhall-exterior.json'));
const [place]=JSON.parse(read('src/gyeongju-cityhall-exterior-place.json'));
test('georeferencing uses the main public frontage segment, not the whole city-compound envelope',()=>{
  assert.equal(source.source.way,1138401440);
  assert.equal(source.source.licence,'ODbL-1.0');
  assert.ok(source.main.frontWidth>53.4&&source.main.frontWidth<54);
  assert.deepEqual(place.xy,source.main.center);
  assert.ok(Math.abs(place.elevation*2-source.main.datum)<.0001);
  assert.ok(source.main.outline.every(v=>v[0]<28));
  assert.ok(source.main.westWing.some(v=>v[1]<-26));
});
test('Meshopt asset has intact facade, roof, PV, and narrowly bounded exterior only',async()=>{
  const glb=read('assets/gyeongju-cityhall-exterior.glb');
  assert.equal(glb.readUInt32LE(0),0x46546c67);
  assert.ok(glb.length<1400000);
  const j=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
  assert.equal(j.images,undefined);
  assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
  const mesh=[];scene.traverse(o=>{if(o.isMesh)mesh.push(o);});
  for(const token of ['MappedMainShell','WestLowWing','DeepPublicCurtainWall','PaleTallPiers','FourthFloorRibbon',
    'VisibleSolarRows','PublicCanopy','ClosedLowerFrontage','CityHall_PublicForecourt','PinesExterior']){
    assert.ok(mesh.some(o=>o.name.includes(token)),token);
  }
  assert.ok(mesh.every(o=>!(/interior|security|parking|route|private|preview/i.test(o.name))));
  assert.ok(j.materials.every(m=>m.alphaMode!=='BLEND'&&!m.extensions?.KHR_materials_transmission));
  const b=new Box3().setFromObject(scene);
  assert.ok(b.min.x>1.207&&b.max.x<1.30);
  assert.ok(b.max.y>source.main.datum/1000+.016&&b.max.y<source.main.datum/1000+.017);
  assert.ok(b.min.z>-2.71&&b.max.z<-2.655);
});
