import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {readFile,mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {Raycaster, Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {isMesh} from './build-geometry-types.ts';
import {sameVerifiedWall,type deriveDaereungwonWall} from './derive-daereungwon-wall-spans.ts';
const base=new URL('../',import.meta.url);
const assets=process.argv[2]??fileURLToPath(new URL('assets/',base));
const plan=process.argv[3]??new URL('data/daereungwon-stonewall-plan.json',base);
const model=process.argv[4]??new URL('assets/daereungwon-stonewall-city.glb',base);
const P=JSON.parse(await readFile(plan,'utf8')) as Awaited<ReturnType<typeof deriveDaereungwonWall>> & {osmWay:number};
assert.equal(P.osmWay,42435919);
assert.equal(P.resolvedSpans.length,5);
assert.equal(P.resolvedSpans.filter(x=>x.connector).length,2);
assert(P.totalLengthM>=360&&P.totalLengthM<380);assert(P.baselineSafetyM>=.30);
const dir=await mkdtemp(join(tmpdir(),'daereungwon-wall-regression-'));
try {
 const out=join(dir,'actual.json');
 execFileSync(process.execPath,[fileURLToPath(new URL('./derive-daereungwon-wall-spans.ts',import.meta.url)),assets,plan.toString().replace(/^file:\/\//,''),out],{encoding:'utf8'});
 assert(sameVerifiedWall(JSON.parse(await readFile(out,'utf8')),P),'The exact current four GLBs must support every authored wall span');
} finally {await rm(dir,{recursive:true,force:true})}
async function load(path:string|URL){
 const b=await readFile(path),r=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 r.scene.updateMatrixWorld(true);return {...r,bytes:b.length};
}
const [{scene,parser,bytes},{scene:host}]=await Promise.all([load(model),load(join(assets,'city-detail.glb'))]);
assert(bytes<=2000000);assert.equal(parser.json.images?.length??0,0);
assert(parser.json.extensionsRequired.includes('EXT_meshopt_compression'));
assert.equal(scene.getObjectByName('daereungwon-stonewall-focus')!.userData.osm_way,42435919);
const parts=['IrregularCore','IndividualFacingStones','ContinuousRoof','ShapedRoofTileCourses'].map(n=>scene.getObjectByName('DaereungwonWall_'+n)!);
assert(parts.every(Boolean));
const points=new Vector3(), anchors=P.resolvedSpans;
const terrain=host.children.filter(o=>isMesh(o)&&/^terrain/.test(o.name));
const t=new Map();let tris=0,edgeProbes=0,maxBankM=0;
scene.traverse(o=>{
 if(!isMesh(o))return;
 const a=o.geometry.attributes.position;tris+=(o.geometry.index?.count??a.count)/3;
 for(let j=0;j<a.count;j+=31){
  points.fromBufferAttribute(a,j).applyMatrix4(o.matrixWorld);
  const x=points.x*1000,y=-points.z*1000;
  const best=Math.min(...anchors.map(({start:[a,b],end:[c,d],lengthM:w})=>{
    const u=((x-a)*(c-a)+(y-b)*(d-b))/(w*w), k=Math.max(0,Math.min(1,u));
    return Math.hypot(x-a-k*(c-a),y-b-k*(d-b));
  }));
  assert(best<=P.wallHalfWidthMaxM+.035,JSON.stringify({best,x,y}));
  maxBankM=Math.max(maxBankM,best);edgeProbes++;
 }
});
assert(edgeProbes>3000&&tris>=100000&&tris<220000);
const r=new Raycaster(), down=new Vector3(0,-1,0);
let topSamples=0,lo=Infinity,hi=-Infinity;
for(const {start:[x,y],end:[u,v],lengthM:L} of anchors){
 const steps=Math.max(2,Math.round(L/1.13));
 for(let i=0;i<steps;i++){
   const k=(i+.43)/steps;
   r.set(new Vector3((x+(u-x)*k)/1e3,.2,-(y+(v-y)*k)/1e3),down);
   const terrainTop=r.intersectObjects(terrain,false)[0];
   const roof=r.intersectObjects(parts.slice(2),true)[0];
   assert(terrainTop&&roof,JSON.stringify({x,y,k}));
   const gap=1000*(roof.point.y-terrainTop.point.y);
   lo=Math.min(lo,gap);hi=Math.max(hi,gap);topSamples++;
   assert(gap>1.49&&gap<1.82,JSON.stringify({x,y,k,gap}));
 }
}
assert(topSamples>=320);
console.log(JSON.stringify({bytes,triangleCount:tris,previewClearanceTriangles:P.checkedTriangles,postFitProbes:edgeProbes,
 halfWidthMaxM:maxBankM,roofGradeProbeCount:topSamples,roofGradeMinMaxM:[lo,hi],immutableProofRevisions:P.revisions,sceneEditableHierarchy:true}));
