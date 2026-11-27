import {glbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import {Mesh, type Object3DEventMap, Object3D} from 'three';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Raycaster,Box3} from 'three';

const read=(f:string)=>readFile(new URL('../'+f,import.meta.url));
test('source identifies the actual current pond perimeter, two mapped islands and three pavilion outlines',async()=>{
 const layout=parseFixture<typeof import('../data/donggung-wolji-layout.odbl.json')>((await read('data/donggung-wolji-layout.odbl.json')).toString('utf8'));
 assert.equal(layout.relationOsmId,10997588);
 assert.deepEqual(layout.innerOsmIds,[791968769,915306216]);
 assert.deepEqual(layout.pavilions.map(v=>v.osmId),[477417219,477417218,477417217]);
 assert.ok(layout.visibleWaterM2>12800&&layout.visibleWaterM2<13200);
 assert.ok(layout.paths.length>=5);
});
test('actual GLB contains independent pond and three mesh pavilions; water does not cover island holes',async()=>{
 const b=await read('assets/donggung-wolji.glb');
 const json=glbFixture(b);
 assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(!json.images?.length&&json.buffers.every(v=>!v.uri));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateWorldMatrix(true,true);
 const mesh=scene.getObjectByName('Wolji_Pond_OSM10997588');
 assert.ok((mesh instanceof Mesh));
 const ray=(x:number,y:number,obj:Object3D|undefined)=>{assert.ok(obj);return new Raycaster(new Vector3(x/1000,1,-y/1000),new Vector3(0,-1,0)).intersectObject(obj,true);};
 assert.ok(ray(1440,338,mesh).length>=1);
 assert.equal(ray(1387,381,mesh).length,0);
 assert.equal(ray(1454,296,mesh).length,0);
 assert.ok(ray(1387,381,scene.getObjectByName('Wolji_Island_1')).length>=1);
 assert.ok(ray(1454,296,scene.getObjectByName('Wolji_Island_2')).length>=1);
 for(const place of ['North','Middle','South']){
  for(const k of ['StonePlinth','Timber','Dancheong','HippedRoof','CeramicCourses'])assert.ok(scene.getObjectByName('Wolji_'+place+'_'+k));
 }
 const bounds=new Box3().setFromObject(scene);
 assert.ok(Math.abs(bounds.min.x-1.225)<.0001&&Math.abs(bounds.max.x-1.556)<.0001);
 assert.ok(Math.abs(bounds.min.z+.455)<.0001&&Math.abs(bounds.max.z+.162)<.0001);
});

test('local terrain colour feathers into the existing DSM instead of a rectangular paint edge',async()=>{
 const b=await read('assets/donggung-wolji.glb');
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 const terrain=scene.getObjectByName('Wolji_Terrain_PhysicalInset');assert.ok(terrain instanceof Mesh);const geom=terrain.geometry;
 const p=geom.getAttribute('position'),c=geom.getAttribute('color');
 assert.ok(c&&c.count===p.count);
 let edge=0,inner=0;
 for(let i=0;i<p.count;i++){
   const d=Math.min(p.getX(i)-1.225,1.556-p.getX(i),p.getZ(i)+.455,-.162-p.getZ(i));
   if(d<.00005){assert.ok(Math.abs(c.getX(i)-.29)<.006&&Math.abs(c.getZ(i)-.22)<.006);edge++;}
   if(d>.036){assert.ok(Math.abs(c.getX(i)-.22)<.006&&Math.abs(c.getZ(i)-.109)<.006);inner++;}
 }
 assert.ok(edge>175&&inner>350);
});

test('three real compressed pavilion roofs have continuous hips and constant-pitch end tile courses',async()=>{
 const layout=parseFixture<typeof import('../data/donggung-wolji-layout.odbl.json')>((await read('data/donggung-wolji-layout.odbl.json')).toString('utf8'));
 const b=await read('assets/donggung-wolji.glb');
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateWorldMatrix(true,true);
 for(const p of layout.pavilions){
  const [x0,y0]=p.center,ca=Math.cos(p.angle),sa=Math.sin(p.angle),U=p.long/2,V=p.wide/2;
  const roof=scene.getObjectByName('Wolji_'+p.key+'_HippedRoof');
  const ceramic=scene.getObjectByName('Wolji_'+p.key+'_CeramicCourses');
  assert.ok((roof instanceof Mesh)&&ceramic?.children.length===2);
  const mesh=ceramic.children.find(v=>v instanceof Mesh&&[v.material].flat().some(m=>m.name==='Wolji · tile'));assert.ok(mesh instanceof Mesh&&roof instanceof Mesh);
  const geom=mesh.geometry,pos=geom.getAttribute('position'),index=geom.index;assert.ok(index);const ceramicMesh=mesh;const roofMesh=roof;
  const a=new Vector3();
  function local(i: number){
   a.fromBufferAttribute(pos,i).applyMatrix4(ceramicMesh.matrixWorld);
   const dx=1000*a.x-x0,dy=-1000*a.z-y0;
   return [dx*ca+dy*sa,-dx*sa+dy*ca,a.y*1000];
  }
  let paired=0,total=0;
  for(let i=0;i<index.count;i+=3){
   const vs=[0,1,2].map(j=>local(index.getX(i+j)));
   if(!vs.every(([x,y])=>Math.abs(x)>.705*U&&Math.abs(y)<V*(Math.abs(x)/U-.70)/.30-.005))continue;
   total++;
   const pairs=[[vs[0],vs[1]],[vs[1],vs[2]],[vs[2],vs[0]]];
   if(pairs.some(([p,q])=>Math.abs(p[1]-q[1])<.008&&Math.abs(p[0]-q[0])>.0005))paired++;
  }
  assert.ok(total>180&&paired>=total*.89,p.key+' end courses squeeze sideways: '+paired+'/'+total);
  function vertical(x: number,y: number){
   return new Raycaster(new Vector3((x0+x*ca-y*sa)/1000,1,-(y0+x*sa+y*ca)/1000),new Vector3(0,-1,0)).intersectObject(roofMesh,false);
  }
  for(const sx of [-1,1])for(const sy of [-1,1]){
   for(const t of [.18,.27,.43,.63,.81,.9]){
    // At each hip, check both neighboring roof fields and look for a seam,
    // backwards winding or double-covered roof surfaces.
    const x=sx*U*(1-.30*t),y=sy*V*(1-t);
    const h0=vertical(x-.008*sx,y+.008*sy),h1=vertical(x+.008*sx,y-.008*sy);
    assert.equal(h0.length,1);assert.equal(h1.length,1);
    assert.ok(Math.abs(h0[0].point.y-h1[0].point.y)<.00006);
   }
  }
 }
});
