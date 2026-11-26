import assert from 'node:assert/strict';
import {readFileSync, existsSync} from 'node:fs';
import {test} from 'node:test';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const file=path=>new URL('../'+path,import.meta.url);

test('three referenced storefronts load as one regional asset with separately frameable exterior geometry',async()=>{
  const url=file('assets/hwangridan-streetfronts.glb');
  assert.ok(existsSync(url),'photo-referenced storefronts GLB is missing');
  const data=readFileSync(url);
  assert.equal(data.readUInt32LE(8),data.length);
  assert.ok(data.length<700_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
  scene.updateMatrixWorld(true);
  const places=JSON.parse(readFileSync(file('src/hwangridan-streetfronts-places.json')));
  assert.deepEqual(places.map(p=>p.id),['hwangnam-jjondeugi','gyeongju-sipwonppang','gabae-hyangju']);
  assert.equal(new Set(places.map(p=>p.osm)).size,3);
  for(const place of places){
    const model=scene.getObjectByName(place.modelNode);
    assert.ok(model,'missing model: '+place.modelNode);
    const bounds=new Box3().setFromObject(model);
    const [x,n]=place.xy;
    assert.ok(Math.abs(bounds.getCenter(new Vector3()).x-x/1000)<.014);
    assert.ok(Math.abs(bounds.getCenter(new Vector3()).z+n/1000)<.014);
    assert.ok(bounds.getSize(new Vector3()).y>.0025);
    const namedMeshes=[];
    model.traverse(o=>{if(o.isMesh)namedMeshes.push(o.name);});
    assert.ok(namedMeshes.some(n=>n.includes('Sign')));
    assert.ok(namedMeshes.some(n=>n.includes('Glass')));
    assert.ok(place.cut[0]<x/1000&&place.cut[2]>x/1000);
    assert.ok(place.cut[1]<-n/1000&&place.cut[3]>-n/1000);
  }
});
