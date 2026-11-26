import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Group,Mesh,PlaneGeometry,MeshStandardMaterial,PerspectiveCamera} from 'three';
import {createEastSea,isEastSeaSurface,shouldAnimateEastSea,EAST_SEA_SWELLS} from '../src/east-sea.ts';

test('only genuine water GLB nodes receive the shader; no second shoreline mesh is created',()=>{
 for(const f of ['gyeongju','gampo']){
  const b=readFileSync(new URL('../assets/'+f+'.glb',import.meta.url));
  const gltf=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
  assert.equal(gltf.nodes.filter(n=>isEastSeaSurface(n.name??'')).length,1);
 }
 const g=new Group(),m=new MeshStandardMaterial(),water=new Mesh(new PlaneGeometry(),m),terrain=new Mesh(new PlaneGeometry(),new MeshStandardMaterial());
 water.name='동해_수평면';terrain.name='감포_방파제';
 const original=water.geometry;
 g.add(water,terrain);
 const sea=createEastSea();sea.install(g);sea.install(g);
 assert.equal(g.children.length,2);
 assert.equal(water.geometry,original);
 assert.match(water.material.customProgramCacheKey(),/east-sea-waves-v3$/);
 assert.doesNotMatch(terrain.material.customProgramCacheKey(),/east-sea/);
});

