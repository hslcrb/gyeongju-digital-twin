import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

test('canonical KTX power and coach decode with metre-scale bodies and wheel tread at rail height',async()=>{
  const cfg=JSON.parse(await readFile(new URL('../src/draken-ktx.json',import.meta.url),'utf8'));
  const gltf=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  for(const [part,expected] of [['power',cfg.powerMetres],['coach',cfg.coachMetres]]){
    const bytes=await readFile(new URL('../assets/ktx-sancheon-'+part+'.glb',import.meta.url));
    assert.equal(bytes.toString('ascii',0,4),'glTF');
    const {scene}=await gltf.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
    const box=new Box3().setFromObject(scene),size=box.getSize(new Vector3());
    assert.ok(Math.abs(size.z-expected)<.65,'authored metre length: '+size.z);
    assert.ok(Math.abs(box.min.y)<.12,'wheel treads are at rail height');
    assert.ok(Math.abs(box.getCenter(new Vector3()).x)<.10,'body is centred over rails');
  }
});
