import {Box3,Triangle,Vector3,type BufferGeometry,type Mesh,type Object3D,type Material} from 'three';

const span=.064, eps=1e-10;
const cell=(v:number)=>Math.floor(v/span);
const key=(x:number,z:number)=>x+':'+z;
// 60 cm camera radius in displayed-world units, in addition to the terrain
// clearance. No fat building bounding box or walls extending through the sky.
export const flightBodyRadius=.00060;
/** Include all four near-plane corners inside the swept sphere. */
export function flightCameraNear(fov:number,aspect:number,zoom=1){
  const vertical=Math.tan(fov*Math.PI/360)/Math.max(zoom,1e-3);
  return Math.min(.00035,.97*flightBodyRadius/Math.hypot(1,vertical,vertical*aspect));
}
const structure=/(?:^shop_|wall|roof|building|facade|external|exterior|station|hall|pavilion|gate(?:house)?|pagoda|tower|deck|bridge|canopy|column|door|window|parapet|solid|masonry|pylon|plinth|boundarystones|벽|지붕|외벽|건물|목가구|기단|석축|방파제|교량|데크|누각|등대|석탑|첨성대|종각|승강장|역사)/i;
const nonSolid=/(?:Copernicus|^(?:terrain|street|sea(?:_|$)|동해|수역|road[_-]?(?!(?:bridge|deck))|rail|motorway|residential|primary|secondary|tertiary|unclassified|service|footway|living_street)|_DSM|Terrain|^mapped-(?:green|trees|tomb-relief)|^garden|gravel|asphalt|pavers|paving|lawn|foliage|billboard|water|sand|beach|shadow|glasshighlight|glyph|GlassBackground|^sign|^label|Cable|TreeTrunk|Tree_)/i;
// Exact opaque mesh families in shipped assets whose modeling names omit a
// generic wall/roof label. Never classify a whole site, scenery or ground.
const provenShell=/^(?:02_Enclosure_(?:CreamShadow|BrickWarm)|04_BrickPiers_Brick(?:Warm|Dark|Light)|05_WestBrickWing_(?:BrickWarm|Mortar)|06_ClockBay_(?:BrickWarm|Mortar)|07_TurquoiseBay_(?:CreamShadow|WarmIvory|GlassDeep|GlassTeal)|Museum_(?:Historic_recessed_(?:upper|lower)_body|Historic_stone_colonnade|Art_stone_upper_volume|Special_low_volume|Wolji_dark_brick_body)|Hwarang_StoneCourse_DressedBlocks|Nokgok_(?:steel_main_55m_2|PSC_outer_[0-4]|pier_stem|pier_cap))$/;
export function isFlightSolid(node:Object3D){
  // These repeat over real raised structures and must not be discarded as
  // generic paving simply because their source material is asphalt.
  const rail=/^Expressway_Guard_(?:Bridge|Ramp|Slope)_(?:1|20|65)_metal(?:_tile_\d+)?$/;
  if(rail.test(node.name)||rail.test(node.parent?.name??''))return true;
  if(/^DongToll_Fixture_\d+$/.test(node.name)||/^PublicSurrounding_ForecourtBollards_/.test(node.name))return true;
  if(/^(?:DeckEdge_Bridge_|Expressway_Bridge_|OSM_교량_데크_메시)/.test(node.name))return true;
  if(provenShell.test(node.name))return true;
  if(nonSolid.test(node.name))return false;
  if(structure.test(node.name))return true;
  // Named grouped architectural assemblies have generated primitive names.
  for(let p=node.parent,depth=0;p&&p.parent&&depth<2;p=p.parent,depth++){
    if(provenShell.test(p.name))return true;
    if(nonSolid.test(p.name))break;
    if(structure.test(p.name))return true;
  }
  return false;
}
type IndexedMesh={mesh:Mesh;label:string;box:Box3;geo:BufferGeometry;index:BufferGeometry['index'];
  buckets:Map<string,Face[]>;wide:Face[];count:number;loaded:boolean};
type Face={tri:Triangle;bounds:Box3;slot:number};
const v0=new Vector3(),v1=new Vector3(),v2=new Vector3(),axis=new Vector3(),near=new Vector3();
const nrm=new Vector3(),u=new Vector3(),w=new Vector3(),c=new Vector3(),p=new Vector3();
const queryBox=new Box3(),finish=new Vector3();

