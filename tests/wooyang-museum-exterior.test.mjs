import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='wooyang-museum-exterior',r=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await r('data/'+A+'.odbl.json')), ground=JSON.parse(await r('data/wooyang-museum-ground.json')),
  [place]=JSON.parse(await r('src/wooyang-museum-places.json'));
const folder=process.env.GYEONGJU_PROJECT_ASSETS;
function other(f){return folder?readFile(folder+'/'+f):r('assets/'+f)}
const buffer=await r('assets/'+A+'.glb'),json=JSON.parse(buffer.subarray(20,20+buffer.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function load(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const a=await load(buffer),b=await load(await other('gyeongju.glb'));
const root=a.children[0],dsm=b.getObjectByName(ground.sourceNode??'경주시_전역__Copernicus_DSM')??b.children.find(o=>o.name.includes('DSM'));
const world=(x,y,z=0)=>new Vector3((d.centre[0]+x*d.u[0]+y*d.v[0])/1000,(208.64+z)/1000,-(d.centre[1]+x*d.u[1]+y*d.v[1])/1000);
const ptLocal=p=>{const n=-p.z*1000-d.centre[1],e=p.x*1000-d.centre[0];return [e*d.u[0]+n*d.u[1],e*d.v[0]+n*d.v[1]]};
const find=re=>root.children.find(o=>re.test(o.name));const box=new Box3().setFromObject(a,true);
function extent(o){const p=[];o.traverse(m=>{if(!m.isMesh)return;const v=new Vector3(),s=m.geometry.attributes.position;
 for(let j=0;j<s.count;j++)p.push(v.fromBufferAttribute(s,j).applyMatrix4(m.matrixWorld).clone())});return p;}
const ray=(x,y)=>new Raycaster(world(x,y,30),new Vector3(0,-1,0),0,.1);
test('World-space packed exterior anchored to mapped geometry and independent public roof forms',()=>{
 assert.ok(buffer.length<1_000_000&&json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.equal(json.images?.length??0,0);assert.equal(d.outerWay,'639679245');assert.equal(d.outline.length,26);
 assert.deepEqual(d.outline[0],d.outline.at(-1));
 const pos=root.getWorldPosition(new Vector3());assert.ok(pos.distanceTo(world(0,0))<.000007);
 assert.equal(root.userData.public_exterior_only,true);
 const [low,high,curve]=[/Lower_north/,/Higher_visible/,/Mapped_curved/].map(find);
 assert.ok(low&&high&&curve);
 const lo=new Box3().setFromObject(low,true),hi=new Box3().setFromObject(high,true);
 assert.ok((hi.max.y-lo.max.y)*1000>4&&(hi.max.y-lo.max.y)*1000<5);
 const pp=extent(curve).map(ptLocal);
 assert.ok(Math.min(...pp.map(q=>q[0]))>68.40&&Math.max(...pp.map(q=>q[0]))<75.15);
 assert.ok(Math.min(...pp.map(q=>q[1]))>6.24&&Math.min(...pp.map(q=>q[1]))<6.40);
 assert.equal(a.children.length,1);
 a.traverse(o=>{if(o.isMesh)assert.equal(o.material.transparent,false);});
 assert.ok(root.children.every(o=>!/artwork|hotel|gallery_layout|interior_plan|private|parking|logo/i.test(o.name)));
});
test('Pavers follow original Copernicus ground; forecourt abuts entrance and stone wall stays grounded',()=>{
 assert.ok(dsm);const p=find(/Public_forecourt/);
 let pass=0;
 for(let ix=0;ix<18;ix++) for(let iy=0;iy<6;iy++){
  const x=50.32+ix*.92+(iy%2?.455:0),y=4.05+iy*.92;
  const R=ray(x,y),z=R.intersectObject(dsm,true)[0]?.point?.y,paver=R.intersectObject(p,true)[0]?.point?.y;
  if(paver==null)continue;
  assert.ok(z&&paver-z>.00005&&paver-z<.00010,[x,y,z,paver]);pass++;
 }
 assert.ok(pass>95);
 const blocks=find(/Stone_museum_shell/);
 for(const [x,y] of [[4,1],[23,3],[47,3],[52,12],[60,14],[73,19],[78,16]]){
  const r=ray(x,y);assert.ok(r.intersectObject(dsm,true)[0]);assert.ok(r.intersectObject(blocks,true)[0]);
 }
});
function proj(obj,pick){
 const out=[];obj.traverse(o=>{
 if(!o.isMesh||!pick(o.name))return;
 const g=o.geometry,p=g.attributes.position,i=g.index,v=new Vector3();
 const p0=Array.from({length:p.count},(_,k)=>ptLocal(v.fromBufferAttribute(p,k).applyMatrix4(o.matrixWorld)));
 for(let j=0;j<(i?.count??p.count);j+=3){
  const t=[0,1,2].map(k=>p0[i?.getX(j+k)??j+k]);
  const xs=t.map(p=>p[0]),ys=t.map(p=>p[1]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
  if(x0>89||x1< -35||y0>57||y1< -18)continue;
  const [a,b,c]=t;if(Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-8)continue;
  out.push({t,x0,x1,y0,y1,name:o.name});
 }
 });return out;
}
function collide(a,b){
 if(a.x0>=b.x1||a.x1<=b.x0||a.y0>=b.y1||a.y1<=b.y0)return false;
 return [a.t,b.t].every(t=>t.every((p,i)=>{
  const q=t[(i+1)%3],wx=q[1]-p[1],wy=p[0]-q[0],ap=a.t.map(v=>wx*v[0]+wy*v[1]),bp=b.t.map(v=>wx*v[0]+wy*v[1]);
  return Math.max(...ap)-Math.min(...bp)>1e-8&&Math.max(...bp)-Math.min(...ap)>1e-8;
 }));
}
function pointSeg(p,a,b){
 const x=b[0]-a[0],y=b[1]-a[1],u=Math.min(1,Math.max(0,((p[0]-a[0])*x+(p[1]-a[1])*y)/(x*x+y*y)));
 return Math.hypot(p[0]-a[0]-x*u,p[1]-a[1]-y*u);
}
test('Does not touch existing paved regional roads or water triangles; tested against mapped adjacent service alignments',()=>{
 const A=proj(a,()=>true), B=proj(b,n=>/수역|sea|footway|road|motorway|primary|secondary|tertiary|trunk|unclassified|service|residential/i.test(n));
 assert.ok(A.length>2000);
 const crossings=[];
 for(const a of A)for(const b of B)if(collide(a,b))crossings.push(b.name);
 assert.deepEqual([...new Set(crossings)],[]);
 let nearest=Infinity;const asset=extent(root).map(ptLocal);
 for(const {local} of d.roads)for(let i=1;i<local.length;i++)for(const p of asset)nearest=Math.min(nearest,pointSeg(p,local[i-1],local[i]));
 assert.ok(nearest>2.9 && nearest<6.1,nearest);
});
test('No duplicate layer for adjacent pavilion, HICO, Botanic Garden, forest or earlier public model',async()=>{
 for(const file of ['gyeongju-hico-exterior.glb','bomun-pavilion-exterior.glb','bomun-donggungwon-exterior.glb','bomun-stage-exterior.glb','city-detail.glb','solgeo-museum-exterior.glb']){
  const s=await load(await other(file));assert.ok(!box.intersectsBox(new Box3().setFromObject(s,true)),file);
 }
 for(const name of ['bomun-woodland.glb','bomun-north-shore.glb','bomun-mulneoul.glb']){
  const s=await load(await other(name)),p=proj(s,()=>true),a0=proj(a,()=>true);
  const c=new Set();for(const q of p)for(const r of a0)if(collide(r,q)){c.add(q.name);break;}
  assert.deepEqual([...c],[],name);
 }
});
test('Public facing camera sees turret, public entry and stone wall without entering',()=>{
 const target=new Vector3(place.xy[0],2*place.elevation,-place.xy[1]).multiplyScalar(.001),eye=target.clone().add(new Vector3(...place.eyeOffsetMetres).multiplyScalar(.001));
 assert.ok(ptLocal(eye)[1]<-20);
 for(const point of [world(72.2,6.55,2.5),world(60.1,9.90,1.8),world(48.8,.18,3.30),world(60.5,22.1,7.4)]){
  const direction=point.clone().sub(eye),ray=new Raycaster(eye,direction.clone().normalize(),0,direction.length()+.0006);
  const res=ray.intersectObject(root,true)[0];assert.ok(res&&res.point.distanceTo(point)<.0015,res?.object.name);
 }
});
