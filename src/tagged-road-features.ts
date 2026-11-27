import {Box3,Vector3,type Group,type Mesh,type Object3D} from 'three';

export const TAGGED_ROAD_FEATURE_ASSET='tagged-road-features.glb';
export const TAGGED_ROAD_HOST='road-network-central.glb';
export const TAGGED_ROAD_CONTEXT=['northwest','northeast','southwest','southeast','central'].map(n=>`road-network-${n}.glb`);
const sourceLayer='road-detail.glb';
const visualRevision='7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c';
const normalizeCandidate=/^Tagged_Zebra_(539994236|539994237|539994240)$/;
const normalizeExisting=/^Marking_(MappedZebra|MarkedCrossing_PatternUnknown)/;
type VisibleStatus='pending'|'mismatch'|'overlap'|'partial'|'verified';

export function legacyCrossingAabbTouches(
 p:readonly [number,number],q:readonly [number,number],r:readonly [number,number],
 bound:readonly [number,number,number,number],
){
 const [x0,z0,x1,z1]=bound,T=[p,q,r];
 if(T.every(x=>x[0]<x0)||T.every(x=>x[0]>x1)||T.every(x=>x[1]<z0)||T.every(x=>x[1]>z1))return false;
 for(let k=0;k<3;k++){
  const a=T[k],b=T[(k+1)%3],x=b[1]-a[1],z=a[0]-b[0];
  const projections=T.map(v=>v[0]*x+v[1]*z);
  if(Math.max(...projections)<x*(x>=0?x0:x1)+z*(z>=0?z0:z1)-1e-12 ||
     Math.min(...projections)>x*(x>=0?x1:x0)+z*(z>=0?z1:z0)+1e-12)return false;
 }
 return true;
}
type Rect=readonly [number,number,number,number];
const cache=new WeakMap<Group,{count:number;rects:Map<string,boolean>}>();
const v=new Vector3();
function geometryConflict(scene:Group,id:string,rect:Rect){
 let m=cache.get(scene);if(!m)cache.set(scene,m={count:0,rects:new Map()});
 if(m.rects.has(id))return {checked:m.count>0,hit:m.rects.get(id)!};
 scene.updateMatrixWorld(true);
 let hit=false,checked=0;
 scene.traverse(o=>{
  const node=o as Mesh;
  if(!node.isMesh||!normalizeExisting.test(node.name))return;
  const geom=node.geometry,set=geom.getAttribute('position'),idx=geom.getIndex();
  const n=idx?.count??set?.count??0;
  if(!set||n===0||n%3) return;
  checked++;
  const point=(i:number)=>{v.fromBufferAttribute(set,idx?.getX(i)??i).applyMatrix4(node.matrixWorld);return [v.x,v.z] as const;};
  for(let i=0;i<n&&!hit;i+=3)
   hit=legacyCrossingAabbTouches(point(i),point(i+1),point(i+2),rect);
 });
 m.count=checked;m.rects.set(id,hit);
 return {checked:checked>0,hit};
}
const finalBoxes=new WeakMap<Object3D,Rect>();
export function syncTaggedRoadFeatures(layers:ReadonlyMap<string,Group>):VisibleStatus{
 const patch=layers.get(TAGGED_ROAD_FEATURE_ASSET);
 if(!patch)return 'pending';
 patch.visible=false;
 const central=layers.get(TAGGED_ROAD_HOST),legacy=layers.get(sourceLayer);
 if(!central||!legacy||!TAGGED_ROAD_CONTEXT.every(tile=>layers.has(tile)))return 'pending';
 const root=patch.getObjectByName('TaggedRoadFeatures_RoadAnchor');
 if(!root||root.userData.visual_only!==true||root.userData.authoritative_road_sha256!==visualRevision||
    central.userData.terminalPaintHostSha256!==visualRevision)return 'mismatch';
 const nodes=root.children.filter(x=>normalizeCandidate.test(x.name));
 if(nodes.length!==3||new Set(nodes.map(n=>n.name)).size!==3)return 'mismatch';
 patch.updateMatrixWorld(true);
 let accepted=0;
 for(const n of nodes){
  let rect=finalBoxes.get(n);
  if(!rect){
   const box=new Box3().setFromObject(n,true);
   if(box.isEmpty()||[...box.min.toArray(),...box.max.toArray()].some(x=>!Number.isFinite(x)))return 'mismatch';
   rect=[box.min.x-.00075,box.min.z-.00075,box.max.x+.00075,box.max.z+.00075];finalBoxes.set(n,rect);
  }
  const result=geometryConflict(legacy,n.name,rect);
  if(!result.checked)return 'pending';
  n.visible=!result.hit;
  if(n.visible)accepted++;
 }
 // Bollards on an independently verified public footpath remain visible even
 // if a newer legacy ribbon has since acquired a crossing in this window.
 patch.visible=true;
 return accepted===nodes.length?'verified':accepted===0?'overlap':'partial';
}
