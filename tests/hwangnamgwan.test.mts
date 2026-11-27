import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Mesh,Box3, Raycaster, Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const file = (path: string) => readFileSync(new URL('../'+path, import.meta.url));
test('frontage GLB is geographically aligned, detailed, and independently loadable', async ()=>{
  const b=file('assets/hwangnamgwan.glb');
  assert.equal(b.readUInt32LE(8),b.length);
  assert.ok(b.length < 1_350_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(b).buffer,'');
  scene.updateMatrixWorld(true);
  const bounds=new Box3().setFromObject(scene);
  const [place]=JSON.parse(file('src/hwangnamgwan-place.json').toString("utf8")) as typeof import("../src/hwangnamgwan-place.json");
  const [x,n]=place.xy;
  const y=place.elevation*2/1000,z=-n/1000;
  assert.ok(bounds.containsPoint(new Vector3(x/1000,y,z)));
  const size=bounds.getSize(new Vector3()).multiplyScalar(1000);
  assert.ok(size.x>35 && size.x<45 && size.z>55 && size.z<59 && size.y>8 && size.y<10);
  let triangles=0, meshes=0;
  scene.traverse(o=>{if((o instanceof Mesh)){meshes++;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;}});
  assert.ok(meshes>=30&&meshes<=85);
  assert.ok(triangles>=42000&&triangles<135000,`triangles=${triangles}`);
  // Along the west–east public entry at eye height, no enclosing box blocks the first four metres.
  const ray=new Raycaster(new Vector3(x/1000-.001,y+.00165,z+.000455),new Vector3(1,0,0),0,.005);
  assert.equal(ray.intersectObject(scene,true).length,0);
  // Sideways into the doorway at the same height must meet actual wall/door geometry.
  const side=new Raycaster(new Vector3(x/1000+.001,y+.00165,z+.000455),new Vector3(0,0,1),0,.004);
  assert.ok(side.intersectObject(scene,true).length>0);
});
