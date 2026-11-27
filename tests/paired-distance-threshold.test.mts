import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Group,Mesh,MeshStandardMaterial,BoxGeometry,PerspectiveCamera,Vector3,InstancedMesh} from 'three';
import {createPairedModelLod} from '../src/paired-model-lod.ts';
const profile=()=>({near:.048,variation:14,band:.006,far:.20});
const regex=/^Tree(Near|Far)_(.*)$/;
const material=new MeshStandardMaterial(),g=new BoxGeometry(.008,.008,.008);g.clearGroups();
function make(n=24){
 const root=new Group();
 for(let i=0;i<n;i++)for(const k of ['Near','Far']){
  const m=new Mesh(g,material);m.name='Tree'+k+'_single_'+i;
  m.position.set((i%6)*.007,0,Math.floor(i/6)*.007);root.add(m);
 }
 return root;
}
function camera(){
 const c=new PerspectiveCamera(28,1,.0004,20);c.position.set(.021,.01,.055);c.lookAt(.012,0,0);return c;
}
test('rotation at same location skips tile distances but restores individual instances as frustum changes',()=>{
 const scene=make(),c=camera(),m=createPairedModelLod(regex,profile);m.install(scene);
 m.update(c);
 const countScene=()=>scene.children.filter((o):o is InstancedMesh=>o instanceof InstancedMesh&&o.name.startsWith('PairedDrawBatch')&&o.visible).map(o=>o.count);
 assert.ok(countScene().length);
 let called=0;const old=Vector3.prototype.distanceToSquared;
 Vector3.prototype.distanceToSquared=function(v:Vector3){called++;return old.call(this,v)};
 try{
  c.lookAt(.07,0,.22);m.update(c);
  assert.equal(called,0);
  assert.ok(scene.children.some(o=>/^Tree(?:Near|Far)/.test(o.name)&&o.visible),'individual fallback reappears with no distance pass');
  c.position.x+=.002;m.update(c);
  assert.ok(called>=24);
 }finally{Vector3.prototype.distanceToSquared=old;}
});

test('near-only, overlap, far-only, and distance cutoff preserve the original order',()=>{
 const scene=new Group(),c=new PerspectiveCamera(),m=createPairedModelLod(regex,()=>({near:.050,variation:1,band:.005,far:.100}));
 for(const k of ['Near','Far']){const t=new Mesh(g,material);t.name='Tree'+k+'_sample';scene.add(t);}
 m.install(scene);
 for(const [distance,visible] of [[.040,[1,0]],[.050,[1,1]],[.062,[0,1]],[.091,[0,1]],[.110,[0,0]]] as const){
  c.position.set(0,0,distance);
  assert.deepEqual(m.update(c),visible);
  assert.deepEqual(scene.children.map(o=>Number(o.visible)),visible);
 }
});