function visible(mesh:Mesh){
  for(let o:Object3D|null=mesh;o;o=o.parent)if(!o.visible)return false;
  return true;
}
function painted(mesh:Mesh,slot:number,contact:Vector3){
  const m=(Array.isArray(mesh.material)?mesh.material[slot]:mesh.material) as Material|undefined;
  if(!m?.visible||m.opacity<=.02)return false;
  const cuts=m.userData.cityCutWindows as readonly (readonly number[])[]|undefined;
  return !cuts?.some(([l,n,r,s])=>contact.x>l&&contact.x<r&&contact.z>n&&contact.z<s);
}
function fill(record:IndexedMesh){
  const {mesh}=record,g=mesh.geometry,vertices=g.getAttribute('position'),index=g.index;
  record.loaded=true;record.geo=g;record.index=index;record.buckets.clear();record.wide.length=0;record.count=0;
  if(!vertices)return;
  const get=(i:number)=>index?.getX(i)??i;
  const draw=g.drawRange,limit=Math.min(index?.count??vertices.count,draw.start+draw.count);
  for(let i=draw.start;i+2<limit;i+=3){
    const group=g.groups.find(r=>i>=r.start&&i+2<r.start+r.count);
    if(Array.isArray(mesh.material)&&g.groups.length&&!group)continue;
    v0.fromBufferAttribute(vertices,get(i)).applyMatrix4(mesh.matrixWorld);
    v1.fromBufferAttribute(vertices,get(i+1)).applyMatrix4(mesh.matrixWorld);
    v2.fromBufferAttribute(vertices,get(i+2)).applyMatrix4(mesh.matrixWorld);
    if(!Number.isFinite(v0.x+v0.y+v0.z+v1.x+v1.y+v1.z+v2.x+v2.y+v2.z))continue;
    if(u.subVectors(v1,v0).cross(w.subVectors(v2,v0)).lengthSq()<1e-28)continue;
    const bounds=new Box3().setFromPoints([v0,v1,v2]);
    const face:Face={tri:new Triangle(v0.clone(),v1.clone(),v2.clone()),bounds,slot:group?.materialIndex??0};
    const x0=cell(bounds.min.x),x1=cell(bounds.max.x),z0=cell(bounds.min.z),z1=cell(bounds.max.z);
    if((x1-x0+1)*(z1-z0+1)>100)record.wide.push(face);
    else for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
      const id=key(x,z),old=record.buckets.get(id);
      if(old)old.push(face);else record.buckets.set(id,[face]);
    }
    record.count++;
  }
}
function vertexHit(start:Vector3,delta:Vector3,deltaSq:number,r:number,vertex:Vector3,mesh:Mesh,slot:number,best:number){
  u.subVectors(start,vertex);
  const d=u.dot(delta),b=d*d-deltaSq*(u.lengthSq()-r*r);
  if(!(d<0&&b>=0))return best;
  const alpha=(-d-Math.sqrt(b))/deltaSq;
  return alpha>eps&&alpha<best&&painted(mesh,slot,vertex)?alpha:best;
}
function edgeHit(start:Vector3,delta:Vector3,r:number,a:Vector3,b:Vector3,mesh:Mesh,slot:number,best:number){
  axis.subVectors(b,a);
  const length=axis.lengthSq();
  if(length<eps*eps)return best;
  u.subVectors(start,a);
  const f=u.dot(axis)/length,g=delta.dot(axis)/length;
  u.addScaledVector(axis,-f);w.copy(delta).addScaledVector(axis,-g);
  const aa=w.lengthSq(),bb=u.dot(w),cc=u.lengthSq()-r*r,k=bb*bb-aa*cc;
  if(aa<=eps*eps||bb>=0||k<0)return best;
  const alpha=(-bb-Math.sqrt(k))/aa,l=f+g*alpha;
  if(alpha>eps&&alpha<best&&l>0&&l<1){
    p.copy(a).addScaledVector(axis,l);
    if(painted(mesh,slot,p))return alpha;
  }
  return best;
}
function intersectSphereTriangle(start:Vector3,delta:Vector3,deltaSq:number,r:number,face:Face,mesh:Mesh,best:number){
  const {tri:t,slot}=face,{a,b,c:corner}=t;
  t.closestPointToPoint(start,near);
  u.subVectors(start,near);
  // A boundary touch while moving away is not a second collision.
  if(u.lengthSq()<=r*r+eps*eps&&u.dot(delta)<-eps*eps&&painted(mesh,slot,near))return 0;
  t.getNormal(nrm);
  const dist=u.subVectors(start,a).dot(nrm),dd=delta.dot(nrm);
  if(Math.abs(dd)>eps){
    const sign=dd<0?1:-1;
    const alpha=(sign*r-dist)/dd;
    if(alpha>eps&&alpha<best){
      c.copy(start).addScaledVector(delta,alpha).addScaledVector(nrm,-sign*r);
      if(t.containsPoint(c)&&painted(mesh,slot,c))best=alpha;
    }
  }
  // Keep the exact face, vertex and edge order without allocating worklists
  // or a contact callback for every triangle in the swept broad phase.
  best=vertexHit(start,delta,deltaSq,r,a,mesh,slot,best);
  best=vertexHit(start,delta,deltaSq,r,b,mesh,slot,best);
  best=vertexHit(start,delta,deltaSq,r,corner,mesh,slot,best);
  best=edgeHit(start,delta,r,a,b,mesh,slot,best);
  best=edgeHit(start,delta,r,b,corner,mesh,slot,best);
  return edgeHit(start,delta,r,corner,a,mesh,slot,best);
}

