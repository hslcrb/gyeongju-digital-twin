import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {Vector3,Raycaster} from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const file=name=>readFile(new URL('../'+name,import.meta.url));
const assets=process.env.CAFE_NEUNG_WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const D=JSON.parse(await file('data/cafe-neung-plan.json'));
const [E,N,Z]=D.originENZMetres,c=Math.cos(D.localYawRadians),s=Math.sin(D.localYawRadians);
const sha=b=>createHash('sha256').update(b).digest('hex');
async function load(b){
 const r=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 r.scene.updateMatrixWorld(true);return r;
}
const W=(x,y,h)=>new Vector3((E+c*x-s*y)/1e3,(Z+h)/1e3,-(N+s*x+c*y)/1e3);
const L=p=>{const x=p.x*1e3-E,y=-p.z*1e3-N;return [c*x+s*y,-s*x+c*y,p.y*1e3-Z];};
const ray=new Raycaster();
const [body,city,road]=await Promise.all([file('assets/cafe-neung-frontage.glb'),readFile(join(assets,'city-detail.glb')),readFile(join(assets,'road-network-central.glb'))]);
const [{scene,parser},{scene:host},{scene:streets}]=await Promise.all([body,city,road].map(load));

test('matched native façade keeps its isolated depth and two distinct opaque bays',()=>{
 assert.equal(sha(city),'73be9a6e635b24e4f1acc643f2f7c348ba4ee74e0863056dfe1132e6f09f6867');
 assert.equal(sha(road),'7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c');
 assert.equal(parser.json.images?.length??0,0);assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert(body.length<450000);
 const root=scene.getObjectByName('cafe-neung-frontage-anchor');assert(root);
 assert.equal(root.userData.host_osm,1480931707);assert(root.userData.original_host_preserved);
 assert.equal(root.userData.address,D.address);
 const vv=new Vector3();let count=0,maxY=-Infinity,minY=Infinity,minX=Infinity,maxX=-Infinity;
 root.traverse(o=>{
  if(!o.isMesh)return;
  count++;assert(!o.material.transparent,o.name);
  const p=o.geometry.attributes.position;
  for(let i=0;i<p.count;i++){
   const [x,y]=L(vv.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld));
   maxY=Math.max(y,maxY);minY=Math.min(y,minY);minX=Math.min(x,minX);maxX=Math.max(x,maxX);
  }
 });
 assert(count>38&&minX>=-9.36&&maxX<=9.40&&minY>-.93&&maxY<.48,[count,minX,maxX,minY,maxY]);
 for(const [x,h,name] of [[-1.17,1.36,/ClosedNontransparentGlass/],[6.69,1.25,/OldBathhouseClosedDoor/],[-7.66,1.14,/IndividualFiredBricks/]]){
  const a=W(x,-7.55,h),b=W(x,0,h);ray.set(a,b.sub(a).normalize());
  assert.match(ray.intersectObject(scene,true)[0]?.object.name??'',name);
 }
 console.log({meshes:count,boxXY:[[minX,minY],[maxX,maxY]],bytes:body.length});
});
test('released building host aligns to both ends and public roads remain outside façade with clearance',()=>{
 const hostWall=host.getObjectByName('building-facadesfacade_grey');assert(hostWall?.isMesh);
 for(const x of [-8.9,-6,-3,0,3,6,8.9]){
  const a=W(x,-2,1.25),b=W(x,1,1.25);ray.set(a,b.sub(a).normalize());
  const hit=ray.intersectObject(hostWall,false)[0];assert(hit);
  assert(Math.abs(L(hit.point)[1])<.005,[x,L(hit.point)]);
 }
 const bounds=[[-9.48,-1.05],[9.48,-1.05],[9.48,.54],[-9.48,.54]];
 const axes=[...bounds,[1,0],[0,1]];
 function intersects(tri) {
  const forms=[...tri.map(([x,y],i)=>[y-tri[(i+1)%3][1],tri[(i+1)%3][0]-x]),axes[4],axes[5]];
  return forms.every(([a,b])=>{
   const x=tri.map(([u,v])=>a*u+b*v),y=bounds.map(([u,v])=>a*u+b*v);
   return Math.min(...x)<=Math.max(...y)+1e-8&&Math.min(...y)<=Math.max(...x)+1e-8;
  });
 }
 let totals=[];
 for(const [o,re] of [[host,/^streets|^street-joints/],[streets,/^Surface_/]]){
  let found=0,seen=0;
  o.traverse(m=>{
   if(!m.isMesh||!re.test(m.name))return;
   const vv=new Vector3(),p=m.geometry.attributes.position,i=m.geometry.index;
   for(let k=0;k<(i?.count??p.count);k+=3){
    const q=[0,1,2].map(t=>L(vv.fromBufferAttribute(p,i?.getX(k+t)??k+t).applyMatrix4(m.matrixWorld)));
    if(q.every(([x])=>x<-25)||q.every(([x])=>x>25)||q.every(([,y])=>y<-21)||q.every(([,y])=>y>15))continue;
    seen++;if(intersects(q))found++;
   }
  });
  assert(seen>0);assert.equal(found,0);totals.push(seen);
 }
 console.log({roadCandidates:totals,overlap:0});
});
