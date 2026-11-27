import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {Mesh, Box3, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

test('the original Korail rolling stock exports two pose roots and four solid navy vector badges', async () => {
  const data = await readFile(new URL('../assets/draken-mugunghwaho.glb', import.meta.url));
  assert.ok(data.length < 800_000, 'compressed detail asset budget');
  const json = JSON.parse(data.toString('utf8', 20, 20 + data.readUInt32LE(12)));
  assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'));
  assert.equal(json.images, undefined, 'body badges must not be textures');
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(data).buffer, '');
  for (const [id, low, high] of [['DrakenLocomotive', 19.7, 20], ['DrakenCoach', 23.4, 23.8]] as const) {
    const vehicle = gltf.scene.getObjectByName(id);
    assert.ok(vehicle?.isObject3D, id);
    assert.deepEqual(vehicle.position.toArray(), [0, 0, 0]);
    const box = new Box3().setFromObject(vehicle, true);
    const size = box.getSize(new Vector3());
    assert.ok(size.z >= low && size.z <= high, 'length remains in original source metres');
    assert.ok(box.min.y > .19 && box.min.y < .21);
    assert.ok(box.min.x < -1.4 && box.max.x > 1.4);
    const signs: number[] = [];
    vehicle.traverse(node => {
      if (!(node instanceof Mesh) || !node.name.startsWith('KorailNavyBadge')) return;
      const m = node.material;
      assert.equal(m.color.getHexString(), '102849');
      assert.equal(m.map, null);
      assert.equal(m.transparent, false);
      assert.ok((node.geometry.index?.count ?? node.geometry.attributes.position.count) > 90);
      signs.push(Math.sign(new Box3().setFromObject(node, true).getCenter(new Vector3()).x));
    });
    assert.deepEqual(signs.sort(), [-1, 1], 'one conforming vector badge on each side');
  }
});
