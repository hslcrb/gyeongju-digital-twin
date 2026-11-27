import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='misil-cafe-frontage',get=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));
const b=await get('assets/'+A+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const a=await parse(b),root=a.getObjectByName(m.focusNode),[X,Y]=m.frontNodeXYM,[[ue,un],[ve,vn]]=m.localAxes;
const input=process.env.MISIL_PROJECT_ASSETS??new URL('../assets/',import.meta.url);
const p=f=>typeof input==='string'?input+'/'+f:new URL(f,input);
const city=await parse(await readFile(p('city-detail.glb')));
const en=(u,v)=>[X+ue*u+ve*v,Y+un*u+vn*v];
const ray=(e,n)=>new Raycaster(new Vector3(e*.001,.125,-n*.001),new Vector3(0,-1,0));
test('Same-address exterior only: brass frame, visible Korean letters, diamond transom, opaque glass and real tiles',()=>{
 const pos=root.getWorldPosition(new Vector3());
 assert.ok(Math.abs(pos.x*1000-X)<.007&&Math.abs(-pos.z*1000-Y)<.007&&Math.abs(pos.y*1000-m.visualBaseM)<.007);
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression')&&!g.images?.length&&b.length<390_000);
 assert.equal(root.userData.public_address,d.publicAddress);assert.equal(root.userData.host_retained,true);
 assert.equal(root.userData.osm_host_way,String(d.osmHostWay));assert.equal(root.children.length,m.meshCount);
 const [mi,sil]=[...'미실'].map(c=>root.getObjectByName('MisilCafe_Vertical_Sign_'+c));
 assert.ok(mi.isMesh&&sil.isMesh);
 assert.equal(mi.userData.surface_text+sil.userData.surface_text,d.mainSign);
 assert.ok(mi.getWorldPosition(new Vector3()).y>sil.getWorldPosition(new Vector3()).y);
 assert.equal(root.getObjectByName('MisilCafe_Exterior_Glass_Lettering').userData.surface_text,d.windowText);
 assert.equal(root.getObjectByName('MisilCafe_Diamond_Transom_Lattice').userData.physical_mesh,true);
 const glass=root.getObjectByName('MisilCafe_Opaque_Glazing');assert.ok(glass.userData.no_interiors);
 glass.traverse(o=>{if(o.isMesh)assert.equal(o.material.transparent,false);});
 const tile=root.getObjectByName('MisilCafe_Overlapping_Roof_Tiles');
 assert.equal(tile.userData.pan_tiles,m.tilePanCount);assert.equal(tile.userData.rows,14);
 assert.ok(!root.children.some(c=>/interior|table|road|furniture|hiddenwing/i.test(c.name)));
});
test('Preserve original L-shaped host, east pavement-side façade hides generic wall without removing it',()=>{
 for(const u of [-3.1,-2.15,-1.2,0,1.4,2.04,3.17]){
  const [x,n]=en(u,-4);const r=new Raycaster(new Vector3(x*.001,(m.visualBaseM+1.28)*.001,-n*.001),new Vector3(ve,0,-vn),0,.013);
  const old=r.intersectObject(city,true).find(h=>/^building-facades/.test(h.object.name)),near=r.intersectObject(a,true)[0];
  assert.ok(old&&near,JSON.stringify([u,!!old,!!near]));
  assert.ok((old.distance-near.distance)*1000>.045,JSON.stringify([u,old.distance,near.distance]));
 }
 for(const u of [-2.4,-.8,.8,2.4])for(const v of [.05,.63,1.32,2.05,2.58]){
  const r=ray(...en(u,v));
  const old=r.intersectObject(city,true).find(h=>/^flat-roofs/.test(h.object.name)),added=r.intersectObject(a,true)[0];
  assert.ok(old&&added,JSON.stringify([u,v]));
  assert.ok((added.point.y-old.point.y)*1000>.24);
 }
 for(const q of [[0,4.24],[5.6,-.4]]){
  const r=ray(...en(...q));
  assert.equal(r.intersectObject(a,true).length,0);
  assert.ok(r.intersectObject(city,true).some(h=>/^flat-roofs/.test(h.object.name)));
 }
 assert.equal(m.cityProxyCut,null);assert.equal(m.terrainCut,null);
});
test('Real DSM threshold contacts and no previous detailed frontage or road below',async()=>{
 const files=['road-network-central.glb','hwangridan-streetfronts.glb','hwangnam-sand-storefront.glb','hwangnam-bread-main-exterior.glb','ryomi-hanok-front.glb'];
 const [roads,...past]=await Promise.all(files.map(async f=>parse(await readFile(p(f)))));
 const box=new Box3().setFromObject(root),over=[];
 for(const scene of past)scene.traverse(o=>{if(o.isMesh&&box.intersectsBox(new Box3().setFromObject(o)))over.push(o.name);});
 assert.deepEqual(over,[]);
 const plinth=root.getObjectByName('MisilCafe_Physical_Threshold_Foundation');
 for(const [e,n,z] of m.foundationGroundProbesM){
  const r=ray(e,n),base=r.intersectObject(city,true).find(o=>o.object.name.startsWith('terrain')),hit=r.intersectObject(plinth,true)[0];
  assert.ok(base&&Math.abs(base.point.y*1000-z)<.025);
  assert.ok(hit&&hit.point.y*1000-z>.16&&hit.point.y*1000-z<.36);
 }
 for(const u of [-3.84,-3.7,-3.5,-2,-1,0,1,2,3.55])for(const v of [-.386,-.34,-.19,.02,1.55,2.57]){
  const r=ray(...en(u,v));
  assert.equal(r.intersectObject(roads,true).length,0);
  assert.ok(!r.intersectObject(city,true).some(h=>/^streets|street-joints/i.test(h.object.name)));
 }
});

test('Exact 2D triangle projection confirms no asphalt under the eave',async()=>{
 const road=await parse(await readFile(p('road-network-central.glb')));
 const bounds=new Box3().setFromObject(root).expandByScalar(.001);
 // Project world triangles to east/north plane. Use a same-world prefilter only for performance.
 function project(scene,select){
  const out=[],pt=new Vector3();
  scene.traverse(o=>{
   if(!o.isMesh||!select(o.name))return;
   const g=o.geometry,ps=g.attributes.position,ix=g.index;
   const pts=Array.from({length:ps.count},(_,k)=>{
    pt.fromBufferAttribute(ps,k).applyMatrix4(o.matrixWorld);return [pt.x*1000,-pt.z*1000];
   });
   for(let k=0;k<(ix?.count??ps.count);k+=3){
    const t=[0,1,2].map(d=>pts[ix?ix.getX(k+d):k+d]);
    const x=t.map(v=>v[0]),y=t.map(v=>v[1]),X0=Math.min(...x),X1=Math.max(...x),Y0=Math.min(...y),Y1=Math.max(...y);
    if(X0>bounds.max.x*1000||X1<bounds.min.x*1000||Y0>-bounds.min.z*1000||Y1<-bounds.max.z*1000)continue;
    const [v,w,r]=t,area=Math.abs((w[0]-v[0])*(r[1]-v[1])-(r[0]-v[0])*(w[1]-v[1]));
    if(area>3e-7)out.push({name:o.name,t,X0,X1,Y0,Y1});
   }
  });
  return out;
 }
 function axis(t,a,b){
   const x=b[1]-a[1],y=a[0]-b[0],q=t.map(v=>x*v[0]+y*v[1]);
   return [Math.min(...q),Math.max(...q)];
 }
 const roadFaces=[...project(road,n=>n.startsWith('Surface_')),...project(city,n=>/^streets|street-joints/.test(n))];
 assert.ok(roadFaces.length>0,'The south road is geometrically adjacent; this should not be a vacuous test');
 for(const e of project(a,()=>true))for(const f of roadFaces){
  if(e.X1<=f.X0||f.X1<=e.X0||e.Y1<=f.Y0||f.Y1<=e.Y0)continue;
  const contact=[e.t,f.t].every(t=>t.every((v,i)=>{
   const w=t[(i+1)%3],r=axis(e.t,v,w),s=axis(f.t,v,w);
   return r[1]-s[0]>1e-7&&s[1]-r[0]>1e-7;
  }));
  assert.equal(contact,false,e.name+' overlaps '+f.name);
 }
});
test('Photo-evidenced north wing: opaque wall and roof above the exact retained host only',()=>{
 const add=root.children.filter(o=>o.name.startsWith('MisilNorth_'));
 assert.equal(add.length,5);
 const [e0,n0]=m.northWing.localOriginEastNorth,[eu,nu]=m.northWing.localEastNorthAxis;
 const point=(u,v,h)=>new Vector3((e0+eu*u-nu*v)*.001,h*.001,-(n0+nu*u+eu*v)*.001);
 const roof=root.getObjectByName('MisilNorth_Courtyard_Roof_Slope');
 const frame=root.getObjectByName('MisilNorth_Visible_Frame');
 const opaque=root.getObjectByName('MisilNorth_Opaque_Glazing');
 opaque.traverse(c=>{if(c.isMesh)assert.equal(c.material.transparent,false);});
 let lo=Infinity,hi=-Infinity,count=0;
 for(const u of [.55,1.27,2.22,3.46,4.79,5.61,6.56])
  for(const v of [-.20,.19,.76,1.56,2.36]){
  const r=new Raycaster(point(u,v,105),new Vector3(0,-1,0),0,.05);
  const old=r.intersectObject(city,true).find(q=>q.object.name.startsWith('flat-roofs'));
  const cut=r.intersectObject(roof,true)[0];
  assert.ok(old&&cut,JSON.stringify([u,v]));
  const dz=(cut.point.y-old.point.y)*1000;
  lo=Math.min(lo,dz);hi=Math.max(hi,dz);count++;
 }
 const fronts=[];
 for(const u of [.9,1.85,3.3,4.84,6.1]){
  const rr=new Raycaster(point(u,-3.5,m.visualBaseM+1.29),new Vector3(-nu,0,-eu),0,.006);
  const original=rr.intersectObject(city,true).find(q=>q.object.name.startsWith('building-facades'));
  const detail=rr.intersectObjects([frame,opaque],true)[0];
  assert.ok(original&&detail,JSON.stringify([u,!!original,!!detail]));
  fronts.push((original.distance-detail.distance)*1000);
 }
 for(const [u,v] of [[3.7,2.9],[7.2,1.5],[3,-1.08]]){
  const rr=new Raycaster(point(u,v,105),new Vector3(0,-1,0),0,.05);
  assert.equal(rr.intersectObjects(add,true).length,0);
 }
 assert.ok(lo>.17&&hi<1.8&&Math.min(...fronts)>.20);
 console.log(JSON.stringify({northRoofRays:count,minRoofClearanceM:lo,maxRoofClearanceM:hi,minWallClearanceM:Math.min(...fronts)}));
});
test('The existing east-facing portion has identical samples and origin',{skip:!process.env.MISIL_OLD_GLB},async()=>{
 const old=await parse(await readFile(process.env.MISIL_OLD_GLB));
 assert.deepEqual(old.getObjectByName(root.name).position.toArray(),root.position.toArray());
 let max=0,rays=0;
 for(const u of [-3.1,-2.4,-1.45,-.8,.8,1.55,2.4,3.1])
  for(const v of [-.25,.05,.31,.63,1.3,1.8,2.05,2.58]){
   const r=ray(...en(u,v)),q0=r.intersectObject(old,true)[0],q1=r.intersectObject(a,true)[0];
   assert.equal(!!q0,!!q1,JSON.stringify([u,v]));
   if(!q0||!q1)continue; rays++;
   max=Math.max(max,Math.abs(q0.point.y-q1.point.y)*1000);
  }
 console.log(JSON.stringify({originalRays:rays,maxDifferenceM:max}));
 assert.ok(rays>=55&&max<.001);
});
