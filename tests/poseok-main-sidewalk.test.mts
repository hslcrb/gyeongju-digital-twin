import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import test from 'node:test';
import assert from 'node:assert/strict';
import {Mesh,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createWalkSurfaces} from '../src/walk-surfaces.ts';
import {POSEOK1068_HOST,POSEOK_MAIN_SIDEWALK,syncPoseok1068Paving} from '../src/poseok1068-paving.ts';

const get=(p:string)=>readFileSync(new URL('../'+p,import.meta.url));
const sha=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
const proof=JSON.parse(get('data/poseok-main-sidewalk-proof.json').toString());
const fit=JSON.parse(get('data/poseok-main-sidewalk-fit.json').toString()) as {
 datum:[[number,number],[number,number]];
 srange:[number,number];trange:[number,number];hostFaces:[[number,number,number],[number,number,number],[number,number,number]][];
};
const [[ax,ay],[bx,by]]=fit.datum,n=Math.hypot(bx-ax,by-ay),ux=(bx-ax)/n,uy=(by-ay)/n;
const world=(s:number,t:number)=>[(ax+s*ux+t*uy)/1000,-(ay+s*uy-t*ux)/1000] as const;
const load=(b:Buffer)=>new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
const vertexKey=(p:number[])=>p.map(x=>x.toFixed(5)).join('/');
const faceKey=(f:number[][])=>f.map(vertexKey).sort().join('|');
function height(x:number,y:number){
 let highest=-Infinity;
 for(const [[x0,y0,z0],[x1,y1,z1],[x2,y2,z2]] of fit.hostFaces){
  const dx=x1-x0,dy=y1-y0,ex=x2-x0,ey=y2-y0;
  const det=dx*ey-dy*ex,X=x-x0,Y=y-y0;
  if(Math.abs(det)<1e-9)continue;
  const p=(X*ey-Y*ex)/det,q=(dx*Y-dy*X)/det;
  if(p>=-1e-7&&q>=-1e-7&&p+q<=1+1e-7)highest=Math.max(highest,z0+p*(z1-z0)+q*(z2-z0));
 }
 return highest;
}
test('rectangular block bay and curb fit the original asphalt without adding paint or cabling',async()=>{
 const bytes=get('assets/'+POSEOK_MAIN_SIDEWALK),original=get('assets/'+POSEOK1068_HOST);
 assert.equal(bytes.byteLength,proof.glbBytes);assert.ok(bytes.byteLength<230_000);
 assert.equal(sha(bytes),proof.modelSHA256);assert.equal(sha(original),proof.ownerSHA256);
 assert.equal(proof.pieces,744);assert.equal(proof.kerbPieces,18);assert.equal(proof.fitProbes,4551);
 const [{scene},{scene:host}]=await Promise.all([load(bytes),load(original)]);
 scene.updateMatrixWorld(true);host.updateMatrixWorld(true);
 const mesh=host.getObjectByName('Surface_Public_Asphalt_-1_0');assert.ok(mesh instanceof Mesh);
 const geo=mesh.geometry,positions=geo.getAttribute('position'),ind=geo.index,v=new Vector3();
 const sample=(i:number)=>{v.fromBufferAttribute(positions,ind?.getX(i)??i).applyMatrix4(mesh.matrixWorld);return [v.x*1000,-v.z*1000,v.y*1000];};
 const pinned=new Set(fit.hostFaces.map(faceKey));
 for(let i=0;i<(ind?.count??positions.count)&&pinned.size;i+=3)pinned.delete(faceKey([sample(i),sample(i+1),sample(i+2)]));
 assert.equal(pinned.size,0);
 let parts=0,tris=0,vertices=0;
 scene.traverse(m=>{
  if(!(m instanceof Mesh))return;parts++;
  assert.match(m.name+' '+m.parent?.name,/Support|Gutter|Paver|Kerb/);
  const p=m.geometry.getAttribute('position');tris+=(m.geometry.index?.count??p.count)/3;
  for(let i=0;i<p.count;i++){
   v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld);
   const x=v.x*1000,y=-v.z*1000,X=x-ax,Y=y-ay;
   const s=X*ux+Y*uy,t=X*uy-Y*ux;
   assert.ok(s>=fit.srange[0]-.001&&s<=fit.srange[1]+.001);
   assert.ok(t>=fit.trange[0]-.001&&t<=fit.trange[1]+.001,'never reaches the live lane');
   const z=v.y*1000-height(x,y);assert.ok(z>=.004&&z<=.130,`invalid contact: ${z}`);
   vertices++;
  }
 });
 assert.equal(parts,4);assert.equal(tris,proof.triangles);assert.ok(vertices>14_000);
});

test('only the low-poly support changes walking height, and hiding the bay restores the original lane',async()=>{
 const [{scene},{scene:host}]=await Promise.all([load(get('assets/'+POSEOK_MAIN_SIDEWALK)),load(get('assets/'+POSEOK1068_HOST))]);
 host.userData.terminalPaintHostSha256=proof.ownerSHA256;scene.userData.poseok1068SHA=proof.modelSHA256;
 const base=createWalkSurfaces(()=>undefined);base.add(host);
 const withInlay=createWalkSurfaces(()=>undefined);withInlay.add(host);withInlay.add(scene);
 const onWalk=world(6,-3.45),onAsphalt=world(6,0);
 const value=(surfaces:typeof base,p:readonly [number,number])=>surfaces.sample(...p)?.height??NaN;
 const d=value(withInlay,onWalk)-value(base,onWalk);
 assert.ok(Math.abs(d-.000105)<.000001);
 assert.equal(value(withInlay,onAsphalt),value(base,onAsphalt));
 const layers=new Map([[POSEOK1068_HOST,host],[POSEOK_MAIN_SIDEWALK,scene]]);
 assert.equal(syncPoseok1068Paving(proof,layers,false,POSEOK_MAIN_SIDEWALK),'fallback');
 assert.equal(value(withInlay,onWalk),value(base,onWalk));
 assert.equal(syncPoseok1068Paving(proof,layers,true,POSEOK_MAIN_SIDEWALK),'verified');
 assert.ok(value(withInlay,onWalk)>value(base,onWalk));
});
