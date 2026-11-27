export type Point=readonly [x:number,y:number];
type Ring=readonly Point[];
export type ReviewGrade='same-id'|'shape-review'|'unverified';
export type Unit={id:string;name:string;kind:'읍'|'면'|'동';polygons:readonly (readonly Ring[])[]};
export type Candidate={id:string;tag:string;east:number;north:number;status:ReviewGrade;levels:number|null;height:number|null};
type Bucket={id:string;name:string;kind:Unit['kind']|'unassigned';sameId:number;shapeReview:number;unverified:number;ruralResidential:number;withHeightHint:number;batches16:number[][]};
const ruralTags=new Set(['house','detached','residential','farm','bungalow','semidetached_house','terrace']);
const candidateStates:Readonly<Record<string,ReviewGrade>>=Object.freeze({
 'shape-consistent-id':'same-id','shape-overlap-different-id':'shape-review','shape-review-id':'shape-review',
 'partial-overlap-review':'shape-review','no-match-in-base-sources':'unverified'
});
function scalar(value:unknown):number|null{
 if(value===null)return null;
 if(typeof value!=='number'||!Number.isFinite(value))throw Error('Invalid source scalar');
 return value;
}
export function decodeBuildingReviewRow(row:unknown):Candidate{
 if(!Array.isArray(row)||row.length<8)throw Error('Invalid review row');
 const [id,tag,status,,ex,nth,l,h]=row as unknown[];
 if(typeof id!=='string'||!/^[wr]\d+$/.test(id)||typeof tag!=='string'||!tag||typeof status!=='string'||!Object.hasOwn(candidateStates,status))
  throw Error('Invalid review row identity');
 const east=scalar(ex),north=scalar(nth),levels=scalar(l),height=scalar(h);
 if(east===null||north===null)throw Error('Missing projected position');
 return {id,tag,status:candidateStates[status],east,north,levels,height};
}
function ringContains(ring:Ring,[x,y]:Point):boolean{
 let inside=false;
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const [u,v]=ring[i],[s,t]=ring[j];
  if((v>y)!==(t>y)&&x<(s-u)*(y-v)/(t-v)+u)inside=!inside;
 }
 return inside;
}
function lonLat(east:number,north:number):Point{
 return [129.211+east/(111320*Math.cos(35.832*Math.PI/180)),35.832+north/111132];
}
function supports(q:Unit,point:Point):boolean{
 return q.polygons.some(([shell,...holes])=>!!shell&&ringContains(shell,point)&&!holes.some(h=>ringContains(h,point)));
}

/** Review ordering only. Never selects a layer for display or declares an unknown house absent. */
export function buildReviewQueue(candidates:readonly Candidate[],units:readonly Unit[]){
 if(new Set(units.map(u=>u.id)).size!==units.length)throw Error('Duplicate unit ID');
 const claimed=new Set<string>();
 const make=(id:string,name:string,kind:Bucket['kind']):Bucket=>({id,name,kind,sameId:0,shapeReview:0,unverified:0,ruralResidential:0,withHeightHint:0,batches16:[]});
 const unassigned=make('unassigned','경계 또는 미분류','unassigned');
 const rows=units.map(u=>make(u.id,u.name,u.kind));const bins=new Map([...rows,unassigned].map(b=>[b.id,new Map<string,number[]>()]));
 for(const c of [...candidates].sort((a,b)=>a.id.localeCompare(b.id,'en'))){
  if(claimed.has(c.id))throw Error('Duplicate source ID '+c.id);claimed.add(c.id);
  const point=lonLat(c.east,c.north);
  const owners=units.flatMap((u,i)=>supports(u,point)?[i]:[]);
  const b=owners.length===1?rows[owners[0]]:unassigned;
  if(c.status==='same-id')b.sameId++;
  if(c.status==='shape-review')b.shapeReview++;
  if(c.status!=='unverified')continue;
  b.unverified++;
  if((b.kind==='읍'||b.kind==='면')&&ruralTags.has(c.tag))b.ruralResidential++;
  if(c.levels!==null||c.height!==null)b.withHeightHint++;
  const east=Math.floor(c.east/500),north=Math.floor(c.north/500),key=east+','+north;
  const g=bins.get(b.id)!;
  const first=g.get(key);
  if(first)first[2]++;
  else g.set(key,[east,north,1]);
 }
 for(const b of [...rows,unassigned]){
  b.batches16=[...bins.get(b.id)!.values()].sort((a,b)=>b[2]-a[2]||a[0]-b[0]||a[1]-b[1]).slice(0,16);
 }
 return {candidateCount:claimed.size,units:[...rows,unassigned],cellMetres:500,
  interpretation:'unverified comes from three base source datasets; a rendered masonry and road survey is still required'};
}
