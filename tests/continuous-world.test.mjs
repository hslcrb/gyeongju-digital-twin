import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Group,Mesh,BoxGeometry,MeshStandardMaterial,Vector3} from 'three';
import {loadSource} from './load-source.mjs';
const {createContinuousWorld,presentationFor,applyWorldComposition,makeTerrainJoin}=await loadSource('../src/continuous-world.ts');
const layer=(asset, priority=0)=>({asset,revision:'rev',priority});
const groupWith=(...names)=>{
  const g=new Group();const m=new MeshStandardMaterial();
  for(const name of names){const n=new Mesh(new BoxGeometry(),m);n.name=name;g.add(n);}
  return g;
};
test('all mounted details remain in one world through camera selection and retries',async()=>{
  const attempts={};const root=new Group();
  let failure;
  const world=createContinuousWorld(root,async spec=>{
    attempts[spec.asset]=(attempts[spec.asset]??0)+1;
    if(spec.asset==='c'&&attempts.c===1)throw Error('expired');
    const model=new Group();model.position.set(Number(spec.priority),7,-3);return model;
  },(spec,model,error)=>{if(error)failure=error});
  const a=layer('a',1),b=layer('b',2),c=layer('c',3);
  await Promise.all([world.ensure(a),world.ensure(a),world.ensure(b),world.ensure(c)]);
  assert.equal(failure.message,'expired');assert.equal(root.children.length,2);
  assert.equal(world.get(a).position.x,1);assert.equal(world.get(b).position.x,2);
  await world.ensure(c);await world.ensure(a);
  assert.deepEqual(attempts,{a:1,b:1,c:2});assert.equal(root.children.length,3);
  assert.ok(root.children.every(o=>o.visible&&o.parent===root));
});
test('regional and detailed ground survive, with local cuts and only duplicate landmark meshes hidden',()=>{
  const base=groupWith('terrain','motorway','첨성대_하부_사각_받침','월정교_하부','경주역_지붕_개념');
  const tabs=new Map([['gyeongju.glb',base]]);
  applyWorldComposition(tabs);
  assert.ok(base.children.every(x=>x.visible));
  const city=groupWith('terrainland','building-facadesfacade_grey','streetsasphalt');
  tabs.set('city-detail.glb',city);tabs.set('cheomseongdae.glb',groupWith('detail'));tabs.set('gampo.glb',groupWith('detail'));tabs.set('hwangnamgwan.glb',groupWith('detail')); 
  applyWorldComposition(tabs);
  assert.equal(base.children[0].visible,true); assert.equal(base.children[1].visible,true);
  assert.equal(base.children[2].visible,false);assert.equal(base.children[3].visible,true);assert.equal(base.children[4].visible,true);
  assert.equal(base.children[0].material.userData.cityCutWindows.length,2);
  assert.equal(city.children[0].material.userData.cityCutWindows.length,0);
  assert.equal(city.children[1].material.userData.cityCutWindows.length,1);
  assert.equal(city.children[2].material.userData.cityCutWindows.length,0);
  const schema={vertexShader:'#include <common>\n#include <worldpos_vertex>',fragmentShader:'#include <common>\n#include <clipping_planes_fragment>',uniforms:{}};
  base.children[0].material.onBeforeCompile(schema);
  assert.match(schema.fragmentShader,/discard/);
  assert.equal(schema.uniforms.cityWindows.value.length,8);
  assert.deepEqual(base.children[4].material.userData.cityCutWindows,[]);
});
test('camera framing neither switches worlds nor cuts off the distant city',()=>{
  const vector=new Vector3(0,0,0);
  const s=presentationFor({center:vector,radius:.07,direction:[-.2,.16,1]},42,.55);
  assert.ok(s.distance>.07);assert.ok(s.far>=150);assert.ok(s.near<.001);
});
test('local elevation join is an upward-facing mesh with a closed ground patch',()=>{
  const patch=makeTerrainJoin({rect:[.6,.2,.7,.4],nx:1,nz:1,heights:[.09,.09,.08,.08],color:'#859a75'});
  assert.equal(patch.geometry.index.count,6);
  assert.ok(patch.geometry.getAttribute('normal').getY(0)>.9);
});
test('a missing road tile retains the legacy roads; the full network is activated together',()=>{
  const base=groupWith('primary','rail','경주역_지붕_개념');
  const tabs=new Map([['gyeongju.glb',base]]);
  for(const id of ['northwest','northeast','southwest','southeast']){
    tabs.set('road-network-'+id+'.glb',groupWith('Surface'));
  }
  applyWorldComposition(tabs);
  assert.ok(base.children.every(o=>o.visible));
  assert.equal(tabs.get('road-network-northwest.glb').visible,false);
  tabs.set('road-network-central.glb',groupWith('Surface'));
  applyWorldComposition(tabs);
  assert.equal(base.children[0].visible,false);
  assert.equal(base.children[1].visible,true);
  assert.equal(tabs.get('road-network-northwest.glb').visible,true);
});
