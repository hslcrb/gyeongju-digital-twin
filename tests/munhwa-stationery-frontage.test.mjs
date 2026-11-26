import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='munhwa-stationery-frontage',get=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));
const b=await get('assets/'+A+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const a=await parse(b),root=a.getObjectByName(m.focusNode),[X,Y]=m.frontNodeXYM,[[ue,un],[ve,vn]]=m.localAxes;
const input=process.env.MUNHWA_PROJECT_ASSETS??new URL('../assets/',import.meta.url);
const p=f=>typeof input==='string'?input+'/'+f:new URL(f,input);
const city=await parse(await readFile(p('city-detail.glb')));
const en=(u,v)=>[X+ue*u+ve*v,Y+un*u+vn*v];
const ray=(e,n)=>new Raycaster(new Vector3(e*.001,.125,-n*.001),new Vector3(0,-1,0));

test('Mapped address, two real signs with mesh glyphs, exterior material only',()=>{
 const pos=root.getWorldPosition(new Vector3());
 assert.ok(Math.abs(pos.x*1000-X)<.007&&Math.abs(-pos.z*1000-Y)<.007&&Math.abs(pos.y*1000-m.visualBaseM)<.007);
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression')&&!g.images?.length&&b.length<500_000);
 assert.equal(root.userData.public_address,d.publicAddress);assert.equal(root.userData.host_retained,true);
 assert.equal(root.userData.osm_host_way,String(d.osmHostWay));assert.equal(root.children.length,m.meshCount);
 assert.equal(m.alleySignPlacementInferred,true);
 for(const [name,label] of Object.entries({Name:'문화문구',Descriptor:'소품샵',City:'慶州',French:'Boutique de cadeaux',English:'Tourist shop',Small_Korean:'문화문구',Hanja:'文化文具'})){
  const o=root.getObjectByName('MunhwaStationery_Sign_'+name);assert.ok(o.isMesh);assert.equal(o.userData.surface_text,label);
 }
 assert.ok(root.getObjectByName('MunhwaStationery_Plaster_and_Closed_Exterior_Paper').userData.no_interiors);
 const tile=root.getObjectByName('MunhwaStationery_Overlapping_Roof_Tiles');
 assert.equal(tile.userData.pan_tiles,m.tilePanCount);assert.equal(tile.userData.rows,13);
 assert.ok(!root.children.some(c=>/interior|table|garden|furniture|otherwing/i.test(c.name)));
});
test('Original host retained, exact south photo face layers in front and other rears remain',()=>{
 for(const u of [-4.16,-3.0,-2.43,-1.2,0,1.4,3.21,4.0]){
  const [x,n]=en(u,-2);const r=new Raycaster(new Vector3(x*.001,(m.visualBaseM+1.30)*.001,-n*.001),new Vector3(ve,0,-vn),0,.006);
  const old=r.intersectObject(city,true).find(h=>/^building-facades/.test(h.object.name)&&h.distance>.00175),near=r.intersectObject(a,true)[0];
  assert.ok(old&&near,JSON.stringify([u,!!old,!!near]));assert.ok((old.distance-near.distance)*1000>.05,JSON.stringify([u,old.distance,near.distance]));
 }
 for(const u of [-3.15,-2.45,-.8,.8,2.82,3.15]){
  const r=ray(...en(u,1.95));const old=r.intersectObject(city,true).find(h=>/^flat-roofs/.test(h.object.name)),added=r.intersectObject(a,true)[0];
  assert.ok(old&&added,JSON.stringify([u,!!old,!!added]));
  assert.ok((added.point.y-old.point.y)*1000>.15,JSON.stringify([u,old.point.y,added.point.y]));
  const rear=ray(...en(u,3.78));assert.equal(rear.intersectObject(a,true).length,0);
  assert.ok(rear.intersectObject(city,true).some(h=>/^flat-roofs/.test(h.object.name)));
 }
 assert.equal(m.cityProxyCut,null);assert.equal(m.terrainCut,null);
});
test('Real DSM deck contacts, existing cultural and street references untouched',async()=>{
 const files=['daereungwon-exterior.glb','hwangridan-streetfronts.glb','hwangnam-sand-storefront.glb','hwangnam-bread-main-exterior.glb','ryomi-hanok-front.glb','misil-cafe-frontage.glb'];
 const [park,...past]=await Promise.all(files.map(async f=>parse(await readFile(p(f)))));
 const box=new Box3().setFromObject(root),over=[];
 for(const scene of past)scene.traverse(o=>{if(o.isMesh&&box.intersectsBox(new Box3().setFromObject(o)))over.push(o.name);});
 assert.deepEqual(over,[]);
 for(const [e,n,z] of m.foundationGroundProbesM){
  const r=ray(e,n),base=r.intersectObject(city,true).find(o=>o.object.name.startsWith('terrain')),hit=r.intersectObject(a,true).find(o=>/foundation/i.test(o.object.name+" "+o.object.parent.name));
  assert.ok(base&&Math.abs(base.point.y*1000-z)<.025);
  assert.ok(hit&&hit.point.y*1000-z>.11&&hit.point.y*1000-z<.42,JSON.stringify([e,n,z,hit?.point?.y*1000]));
 }
 for(const [e,n] of [m.placeXYM,...m.foundationGroundProbesM])assert.equal(ray(e,n).intersectObject(park,true).length,0);
});
test('Exact 2D triangle projection confirms no asphalt beneath the outdoor pieces',async()=>{
 const road=await parse(await readFile(p('road-network-central.glb')));
 const bounds=new Box3().setFromObject(root).expandByScalar(.008);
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
    if(area>3e-7)out.push({name:o.parent.name+":"+o.name,t,X0,X1,Y0,Y1});
   }
  });
  return out;
 }
 function axis(t,a,b){
   const x=b[1]-a[1],y=a[0]-b[0],q=t.map(v=>x*v[0]+y*v[1]);
   return [Math.min(...q),Math.max(...q)];
 }
 const roadFaces=[...project(road,n=>n.startsWith('Surface_')),...project(city,n=>/^streets|street-joints/.test(n))];
 assert.ok(roadFaces.length>0,'The east alley is geometrically adjacent; this should not be a vacuous test');
 for(const e of project(a,()=>true))for(const f of roadFaces){
  if(e.X1<=f.X0||f.X1<=e.X0||e.Y1<=f.Y0||f.Y1<=e.Y0)continue;
  const contact=[e.t,f.t].every(t=>t.every((v,i)=>{
   const w=t[(i+1)%3],r=axis(e.t,v,w),s=axis(f.t,v,w);
   return r[1]-s[0]>1e-7&&s[1]-r[0]>1e-7;
  }));
  assert.equal(contact,false,e.name+' overlaps '+f.name);
 }
});

test('Short authored camera can see both street signs, the timber leaf and the white wall without clipping into the neighboring proxy',async()=>{
 const [place]=JSON.parse(await get('src/munhwa-stationery-places.json'));
 const road=await parse(await readFile(p('road-network-central.glb')));
 const eye=new Vector3(place.xy[0],place.elevation*2,-place.xy[1]).add(new Vector3(...place.eyeOffsetMetres)).multiplyScalar(.001);
 const [u,v]=m.streetAssemblyLocal;
 const locale=(u,v,z)=>{const [e,n]=en(u,v);return new Vector3(e*.001,(m.visualBaseM+z)*.001,-n*.001);};
 const named=nm=>a.getObjectByName('MunhwaStationery_Sign_'+nm).getWorldPosition(new Vector3());
 const targets=[named('Name'),named('Hanja'),locale(u+.2,v,.8),locale(u+.2,v-2.4,.8),locale(u+.2,v+1.7,1.02),locale(u+.2,v,.4),locale(u+.28,v+2.15,2.34)];
 for(const t of targets){
  const ray=new Raycaster(eye,t.clone().sub(eye).normalize(),.00006,eye.distanceTo(t)-.000024);
  assert.equal(ray.intersectObjects([city,road],true).length,0);
 }
});
