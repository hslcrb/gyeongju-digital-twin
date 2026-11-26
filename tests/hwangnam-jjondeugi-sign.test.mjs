import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {Box3,Group,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import ts from 'typescript';

const dir=new URL('../',import.meta.url);
const get=p=>readFile(new URL(p,dir));
const a='hwangnam-jjondeugi-sign';
const d=JSON.parse(await get('data/'+a+'.json'));
const b=await get('assets/'+a+'.glb'), gl=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const input=process.env.JJONDEUGI_PROJECT_ASSETS??new URL('assets/',dir);
const p=f=>typeof input==='string'?input+'/'+f:new URL(f,input);
const baseline=await readFile(p(d.baseLayer));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(buf){const r=await loader.parseAsync(Uint8Array.from(buf).buffer,'');r.scene.updateMatrixWorld(true);return r.scene;}
const js=ts.transpileModule(await get('src/jjondeugi-sign-ownership.ts').then(b=>b.toString()),{
  compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext},
}).outputText.replace(/(['"])three\1/g,()=>JSON.stringify(import.meta.resolve('three')));
const {updateJjondeugiSignOwnership:apply}=await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'));
const owned=Object.keys(d.legacySignParts);
const keepOriginal=scene=>{
 const result=new Map();scene.traverse(o=>{if(o.parent?.name!==d.targetNode||!owned.includes(o.name))result.set(o,o.visible);});return result;
};
const checkOriginal=before=>{for(const [o,v] of before)assert.equal(o.visible,v,o.name);};
const named=(o,name)=>o.children.find(n=>n.name===name);

test('Blender/Meshopt detail only: exact anchor, natural five Hangul glyphs with independent housing and letter face',async()=>{
 const patch=await parse(b), root=patch.getObjectByName(d.patchNode);
 assert.ok(gl.extensionsUsed.includes('EXT_meshopt_compression')&&!gl.images?.length&&b.length<170_000);
 assert.equal(root.userData.public_address,d.address);assert.equal(root.userData.no_logo_or_interiors,true);
 assert.equal(root.userData.paired_original,d.targetNode);assert.equal(root.userData.osm_way,String(d.osmWay));
 assert.equal(root.children.length,13);
 assert.ok(root.position.toArray().every((v,i)=>Math.abs(v-d.rootTranslation[i])<1e-7));
 const inv=root.matrixWorld.clone().invert(),v=new Vector3(),full=new Box3();
 for(const ch of ['황','남','쫀','드','기']){
  const [wall,front]=root.children.filter(o=>o.userData.plain_surface_text===ch);
  assert.ok(wall.isMesh&&front.isMesh&&wall.userData.part==='housing'&&front.userData.part==='face');
  const shape=o=>{const out=new Box3(),p=o.geometry.attributes.position;
    for(let i=0;i<p.count;i++)out.expandByPoint(v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).applyMatrix4(inv));return out;};
  const shell=shape(wall),face=shape(front);
  assert.ok(Math.abs(shell.max.y-shell.min.y-.323)<.004);
  assert.ok(Math.abs(face.max.y-face.min.y-.265)<.004);
  assert.ok(shell.max.x-shell.min.x>face.max.x-face.min.x+.035);
  assert.ok(face.max.z>shell.max.z+.002&&face.min.z>=shell.min.z);
  full.union(shell);
 }
 const w=full.max.x-full.min.x;
 assert.ok(w>1.80&&w<2.08&&full.min.x>1.20&&full.max.x<3.33);
 assert.ok(named(root,'JjondeugiSign_Low_Charcoal_Mounting_Channel').userData.not_whole_signboard);
 assert.ok(named(root,'JjondeugiSign_Warm_Eave_Light_Strip').userData.emissive_surface_only);
});

test('Apply to exactly three old direct children under the authentic packed owner; keep all other shops, eave, threshold, road & body',async()=>{
 const [old,patch]=await Promise.all([parse(baseline),parse(b)]);
 const original=keepOriginal(old),shop=old.getObjectByName(d.targetNode);
 assert.ok(old.children.length>=8);
 assert.equal(shop.children.length,d.rootChildCountAtInspection);
 assert.ok(owned.every(n=>named(shop,n).visible));
 assert.ok(apply(old,patch,true));
 assert.ok(owned.every(n=>named(shop,n).visible===false));
 assert.equal(patch.visible,true);
 checkOriginal(original);
 assert.equal(named(shop,'SideSignPrint').visible,true);
 assert.equal(named(shop,'Frieze_Plaster').visible,true);
 assert.equal(named(shop,'MappedExterior_Plaster').visible,true);
 assert.equal(named(shop,'RafterEnds_CutEnd').visible,true);
 assert.ok(apply(old,patch,true));
 checkOriginal(original);
 assert.equal(apply(old,null,true),false);
 assert.ok(owned.every(n=>named(shop,n).visible));
 assert.equal(patch.visible,false);
 assert.ok(apply(old,patch,true));
 assert.equal(apply(old,patch,false),false);
 assert.ok(owned.every(n=>named(shop,n).visible));
 assert.equal(patch.visible,false);
});

test('Fail close to original for missing, duplicate, moved, resized or mismatched sources',async()=>{
 const [a0,d0,m0,h0,c0,p0]=await Promise.all(Array.from({length:6},()=>parse(baseline)));
 const [patch,gc]=await Promise.all([parse(b),parse(b)]);
 assert.equal(apply(null,patch,true),false);assert.equal(patch.visible,false);
 assert.equal(apply(a0,new Group(),true),false);
 const g=d0.getObjectByName(d.targetNode);g.add(named(g,'Icon_Chili').clone());
 assert.equal(apply(d0,patch,true),false);
 m0.getObjectByName(d.targetNode).position.x+=.000025;
 assert.equal(apply(m0,patch,true),false);
 const f=named(h0.getObjectByName(d.targetNode),'SignBacking_Steel');f.scale.x*=1.04;
 assert.equal(apply(h0,patch,true),false);
 gc.getObjectByName(d.patchNode).userData.osm_way='0';
 assert.equal(apply(c0,gc,true),false);
 assert.ok(apply(p0,patch,true));
 const good=p0.getObjectByName(d.targetNode),keep=named(good,'Icon_Chili');keep.scale.x*=1.19;
 assert.equal(apply(p0,patch,true),false);
 assert.ok(owned.every(n=>named(good,n).visible));
 assert.equal(patch.visible,false);
});

test('Existing roads retain geometry and surface clearances under the storefront’s original eave',async()=>{
 const [patch,old,city,roads]=await Promise.all([parse(b),parse(baseline),readFile(p('city-detail.glb')).then(parse),readFile(p('road-network-central.glb')).then(parse)]);
 const r=patch.getObjectByName(d.patchNode),br=new Box3().setFromObject(r),box=br.clone().expandByScalar(.016);
 const mathAxis=(t,a,b)=>{
  const h=b[1]-a[1],v=a[0]-b[0],c=t.map(q=>h*q[0]+v*q[1]);return [Math.min(...c),Math.max(...c)];
 };
 function project(root,condition){
  const out=[];
  root.traverse(o=>{
   if(!o.isMesh||!condition(o))return;
   const g=o.geometry, p=g.attributes.position,idx=g.index;
   const v=new Vector3(), V=Array.from({length:p.count},(_,n)=>{
    v.fromBufferAttribute(p,n).applyMatrix4(o.matrixWorld);return [1000*v.x,-1000*v.z,1000*v.y];
   });
   for(let i=0;i<(idx?.count??V.length);i+=3){
    const t=[0,1,2].map(j=>V[idx?idx.getX(i+j):i+j]),xs=t.map(v=>v[0]),ys=t.map(v=>v[1]);
    const [x0,x1,y0,y1]=[Math.min(...xs),Math.max(...xs),Math.min(...ys),Math.max(...ys)];
    if(x1<box.min.x*1000||x0>box.max.x*1000||y1<-box.max.z*1000||y0>-box.min.z*1000)continue;
    const [v,w,s]=t, A=Math.abs((w[0]-v[0])*(s[1]-v[1])-(w[1]-v[1])*(s[0]-v[0]));
    if(A>1e-7)out.push({name:o.name,t,x0,x1,y0,y1,h0:Math.min(...t.map(q=>q[2])),h1:Math.max(...t.map(q=>q[2]))});
   }
  });return out;
 }
 const road=[...project(roads,o=>o.name.startsWith('Surface_')),...project(city,o=>/^streets|street-joints/.test(o.name))];
 assert.ok(road.length>0);
 assert.ok(project(r,()=>true).length>150);
 let intersections=0,minClear=Number.POSITIVE_INFINITY;
 for(const e of project(r,()=>true))for(const f of road){
  if(e.x1<=f.x0||f.x1<=e.x0||e.y1<=f.y0||f.y1<=e.y0)continue;
  const overlap=[e.t,f.t].every(t=>t.every((x,i)=>{
   const y=t[(i+1)%3],u=mathAxis(e.t,x,y),v=mathAxis(f.t,x,y);
   return u[1]-v[0]>1e-7&&v[1]-u[0]>1e-7;
  }));if(overlap){intersections++;minClear=Math.min(minClear,e.h0-f.h1);}
 }
 const o=old.getObjectByName(d.targetNode), preserved=[named(o,'Cladding_BlueTin'),named(o,'MappedExterior_Plaster')];
 assert.ok(preserved.every(o=>o.visible));
 assert.ok(intersections>0,'Both mapped roads pass under the original eave in plan');
 assert.ok(minClear>2.10,JSON.stringify({minClear,intersections}));
 // Every point of every newly placed piece stays in the actual original continuous eave-underlay
 // projection (not an arbitrary city/place box), hence no extension toward the carriageway.
 const inv=o.matrixWorld.clone().invert(),pt=new Vector3(),pr=new Box3();
 const eave=named(o,'RoofUnderlay_TileDark'), ap=eave.geometry.attributes.position;
 for(let i=0;i<ap.count;i++)pr.expandByPoint(pt.fromBufferAttribute(ap,i).applyMatrix4(eave.matrixWorld).applyMatrix4(inv));
 const high=pr.min.y;
 r.traverse(a=>{
   if(!a.isMesh)return;
   const p=a.geometry.attributes.position;
   for(let i=0;i<p.count;i++){
      pt.fromBufferAttribute(p,i).applyMatrix4(a.matrixWorld).applyMatrix4(inv);
      assert.ok(pt.x>pr.min.x&&pt.x<pr.max.x&&pt.z>pr.min.z&&pt.z<pr.max.z&&pt.y<high);
   }
 });
});

test('Pedestrian eye rays from Poseok-ro can see the independent strokes below the retained timber beam',async()=>{
 const [old,patch]=await Promise.all([parse(baseline),parse(b)]);
 const o=old.getObjectByName(d.targetNode), n=patch.getObjectByName(d.patchNode);
 assert.ok(apply(old,patch,true));
 const eye=o.localToWorld(new Vector3(1.3,1.67,6.89));
 const probeNames=['Frieze_Plaster','EaveBeam_Beam','RafterEnds_CutEnd','SideSignPrint','SideSign_Chili'];
 for(const glyph of n.children.filter(n=>n.userData.part==='face')){
  const p=glyph.geometry.attributes.position;
  let best=new Vector3();
  for(const i of [0,Math.floor(p.count/4),Math.floor(p.count/2)]){
   const q=glyph.localToWorld(new Vector3().fromBufferAttribute(p,i));
   const ray=new Raycaster(eye,q.clone().sub(eye).normalize(),.000045,eye.distanceTo(q)-.000014);
   assert.equal(ray.intersectObjects(probeNames.map(x=>named(o,x)),false).length,0,glyph.name);
   best=q;
  }
  assert.ok(best.y>o.position.y+.00259);
 }
});
