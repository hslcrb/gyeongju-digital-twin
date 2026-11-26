import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=p=>readFileSync(new URL('../'+p,import.meta.url)),get=p=>JSON.parse(raw(p));
const D=get('data/wonseong-tomb.json'),Q=get('data/wonseong-context.json'),[P]=get('src/wonseong-tomb-place.json');
const [X,Y]=D.projectedCenter;
function h(x,y){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Outside mounted regional DSM triangles');
}
test('true mound center is independent of candidate OSM labels and distinct from existing tombs',()=>{
 assert.deepEqual(D.osmNameNodes.map(t=>t[0]),[5923867786,5923867886]);
 assert.ok(D.osmMarkerOffsetsMetres[0]>27&&D.osmMarkerOffsetsMetres[1]>54);
 const N=2**D.imagery.z*256,[i,j]=D.imagery.tile;
 const [x,y]=D.imagery.moundCenterPixel,lon=360*(i*256+x)/N-180,lat=Math.atan(Math.sinh(Math.PI*(1-2*(j*256+y)/N)))*180/Math.PI;
 assert.ok(Math.abs(lat-D.latitudeLongitude[0])<1e-10&&Math.abs(lon-D.latitudeLongitude[1])<1e-10);
 assert.deepEqual(Q.footprints,{mound:{},frontStone:{}});assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Q.nearest['kim-yusin-tomb-exterior']>15_000&&Q.nearest['muyeol-royal-tomb-exterior']>13_900);
 assert.deepEqual(P.xy,D.projectedCenter);assert.ok(Math.abs(P.elevation*2-2.1-h(X,Y))<.001);
});
test('Meshopt dome color, actual 25 rail caps, 6m peak, closed stone apron/plate and no approach assets',async()=>{
 const bytes=raw('assets/wonseong-tomb.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.ok(bytes.length<230000);
 const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
 assert.ok(doc.extensionsRequired.includes('EXT_meshopt_compression'));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=10);
 assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 assert.ok(Math.abs(new Box3().setFromObject(scene,true).max.y*1000-h(X,Y)-6)<.008);
 const pts={};
 scene.traverse(o=>{if(o.isMesh){
  if(o.material.name==='grass'){
   const c=o.geometry.attributes.color;
   assert.ok(c.count>5000&&Math.abs(c.getX(51)-c.getX(1230))>.003);
  }
  for(let i=0;i<o.geometry.attributes.position.count;i++){
   const a=new Vector3().fromBufferAttribute(o.geometry.attributes.position,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
   (pts[o.material.name]??=[]).push([a.x,-a.z,a.y]);
  }
 }});
 const rail=12.63;
 for(let k=0;k<25;k++){
  const t=-Math.PI/2+(k+.50)*Math.PI*2/25;
  const p=[X+rail*Math.cos(t),Y+rail*Math.sin(t)];const z=h(...p)+.044;
  const c=pts['granite-lighter'].filter(q=>Math.hypot(q[0]-p[0],q[1]-p[1])<.23&&Math.abs(q[2]-z-1.692)<.013);
  assert.ok(c.length>=4,`cap at railing post ${k}`);
  for(const dv of [.535,1.043]){
   const c2=[...(pts.granite??[]),...(pts['granite-cool']??[])].filter(q=>Math.hypot(q[0]-p[0],q[1]-p[1])<.21&&Math.abs(q[2]-z-dv)<.17);
   assert.ok(c2.length>=2,`rail at post ${k} level ${dv}`);
  }
 }
 const [sx,sy]=D.stoneOffset.map((n,i)=>n+[X,Y][i]);
 const slab=pts['stone-edge'].filter(p=>Math.hypot(p[0]-sx,p[1]-sy)<2);
 assert.ok(slab.some(p=>p[2]<h(p[0],p[1])-.05&&p[2]>h(p[0],p[1])-.09));
 assert.ok(Object.values(pts).flat().every(p=>Math.hypot(p[0]-X,p[1]-Y)<17),'no detached distant sculptures or park extents');
});
