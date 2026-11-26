import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { gunzipSync } from 'node:zlib';
import { Box3, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const read = p => readFile(new URL('../'+p, import.meta.url));
const snapshot = JSON.parse(gunzipSync(await read('data/gyeongju-scene.json.gz')));
const places = JSON.parse(await read('src/education-exteriors.json'));
const source = JSON.parse(await read('scripts/education-exteriors.json'));
const bytes = await read('assets/education-exteriors.glb');
const json = JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)).toString());

test('separate payload is self-contained, modest and contains three approved landmark anchors',()=>{
  assert.equal(bytes.readUInt32LE(0),0x46546c67);
  assert.equal(bytes.readUInt32LE(8),bytes.length);
  assert.ok(bytes.length<80_000);
  assert.equal(json.scenes[0].nodes.length,3);
  assert.equal(json.buffers.some(b=>b.uri),false);
  assert.equal(json.images,undefined);
  assert.equal(json.cameras,undefined);
  assert.deepEqual(places.map(p=>p.id),source.map(p=>p.id));
  assert.equal(source.filter(p=>p.exteriorConfidence==='site-marker-only').length,2);
  assert.equal(json.nodes.some(n=>/gate|interior|entry|cctv|classroom|access/i.test(n.name)),false);
});

test('the viewer’s actual GLTFLoader imports all landmarks in base world and each camera sees local geometry',async()=>{
  const {scene}=await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer,'');
  const {grid:g}=snapshot;
  for(const p of places){
    const group=scene.children.find(o=>o.name==='Education_'+p.id);
    assert.ok(group,p.id);
    const [x,y]=p.xy;
    const c=(x-g.x)/g.step,r=(y-g.y)/g.step;
    const i=Math.floor(c),j=Math.floor(r),u=c-i,v=r-j;
    const [a,b,d,e]=[g.heights[j][i],g.heights[j][i+1],g.heights[j+1][i+1],g.heights[j+1][i]];
    const z=u>=v?a+(b-a)*u+(d-b)*v:a+(d-e)*u+(e-a)*v;
    const anchor=new Vector3(x/1000,z/500,-y/1000);
    assert.ok(group.getWorldPosition(new Vector3()).distanceTo(anchor)<0.000001);
    assert.ok(new Box3().setFromObject(group).containsPoint(anchor));
    assert.ok(group.children.length>=4);
    assert.equal(group.userData.accuracy,source.find(s=>s.id===p.id).exteriorConfidence);
  }
  const h=scene.children.find(o=>o.name==='Education_hwangseong-elementary');
  for(const [index,count] of [[1,3],[2,2]])
    assert.equal(h.children.filter(n=>n.name.includes('-volume-'+index+'-storey-')).length,count);
});
