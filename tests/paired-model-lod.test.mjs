import {test} from 'node:test';
import assert from 'node:assert/strict';
import {BoxGeometry,Group,Matrix4,Mesh,MeshStandardMaterial,PerspectiveCamera,Vector3} from 'three';
import {loadSource} from './load-source.mjs';
const {createPairedModelLod}=await loadSource('../src/paired-model-lod.ts');
test('independent trunks and undergrowth share the same camera transition without disappearing at the boundary',()=>{
 const group=new Group();
 const near=new Mesh(),far=new Mesh(),missingNear=new Mesh();
 near.name='TestNear_tree';far.name='TestFar_tree';missingNear.name='TestFar_tuft';
 group.add(near,far,missingNear);
 const lod=createPairedModelLod(/^Test(Near|Far)_(.*)$/,k=>({
  near:k==='tuft'? .02:.05,variation:1,band:.005,far:k==='tuft'? .10:.60,
 }));
 const camera=new PerspectiveCamera();lod.install(group);
 assert.deepEqual(lod.update(camera),[1,1]);assert.ok(near.visible&&!far.visible&&missingNear.visible);
 assert.equal(lod.update(camera),undefined);
 camera.position.x=.051;assert.deepEqual(lod.update(camera),[1,2]);assert.ok(near.visible&&far.visible);
 camera.position.x=.07;assert.deepEqual(lod.update(camera),[0,2]);assert.ok(!near.visible&&far.visible);
 camera.position.x=.2;assert.deepEqual(lod.update(camera),[0,1]);assert.ok(far.visible&&!missingNear.visible);
 camera.position.x=1;assert.deepEqual(lod.update(camera),[0,0]);assert.ok(!near.visible&&!far.visible);
});


test('identical local singles share draws without pooling fades, transforms, or shadow states',()=>{
 const root=new Group(),geometry=new BoxGeometry(.002,.006,.002),material=new MeshStandardMaterial();
 geometry.clearGroups();root.position.set(23,.11,-4);
 const parts=[];
 for(const [i,x] of [0,.004,.008,.014].entries()){
  const near=new Mesh(geometry,material),far=new Mesh(geometry,material);
  for(const [level,mesh] of [['Near',near],['Far',far]]){
   mesh.name='Test'+level+'_single_'+i;mesh.position.x=x;
   mesh.castShadow=i===3;
   root.add(mesh);parts.push(mesh);
  }
 }
 const lod=createPairedModelLod(/^Test(Near|Far)_(.*)$/,()=>({
  near:.05,variation:1,band:.01,far:.8,
 }));
 const camera=new PerspectiveCamera(75,1,.0001,35);
 camera.position.copy(root.position).add(new Vector3(.052,0,0));camera.lookAt(root.position);
 lod.install(root);assert.deepEqual(lod.update(camera),[4,3]);
 const batches=root.children.filter(o=>o.isInstancedMesh);
 assert.equal(batches.length,2);
 assert.deepEqual(batches.map(b=>b.count),[3,3]);
 assert.ok(parts[6].visible&&!parts[7].visible);
 assert.ok(parts.slice(0,6).every(x=>!x.visible));
 const n=batches.find(b=>b.name.includes('Near'));
 const attr=n.geometry.getAttribute('pairedParameters');
 assert.notEqual(attr.getX(0),attr.getX(1));
 const matrix=new Matrix4();
 for(let i=0;i<3;i++){
  n.getMatrixAt(i,matrix);matrix.premultiply(n.matrixWorld);
  assert.ok(new Vector3().setFromMatrixPosition(matrix).distanceTo(parts[i*2].getWorldPosition(new Vector3()))<1e-7);
 }
 const previous=attr.version;assert.equal(lod.update(camera),undefined);assert.equal(attr.version,previous);
 camera.position.x+=.1;
 assert.deepEqual(lod.update(camera),[0,4]);
 assert.equal(n.count,0);assert.ok(!n.visible);
 assert.ok(batches.find(b=>b!==n).visible);
 camera.position.x+=2;
 assert.deepEqual(lod.update(camera),[0,0]);assert.ok(batches.every(b=>!b.visible));
});

test('skip styled hooks, negative scale and separate distant spatial cells',()=>{
 const root=new Group(),geometry=new BoxGeometry(.01,.01,.01),material=new MeshStandardMaterial();
 geometry.clearGroups();
 for(const [i,x] of [.01,.011,.012,.2,.014].entries()){
  const m=new Mesh(geometry,i===4?new MeshStandardMaterial():material);
  m.name='TestNear_single_'+i;m.position.x=x;if(i===2)m.scale.x=-1;
  if(i===4)m.material.onBeforeCompile=()=>{};
  root.add(m);
 }
 const lod=createPairedModelLod(/^Test(Near|Far)_(.*)$/,()=>({near:.05,variation:1,band:.01,far:.8}));
 const camera=new PerspectiveCamera(75,1,.0001,35);camera.position.z=.04;camera.lookAt(.02,0,0);
 lod.install(root);assert.deepEqual(lod.update(camera),[5,0]);
 const b=root.children.filter(o=>o.isInstancedMesh);
 assert.equal(b.length,1);assert.equal(b[0].count,2);
 assert.ok(root.children[2].visible&&root.children[3].visible&&root.children[4].visible);
});


test('a stationary turn updates visibility without adding out-of-frame triangles',()=>{
 const root=new Group(),geometry=new BoxGeometry(.002,.006,.002),material=new MeshStandardMaterial();
 geometry.clearGroups();
 for(const [i,x] of [.004,.01,.05].entries()){
  const m=new Mesh(geometry,material);m.name='TestNear_single_'+i;m.position.x=x;root.add(m);
 }
 const camera=new PerspectiveCamera(34,1,.0001,1);camera.position.set(.007,0,.035);camera.lookAt(.007,0,0);
 const lod=createPairedModelLod(/^Test(Near|Far)_(.*)$/,()=>({near:.2,variation:1,band:.01,far:.8}));
 lod.install(root);assert.deepEqual(lod.update(camera),[3,0]);
 const batch=root.children.find(o=>o.isInstancedMesh);
 assert.equal(batch.count,2);
 camera.lookAt(.05,0,0);
 assert.deepEqual(lod.update(camera),[3,0]);assert.equal(batch.count,0);
 assert.ok(root.children[2].visible);
 camera.lookAt(.007,0,0);
 assert.deepEqual(lod.update(camera),[3,0]);assert.equal(batch.count,2);
});
