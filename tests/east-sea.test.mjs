import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Group,Mesh,PlaneGeometry,MeshStandardMaterial,PerspectiveCamera} from 'three';
import {createEastSea,isEastSeaSurface,shouldAnimateEastSea,EAST_SEA_SWELLS,refineHarborWater,MAX_HARBOR_AMP_METRES} from '../src/east-sea.ts';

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
 assert.match(water.material.customProgramCacheKey(),/east-sea-waves-v4$/);
 assert.doesNotMatch(terrain.material.customProgramCacheKey(),/east-sea/);
});

test('regional cut shader and water waves coexist after material replacement',()=>{
 const sea=createEastSea(),g=new Group(),material=new MeshStandardMaterial(),mesh=new Mesh(new PlaneGeometry(),material);
 mesh.name='동해_수평면';g.add(mesh);sea.install(g);
 const clipped=new MeshStandardMaterial();
 clipped.customProgramCacheKey=()=> 'regional-cut';
 clipped.onBeforeCompile=shader=>{shader.uniforms.cityWindows={value:[]};};
 mesh.material=clipped;sea.install(g);
 assert.equal(clipped.customProgramCacheKey(),'regional-cut|east-sea-waves-v4');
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
 assert.match(m.customProgramCacheKey(),/east-sea-shoal-v5/);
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
 assert.match(mat.customProgramCacheKey(),/rock-wash-v3/);
 assert.match(shader.fragmentShader,/diffuseColor\.a\*=smoothstep\(\.015,\.22,shore\)/);
});

test('water decoration preserves a changing base shader capacity key',()=>{
 const g=new Group(),mat=new MeshStandardMaterial();
 let capacity=4;mat.customProgramCacheKey=()=> 'cut/'+capacity;
 const surface=new Mesh(new PlaneGeometry(),mat);surface.name='동해_수평면';g.add(surface);
 createEastSea().install(g);
 assert.equal(mat.customProgramCacheKey(),'cut/4|east-sea-waves-v4');
 capacity=20;
 assert.equal(mat.customProgramCacheKey(),'cut/20|east-sea-waves-v4');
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

test('Gampo keeps its mapped coastline and supplies bounded GPU swell vertices on the existing mesh',async()=>{
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const src=readFileSync(new URL('../assets/gampo.glb',import.meta.url));
 const loaded=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(src.buffer.slice(src.byteOffset,src.byteOffset+src.byteLength),'');
 let water;loaded.scene.traverse(o=>{if(o.isMesh&&isEastSeaSurface(o.name))water=o;});
 assert.ok(water);
 const original=water.geometry,oldCount=original.getAttribute('position').count;
 assert.equal(oldCount,174);
 const box=new Group();box.add(water);
 const sea=createEastSea();sea.install(box);
 const refined=water.geometry;
 assert.notEqual(refined,original);sea.install(box);assert.equal(water.geometry,refined);
 assert.equal(box.children.length,1);
 const xyz=refined.getAttribute('position'),edge=refined.getAttribute('harborWaterBorder');
 assert.equal(xyz.count,edge.count);
 assert.ok(xyz.count>9500&&xyz.count<28500,xyz.count);
 assert.ok(refined.getAttribute('color'));
 const metrics=g=>{
  const p=g.getAttribute('position'),indices=g.index;
  let area=0,longest=0;
  for(let i=0;i<indices.count;i+=3){
   const [a,b,c]=[0,1,2].map(k=>indices.getX(i+k));
   const ux=p.getX(b)-p.getX(a),uz=p.getZ(b)-p.getZ(a);
   const vx=p.getX(c)-p.getX(a),vz=p.getZ(c)-p.getZ(a);
   area+=Math.abs(ux*vz-vx*uz)*.5;
   longest=Math.max(longest,Math.hypot(ux,uz),Math.hypot(vx,vz),Math.hypot(ux-vx,uz-vz));
  }
  return {area,longest};
 };
 const coarse=metrics(original),fine=metrics(refined);
 assert.ok(Math.abs(fine.area-coarse.area)<.0002,[coarse.area,fine.area]);
 assert.ok(fine.longest<.023004,fine.longest);
 for(let i=0;i<oldCount;i++)for(const key of ['position','color']){
   const before=original.getAttribute(key),after=refined.getAttribute(key);
   for(let k=0;k<before.itemSize;k++)assert.ok(Math.abs(before.getComponent(i,k)-after.getComponent(i,k))<1e-6);
 }
 assert.ok(edge.array.filter(x=>x<.001).length>300);
 assert.ok(edge.array.filter(x=>x>50).length>3000);
 assert.equal(refineHarborWater(original,.002,300),undefined,'bounded private failure must keep the authored underside');
 const shader={uniforms:{},vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <normal_fragment_maps>\n#include <lights_fragment_end>'};
 water.material.onBeforeCompile(shader,{});
 assert.match(shader.vertexShader,/transformed\.y\+=vSeaGeometry/);
 assert.match(shader.vertexShader,/smoothstep\(5\.,51\.,harborWaterBorder\)/);
 assert.match(shader.vertexShader,/vec2\(-\.82,\.57\)/);
 assert.match(shader.vertexShader,/vec2\(-\.52,-\.854\)/);
 assert.match(shader.fragmentShader,/reflectedLight\.directSpecular \*= \.24/);
 assert.ok(MAX_HARBOR_AMP_METRES>1&&MAX_HARBOR_AMP_METRES<1.2);
});

test('natural coast drives existing grid heights from optical colors, not a second shore rectangle',()=>{
 const g=new Group(),mat=new MeshStandardMaterial();
 mat.name='Sea_GampoNature_ShoreDepth';
 const plane=new Mesh(new PlaneGeometry(),mat);plane.name='동해_수평면_자연해안_남부';g.add(plane);
 const source={uniforms:{},vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <normal_fragment_maps>'};
 createEastSea().install(g);mat.onBeforeCompile(source);
 assert.match(source.vertexShader,/optical=clamp\(\(vColor\.g-/);
 assert.match(source.vertexShader,/1\.-smoothstep\(\.79,\.99,optical\)/);
 assert.match(source.vertexShader,/transformed\.y\+=/);
 assert.match(source.vertexShader,/liftedBreaker\(breakerEvent-1/);
 assert.doesNotMatch(source.vertexShader,/harborWaterBorder/);
});