export function createFlightSolids(){
  const seen=new WeakSet<Object3D>(), records:IndexedMesh[]=[], grid=new Map<string,IndexedMesh[]>(),wide:IndexedMesh[]=[];
  const considered=new Set<IndexedMesh>(), checked=new Set<Face>();
  const trace={meshes:0,triangles:0,obstacle:''};
  function add(root:Object3D){
    let changed=false;
    root.updateWorldMatrix(true,true);
    root.traverse(object=>{
      const mesh=object as Mesh;
      if(!mesh.isMesh||('isInstancedMesh' in mesh)||('isSkinnedMesh' in mesh)||seen.has(mesh)||!isFlightSolid(mesh))return;
      const geo=mesh.geometry;
      if(!geo.hasAttribute('position'))return;
      if(!geo.boundingBox)geo.computeBoundingBox();
      const box=geo.boundingBox!.clone().applyMatrix4(mesh.matrixWorld);
      if(box.isEmpty()||!Number.isFinite(box.min.x+box.max.y+box.min.z))return;
      seen.add(mesh);
      // GLTF multi-material primitives inherit the named visible shell.
      const label=/^mesh_\d+(?:_\d+)?$/.test(mesh.name)&&mesh.parent?.name?mesh.parent.name:mesh.name;
      const record:IndexedMesh={mesh,label,box,geo,index:null,buckets:new Map(),wide:[],count:0,loaded:false};
      records.push(record);
      const x0=cell(box.min.x),x1=cell(box.max.x),z0=cell(box.min.z),z1=cell(box.max.z);
      if((x1-x0+1)*(z1-z0+1)>72)wide.push(record);
      else for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
        const id=key(x,z),old=grid.get(id);if(old)old.push(record);else grid.set(id,[record]);
      }
      changed=true;
    });
    return changed;
  }
  function stop(start:Vector3,delta:Vector3,radius=flightBodyRadius){
    const deltaSq=delta.lengthSq();
    if(deltaSq<eps*eps)return 1;
    finish.copy(start).add(delta);
    queryBox.min.copy(start).min(finish).addScalar(-radius);
    queryBox.max.copy(start).max(finish).addScalar(radius);
    const x0=cell(queryBox.min.x),x1=cell(queryBox.max.x),z0=cell(queryBox.min.z),z1=cell(queryBox.max.z);
    // A record/face appears at most once when there is only one queried cell.
    // 'wide' entries never also appear in a cell.
    const sharedCells=x0!==x1||z0!==z1;
    if(sharedCells){considered.clear();checked.clear();}
    trace.meshes=trace.triangles=0;trace.obstacle='';
    let best=1;
    function inspect(r:IndexedMesh){
      if(best===0)return;
      if(sharedCells){
        if(considered.has(r))return;
        considered.add(r);
      }
      if(!r.box.intersectsBox(queryBox)||!visible(r.mesh))return;
      trace.meshes++;
      if(!r.loaded||r.index!==r.mesh.geometry.index||r.geo!==r.mesh.geometry)fill(r);
      const test=(f:Face)=>{
        if((sharedCells&&checked.has(f))||!f.bounds.intersectsBox(queryBox))return;
        if(sharedCells)checked.add(f);
        trace.triangles++;
        const hit=intersectSphereTriangle(start,delta,deltaSq,radius,f,r.mesh,best);
        if(hit<best){best=hit;trace.obstacle=r.label;}
      };
      for(let z=z0;z<=z1&&best>0;z++)for(let x=x0;x<=x1&&best>0;x++)
        for(const face of r.buckets.get(key(x,z))??[])test(face);
      for(const face of r.wide)test(face);
    }
    for(let z=z0;z<=z1&&best>0;z++)for(let x=x0;x<=x1&&best>0;x++)for(const r of grid.get(key(x,z))??[])inspect(r);
    for(const r of wide)inspect(r);
    if(sharedCells){considered.clear();checked.clear();}
    if(best===1)return 1;
    return Math.max(0,best-.000012/Math.sqrt(deltaSq));
  }
  return {add,stop,trace,get meshes(){return records.length;}};
}
