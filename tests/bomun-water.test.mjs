import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {DoubleSide,PerspectiveCamera,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {BOMUN_WATER_LEGACY,BOMUN_WATER_NAME,BOMUN_HEIGHT_METRES,createBomunWater,verifiedBomunWater} from '../src/bomun-water.ts';
import {createFlightTerrain,sweepFlight} from '../src/flight-terrain.ts';
const file=n=>readFileSync(new URL('../assets/'+n,import.meta.url));
async function load(n){
 const b=file(n);return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')).scene;
}
const fixture=()=>Promise.all([load('gyeongju.glb'),load('bomun-water.glb')]);
function area(g){
 const a=g.attributes.position,ix=g.index;let m2=0;
 for(let i=0;i<ix.count;i+=3){
  const [p,q,r]=[0,1,2].map(j=>ix.getX(i+j));
  m2+=Math.abs((a.getX(q)-a.getX(p))*(a.getZ(r)-a.getZ(p))-(a.getZ(q)-a.getZ(p))*(a.getX(r)-a.getX(p)))*.5e6;
 }return m2;
}
function boundary(g){
 const a=g.attributes.position,ix=g.index,edge=new Map();
 const point=i=>[a.getX(i)*1000,a.getZ(i)*1000];
 for(let i=0;i<ix.count;i+=3){
  const tri=[0,1,2].map(j=>point(ix.getX(i+j)));
  for(let j=0;j<3;j++){
   const p=tri[j],q=tri[(j+1)%3],pk=p.join(','),qk=q.join(',');
   const k=pk<qk?pk+'|'+qk:qk+'|'+pk;
   if(pk===qk)continue;
   const old=edge.get(k);if(old)old.n++;else edge.set(k,{p,q,n:1});
  }
 }
 return [...edge.values()].filter(e=>e.n===1);
}
function d2([x,y],{p:[a,b],q:[c,d]}){
 const dx=c-a,dy=d-b;
 const t=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy)));
 return (x-a-t*dx)**2+(y-b-t*dy)**2;
}
test('original SHA pin and exact outline, visual plane, XY filled area, littoral UV and mesh budget',async()=>{
 assert.equal(createHash('sha256').update(file('gyeongju.glb')).digest('hex'),'b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880');
 const [host,next]=await fixture();
 const {host:h,mesh:m,bounds}=verifiedBomunWater(host,next);
 assert.equal(h.geometry.index.count/3,277);
 assert.equal(m.geometry.index.count/3,25017);
 assert.ok(Math.abs(area(h.geometry)-area(m.geometry))<.03);
 const former=boundary(h.geometry),nextEdges=boundary(m.geometry);
 assert.equal(former.length,279);assert.ok(nextEdges.length>600);
 for(const {p,q} of nextEdges)for(const v of [p,q])assert.ok(former.some(e=>d2(v,e)<.001**2),v.join(','));
 assert.equal(bounds.min.y*1000,BOMUN_HEIGHT_METRES);
 assert.equal(bounds.max.y*1000,BOMUN_HEIGHT_METRES);
 const u=m.geometry.attributes.uv;
 let shore=0,inner=0;for(let i=0;i<u.count;i++){const n=u.getX(i);assert.ok(n>=0&&n<=1);if(n<.0001)shore++;if(n>.9999)inner++;}
 assert.ok(shore>650&&inner>5000);
 assert.ok(file('bomun-water.glb').length<130_000);
});
test('missing, wrong-name, duplicate or moved owner cannot drop fallback; valid swap hides only the named original',async()=>{
 const [root,layer]=await fixture(),original=root.getObjectByName(BOMUN_WATER_LEGACY);
 const runtime=createBomunWater();
 assert.equal(runtime.mount(root,undefined),false);assert.equal(original.visible,true);
 const shape=layer.getObjectByName(BOMUN_WATER_NAME);
 const bad=layer.clone();bad.add(shape.clone());assert.equal(runtime.mount(root,bad),false);assert.equal(bad.visible,false);assert.equal(original.visible,true);
 const moved=layer.clone();moved.position.x=.02;assert.equal(runtime.mount(root,moved),false);assert.equal(original.visible,true);
 const wrong=layer.clone();wrong.getObjectByName(BOMUN_WATER_NAME).name='bad';
 assert.equal(runtime.mount(root,wrong),false);assert.equal(original.visible,true);
 const oldOthers=[];root.traverse(n=>{if(n!==original)oldOthers.push(n);});
 const states=oldOthers.map(n=>n.visible);
 assert.equal(runtime.mount(root,layer),true);assert.equal(original.visible,false);
 assert.deepEqual(oldOthers.map(n=>n.visible),states);
 assert.equal(shape.material.side,DoubleSide);
 assert.equal(shape.material.transparent,true);
 assert.equal(shape.material.forceSinglePass,true);
 assert.equal(shape.material.depthWrite,false);
});
test('lake runs only when visible/near, supports cameras on either side, reduced-motion zeroes clock',async()=>{
 const [r,l]=await fixture(),runtime=createBomunWater();
 assert.equal(runtime.mount(r,l),true);const lake=l.getObjectByName(BOMUN_WATER_NAME);
 const c=new PerspectiveCamera(58,1,.0004,500);
 const see=(pos,target)=>{c.position.set(...pos);c.lookAt(new Vector3(...target));c.updateMatrixWorld();};
 see([5.8,.25,-1.4],[5.9,.195,-1.4]);
 assert.equal(runtime.frame(3000,c,false,false),true);assert.equal(lake.material.uniforms.lakeClock.value,3);
 assert.equal(runtime.frame(4000,c,false,true),false);assert.equal(lake.material.uniforms.lakeClock.value,0);
 assert.equal(runtime.frame(5000,c,true,false),false);
 see([5.8,.193,-1.4],[5.8,.23,-1.391]);assert.equal(runtime.frame(6100,c,false,false),true);
 see([5.8,.4,-1.4],[5.8,.7,-1.39]);assert.equal(runtime.frame(7100,c,false,false),false);
 see([9.9,.9,-1.4],[5.8,.195,-1.4]);assert.equal(runtime.frame(8100,c,false,false),false);
 runtime.light(.17,.89,.77,[.1,.2,.3]);
 assert.equal(lake.material.uniforms.lakeDay.value,.17);assert.equal(lake.material.uniforms.lakeWarm.value,.89);
 assert.ok(Math.abs(lake.material.uniforms.lakeSun.value.length()-1)<1e-12);
});

test('the physically reachable western pocket never weakens the actual DSM flight floor',async()=>{
 const [r,l]=await fixture();
 const terrain=createFlightTerrain();
 assert.equal(terrain.add(r),true);
 assert.equal(terrain.add(l),false);
 const ground=terrain.height(5.038,-1.771);
 assert.ok(ground>.187&&ground<.188);
 const start=new Vector3(5.038,.202,-1.771);
 const end=new Vector3(5.038,.181,-1.771);
 const hit=start.clone();sweepFlight(hit,end.x-start.x,end.y-start.y,end.z-start.z,terrain.height,{peak:terrain.peak,maximum:terrain.maximum});
 assert.ok(hit.y<BOMUN_HEIGHT_METRES/1000);
 assert.ok(Math.abs(hit.y-ground-.0032)<1e-8);
});
