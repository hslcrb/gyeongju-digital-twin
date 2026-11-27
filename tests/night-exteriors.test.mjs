import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {BoxGeometry,Group,Mesh,MeshStandardMaterial,InstancedMesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createNightExteriors,exteriorNightStrength} from '../src/night-exteriors.ts';
test('same solar time gives continuous night weight and exactly zero by day',()=>{
  assert.equal(exteriorNightStrength(12,.7),0);
  assert.equal(exteriorNightStrength(-3.5,.2),0);
  assert.equal(exteriorNightStrength(-13,0),1);
  assert.ok(Math.abs(exteriorNightStrength(-40,1)-.66)<1e-7);
  for(let v=-3.5;v>=-13;v-=.25)assert.ok(exteriorNightStrength(v,0)<=exteriorNightStrength(v-.25,0));
  assert.equal(exteriorNightStrength(NaN,1),0);
});
function make(name,m=new MeshStandardMaterial(),instance=false){
 const o=instance?new InstancedMesh(new BoxGeometry(),m,4):new Mesh(new BoxGeometry(),m);
 o.name=name;return o;
}
function compile(material){
 const shader={uniforms:{},fragmentShader:'#include <common>\n#include <lights_fragment_end>',vertexShader:'#include <common>'};
 material.onBeforeCompile(shader,{});
 return shader;
}
test('opaque shared shell gets directional fill, keeps exact live cut and other shader',()=>{
 const facade=new MeshStandardMaterial();
 facade.name='Render Plaster';
 facade.onBeforeCompile=s=>{s.uniforms.windows={value:4};};
 let capacity=4;facade.customProgramCacheKey=()=> 'cut/'+capacity;facade.userData.cityCutWindows=[];
 const root=new Group();
 const wall=make('Main Opaque Wall',facade,true);
 const terrain=make('Terrain_Surround',facade);
 root.add(wall,terrain);
 const night=createNightExteriors();assert.equal(night.install('gyeongju-museum-exterior.glb',root),1);
 assert.equal(wall.material,facade,'day keeps the exact original GPU material');
 assert.equal(terrain.material,facade);
 assert.equal(night.install('gyeongju-museum-exterior.glb',root),0);
 night.update(-14,0);
 assert.notEqual(wall.material,facade);assert.equal(terrain.material,facade);
 const shader=compile(wall.material);assert.equal(shader.uniforms.exteriorNightWeight.value,1);
 assert.equal(shader.uniforms.windows.value,4,'existing callback composes');
 assert.match(shader.fragmentShader,/if\(exteriorNightWeight>0\./);
 assert.match(shader.fragmentShader,/reflectedLight\.indirectDiffuse \+= diffuseColor/);
 assert.doesNotMatch(shader.fragmentShader,/totalEmissiveRadiance/);
 assert.match(wall.material.customProgramCacheKey(),/^cut\/4\|gyeongju-exterior-night-v1$/);
 facade.userData.cityCutWindows=[[0,0,1,1]];
 assert.equal(wall.material.userData.cityCutWindows,facade.userData.cityCutWindows,'live cut metadata shared');
 capacity=20;assert.match(wall.material.customProgramCacheKey(),/^cut\/20/);
 night.update(-14,0);assert.equal(shader.uniforms.exteriorNightWeight.value,1);
 night.update(5,.7);assert.equal(shader.uniforms.exteriorNightWeight.value,0);
 assert.equal(wall.material,facade,'sunrise restores exact material, not a uniform-only approximation');
});
test('existing warm fixtures, emissive authored faces, glazing, lighting validation and marking props are untouched',()=>{
 const root=new Group();
 const glowing=new MeshStandardMaterial({emissive:0xffff7b});glowing.name='anonymous fixture authored from GLB';
 const entries=[
  make('Warm Bulb'),make('Opaque Roof Light',glowing),make('Facade Exterior Glass'),
  make('Grass_EntranceStrip'),make('성문_조명'),make('Street_Sign_001'),
  make('Facade glass',new MeshStandardMaterial({transparent:true,opacity:.8})),
 ];
 for(const o of entries)root.add(o);
 const before=entries.map(o=>o.material);
 assert.equal(createNightExteriors().install('sesame-exterior.glb',root),0);
 assert.deepEqual(entries.map(o=>o.material),before);
});
async function parse(file){
 const b=readFileSync(new URL('../assets/'+file,import.meta.url));return(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
 .parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')).scene;
}
test('true city, mountain temple and local business GLBs engage exterior fill without altering their authored emissive materials',async()=>{
 for(const name of ['gyeongju.glb','city-detail.glb','gampo.glb','bulguksa.glb','gyeongju-museum-exterior.glb','gyeongju-birdpark-exterior-city.glb','gyeongju-central-market-city.glb','gyeongju-sipwonppang-frontage.glb','hwangridan-streetfronts.glb']){
  const scene=await parse(name),system=createNightExteriors(),original=[];
  scene.traverse(o=>{if(o.isMesh&&!Array.isArray(o.material)&&o.material.emissive&&(o.material.emissive.r>1e-6||o.material.emissive.g>1e-6||o.material.emissive.b>1e-6))original.push([o,o.material]);});
  system.update(-14,.1);
  const added=system.install(name,scene);
  assert.ok(added>0,name+' exterior count '+added);
  for(const [o,material] of original)assert.equal(o.material,material,name+' retains '+material.name);
 }
});
