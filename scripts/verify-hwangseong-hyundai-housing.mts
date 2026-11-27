import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {isMesh,type Point2} from './build-geometry-types.ts';
import {inspectExistingHousing} from './check-hwangseong-hyundai-host.ts';
const base=new URL('../',import.meta.url);
const rd=async <T,>(path:string):Promise<T>=>JSON.parse(await readFile(new URL(path,base),'utf8')) as T;
type Plan={siteNumbers:string[];buildings:(Parameters<typeof inspectExistingHousing>[1]['buildings'][number] & {levels:number;heightMeasuredM:number|null})[]};
type Metrics={windowsModeled:boolean;groundsModified:boolean;buildings:{building:string|number;osmWay:number;shellBaseZMetres:number;xy:Point2[];roofZMetres:number;exteriorRiseM:number}[]};
type HostProof={footprints:unknown;sources:Record<string,{gitBlob:string}>};
const P=await rd<Plan>('data/hwangseong-hyundai1-plan.json'),M=await rd<Metrics>('data/hwangseong-hyundai1-metrics.json');
const assets=process.argv[2]??fileURLToPath(new URL('assets/',base));
const actual=await inspectExistingHousing(assets,P);
const baseline=await rd<HostProof>('data/hwangseong-hyundai1-host-proof.json');
assert.deepEqual(actual.footprints,baseline.footprints);
for(const [name,value] of Object.entries(baseline.sources))if(name!=='city-detail.glb')assert.equal(actual.sources[name].gitBlob,value.gitBlob);
assert.equal(actual.clear,true);
assert.deepEqual(P.siteNumbers,['101','102']);
assert(P.buildings.every(x=>x.levels===15&&x.heightMeasuredM===null));
assert.equal(M.windowsModeled,false);assert.equal(M.groundsModified,false);
async function model(path:string|URL){
 const b=await readFile(path),l=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 l.scene.updateMatrixWorld(true);return {...l,bytes:b.length};
}
const [{scene,parser,bytes},{scene:host}]=await Promise.all([model(new URL('assets/hwangseong-hyundai1-exterior.glb',base)),model(join(assets,'gyeongju.glb'))]);
assert(bytes<40000&&!parser.json.images?.length&&parser.json.extensionsRequired.includes('EXT_meshopt_compression'));
const d=new Vector3(0,-1,0),r=new Raycaster(),pos=new Vector3(),ground=host.children.filter(o=>isMesh(o)&&/DSM/.test(o.name));
let probes=0,roofChecks=0,voidChecks=0,before=Infinity,after=-Infinity,glbTris=0,objects=0;
scene.traverse(o=>{if(isMesh(o)){glbTris+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;objects++;}});
for(const b of M.buildings){
 const stem='HwangseongHyundai_'+b.building+'_', hull=scene.getObjectByName(stem+'AuditedFoundationToFlatRoof'),foundation=scene.getObjectByName(stem+'DrapedFoundation');
 assert(hull&&foundation&&isMesh(foundation)&&hull.userData.osm_way===b.osmWay&&hull.userData.municipal_levels===15);
 const F=foundation.geometry.attributes.position;
 for(let i=0;i<F.count;i++){
   pos.fromBufferAttribute(F,i).applyMatrix4(foundation.matrixWorld);
   if(Math.abs(pos.y*1000-b.shellBaseZMetres)<.02)continue;
   r.set(new Vector3(pos.x,.300,pos.z),d);
   const support=r.intersectObjects(ground,false)[0];
   assert(support);
   const diff=1000*(pos.y-support.point.y);
   assert(diff<-.12&&diff>-.16,String(diff));
   before=Math.min(before,diff);after=Math.max(after,diff);probes++;
 }
 const Q=b.xy;
 const inside=(x:number,y:number)=>Q.reduce((a,[u,v],k)=>{const [s,t]=Q[(k+1)%Q.length];return a!==(v>y!==t>y&&x<(s-u)*(y-v)/(t-v)+u);},false);
 const loX=Math.min(...Q.map(x=>x[0])),hiX=Math.max(...Q.map(x=>x[0])),loY=Math.min(...Q.map(x=>x[1])),hiY=Math.max(...Q.map(x=>x[1]));
 for(let x=loX+.86;x<hiX-.2;x+=3.42)for(let y=loY+1.07;y<hiY-.2;y+=3.36){
  r.set(new Vector3(x/1e3,.4,-y/1e3),d);
  const top=r.intersectObject(hull,true)[0];
  if(inside(x,y)){
    assert(top);assert(Math.abs(top.point.y*1000-b.roofZMetres)<.012);roofChecks++;
  } else {assert(!top);voidChecks++;}
 }
}
assert(probes>=300&&roofChecks>150&&voidChecks>170);
console.log(JSON.stringify({triangles:glbTris,packedBytes:bytes,visibleGLBMeshPrimitives:objects,footingsChecked:probes,
 modelHeightFromShellM:M.buildings[0].exteriorRiseM,foundationAboveTerrainMetres:[before,after],
 roofInteriorProbes:roofChecks,roofEmptyPolygonProbes:voidChecks,crossLayerProofTriangles:Object.values(actual.sources).reduce((n,x)=>n+x.trianglesChecked,0),
 optionalExposure:true,realFullCityCoverage:false}));