test('regional cut shader and water waves coexist after material replacement',()=>{
 const sea=createEastSea(),g=new Group(),material=new MeshStandardMaterial(),mesh=new Mesh(new PlaneGeometry(),material);
 mesh.name='동해_수평면';g.add(mesh);sea.install(g);
 const clipped=new MeshStandardMaterial();
 clipped.customProgramCacheKey=()=> 'regional-cut';
 clipped.onBeforeCompile=shader=>{shader.uniforms.cityWindows={value:[]};};
 mesh.material=clipped;sea.install(g);
 assert.equal(clipped.customProgramCacheKey(),'regional-cut|east-sea-waves-v3');
 const shader={uniforms:{},vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <normal_fragment_maps>'};
 clipped.onBeforeCompile(shader,{});
 assert.ok('cityWindows' in shader.uniforms&&'seaClock' in shader.uniforms);
 assert.equal(shader.fragmentShader.match(/swell\(vec2\(/g).length,EAST_SEA_SWELLS.length);
 assert.equal(new Set(EAST_SEA_SWELLS.map(s=>s[3])).size,EAST_SEA_SWELLS.length);
 const cam=new PerspectiveCamera();cam.position.set(0,1,1);cam.lookAt(0,0,0);cam.updateMatrixWorld();
 assert.ok(sea.frame(100,cam,false,false));assert.ok(sea.frame(125,cam,false,false));
 assert.equal(shader.uniforms.seaClock.value,.025);
 assert.equal(sea.frame(5000,cam,true,false),false);
 assert.ok(sea.frame(5100,cam,false,false));assert.equal(shader.uniforms.seaClock.value,.025);
});

test('wave rendering is demand based with frustum, distance, tab and reduced-motion gates',()=>{
 assert.equal(shouldAnimateEastSea(true,true,1,false,false),true);
 for(const args of [[false,true,1,false,false],[true,false,1,false,false],[true,true,7,false,false],[true,true,1,true,false],[true,true,1,false,true]])
  assert.equal(shouldAnimateEastSea(...args),false);
});

test('Blender optical shoreline vertex colours activate only the shallow-water wave variant',()=>{
 const group=new Group();
 const m=new MeshStandardMaterial();m.name='Sea_GampoNature_ShoreDepth';
 const coast=new Mesh(new PlaneGeometry(1,1),m);coast.name='동해_수평면_자연해안_남부';group.add(coast);
 const sea=createEastSea();sea.install(group);
 const shader={vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <normal_fragment_maps>',uniforms:{}};
 m.onBeforeCompile(shader);
 assert.match(m.customProgramCacheKey(),/east-sea-shoal-v4/);
 assert.match(shader.fragmentShader,/vColor\.g/);
 assert.match(shader.fragmentShader,/coastPacket\(event-1\./);
 assert.doesNotMatch(shader.fragmentShader,/sin\(shoal/);
});

test('shore packets stay out of regional ocean shader and use a finite wake on the local optical field',()=>{
 const group=new Group();
 const o=new Mesh(new PlaneGeometry(),new MeshStandardMaterial());o.name='동해_수평면';
 const m=new MeshStandardMaterial();m.name='Sea_GampoNature_ShoreDepth';
 const s=new Mesh(new PlaneGeometry(),m);s.name='동해_수평면_자연해안_남부';
 group.add(o,s);
 const sea=createEastSea();sea.install(group);
 function inject(material){
   const shader={vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <normal_fragment_maps>',uniforms:{}};
   material.onBeforeCompile(shader);return shader.fragmentShader;
 }
 assert.doesNotMatch(inject(o.material),/coastPacket|pulseHash/);
 const source=inject(m);
 assert.match(source,/present=smoothstep.*1\.-smoothstep/);
 assert.match(source,/return motionLod\*waterPixels\*present\*breakup/);
 assert.match(source,/pulseHash\(event\+55\.1\)/);
 assert.match(source,/fwidth\(shore\)/);
});

test('detached rock wash blends out instead of replacing the regional sea with a rectangle',()=>{
 const g=new Group(),mat=new MeshStandardMaterial();mat.name='Sea_Munmu_Shore optical fade';
 const m=new Mesh(new PlaneGeometry(),mat);m.name='동해_·_수심_·_Daewangam_visible_rock_wash';g.add(m);
 createEastSea().install(g);
 const shader={vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <normal_fragment_maps>',uniforms:{}};
 mat.onBeforeCompile(shader);
 assert.equal(mat.transparent,true);
 assert.equal(mat.depthWrite,false);
 assert.match(mat.customProgramCacheKey(),/rock-wash-v2/);
 assert.match(shader.fragmentShader,/diffuseColor\.a\*=smoothstep\(\.015,\.22,shore\)/);
});

test('water decoration preserves a changing base shader capacity key',()=>{
 const g=new Group(),mat=new MeshStandardMaterial();
 let capacity=4;mat.customProgramCacheKey=()=> 'cut/'+capacity;
 const surface=new Mesh(new PlaneGeometry(),mat);surface.name='동해_수평면';g.add(surface);
 createEastSea().install(g);
 assert.equal(mat.customProgramCacheKey(),'cut/4|east-sea-waves-v3');
 capacity=20;
 assert.equal(mat.customProgramCacheKey(),'cut/20|east-sea-waves-v3');
});

test('far ocean skips the six fine wave terms, but reduced motion does not flatten nearby still water',()=>{
 const g=new Group(),m=new MeshStandardMaterial(),seaMesh=new Mesh(new PlaneGeometry(),m);
 seaMesh.name='동해_수평면';g.add(seaMesh);
 const sea=createEastSea();sea.install(g);
 const shader={uniforms:{},vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <normal_fragment_maps>'};
 m.onBeforeCompile(shader);
 assert.match(shader.fragmentShader,/if\(seaFineDetail>0\.5\)\{\s*swell\(vec2/);
 const cam=new PerspectiveCamera();cam.position.set(0,10,10);cam.lookAt(0,0,0);cam.updateMatrixWorld();
 assert.equal(sea.frame(100,cam,false,false),false);
 assert.equal(shader.uniforms.seaFineDetail.value,0);
 cam.position.set(0,1,1);cam.lookAt(0,0,0);cam.updateMatrixWorld();
 assert.equal(sea.frame(200,cam,false,true),false);
 assert.equal(shader.uniforms.seaFineDetail.value,1);
 assert.equal(shader.uniforms.seaClock.value,0);
 seaMesh.visible=false;
 assert.equal(sea.frame(300,cam,false,false),false);
 assert.equal(shader.uniforms.seaFineDetail.value,0);
});
