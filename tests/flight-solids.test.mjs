import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {BoxGeometry,BufferGeometry,Float32BufferAttribute,Group,Mesh,MeshStandardMaterial,Triangle,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createFlightSolids,flightBodyRadius,isFlightSolid} from '../src/flight-solids.ts';
import {createFlightTerrain,sweepFlight,flightClearance} from '../src/flight-terrain.ts';
const v=(x,y,z)=>new Vector3(x,y,z);
const box=(name,w,h,d,x,y,z)=>{
  const o=new Mesh(new BoxGeometry(w,h,d),new MeshStandardMaterial());o.name=name;o.position.set(x,y,z);return o;
};
const meshTri=(name,xyz)=>{
  const o=new Mesh(new BufferGeometry(),new MeshStandardMaterial());
  o.name=name;o.geometry.setAttribute('position',new Float32BufferAttribute(xyz,3));return o;
};

test('a fast step cannot tunnel through a 20cm wall; air over its roof stays free',()=>{
 const wall=box('Regional_Building_Wall',.0002,.012,.020,.013,.006,-.003);
 const index=createFlightSolids();assert.ok(index.add(wall));assert.equal(index.add(wall),false);
 const p=v(-.042,.006,-.003),d=v(.100,0,0),now=index.stop(p,d);
 assert.ok(now>.54&&now<.546,now);
 const eye=p.clone().addScaledVector(d,now);assert.ok(eye.x<.013-.0001-flightBodyRadius);
 assert.equal(index.stop(v(-.042,.016,-.003),d),1);
 assert.equal(index.stop(eye,v(-.020,0,0)),1,'can reverse away after the hit');
 assert.equal(index.stop(v(-.042,.006,-.05),d),1,'no broad infinite wall');
});
test('a vertical descent meets the real roof, and an elevated bridge leaves a navigable lower corridor',()=>{
 const root=new Group(),roof=box('Pavilion Roof',.022,.001,.022,0,.012,0);
 const deck=box('DeckEdge_Bridge_Asphalt_-1_0',.012,.0005,.018,.055,.009,0);
 root.add(roof,deck);const index=createFlightSolids();index.add(root);
 const eye=v(0,.025,0);let stop=index.stop(eye,v(0,-.035,0));
 assert.ok(stop>.33&&stop<.35,stop);sweepFlight(eye,0,-.035,0,()=>0,{stop:index.stop});
 assert.ok(eye.y>.01308&&eye.y<.01316,eye.y);
 assert.equal(index.stop(v(.03,.004,0),v(.062,0,0)),1);
 assert.ok(index.stop(v(.03,.009,0),v(.062,0,0))<1);
});
test('edge and corner contacts include camera body radius; diagonal geometries and negative coordinates work',()=>{
 const index=createFlightSolids(),group=new Group();
 group.position.set(-.065,.005,-.020);group.rotation.y=Math.PI/6;
 group.add(meshTri('Thin masonry wall',[0,0,0, 0,.010,0, 0,0,.010]));
 index.add(group);
 const wall=group.children[0],corner=wall.localToWorld(v(0,.010,0));
 const horizontal=v(.8660254,0,-.5);
 const start=corner.clone().addScaledVector(horizontal,-.010).add(v(0,.00035,0));
 const delta=horizontal.clone().multiplyScalar(.019);
 const hit=index.stop(start,delta);
 assert.ok(hit>.49&&hit<.53,hit);
 assert.equal(index.stop(start.clone().add(v(0,.001,0)),delta),1);
});
test('hidden layers, clipped city proxies, and live Meshopt owner index variants never create invisible walls',()=>{
 const geo=new BufferGeometry().setAttribute('position',new Float32BufferAttribute([
  0,0,-.01, 0,.01,-.01, 0,0,.01,
  .08,0,-.01, .08,.01,-.01, .08,0,.01
 ],3));
 const index=createFlightSolids(),group=new Group();
 const wall=new Mesh(geo,new MeshStandardMaterial());wall.name='Mapped building facade';
 geo.setIndex([0,1,2,3,4,5]);group.add(wall);index.add(group);
 const p=v(-.04,.003,0),d=v(.060,0,0);
 assert.ok(index.stop(p,d)<1);
 group.visible=false;assert.equal(index.stop(p,d),1);group.visible=true;
 wall.material.userData.cityCutWindows=[[-.001,-.01,.001,.01]];
 assert.equal(index.stop(p,d),1);wall.material.userData.cityCutWindows=[];
 geo.setIndex([3,4,5]);assert.equal(index.stop(p,d),1,'removed proxy triangle cannot collide');
 assert.ok(index.stop(v(.068,.003,0),v(.022,0,0))<1,'unmasked neighbor remains solid');
 geo.setIndex([0,1,2,3,4,5]);assert.ok(index.stop(p,d)<1,'restored fallback remains solid');
});
test('DSM exact segment catches a ridge narrower than the old stepping distance',()=>{
 const t=createFlightTerrain();
 t.add(meshTri('Copernicus DSM',[-1,0,-1,1,0,-1,-1,0,1]));
 t.add(meshTri('Terrain_Bulguksa', [.0014,0,-.001,.0018,.025,0,.0014,0,.001]));
 assert.equal(t.height(0,-.0001),0);
 assert.equal(t.height(.004,-.0001),0);
 assert.ok(t.peak(0,-.0001,.004,-.0001)>.020);
 const eye=v(0,.004,-.0001);
 sweepFlight(eye,.004,0,0,t.height,{peak:t.peak});
 assert.ok(eye.y>.020+flightClearance,eye.y);
});
async function parse(file){
 const b=readFileSync(new URL('../assets/'+file,import.meta.url));return(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
 .parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')).scene;
}
test('actual GLB shells from mapped Gampo, city-detail and Bulguksa collide against their emitted faces',async()=>{
 const lookups=[
  ['gampo.glb',/^감포_건물.*벽체/],
  ['city-detail.glb',/^building-facades/],
  ['bulguksa.glb',/^Anyangmun_door_and_wall_panels$/],
  ['gyeongju-birdpark-exterior-city.glb',/roof/i],
 ];
 for(const [file,names] of lookups){
  const scene=await parse(file),index=createFlightSolids();index.add(scene);
  let mesh;
  scene.traverse(o=>{if(!mesh&&o.isMesh&&names.test(o.name))mesh=o;});
  assert.ok(mesh&&isFlightSolid(mesh),file);
  const geo=mesh.geometry,attr=geo.getAttribute('position'),i=geo.index;
  const a=v(),b=v(),c=v();
  let success=false;
  for(let x=0;x<Math.min(i?.count??attr.count,330);x+=3){
   for(const [g,j] of [[a,0],[b,1],[c,2]])g.fromBufferAttribute(attr,i?.getX(x+j)??x+j).applyMatrix4(mesh.matrixWorld);
   const tri=new Triangle(a,b,c);
   if(tri.getArea()<1e-7)continue;
   const center=tri.getMidpoint(v()),normal=tri.getNormal(v());
   if(index.stop(center.clone().addScaledVector(normal,.005),normal.multiplyScalar(-.010))<1){success=true;break;}
  }
  assert.ok(index.trace.obstacle.length>0);
  assert.ok(success,file+' exact rendered shell interception');
  assert.ok(index.trace.meshes<180,'grid restricted broadphase');assert.ok(index.trace.triangles<10000,'query triangle budget');
 }
});

test('flight far above the highest ground still checks structure with one swept query',()=>{
 const eye=v(0,2,0);let n=0;
 sweepFlight(eye,.48,0,0,()=>0,{maximum:()=>1,peak(){throw Error('should not scan terrain above its entire maximum');},stop(start,delta){
   n++;assert.equal(start.y,2);assert.equal(delta.x,.48);return 1;
 }});
 assert.equal(n,1);assert.equal(eye.x,.48);
});
