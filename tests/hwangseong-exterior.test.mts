import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {Box3,Group,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {loadSource} from './load-source.mts';
const read=(p:string)=>readFileSync(new URL('../'+p,import.meta.url));
const data=parseFixture<{provenance:{building:string;license:string};main:{center:[number,number];surfaceWorldY:number;elevation:number;width:number;localOuterRing:[number,number][]}}>(read('data/hwangseong-exterior.json').toString('utf8'));
test('mapped public outer footprint matches the project position and Copernicus height',()=>{
  assert.match(data.provenance.building,/way\/1333352583$/);
  assert.equal(data.provenance.license,'ODbL-1.0');
  assert.ok(Math.abs(data.main.center[0]-1111.3)<2&&Math.abs(data.main.center[1]-3044.9)<2);
  assert.ok(Math.abs(data.main.surfaceWorldY*500-data.main.elevation)<.0001);
  assert.ok(data.main.width>118&&data.main.width<120);
  const [a,b]=data.main.localOuterRing;
  assert.equal(a[1],b[1]);
  assert.ok(Math.abs(Math.hypot(b[0]-a[0],b[1]-a[1])-data.main.width)<.01);
  assert.equal(data.main.localOuterRing.length,16);
});
test('actual runtime decodes a compact photo-informed exterior with distinct named geometry',async()=>{
  const glb=read('assets/hwangseong-elementary-exterior.glb');
  assert.equal(glb.readUInt32LE(0),0x46546c67);
  assert.ok(glb.byteLength<400000);
  const metadata=parseFixture<{images?:unknown[];extensionsUsed:string[]}>(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
  assert.equal(metadata.images,undefined,'no source photo textures or graphics are packaged');
  assert.ok(metadata.extensionsUsed.includes('EXT_meshopt_compression'));
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
  for(const token of ['BuildingShell','PeachBrickPanels','RecessedWindows','TealCurtainWall','RedGables','OuterCanopy']){
    const found=[];
    scene.traverse(o=>{if(o instanceof Mesh&&o.name.includes(token))found.push(o);});
    assert.ok(found.length,token);
  }
  const b=new Box3().setFromObject(scene);
  assert.ok(b.min.x>.99&&b.max.x<1.20);
  assert.ok(b.min.z>-3.10&&b.max.z<-2.98);
  assert.ok(b.min.y<.0825&&b.max.y>.094);
});
test('fallback diagram disappears only after the new exterior actually mounts',async()=>{
  const {applyWorldComposition}=await loadSource<typeof import('../src/continuous-world.ts')>('../src/continuous-world.ts');
  const education=new Group(),marker=new Group();
  marker.name='Education_hwangseong-elementary';
  education.add(marker);
  const layers=new Map([['education-exteriors.glb',education]]);
  applyWorldComposition(layers);
  assert.equal(marker.visible,true);
  layers.set('hwangseong-elementary-exterior.glb',new Group());
  applyWorldComposition(layers);
  assert.equal(marker.visible,false);
  layers.delete('hwangseong-elementary-exterior.glb');
  applyWorldComposition(layers);
  assert.equal(marker.visible,true);
});
