import {Vector3,type Mesh,type Object3D} from 'three';
type Face=[ax:number,az:number,ay:number,bx:number,bz:number,by:number,cx:number,cz:number,cy:number,inv:number,priority:number,active:(()=>boolean)|undefined];
type GroundSource={asset:string;active?:()=>boolean};
const span=.125;
const up=1e-7;
const idx=(v:number)=>Math.floor(v/span);
const key=(x:number,z:number)=>x+':'+z;
const priorityFor=(name:string)=>{
  // Physical dry inset and visible water surface only, never a riverbed.
  if(/^Seocheon_Local_(?:Bank_Paired_DSM|Water_Visible_Only|ExposedSand_Airphoto_Only)/.test(name))return 4;
  if(/^YonggulTerrainPatch/.test(name))return 6;
  if(/^(?:(?:Oreung|Samneung)_Mound_|Muyeol_Royal_Mound_GrassExterior|Yusin_GrassMound_Exterior|봉황대[ _]봉분[ _]382249600|(?:cheonmachong|hwangnamdaechong|michuwangneung|geomchong|tumulus-\d+).*mound)/i.test(name))return 5;
  if(/interpretive[ _]apron/i.test(name))return 5;
  if(/^(Gyerim_walkway_gravel|석빙고[ _]잔디[ _]봉토|Terrain_Bulguksa|Terrain_BulgukKindergarten|Terrain_Museum_Courtyard|Terrain_GampoNature|BeachWet_|BeachDry_)/.test(name))return 5;
  if(/^(?:Blended terrain join|Wolji_Terrain_PhysicalInset|Gwangajeong_DSM_PhysicalInset|Gameunsa_DSM_PhysicalInset|Hwarang_DSM_PhysicalInset|Yangnam_regional_coastline_fitted_DSM_rim|GyeongjuTower_terrain_fitted_pad|Tongiljeon_DSM_PhysicalInset|Nawon_DSM_PhysicalInset|Yusin_DSM_PhysicalInset|WiseCentennial_ConditionalRegionalDSMInset|Terrain_BomunNorthShore_Reconciled)/.test(name))return 2;
  if(/^01_Context_(Foreground|Terrace|Sill)/.test(name))return 3;
  if(/^terrain[/_ -]|^감포 일대.*DSM/.test(name))return 4;
  if(/Copernicus.?DSM|^terrain$/.test(name))return 1;
  if(/^동해/.test(name))return 0;
  return -1;
};
// Wonseong exports eight material primitives from one unnamed Meshopt node.
// Match only its known grass surface; an ordinary green roof is not ground.
function authoredGround(mesh:Mesh,asset?:string){
  if(asset==='wonseong-tomb.glb'&&!Array.isArray(mesh.material)&&mesh.material.name==='grass')return 5;
  if(asset==='cheoksa-north-rock.glb'&&/^CheoksaNorth_Exposed_Rock_/.test(mesh.name))return 5;
  if(asset==='jeonchon-outer-rock-exposure.glb'&&/^Jeonchon_Outer_Exposed_Rock_/.test(mesh.name))return 5;
  return -1;
}
/** Index actual world-space rendered faces, including later local mesh replacements. */
export function createFlightTerrain(){
  const buckets=new Map<string,Face[]>();
  const large:Face[]=[];
  const seen=new WeakSet<Object3D>();
  let regional=false;
  function add(layer:Object3D,source?:GroundSource){
    let added=false;
    layer.updateWorldMatrix(true,true);
    const a=new Vector3(),b=new Vector3(),c=new Vector3();
    layer.traverse(node=>{
      const mesh=node as Mesh;
      if(!mesh.isMesh||seen.has(mesh))return;
      // glTF loader preserves a named multi-material terrain node as a group.
      // Its actual render Mesh children may only have generated mesh IDs.
      let priority=Math.max(priorityFor(mesh.name),authoredGround(mesh,source?.asset));
      for(let p=mesh.parent,depth=0;priority<0&&p&&depth<2;depth++,p=p.parent)priority=priorityFor(p.name);
      const geo=mesh.geometry,pos=geo.getAttribute('position'),index=geo.index;
      if(priority<0||!pos)return;
      seen.add(mesh);
      for(let i=0,n=index?.count??pos.count;i+2<n;i+=3){
        a.fromBufferAttribute(pos,index?.getX(i)??i).applyMatrix4(mesh.matrixWorld);
        b.fromBufferAttribute(pos,index?.getX(i+1)??i+1).applyMatrix4(mesh.matrixWorld);
        c.fromBufferAttribute(pos,index?.getX(i+2)??i+2).applyMatrix4(mesh.matrixWorld);
        const det=(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);
        if(Math.abs(det)<1e-12)continue;
        added=true;
        const face:Face=[a.x,a.z,a.y,b.x,b.z,b.y,c.x,c.z,c.y,1/det,priority,source?.active];
        const x0=idx(Math.min(a.x,b.x,c.x)),x1=idx(Math.max(a.x,b.x,c.x));
        const z0=idx(Math.min(a.z,b.z,c.z)),z1=idx(Math.max(a.z,b.z,c.z));
        if(priority===1)regional=true;
        if((x1-x0+1)*(z1-z0+1)>180){large.push(face);continue;}
        for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
          const k=key(x,z),items=buckets.get(k);
          if(items)items.push(face);else buckets.set(k,[face]);
        }
      }
    });
    return added;
  }
  function height(x:number,z:number){
    let high=-Infinity,best=-Infinity;
    const test=([ax,az,ay,bx,bz,by,cx,cz,cy,inv,priority,active]:Face)=>{
      if(priority<best||(active&&!active()))return;
      const u=((x-ax)*(cz-az)-(z-az)*(cx-ax))*inv;
      const v=((bx-ax)*(z-az)-(bz-az)*(x-ax))*inv;
      if(u < -up||v < -up||u+v>1+up)return;
      const y=ay+u*(by-ay)+v*(cy-ay);
      if(priority>best){best=priority;high=y;} else high=Math.max(high,y);
    };
    for(const tri of buckets.get(key(idx(x),idx(z)))??[])test(tri);
    for(const tri of large)test(tri);
    return Number.isFinite(high)?Math.max(0,high):0;
  }
  return {add,height,get ready(){return regional;}};
}
export const flightClearance=.0032;  // 3.2 display metres, including camera near-plane margin
export function sweepFlight(eye:{x:number;y:number;z:number},dx:number,dy:number,dz:number,height:(x:number,z:number)=>number){
  const steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.004));
  let y=eye.y;
  let floor=height(eye.x,eye.z);
  for(let i=1;i<=steps;i++){
    floor=height(eye.x+dx*i/steps,eye.z+dz*i/steps);
    y=Math.max(floor+flightClearance,Math.min(85,y+dy/steps));
  }
  eye.x+=dx;eye.z+=dz;eye.y=y;
  return floor;
}
