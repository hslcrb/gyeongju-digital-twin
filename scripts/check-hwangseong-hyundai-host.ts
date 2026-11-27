import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector2,Vector3,ShapeUtils} from 'three';
const sources={
 'gyeongju.glb':/^(?:motorway|trunk|primary|secondary|tertiary|residential|unclassified|service|living_street|pedestrian|footway)(?:$|[._])|(?:building|apartment|roof|block|건물|주택|아파트|옥상|황리단길.*묶음)/i,
 'city-detail.glb':/(?:building|street|roof|block|footprint|structures)/i,
 'road-network-central.glb':/^(?:Surface_|DeckEdge_|Marking_|Guard_)/,
 'road-streetscape.glb':/./
};
const xFactor=111320*Math.cos(35.832*Math.PI/180);
export const project=([lon,lat]:Point2):Point2=>[(lon-129.211)*xFactor,(lat-35.832)*111132];
const cross=(a:Point2,b:Point2,c:Point2)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
const edges=(p:Point2[])=>p.map((v,i)=>[v,p[(i+1)%p.length]] as const);
function intersect(T:Point2[],Q:Point2[]) {
 const inside=(q:Point2,p:Point2[])=>{const s=edges(p).map(([a,b])=>cross(a,b,q));return s.every(x=>x>=-1e-10)||s.every(x=>x<=1e-10);};
 return T.some(x=>inside(x,Q))||Q.some(x=>inside(x,T))||edges(T).some(([a,b])=>edges(Q).some(([c,d])=>cross(a,b,c)*cross(a,b,d)<0&&cross(c,d,a)*cross(c,d,b)<0));
}
function bounds(t:Point2[]):Bounds4{return [Math.min(...t.map(p=>p[0])),Math.max(...t.map(p=>p[0])),Math.min(...t.map(p=>p[1])),Math.max(...t.map(p=>p[1]))];}
const miss=(a:Bounds4,b:Bounds4)=>a[0]>b[1]||b[0]>a[1]||a[2]>b[3]||b[2]>a[3];
const hash=(b:Buffer)=>createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
export async function inspectExistingHousing(assetDir:string,plan:{buildings:{rings:Point2[][];building:string|number}[]}) {
 const forms=plan.buildings.map(building=>{
  const polygon=building.rings[0].slice(0,-1).map(project);
  const T=ShapeUtils.triangulateShape(polygon.map(v=>new Vector2(...v)),[]).map(t=>t.map(k=>polygon[k]));
  assert.equal(T.length,polygon.length-2);
  return {id:building.building,polygon,b:bounds(polygon),T};
 });
 const region=bounds(forms.flatMap(f=>f.polygon)),whole=new Box3(new Vector3(region[0]/1000,-1,-region[3]/1000),new Vector3(region[1]/1000,2,-region[2]/1000));
 const result:Record<string,{gitBlob:string;bytes:number;nearbyMeshes:number;trianglesChecked:number;names:string[];hits:Record<string,number>}>={},m=new Vector3();
 for(const [name,pattern] of Object.entries(sources)){
  const b=await readFile(join(assetDir,name));const G=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
  G.scene.updateMatrixWorld(true);
  let nearbyMeshes=0,trianglesChecked=0,names:string[]=[];
  const hits=Object.fromEntries(forms.map(f=>[f.id,0]));
  G.scene.traverse(o=>{
   if(!isMesh(o)||!pattern.test(o.name)||!new Box3().setFromObject(o).intersectsBox(whole))return;
   nearbyMeshes++;names.push(o.name);
   const v=o.geometry.attributes.position,I=o.geometry.index;
   const point=(j:number):Point2=>{m.fromBufferAttribute(v,I?.getX(j)??j).applyMatrix4(o.matrixWorld);return [m.x*1000,-m.z*1000];};
   for(let j=0;j<(I?.count??v.count);j+=3){
    const T=[point(j),point(j+1),point(j+2)];
    if(Math.abs(cross(T[0],T[1],T[2]))<1e-9)continue;
    trianglesChecked++;const bb=bounds(T);
    for(const f of forms)if(!miss(f.b,bb)&&f.T.some(q=>intersect(T,q)))hits[f.id]++;
   }
  });
  result[name]={gitBlob:hash(b),bytes:b.length,nearbyMeshes,trianglesChecked,names,hits};
 }
 return {sources:result,clear:Object.values(result).every(x=>Object.values(x.hits).every(n=>!n)),footprints:forms.map(f=>({id:f.id,boundsM:f.b})),centerTile:true};
}
if(import.meta.url===pathToFileURL(resolve(process.argv[1])).href){
 const p=JSON.parse(await readFile(process.argv[3],'utf8'));console.log(JSON.stringify(await inspectExistingHousing(process.argv[2],p),null,2));
}
