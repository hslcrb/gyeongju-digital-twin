import type {Object3D} from 'three';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {Mesh,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {inspectGeunhwaGrade} from '../scripts/geunhwa-grade-road-readiness.ts';
const fixture=resolve(process.env.GEUNHWA_FIXTURE_ASSETS||'assets');
const [regional,school,grade]=await Promise.all([fixture+'/gyeongju.glb',fixture+'/geunhwa-middle-exterior.glb','assets/geunhwa-continuous-grade.glb'].map(f=>readFile(f)));
const parse=async (f:Buffer)=>{const s=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(f).buffer,'')).scene;s.updateMatrixWorld(true);return s;};
const [orig,newScene]=await Promise.all([parse(regional),parse(grade)]);
const region=orig.getObjectByName('경주시_전역_·_Copernicus_DSM');
const local=newScene.getObjectByName('Geunhwa_DSM_ContinuousApproach');
function z(obj:Object3D,x:number,y:number){return (new Raycaster(new Vector3(x/1000,1,-y/1000),new Vector3(0,-1,0)).intersectObject(obj,true)[0]?.point.y??NaN)*1000;}
assert(region&&local);
test('no near-site drawn pavement is injected; missing exact NE forces legacy',async ()=>{
 const v=await inspectGeunhwaGrade({regional,school,grade,northeast:Buffer.from('synthetic-fixture')});
 assert.equal(v.reason,'missing-exact-northeast-road');
 const m=await inspectGeunhwaGrade({regional,school,grade,northeast:undefined});assert.equal(m.ready,false);
 assert.equal(newScene.children.filter(o=>(o instanceof Mesh)).length,1);
});
test('80 neighboring perimeter rays match published regional terrain',()=>{
 const corners=[[1310,4265],[1530,4265],[1530,4450],[1310,4450]];
 const diffs=[];
 for(const [i,a] of corners.entries()){const b=corners[(i+1)%4];
  for(let j=0;j<20;j++){const t=(j+.5)/20,x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t;
    const sx=x===1310?x+.03:x===1530?x-.03:x, sy=y===4265?y+.03:y===4450?y-.03:y;
    diffs.push(Math.abs(z(region,sx,sy)-z(local,sx,sy)));
   }
 }
 const max=Math.max(...diffs);console.log('perimeter max virtual-m difference',max);assert.ok(max<.05);
});
test('new grade covers former missing inlay and ground lies underneath existing apron',()=>{
 for(const [x,y] of [[1440,4423],[1440,4410],[1440,4400],[1440,4296]])assert.ok(Number.isFinite(z(local,x,y)));
 for(const [x,y] of [[1394,4389],[1427,4389],[1440,4370],[1460,4389]])assert.ok(Math.abs(z(local,x,y)-91.575)<1,String([x,y,z(local,x,y)]));
});
test('mapped driveway grade is retained except for narrowly verified buried termination',async ()=>{
 const d=JSON.parse(await readFile('data/geunhwa-grade-context.odbl.json','utf8')) as typeof import("../data/geunhwa-grade-context.odbl.json");const p=d.approach.centerline;
 let n=0,max=0,cut=0;
 for(let i=1;i<p.length;i++)for(let j=0;j<40;j++){
  const u=j/40,x=p[i-1][0]*(1-u)+p[i][0]*u,y=p[i-1][1]*(1-u)+p[i][1]*u;
  if(x<=1310||x>=1530||y<=4265||y>=4450)continue;n++;
  const delta=z(region,x,y)-z(local,x,y);
  if(x>1360&&x<1410&&y>4288&&y<4332){cut=Math.max(cut,delta);continue;}
  max=Math.max(max,Math.abs(delta));
 }
 console.log('mapped driveway samples/max difference away from tip/terminating cut',n,max,cut);assert.ok(n>40&&max<.06&&cut>.4&&cut<3);
});

const northeastFile=process.env.GEUNHWA_EXACT_NE??resolve(fixture,'road-network-northeast.glb');
const exactNE=await readFile(northeastFile).catch(error=>{
 if(error.code!=='ENOENT'||process.env.GEUNHWA_EXACT_NE)throw error;
 return null;
});
test('verified exact northeast tile shows all sampled original roads after localized cut',{skip:!exactNE},async ()=>{
 const northeast=exactNE;
 const m=await inspectGeunhwaGrade({regional,school,grade,northeast:northeast??undefined});console.log(m);
 assert.equal(m.ready,true);assert.equal(m.count,2309);assert.equal(m.buried,0);assert.equal(m.tooClose,0);assert.equal(m.miss,0);
});
