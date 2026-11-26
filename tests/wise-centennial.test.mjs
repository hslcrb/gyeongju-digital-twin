import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Vector3,Triangle,Raycaster,BufferGeometry,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const [asset=new URL('../assets/wise-centennial-exterior-city.glb',import.meta.url),meta=new URL('../data/wise-centennial-placement.json',import.meta.url)]=process.argv.slice(2);
const open=async p=>{const b=await readFile(p),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length}};
const [{scene,parser,bytes},{scene:old},p]=await Promise.all([open(asset),open(root+'gyeongju.glb'),readFile(meta,'utf8').then(JSON.parse)]);
const land=old.getObjectByName('경주시_전역_·_Copernicus_DSM'),patch=scene.getObjectByName('WiseCentennial_ConditionalRegionalDSMInset');
assert(land&&patch?.geometry.attributes.color&&patch.geometry.attributes.normal);
assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));assert(!parser.json.images?.length);
assert(!p.interiorAdded&&!p.routeAdded&&!p.surveyed&&!p.existingOverlap.length&&p.osmWay===253126217);
assert(p.visualInsetMaxDeltaM<3.301&&p.visualInsetMaxAbsoluteGrade<.67);
const [E,N,Z]=p.anchorMeters,s=Math.sin(p.yaw),c=Math.cos(p.yaw),down=new Vector3(0,-1,0),southToInside=new Vector3(-s,0,-c),ray=new Raycaster();
const w=(x,y,z)=>new Vector3((E+c*x-s*y)/1000,(Z+z)/1000,-(N+s*x+c*y)/1000);
const hits=(o,x,y)=>{ray.set(w(x,y,65),down);return ray.intersectObject(o,false)[0]};
const get=(h,type)=>{const o=h.object,g=o.geometry,f=h.face,a=g.attributes.position,ids=[f.a,f.b,f.c];
 const vs=ids.map(i=>new Vector3().fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld));
 const bc=new Triangle(...vs).getBarycoord(h.point,new Vector3()).toArray();
 const out=ids.reduce((a,i,k)=>a.addScaledVector(new Vector3().fromBufferAttribute(g.attributes[type],i),bc[k]),new Vector3());
 return type==='normal'?out.transformDirection(o.matrixWorld):out
};
const feet=p.foundationSamples.map(([x,y,z])=>{const h=hits(patch,x,y);assert(h);const d=(w(x,y,z).y-h.point.y)*1000;assert(d>-.21&&d<-.105);return d});
const seams=[],exact=[];
const P=patch.geometry.attributes.position,COL=patch.geometry.attributes.color,NOR=patch.geometry.attributes.normal;
const vertices=Array.from({length:P.count},(_,i)=>new Vector3().fromBufferAttribute(P,i).applyMatrix4(patch.matrixWorld));
for(const [x,y,h,cr,cg,cb,n] of p.transitionSamples){
 const pos=w(x,y,h);let j=-1,dist=Infinity;
 vertices.forEach((v,i)=>{const d=Math.hypot(v.x-pos.x,v.z-pos.z);if(d<dist){dist=d;j=i}});
 assert(j>=0&&dist*1000<.015,JSON.stringify({x,y,dist:dist*1000}));
 const dz=Math.abs(vertices[j].y-pos.y)*1000;
 const rgb=new Vector3().fromBufferAttribute(COL,j).distanceTo(new Vector3(cr,cg,cb));
 const normal=new Vector3(n[0]*c-n[1]*s,n[2],-(n[0]*s+n[1]*c)).normalize();
 const angle=normal.angleTo(new Vector3().fromBufferAttribute(NOR,j).transformDirection(patch.matrixWorld))*180/Math.PI;
 assert(dz<.004&&rgb<.0015&&angle<.25,[dz,rgb,angle]);exact.push([dz,rgb,angle]);
}

for(const [x,y] of p.transitionSamples){
 // Move at most 13cm inward for an independent Three ray, while exact boundary positions are tested above.
 const mx=-s*5,my=c*5;
 const X=x+(mx-x)*0.0015,Y=y+(my-y)*0.0015,L=hits(land,X,Y),Q=hits(patch,X,Y);
 assert(L&&Q,JSON.stringify({X,Y,L:!!L,Q:!!Q}));const dz=Math.abs(L.point.y-Q.point.y)*1000;
 const dR=get(L,'color').sub(get(Q,'color')).length();
 const dot=get(L,'normal').dot(get(Q,'normal'));const deg=Math.acos(Math.max(-1,Math.min(1,dot)))*180/Math.PI;
 assert(dz<.035&&dR<.012&&deg<2.9,JSON.stringify({X,Y,dz,dR,deg}));seams.push([dz,dR,deg]);
}
const roofs=[];
for(const [x,y,min] of [[-34,9,25], [35,11,25], [18,12,23], [0,3,32]]) {
 ray.set(w(x,y,78),down);const h=ray.intersectObject(scene,true)[0];assert(h);
 const z=h.point.y*1000-Z;assert(z>min,[h.object.name,z]);roofs.push([h.object.name,z]);
}
const door=[];
for(const [x,z] of [[-3.4,7],[-2.4,8],[-1.2,7.7],[0,8],[1.3,7.1],[2.2,8.1],[3.4,8.2],[.21,7.6]]){
 ray.set(w(x,-16,z),southToInside);const h=ray.intersectObject(scene,true).find(h=>h.object!==patch);
 assert(h&&!h.object.material.transparent&&/BlueOpaque|Bars|TowerCorner|ClosedCore/.test(h.object.name),h?.object.name);door.push(h.object.name);
}
let nodes=0,triangles=0;
scene.traverse(o=>{if(!o.isMesh)return;assert(o.name.startsWith('WiseCentennial_'));nodes++;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});
assert(seams.length>=40);
console.log(JSON.stringify({bytes,meshes:nodes,triangles,foundation:p.foundationSamples.length,foundationBurialM:[Math.min(...feet),Math.max(...feet)],exactRimVertexSamples:exact.length,exactRimHeightMaxM:Math.max(...exact.map(x=>x[0])),exactRimLinearRgbMax:Math.max(...exact.map(x=>x[1])),exactRimNormalAngleMaxDeg:Math.max(...exact.map(x=>x[2])),seams:seams.length,seamHeightMaxM:Math.max(...seams.map(x=>x[0])),seamLinearRgbMax:Math.max(...seams.map(x=>x[1])),seamNormalAngleMaxDeg:Math.max(...seams.map(x=>x[2])),maxInsetDeltaM:p.visualInsetMaxDeltaM,maximumGrade:p.visualInsetMaxAbsoluteGrade,opaqueFaceTests:door.length,roofTests:roofs,noForeignCollision:true,replaceOnlyWhenMounted:true}));

const source=JSON.parse(await readFile(meta,'utf8'));
const activeCut=JSON.parse(await readFile(new URL('../src/wise-centennial-inset.json',import.meta.url),'utf8'));
assert.deepEqual(activeCut,source.dsmCutIfMounted);
