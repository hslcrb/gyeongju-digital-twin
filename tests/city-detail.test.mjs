import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const file = name => readFileSync(new URL('../'+name, import.meta.url));
test('north and south OSM inputs are pinned, deduplicated and contain only civil tags',()=>{
  const d=JSON.parse(gunzipSync(file('data/city-detail.json.gz')));
  assert.equal(d.inputs.length,2);
  assert.ok(d.inputs.every(t=>/^[0-9a-f]{64}$/.test(t.sha256)));
  assert.ok(d.ways.length>5000);
  assert.equal(new Set(d.ways.map(w=>w[0])).size,d.ways.length);
  assert.ok(d.ways.every(w=>Object.keys(w[2]).every(k=>!k.startsWith('addr:') && k!=='name')));
});

test('city GLB loads, keeps shared coordinates and fits the rendering budget',async()=>{
  const b=file('assets/city-detail.glb');
  assert.equal(b.readUInt32LE(8),b.length);
  assert.ok(b.length<1_500_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
  const bound=new Box3().setFromObject(scene);
  assert.ok(bound.min.x<-.84&&bound.max.x>1.10);
  assert.ok(bound.min.z<-2.37&&bound.max.z>.31);
  const markers=JSON.parse(file('src/city-detail-places.json'));
  assert.ok(markers.every(p=>p.xy[0]/1000>=bound.min.x && p.xy[0]/1000<=bound.max.x &&
     -p.xy[1]/1000>=bound.min.z && -p.xy[1]/1000<=bound.max.z));
  let faces=0,meshes=0;
  scene.traverse(o=>{if(o.isMesh){meshes++;faces+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;}});
  assert.ok(meshes>=15&&meshes<40,`meshes=${meshes}`);
  assert.ok(faces>=80000&&faces<160000,`faces=${faces}`);
});
