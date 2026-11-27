import {Box3,Vector3,type Mesh,type Object3D,type Material} from 'three';
import type {WalkSample} from './walk-motion';

type Kind='paved'|'grass'|'water'|'protected';
type View={mesh:Mesh;kind:Kind;bounds:Box3;cells?:Map<number,Face[]>;wide?:Face[]};
type Face={a:Vector3;b:Vector3;c:Vector3;det:number;slot:number};
const cell=.025,ix=(v:number)=>Math.floor(v/cell);
const cellKey=(x:number,z:number)=>(x+16384)*32768+z+16384;
const tolerance=.00013;

function classify(node:Mesh):Kind|undefined{
  const id=[node.name,node.parent?.name??''].join(' ');
  const mats=Array.isArray(node.material)?node.material:[node.material];
  const names=mats.map(m=>m.name).join(' ');
  if(/수역|수평면|LakeWaterSurface|^EastSea|(?:^|[_ ])(?:Water|RiverWater)(?:$|[_. ])|[Rr]iver[_ ]water/.test(id)||
      mats.length===1&&/^(?:water|water surface)$/i.test(names))return 'water';
  if(/(?:Royal_Mound|GrassMound_Exterior|대릉원_고분_개념|mapped-tomb-relief|tumulus-\d+.*mound|석빙고.*봉토)/i.test(id))return 'protected';
  if(/(?:^mapped-greenlawn|(?:^|[_ ])(?:Ground_Grass|Walkable_Grass|Terrain_Grass)(?:$|[_. ])|LowPlantingEdges_Grass|PublicSurrounding_SouthPlantedBand_Lawn)/i.test(id))return 'grass';
  // Quantized GLBs can wrap the only walk-support mesh in a named parent.
  if(node.name==='Surface_Public_Poseok_Sidewalk_Support'||node.parent?.name==='Surface_Public_Poseok_Sidewalk_Support')return 'paved';
  if(/^(?:Surface_Public_|DongToll_Closed_Pavement|terrainCityHall_PublicForecourt_Paving|streets|Wolji_Walkway|Gyerim_walkway|CityHall_Public_(?:Parking|Paving)|CityHallParking|PublicSurrounding_AsphaltExactGrade)|(?:^| )Expressway_(?:Ramp|Main|Bridge)_/.test(id)){
    if(/^(?:Underground|Marking|Guard|DeckEdge)/.test(node.name)||/pavement section|parapet|paint/.test(names))return;
    return 'paved';
  }
}
function visible(node:Object3D){
  for(let p:Object3D|null=node;p;p=p.parent)if(!p.visible)return false;
  return true;
}
function materialAt(mat:Material,x:number,z:number){
  if(!mat.visible||mat.opacity<.02)return false;
  const cuts=mat.userData.cityCutWindows as readonly (readonly number[])[]|undefined;
  return !cuts?.some(([a,b,c,d])=>x>a&&x<c&&z>b&&z<d);
}

