import {glbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(p:string)=>readFileSync(new URL('../'+p,import.meta.url));
const meta=parseFixture<typeof import('../data/seokguram-exterior.json')>((read('data/seokguram-exterior.json')).toString('utf8'));
const [p]=parseFixture<typeof import('../src/seokguram-exterior-place.json')>((read('src/seokguram-exterior-place.json')).toString('utf8'));
test('only the mapped wooden cover envelope and project datum are used',()=>{
  assert.equal(meta.source.way,372401044);
  assert.equal(meta.source.externalOnly,true);
  assert.equal(meta.source.licence,'ODbL-1.0');
  assert.equal(meta.shell.mapRing.length,8);
  assert.deepEqual(p.xy,meta.shell.center);
  assert.ok(meta.shell.width>=11.28&&meta.shell.width<=11.31);
  assert.ok(meta.shell.depth>=7.60&&meta.shell.depth<=7.66);
  assert.ok(Math.abs(p.elevation*2-meta.shell.datum)<.0001);
});
test('actual Meshopt payload retains roof tiles, opaque front lattice and no protected interiors',async()=>{
  const b=read('assets/seokguram-exterior.glb');
  assert.equal(b.readUInt32LE(0),0x46546c67);
  assert.ok(b.length<1200000);
  const j=glbFixture(b);
  assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
  assert.equal(j.images,undefined,'reference images are not included');
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
  const meshes:Mesh[]=[];
  scene.traverse(o=>{if((o instanceof Mesh))meshes.push(o);});
  for(const part of ['ShellFootingOnly','ClosedTimberEnvelope','DancheongFrieze','HippedGableTiles',
    'CurvedRoofRidges','TurquoiseLattice','VermilionColumns','ExposedRafters']){
    assert.ok(meshes.some(o=>o.name.includes(part)),part);
  }
  assert.ok(meshes.every(o=>!(/cave|interior|passage|buddha|stairs|terrace|preview/i.test(o.name))));
  assert.ok(j.materials.every(m=>m.alphaMode!=='BLEND'&&m.extensions?.KHR_materials_transmission===undefined));
  const bounds=new Box3().setFromObject(scene);
  const c=bounds.getCenter(new Vector3());
  assert.ok(Math.abs(c.x-p.xy[0]/1000)<.001);
  assert.ok(Math.abs(c.z+p.xy[1]/1000)<.001);
  assert.ok(bounds.max.y>meta.shell.datum/1000+.0057&&bounds.max.y<meta.shell.datum/1000+.007);
});
