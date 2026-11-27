import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Mesh,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {ROCK_COAST_PREFIX,ROCK_COAST_WATER,isLegacySongdaemalPlatform,isRockCoastReady,decorateRockCoast} from '../src/rock-coast.ts';
import {createFlightTerrain} from '../src/flight-terrain.ts';
const asset=n=>readFileSync(new URL('../assets/'+n+'.glb',import.meta.url));
const load=async n=>{
 const b=asset(n),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 scene.updateMatrixWorld(true);return scene;
};
const wetNodes=(group,prefix)=>{
 const out=[];group.traverse(n=>{if(n instanceof Mesh&&n.name.startsWith(prefix))out.push(n);});return out;
};
const at=(mesh,i,v)=>v.fromBufferAttribute(mesh.geometry.attributes.position,mesh.geometry.index.getX(i)).applyMatrix4(mesh.matrixWorld);
const low=new Vector3(0,-1,0);
test('four source rocks, one wet layer, no texture request, exact legacy target names',async()=>{
 const [old,c]=await Promise.all([load('songdaemal-lighthouse-exterior'),load('songdaemal-rock-shore')]);
 assert.equal(isRockCoastReady(c),true);
 const all=wetNodes(c,'');assert.equal(all.length,5);
 assert.ok(all.every(m=>!m.material.map&&m.geometry.index&&m.geometry.attributes.color));
 assert.ok(asset('songdaemal-rock-shore').length<950000);
 assert.equal(wetNodes(old,'').filter(n=>isLegacySongdaemalPlatform(n.name)).length,19);
 assert.ok(wetNodes(old,'').filter(n=>!isLegacySongdaemalPlatform(n.name)).length>10);
 const reject=c.clone();reject.getObjectByName(all[0].name).name='Changed';
 assert.equal(isRockCoastReady(reject),false);
});
test('four independent closed shells stay in the reference bounds; all filled wash triangles are over actual Gampo ocean',async()=>{
 const c=await load('songdaemal-rock-shore'),g=await load('gampo');
 const rocks=wetNodes(c,ROCK_COAST_PREFIX);
 const m=wetNodes(c,'동해')[0],ocean=wetNodes(g,'동해')[0];assert.ok(m.material.name.startsWith(ROCK_COAST_WATER));
 for(const rock of rocks){
  const bounds=new Box3().setFromObject(rock,true);
  assert.ok(bounds.min.x>27.087&&bounds.min.z>2.777&&bounds.max.x<27.167&&bounds.max.z<2.856);
  assert.ok(bounds.max.y>.0004&&bounds.max.y<.009&&bounds.min.y<-.00045);
  const edge=new Map();const v=new Vector3();
  const k=i=>at(rock,i,v).toArray().map(x=>x.toFixed(12)).join('/');
  for(let i=0;i<rock.geometry.index.count;i+=3){
   const p=[k(i),k(i+1),k(i+2)];
   assert.equal(new Set(p).size,3);
   for(let j=0;j<3;j++){
    const kk=[p[j],p[(j+1)%3]].sort().join('|');edge.set(kk,(edge.get(kk)??0)+1);
   }
  }
  assert.ok([...edge.values()].every(x=>x===2),'not closed '+rock.name);
 }
 const ray=new Raycaster(),v=new Vector3(),sum=new Vector3();let count=0;
 for(let i=0;i<m.geometry.index.count;i+=3){
  sum.set(0,0,0);for(let j=0;j<3;j++)sum.add(at(m,i+j,v));sum.multiplyScalar(1/3);
  assert.ok(sum.y>.00015&&sum.y<.00021);
  ray.set(sum,low);assert.ok(ray.intersectObject(ocean,false).length,JSON.stringify(sum.toArray()));
  count++;
 }
 assert.ok(count>1600);
});
test('rock wrap uses shared sea time; wash does not register as terrain',async()=>{
 const c=await load('songdaemal-rock-shore'),r=wetNodes(c,ROCK_COAST_PREFIX)[0];
 const clock={value:6.2},day={value:.2};
 decorateRockCoast(r,clock,day,new WeakSet());
 const shader={uniforms:{},fragmentShader:'#include <common>\n#include <roughnessmap_fragment>',vertexShader:'#include <common>\n#include <begin_vertex>'};
 r.material.onBeforeCompile(shader,{});
 assert.equal(shader.uniforms.rockClock,clock);
 assert.equal(shader.uniforms.rockDay,day);
 assert.match(shader.vertexShader,/vRockWorld/);
 assert.match(shader.fragmentShader,/wetRock/);
 const flight=createFlightTerrain();assert.equal(flight.add(c),true);
 const m=wetNodes(c,'동해')[0],solo=m.clone();
 assert.equal(createFlightTerrain().add(solo),false);
});
