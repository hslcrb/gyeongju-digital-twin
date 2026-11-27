import {glbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import {Mesh, type Object3DEventMap, Object3D} from 'three';
import T from 'node:test';
import A from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {Vector3,Raycaster,DoubleSide,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=new URL('../',import.meta.url);
const src=parseFixture<typeof import('../data/bonghwangdae-exterior.odbl.json')>(read(new URL('data/bonghwangdae-exterior.odbl.json',root)).toString('utf8'));
const place=parseFixture<typeof import('../src/bonghwangdae-place.json')>(read(new URL('src/bonghwangdae-place.json',root)).toString('utf8'))[0];
const bytes=read(new URL('assets/bonghwangdae-exterior.glb',root));
const j=glbFixture(bytes);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
scene.updateMatrixWorld(true);
const get=(prefix: string)=>{const a: Object3D<Object3DEventMap>[]=[];scene.traverse(o=>{if((prefix ? o.name.startsWith(prefix) : (o instanceof Mesh)))a.push(o)});return a;};
const m=get('봉황대_봉분')[0], all=get('');
const bbox=new Box3().setFromObject(m); const {min,max}=bbox;
const ray=(x:number,y:number,ob:Object3D[],from=1,to=-1)=>new Raycaster(new Vector3(x/1000,from,-y/1000),new Vector3(0,to,0),0,2).intersectObjects(ob,true)[0]?.point.y*1000;
const close=(a: number,b: number,t=.035)=>A.ok(Math.abs(a-b)<t,`${a} != ${b}, error ${a-b}`);
T('mapped mound stays on its exact footprint; height 21.1m not doubled; 16 nearby Daereungwon mounds are not in this model',()=>{
 const [x0,y0,x1,y1]=src.moundBoundsM;
 close(min.x*1000,x0);close(max.x*1000,x1);close(-max.z*1000,y0);close(-min.z*1000,y1);
 const focus=scene.getObjectByName('bonghwangdae-focus');A.ok(focus);const base=focus.position.y*1000;
 A.ok(max.y*1000-base>21.05&&max.y*1000-base<21.35);
 A.ok(src.distanceFromDaereungwonM>140);A.equal(src.moundWay,382249600);
 A.equal(all.length,13);A.deepEqual(place.xy.map(x=>+x.toFixed(4)),src.center.map(x=>+x.toFixed(4)));
 A.equal(j.images?.length||0,0);
});
T('crest is solid with a shallow depression, no paths or openings up the mound, roots at authored bright surface',()=>{
 const [x,y]=src.center;const high=ray(x-1.4,y+.65,[m]);const dip=ray(x+.62,y+1.25,[m]);
 A.ok(high-dip>.30&&high-dip<1.0);
 A.ok(Number.isFinite(ray(x,y,[m],.06,1)),'sealed bottom');
 A.ok(!Number.isFinite(ray(x,y,get('봉황대_외곽'))));
 const paths=get('봉황대_외곽'),plaza=get('봉황대_동편');
 A.equal(paths.length,1);A.equal(plaza.length,1);
 A.ok(Number.isFinite(ray(45,1050,plaza)));
 const treeMeshes=get('고목_');A.equal(treeMeshes.length,8);
 for(const [idx,{xy}] of src.trees.entries()){
  const trunk=get(`고목_${idx+1}_줄기`)[0], solid=ray(xy[0],xy[1],[m]), b=new Box3().setFromObject(trunk);
  A.ok(b.min.y*1000<solid&&b.max.y*1000>solid+8);
  const leaves=get(`고목_${idx+1}_개별`)[0].children[0];A.ok(leaves instanceof Mesh&&(leaves.geometry.index?.count??0)/3>10000);
 }
 for(const mesh of all){A.ok(mesh instanceof Mesh);const ns=mesh.geometry.getAttribute('normal');A.ok(ns&&ns.count>0);}
});
const cityURL=new URL('assets/city-detail.glb',root);
const oldRoot=process.env.BONGHWANGDAE_REPO ? new URL('file://'+process.env.BONGHWANGDAE_REPO.replace(/\/$/,'')+'/assets/city-detail.glb') : cityURL;
T('city-detail replacement rectangle cannot cut neighboring proxy mound faces',async()=>{
  let raw;try{raw=read(oldRoot);}catch(e){if(e instanceof Error&&'code' in e&&e.code==='ENOENT')return;throw e;}
  const {scene:city}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
  city.updateMatrixWorld(true);
  const old=city.getObjectByName('mapped-tomb-reliefearth');A.ok(old instanceof Mesh&&old.geometry.index);const a=old.geometry.getAttribute('position'),idx=old.geometry.index.array;
  const cut=[-.07215,-1.07058,.00708,-.99149], pts=[new Vector3(),new Vector3(),new Vector3()];
  let touches=0;
  for(let k=0;k<idx.length;k+=3){
    for(let i=0;i<3;i++)pts[i].fromBufferAttribute(a,idx[k+i]).applyMatrix4(old.matrixWorld);
    if(pts.every(p=>p.x<cut[0])||pts.every(p=>p.x>cut[2])||pts.every(p=>p.z<cut[1])||pts.every(p=>p.z>cut[3]))continue;
    A.ok(pts.every(p=>p.x>cut[0]&&p.x<cut[2]&&p.z>cut[1]&&p.z<cut[3]),'no neighbouring face crosses the cut');
    touches++;
  }
  A.equal(touches,142);
});
