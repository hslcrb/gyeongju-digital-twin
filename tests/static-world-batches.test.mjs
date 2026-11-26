import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFile } from 'node:fs/promises';
import {
  Box3, BoxGeometry, Group, InstancedMesh, Matrix4, Mesh, MeshStandardMaterial,
  Raycaster, Vector3,
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { loadSource } from './load-source.mjs';

const { batchStaticWorldMeshRepeats, restoreStaticWorldMeshRepeats } =
  await loadSource('../src/static-world-batches.ts');
const worldAsset = (name) => new URL(name, new URL('../assets/', import.meta.url));

function matricesClose(a,b,epsilon=1e-7) {
  assert.ok(a.elements.every((x,i) => Math.abs(x-b.elements[i])<=epsilon),
    JSON.stringify({ actual:a.elements, expected:b.elements }));
}
function countDrawables(root) {
  let n=0;
  root.traverseVisible(o=>{if(o.isMesh)n++;});
  return n;
}
function specimen() {
  const material = new MeshStandardMaterial();
  const geometry = new BoxGeometry(.001,.001,.001);
  geometry.clearGroups();
  const scene = new Group(), anchor = new Group(), root = new Group();
  anchor.position.set(1,.10,2);
  anchor.rotation.y = Math.PI / 5;
  root.position.set(2, -2, .0101);
  scene.add(anchor);anchor.add(root);
  const create = (name, x, y=.003, z=.02) => {
    const mesh = new Mesh(geometry,material);
    mesh.position.set(x,y,z);
    mesh.name=name;
    root.add(mesh);
    return mesh;
  };
  return { scene, anchor, root, create, geometry, material };
}

test('batching keeps each source node, world pose, shadow flags and raycast identity; it is reversible', () => {
  const { scene, anchor, root, create } = specimen();
  const a=create('Tie_tip_C19',.005), b=create('Tie_tip_C19001',.011);
  a.castShadow=b.castShadow=true;
  a.receiveShadow=b.receiveShadow=true;
  a.scale.set(.7,1.3,1.7);
  b.rotation.z=.6;b.scale.set(1.2,.7,1.8);
  const originalChildren = [...root.children];
  scene.updateMatrixWorld(true);
  const initial = [a.matrixWorld.clone(), b.matrixWorld.clone()];
  const ray=new Raycaster(a.getWorldPosition(new Vector3()).add(new Vector3(0,1,0)),new Vector3(0,-1,0));
  const hitOrig=ray.intersectObject(root,true).map(x=>x.object);
  const stats=batchStaticWorldMeshRepeats('cheomseongdae.glb',root);
  assert.deepEqual(stats,{sources:2,batches:1,submissionsSaved:1});
  assert.equal(batchStaticWorldMeshRepeats('cheomseongdae.glb',root),stats);
  const batch = root.children.find(o=>o.isInstancedMesh), pose = new Matrix4();
  assert.equal(batch.geometry,a.geometry);
  assert.equal(batch.material,a.material);
  assert.equal(batch.castShadow,true);
  assert.equal(batch.receiveShadow,true);
  for (let i=0;i<initial.length;i++) {
    batch.getMatrixAt(i,pose);
    matricesClose(pose.premultiply(batch.matrixWorld),initial[i]);
  }
  assert.equal(root.getObjectByName(a.name),a);
  assert.equal(root.getObjectByName(b.name),b);
  assert.deepEqual(ray.intersectObject(root,true).map(x=>x.object),hitOrig);
  assert.equal(a.visible,false);
  assert.equal(b.visible,false);
  anchor.position.y+=.01;
  scene.updateMatrixWorld(true);
  batch.getMatrixAt(1,pose);
  matricesClose(pose.premultiply(batch.matrixWorld),b.matrixWorld);
  restoreStaticWorldMeshRepeats(root);
  assert.deepEqual(root.children,originalChildren);
  assert.equal(a.visible,true);
  assert.equal(b.visible,true);
});

test('excludes disparate cells, named gameplay, visibility, material/state mismatch and unsupported matrices', () => {
  const { root, create, material, geometry } = specimen();
  create('Tie_tip_C11',.008);
  create('Tie_tip_C12',.25);
  create('Tie_tip_C13',.006).visible=false;
  create('Tie_tip_C14',.006).castShadow=true;
  create('Tie_tip_C15',.006).scale.x=-1;
  create('Tie_tip_C16',.006).material=new MeshStandardMaterial({transparent:true});
  create('Tie_tip_C17',.006).material=new MeshStandardMaterial({alphaTest:.4});
  const other=create('Tie_tip_C18',.006);other.geometry=geometry.clone();
  create('Door_collision_anchor',.007);
  const nested=new Group();nested.scale.set(4,.5,1);root.add(nested);
  const shear=create('Tie_tip_C21',.006);shear.rotation.z=1;nested.add(shear);
  const skin=new InstancedMesh(geometry,material,3);skin.name='Tie_tip_C22';root.add(skin);
  assert.equal(batchStaticWorldMeshRepeats('cheomseongdae.glb',root).batches,0);
  assert.equal(root.getObjectByName('Door_collision_anchor').visible,true);
  assert.equal(batchStaticWorldMeshRepeats('draken-mugunghwaho.glb',root).batches,0);
});

test('actual authored GLBs reduce draw submissions without changing bounds, source transforms or triangle counts', async () => {
  const seen=[];
  for (const asset of ['cheomseongdae.glb','hwangnam-sand-storefront.glb','road-streetscape.glb']) {
    const b=await readFile(worldAsset(asset));
    const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
      .parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
    scene.updateMatrixWorld(true);
    if(asset==='road-streetscape.glb')scene.traverse(node=>{
      if(node.isMesh){node.receiveShadow=true;if(/Kit|glyph|signal|plaque/i.test(node.name))node.castShadow=true;}
    });
    const beforeBounds=new Box3().setFromObject(scene);
    const drawableBefore=countDrawables(scene), initial = new Map();
    scene.traverse(node=>initial.set(node,node.matrixWorld.clone()));
    const triangles = ()=>{
      let n=0;
      scene.traverseVisible(o=>{if(o.isMesh)n+=(o.geometry.index?.count??o.geometry.getAttribute('position').count)/3*(o.isInstancedMesh?o.count:1)});
      return n;
    };
    const numTriangles=triangles();
    if(asset==='road-streetscape.glb')
      assert.equal(batchStaticWorldMeshRepeats(asset,scene).batches,0,'road experiment is not active by default');
    const stats=batchStaticWorldMeshRepeats(asset,scene,{experimentalRoad:true}), drawableAfter=countDrawables(scene);
    const afterBounds=new Box3().setFromObject(scene);
    assert.ok(stats.batches>0,asset);
    assert.equal(drawableBefore-drawableAfter,stats.submissionsSaved);
    assert.equal(triangles(),numTriangles);
    assert.ok(beforeBounds.min.distanceTo(afterBounds.min)<1e-6 && beforeBounds.max.distanceTo(afterBounds.max)<1e-6,
      JSON.stringify({asset,beforeBounds,afterBounds}));
    for(const [node,m] of initial) {
      matricesClose(node.matrixWorld,m);
      assert.equal(scene.getObjectById(node.id),node);
    }
    seen.push({asset,drawables:[drawableBefore,drawableAfter],triangles:numTriangles,...stats});
  }
  console.info(JSON.stringify(seen));
});