export function createWalkSurfaces(ground:(x:number,z:number)=>number|undefined){
  const seen=new WeakSet<Object3D>();
  const pending:Object3D[]=[];
  const byNear=new Map<number,View[]>(),wide:View[]=[];
  const coarseCell=(n:number)=>Math.floor(n/.25);
  // Most objects never become support candidates. Triangle indexing remains
  // lazy until walking, to preserve overview load time and memory.
  function add(layer:Object3D){
    if(seen.has(layer))return;
    seen.add(layer);pending.push(layer);
  }
  function collect(layer:Object3D){
    layer.updateWorldMatrix(true,true);
    layer.traverse(node=>{
      const mesh=node as Mesh;
      if(!mesh.isMesh||'isInstancedMesh' in mesh)return;
      const kind=classify(mesh);
      if(!kind||!mesh.geometry?.attributes.position)return;
      if(!mesh.geometry.boundingBox)mesh.geometry.computeBoundingBox();
      const bounds=mesh.geometry.boundingBox!.clone().applyMatrix4(mesh.matrixWorld);
      if(bounds.isEmpty())return;
      // Existing views already store fixed world bounds. Append new views in
      // the original layer/traversal order and keep their lazy face caches.
      const view={mesh,kind,bounds};
      const {min,max}=bounds,l=coarseCell(min.x),r=coarseCell(max.x),s=coarseCell(min.z),n=coarseCell(max.z);
      if((r-l+1)*(n-s+1)>110){wide.push(view);return;}
      for(let z=s;z<=n;z++)for(let x=l;x<=r;x++){
        const k=cellKey(x,z),bin=byNear.get(k);if(bin)bin.push(view);else byNear.set(k,[view]);
      }
    });
  }
  function bake(v:View){
    const m=v.mesh,g=m.geometry,p=g.attributes.position,id=g.index;
    const vert=(i:number)=>new Vector3().fromBufferAttribute(p,id?.getX(i)??i).applyMatrix4(m.matrixWorld);
    const cells=new Map<number,Face[]>(),wide:Face[]=[];
    for(let i=g.drawRange.start,n=Math.min(id?.count??p.count,g.drawRange.start+g.drawRange.count);i+2<n;i+=3){
      const a=vert(i),b=vert(i+1),c=vert(i+2);
      const det=(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);
      if(Math.abs(det)<1e-12||v.kind==='paved'&&det>0)continue; // upward paving faces only
      const slot=Array.isArray(m.material)?g.groups.find(r=>i>=r.start&&i+2<r.start+r.count)?.materialIndex??0:0;
      const f={a,b,c,det,slot};
      const x0=ix(Math.min(a.x,b.x,c.x)),x1=ix(Math.max(a.x,b.x,c.x));
      const z0=ix(Math.min(a.z,b.z,c.z)),z1=ix(Math.max(a.z,b.z,c.z));
      if((x1-x0+1)*(z1-z0+1)>80){wide.push(f);continue;}
      for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
        const k=cellKey(x,z),bin=cells.get(k);if(bin)bin.push(f);else cells.set(k,[f]);
      }
    }
    v.cells=cells;v.wide=wide;
  }
  function sample(x:number,z:number,maxGround=Infinity):WalkSample|undefined{
    if(!Number.isFinite(x+z)||Math.abs(x)>250||Math.abs(z)>250)return;
    for(const layer of pending)collect(layer);
    pending.length=0;
    let water=-Infinity,road=-Infinity,grass=-Infinity,protectedArea=-Infinity;
    const key=cellKey(ix(x),ix(z));
    function measure(v:View){
      const {min,max}=v.bounds;
      if(x<min.x||x>max.x||z<min.z||z>max.z||!visible(v.mesh))return;
      if(!v.cells)bake(v);
      const record=({a,b,c,det,slot}:Face)=>{
        const s=((x-a.x)*(c.z-a.z)-(z-a.z)*(c.x-a.x))/det;
        const t=((b.x-a.x)*(z-a.z)-(b.z-a.z)*(x-a.x))/det;
        if(s< -1e-8||t< -1e-8||s+t>1+1e-8)return;
        const y=a.y+s*(b.y-a.y)+t*(c.y-a.y);
        const m=Array.isArray(v.mesh.material)?v.mesh.material[slot]:v.mesh.material;
        if(!m||!materialAt(m,x,z))return;
        if(v.kind==='paved'&&y<=maxGround)road=Math.max(road,y);
        if(v.kind==='water')water=Math.max(water,y);
        if(v.kind==='grass')grass=Math.max(grass,y);
        if(v.kind==='protected')protectedArea=Math.max(protectedArea,y);
      };
      for(const f of v.cells!.get(key)??[])record(f);
      for(const f of v.wide!)record(f);
    }
    for(const v of byNear.get(cellKey(coarseCell(x),coarseCell(z)))??[])measure(v);
    for(const v of wide)measure(v);
    const base=ground(x,z);
    const height=Math.max(base??-Infinity,road);
    if(!Number.isFinite(height))return water> -Infinity?{height:water,blocked:'water'}:undefined;
    if(water>=height-tolerance&&road<=water+tolerance)return {height,blocked:'water'};
    if(protectedArea>=height-.001)return {height,blocked:'protected'};
    return {height,grass:road<(base??-Infinity)-.00005&&Math.abs(grass-height)<.00048};
  }
  return {add,sample};
}
