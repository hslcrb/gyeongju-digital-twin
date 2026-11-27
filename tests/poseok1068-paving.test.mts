import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {Mesh,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {POSEOK1068_HOST,POSEOK1068_PAVING,syncPoseok1068Paving} from '../src/poseok1068-paving.ts';

const get=(p:string)=>readFileSync(new URL('../'+p,import.meta.url));
const proof=JSON.parse(get('data/poseok1068-paving-proof.json').toString());
const fit=JSON.parse(get('data/poseok1068-paving-fit.json').toString()) as {
  datum:[[number,number],[number,number]];srange:[number,number];trange:[number,number];
  hostFaces:[[number,number,number],[number,number,number],[number,number,number]][];
  ownerSHA256:string;
};
const sha=(data:Buffer)=>createHash('sha256').update(data).digest('hex');
const load=(blob:Buffer)=>new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(blob).buffer,'');
function vertical(x:number,y:number,faces:typeof fit.hostFaces):number{
  let highest=-Infinity;
  for(const [[ax,ay,az],[bx,by,bz],[cx,cy,cz]] of faces){
    const dx=bx-ax,dy=by-ay,ex=cx-ax,ey=cy-ay,det=dx*ey-dy*ex;
    if(Math.abs(det)<1e-10)continue;
    const X=x-ax,Y=y-ay,s=(X*ey-Y*ex)/det,t=(dx*Y-dy*X)/det;
    if(Math.min(s,t)>=-1e-7&&s+t<=1+1e-7)highest=Math.max(highest,az+s*(bz-az)+t*(cz-az));
  }
  return highest;
}

test('one reference bay, four draw groups, and every rendered vertex follows the exact road host',async()=>{
  const owner=get('assets/'+POSEOK1068_HOST),bytes=get('assets/'+POSEOK1068_PAVING);
  assert.equal(sha(owner),fit.ownerSHA256);
  assert.equal(sha(owner),proof.ownerSHA256);
  assert.equal(sha(bytes),proof.modelSHA256);
  assert.equal(bytes.byteLength,proof.glbBytes);
  assert.ok(bytes.byteLength<570_000);
  assert.ok(proof.pieces>800 && proof.fitProbes===7421);
  const [{scene},{scene:host}]=await Promise.all([load(bytes),load(owner)]);
  scene.updateMatrixWorld(true);
  host.updateMatrixWorld(true);
  const ownerMesh=host.getObjectByName('Surface_Public_Asphalt_-1_0');
  assert.ok(ownerMesh instanceof Mesh);
  const pos=ownerMesh.geometry.getAttribute('position'),indices=ownerMesh.geometry.index;
  const v=new Vector3(), point=(i:number)=>{v.fromBufferAttribute(pos,indices?.getX(i)??i).applyMatrix4(ownerMesh.matrixWorld);return [v.x*1000,-v.z*1000,v.y*1000] as [number,number,number];};
  const key=(t:typeof fit.hostFaces[number])=>t.map(vtx=>vtx.map(n=>n.toFixed(5)).join('/')).sort().join('|');
  const extract=new Set(fit.hostFaces.map(key));
  for(let i=0;i<(indices?.count??pos.count)&&extract.size;i+=3)extract.delete(key([point(i),point(i+1),point(i+2)]));
  assert.equal(extract.size,0,'contact faces must be from the current web road');
  const [[ox,oy],[ex,ey]]=fit.datum,n=Math.hypot(ex-ox,ey-oy),ux=(ex-ox)/n,uy=(ey-oy)/n;
  let groups=0,triangles=0,points=0,tinted=0;
  scene.traverse(o=>{
    if(!(o instanceof Mesh))return;
    groups++;
    const p=o.geometry.getAttribute('position'),c=o.geometry.getAttribute('color');
    triangles+=(o.geometry.index?.count??p.count)/3;
    if(c){assert.equal(p.count,c.count);tinted++;}
    for(let i=0;i<p.count;i++){
      v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);
      const x=v.x*1000,y=-v.z*1000,dX=x-ox,dY=y-oy;
      const s=dX*ux+dY*uy,t=-dX*uy+dY*ux;
      assert.ok(s>=fit.srange[0]-.001&&s<=fit.srange[1]+.001&&t>=fit.trange[0]-.001&&t<=fit.trange[1]+.001);
      const delta=v.y*1000-vertical(x,y,fit.hostFaces);
      assert.ok(delta>.007&&delta<.035,`unsupported vertex ${i}: ${delta}`);
      points++;
    }
  });
  assert.equal(groups,4);
  assert.equal(tinted,1);
  assert.equal(triangles,proof.triangles);
  assert.ok(points>25_000);
});

test('never draw an inlay without the exact owner; both load orders and revision mismatch are reversible',()=>{
  const map=new Map<string,{visible:boolean;userData:Record<string,unknown>}>();
  const owner={visible:true,userData:{terminalPaintHostSha256:proof.ownerSHA256}};
  const paving={visible:true,userData:{poseok1068SHA:proof.modelSHA256}};
  assert.equal(syncPoseok1068Paving(proof,map,true),'fallback');
  map.set(POSEOK1068_PAVING,paving);
  assert.equal(syncPoseok1068Paving(proof,map,true),'fallback');
  assert.equal(paving.visible,false);
  map.set(POSEOK1068_HOST,owner);
  assert.equal(syncPoseok1068Paving(proof,map,false),'fallback');
  assert.equal(syncPoseok1068Paving(proof,map,true),'verified');
  owner.userData.terminalPaintHostSha256='stale';
  assert.equal(syncPoseok1068Paving(proof,map,true),'fallback');
  assert.equal(paving.visible,false);
  owner.userData.terminalPaintHostSha256=proof.ownerSHA256;
  assert.equal(syncPoseok1068Paving(proof,map,true),'verified');
  paving.userData.poseok1068SHA='stale';
  assert.equal(syncPoseok1068Paving(proof,map,true),'fallback');
  map.delete(POSEOK1068_PAVING);
  assert.equal(syncPoseok1068Paving(proof,map,true),'fallback');
});
