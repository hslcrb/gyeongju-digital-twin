import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3, Raycaster, Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

test('Cheomseongdae loads in Three at the existing world position, with a genuinely open window', async () => {
  const path = new URL('../assets/cheomseongdae.glb',import.meta.url);
  const buf = await readFile(path);
  assert.ok(buf.byteLength<250_000, String(buf.byteLength));
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'');
  gltf.scene.updateMatrixWorld(true);
  const bound=new Box3().setFromObject(gltf.scene);
  const anchor=new Vector3(.7205,.0884,-.3003);
  const ctr=bound.getCenter(new Vector3());
  const dims=bound.getSize(new Vector3());
  assert.ok(Math.abs(ctr.x-anchor.x)<1e-5 && Math.abs(ctr.z-anchor.z)<1e-5);
  assert.ok(Math.abs(bound.min.y-anchor.y)<1e-5);
  assert.ok(Math.abs(dims.y-.00951)<2e-5);
  assert.ok(dims.x>.0067 && dims.x<.0069);
  const theta=-74*Math.PI/180;
  const normal=new Vector3(Math.cos(theta),0,-Math.sin(theta));
  const tangent=new Vector3(-Math.sin(theta),0,-Math.cos(theta));
  const sill=.79+12*(8.08/27);
  const target=anchor.clone().add(new Vector3(0,(sill+.44)*.001,0));
  const through=new Raycaster(target.clone().addScaledVector(normal,.006),normal.clone().negate(),0,.010);
  const inner=through.intersectObject(gltf.scene,true)[0];
  assert.ok(inner?.distance>.006, "aperture must reveal the rear wall, not a black plug");
  const next=new Raycaster(through.ray.origin.clone().addScaledVector(tangent,.00072),through.ray.direction.clone(),0,.010);
  const exterior=next.intersectObject(gltf.scene,true)[0];
  assert.ok(exterior?.distance<.005, "neighboring ray must hit front masonry");
});
