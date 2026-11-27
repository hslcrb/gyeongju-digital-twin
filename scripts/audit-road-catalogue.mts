/** Audit the rendered and editorial road geometry families, excluding non-road buildings. */
import {existsSync,readFileSync} from 'node:fs';
import {join} from 'node:path';
import {Vector3,Matrix4,Mesh,InstancedMesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const args=process.argv.slice(2);
const assets=args.find(a=>!a.startsWith('--'))||new URL('../assets/',import.meta.url).pathname;
const requireComplete=process.argv.includes('--require-complete');
type CatalogEntry=[string,string,RegExp];
interface GradeSample {eastNorthMetres:[number,number];gradePercent:number;mesh:string}
const catalogue:CatalogEntry[]=[
 ['gyeongju','regional-fallback',/^(?:motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service|pedestrian|footway)(?:$|_)/],
 ['city-detail','city-fallback',/^(streets|street[-_]?joints)/],
 ['gampo','coast-ground',/^감포[_ ]도로/],
 ['gampo-corridor','named-route-overlay',/^(?:국도4호선|감포연결|OSM_교량)/],
 ...['central','northwest','northeast','southwest','southeast'].map((k):CatalogEntry=>['road-network-'+k,'citywide-detailed',/^(?:Surface|DeckEdge)_/]),
 ['road-detail','markings-and-poles',/^(?:Marking|Lamp)_/],
 ['road-below-grade','editorial-underground',/^Underground_/],
 ['gyeongju-expressways','named-expressway',/^Expressway_/],
 ...['','-dong','-nam','-seo'].map((k):CatalogEntry=>['gyeongju'+k+'-toll','named-toll-yard',/광장.*asphalt|asphalt|차로[_ ]구획/i]),
 ['road-streetscape','street-furniture-and-paving',/pav|curb|kerb|asphalt|Road_section/i],
 ['poseok-lane-markings','poseok-painted-detail',/^Inferred/],
 ['terminal-crossing-paint','terminal-painted-detail',/Paint|Zebra|Stripe|White/i],
];

const approxBirdRegion=[4.15,-2.42,5.1,-1.60]; // GLB world X/Z km; NOT a confirmed screenshot camera.
const v1=new Vector3(),v2=new Vector3(),v3=new Vector3(),a=new Vector3(),b=new Vector3(),normal=new Vector3(),world=new Matrix4();
const output=[],missing=[];
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
for(const [name,family,match] of catalogue){
 const path=join(assets,name+'.glb');
 if(!existsSync(path)){missing.push(name);continue;}
 const disk=readFileSync(path);
 const {scene}=await loader.parseAsync(Uint8Array.from(disk).buffer,'');
 scene.updateMatrixWorld(true);
 let meshes=0,instances=0,triangles=0,upwardTriangles=0,grade10=0,grade30=0;
 let trial=0,trial10=0,trial30=0;
 const trialNodes=new Map<string,number>(),top:GradeSample[]=[];const bounds=[Infinity,Infinity,-Infinity,-Infinity];
 scene.traverse(obj=>{
   if(!(obj instanceof Mesh)||!match.test(obj.name)&&!match.test(obj.parent?.name ?? ''))return;
   meshes++;const p=obj.geometry.getAttribute('position'),idx=obj.geometry.index,N=idx?.count??p.count;
   if(!p)return;
   const i=(k:number)=>idx?idx.getX(k):k;
   for(let phase=0;phase<(obj instanceof InstancedMesh?obj.count:1);phase++){
    instances++;
    if(obj instanceof InstancedMesh){obj.getMatrixAt(phase,world);world.premultiply(obj.matrixWorld);}
    else world.copy(obj.matrixWorld);
    for(let k=0;k+2<N;k+=3){
     triangles++;
     v1.fromBufferAttribute(p,i(k)).applyMatrix4(world);
     v2.fromBufferAttribute(p,i(k+1)).applyMatrix4(world);
     v3.fromBufferAttribute(p,i(k+2)).applyMatrix4(world);
     const g=normal.crossVectors(a.subVectors(v2,v1),b.subVectors(v3,v1));
     const h=Math.hypot(g.x,g.z),dy=Math.abs(g.y);
     // Skip vertical/rim faces and inverted bottom faces. This is absolute
     // triangle plane grade, not a verified road's longitudinal or cross grade.
     if(g.y<=1e-14||dy/Math.hypot(dy,h)<.40)continue;
     upwardTriangles++;
     const grade=100*h/dy;
     grade10+=+(grade>=10);grade30+=+(grade>=30);
     const E=(v1.x+v2.x+v3.x)/3,Z=(v1.z+v2.z+v3.z)/3;
     bounds[0]=Math.min(bounds[0],E);bounds[1]=Math.min(bounds[1],Z);
     bounds[2]=Math.max(bounds[2],E);bounds[3]=Math.max(bounds[3],Z);
     const [x0,z0,x1,z1]=approxBirdRegion;
     if(E<x0||E>x1||Z<z0||Z>z1)continue;
     trial++;
     trial10+=+(grade>=10);trial30+=+(grade>=30);
     trialNodes.set(obj.name,(trialNodes.get(obj.name)||0)+1);
     if(grade>=24){top.push({eastNorthMetres:[+(E*1000).toFixed(2),+(-Z*1000).toFixed(2)],gradePercent:+grade.toFixed(1),mesh:obj.name});top.sort((a,b)=>b.gradePercent-a.gradePercent);if(top.length>5)top.pop();}
   }}
 });
 output.push({asset:name,family,bytes:disk.length,meshes,instances,triangles,upwardTriangles,grade10,grade30,
  centroidBoundsWorldKm:Number.isFinite(bounds[0])?bounds.map(x=>+x.toFixed(5)):null,
  birdparkCandidateWindow:{trial,trial10,trial30,names:[...trialNodes.keys()],representativeHighGrades:top}});
}
const fullyAudited=!missing.length;
console.log(JSON.stringify({fullyAudited,missing,method:'upward triangle plane % pitch; not direction-specific and excludes near-vertical walls',birdparkCandidateBoundsWorldKm:approxBirdRegion,roads:output},null,2));
if(requireComplete&&!fullyAudited){console.error('Road catalogue incomplete; no complete-city result.');process.exitCode=2;}
