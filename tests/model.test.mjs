import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
const asset=readFileSync(new URL('../assets/gyeongju.glb',import.meta.url));
const source=JSON.parse(gunzipSync(readFileSync(new URL('../data/gyeongju-scene.json.gz',import.meta.url))));
const places=JSON.parse(readFileSync(new URL('../src/places.json',import.meta.url)));
test('the elevation grid covers every boundary ring, including its second polygon',()=>{
  assert.equal(source.boundaryCode,'47130');
  assert.equal(source.polygons.length,2);
  const {x,y,step,heights}=source.grid;
  assert.ok(heights.every(r=>r.length===heights[0].length&&r.every(Number.isFinite)));
  for(const poly of source.polygons)for(const ring of poly){
    assert.deepEqual(ring[0],ring.at(-1));
    for(const [e,n] of ring)assert.ok(e>=x&&e<=x+(heights[0].length-1)*step&&n>=y&&n<=y+(heights.length-1)*step);
  }
  assert.ok(Math.max(...heights.map(r=>Math.max(...r)))>800);
  assert.ok(heights.some(r=>r.some(z=>z===0)));
});
test('source contains roads, rail, local footprints, named water and valid viewpoints',()=>{
  for(const layer of ['motorway','trunk','primary','secondary','rail','footway']) assert.ok(source.paths.some(p=>p[0]===layer),layer);
  assert.ok(source.footprints.length>500);
  assert.ok(source.waters.some(w=>w[0]===28419792));
  assert.deepEqual(places,source.places);
  assert.equal(new Set(places.map(p=>p.id)).size,places.length);
  for(const p of places)assert.ok(p.xy.every(Number.isFinite)&&p.zoom>0&&Number.isFinite(p.elevation),p.id);
});
test('the single web GLB includes city, district and destination meshes within its byte budget',()=>{
  assert.equal(asset.toString('ascii',0,4),'glTF');
  assert.equal(asset.readUInt32LE(4),2);
  assert.equal(asset.readUInt32LE(8),asset.length);
  assert.ok(asset.length<2_500_000);
  const m=JSON.parse(asset.toString('utf8',20,20+asset.readUInt32LE(12)));
  assert.ok(m.extensionsRequired.includes('EXT_meshopt_compression'));
  assert.ok(m.meshes.length<80);
  const names=m.nodes.map(n=>n.name).filter(Boolean);
  for(const s of ['경주시 전역','동해 수평면','경주시 외곽선','경주 요금소','첨성대','황리단길 묶음','수역 28419792']){
    assert.ok(names.some(n=>n.includes(s)),s);
  }
  assert.ok(m.meshes.some(mesh=>mesh.primitives.some(p=>p.attributes.COLOR_0!==undefined)));
});
test('Three decodes the shipped Meshopt model into a usable scene',async()=>{
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
  const {Box3,Vector3}=await import('three');
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const input=asset.buffer.slice(asset.byteOffset,asset.byteOffset+asset.byteLength);
  const {scene}=await loader.parseAsync(input,'');
  let meshes=0;scene.traverse(o=>{if(o.isMesh&&o.geometry.getAttribute('position').count)meshes++});
  assert.ok(meshes>=40&&meshes<=75);
  const extent=new Box3().setFromObject(scene).getSize(new Vector3());
  assert.ok(extent.x>45&&extent.z>45&&extent.y>2);
});
