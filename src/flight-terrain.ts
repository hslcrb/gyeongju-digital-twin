import {Vector3,type Mesh,type Object3D} from 'three';
type Face=[ax:number,az:number,ay:number,bx:number,bz:number,by:number,cx:number,cz:number,cy:number,inv:number,priority:number,active:(()=>boolean)|undefined];
type GroundSource={asset:string;active?:()=>boolean};
const span=.125;
const up=1e-7;
const idx=(v:number)=>Math.floor(v/span);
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
  if(/^RockCoast_Intertidal_/.test(name))return 3;
  if(name==='동해_수평면_자연해안_송대말_암반접촉')return -1;
  if(/^동해/.test(name))return 0;
  return -1;
};
// Wonseong exports eight material primitives from one unnamed Meshopt node.
// Match only its known grass surface; an ordinary green roof is not ground.
function authoredGround(mesh:Mesh,asset?:string){
  if(asset==='dong-toll-approach.glb'&&/^DongToll_(?:DSM_PhysicalInset|Closed_Pavement)/.test(mesh.name))return 3;
  if(asset==='hwarang-village-hall-grade.glb'&&mesh.name.startsWith('Hwarang_Visible_EntryApron'))return 3;
  if(asset==='geunhwa-continuous-grade.glb'&&mesh.name.startsWith('Geunhwa_DSM_ContinuousApproach'))return 2;
  if(asset==='wonseong-tomb.glb'&&!Array.isArray(mesh.material)&&mesh.material.name==='grass')return 5;
  if(asset==='cheoksa-north-rock.glb'&&/^CheoksaNorth_Exposed_Rock_/.test(mesh.name))return 5;
  if(asset==='jeonchon-outer-rock-exposure.glb'&&/^Jeonchon_Outer_Exposed_Rock_/.test(mesh.name))return 5;
  return -1;
}
/** Index actual world-space rendered faces, including later local mesh replacements. */
export function createFlightTerrain(){
  const rows=new Map<number,Map<number,Face[]>>();
  const large:Face[]=[];
  const seen=new WeakSet<Object3D>();
  let regional=false,maximum=0;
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
      for(let p=mesh.parent,depth=0;priority<0&&p&&depth<2;depth++,p=p.parent)priority=Math.max(priorityFor(p.name),source?.asset==='dong-toll-approach.glb'&&/^DongToll_(?:DSM_PhysicalInset|Closed_Pavement)/.test(p.name)?3:-1);
      const geo=mesh.geometry,pos=geo.getAttribute('position'),index=geo.index;
      if(priority<0||!pos)return;
      seen.add(mesh);
      for(let i=0,n=index?.count??pos.count;i+2<n;i+=3){
        a.fromBufferAttribute(pos,index?.getX(i)??i).applyMatrix4(mesh.matrixWorld);
        b.fromBufferAttribute(pos,index?.getX(i+1)??i+1).applyMatrix4(mesh.matrixWorld);
        c.fromBufferAttribute(pos,index?.getX(i+2)??i+2).applyMatrix4(mesh.matrixWorld);
        const det=(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);
        if(Math.abs(det)<1e-12)continue;
        added=true;maximum=Math.max(maximum,a.y,b.y,c.y);
        const face:Face=[a.x,a.z,a.y,b.x,b.z,b.y,c.x,c.z,c.y,1/det,priority,source?.active];
        const x0=idx(Math.min(a.x,b.x,c.x)),x1=idx(Math.max(a.x,b.x,c.x));
        const z0=idx(Math.min(a.z,b.z,c.z)),z1=idx(Math.max(a.z,b.z,c.z));
        if(priority===1)regional=true;
        if((x1-x0+1)*(z1-z0+1)>180){large.push(face);continue;}
        for(let z=z0;z<=z1;z++){
          let row=rows.get(z);
          if(!row)rows.set(z,row=new Map());
          for(let x=x0;x<=x1;x++){
            const items=row.get(x);
            if(items)items.push(face);else row.set(x,[face]);
          }
        }
      }
    });
    return added;
  }
  function surfaceHeight(x:number,z:number){
    let high=-Infinity,best=-Infinity;
    const test=([ax,az,ay,bx,bz,by,cx,cz,cy,inv,priority,active]:Face)=>{
      if(priority<best||(active&&!active()))return;
      const u=((x-ax)*(cz-az)-(z-az)*(cx-ax))*inv;
      const v=((bx-ax)*(z-az)-(bz-az)*(x-ax))*inv;
      if(u < -up||v < -up||u+v>1+up)return;
      const y=ay+u*(by-ay)+v*(cy-ay);
      if(priority>best){best=priority;high=y;} else high=Math.max(high,y);
    };
    const local=rows.get(idx(z))?.get(idx(x));
    if(local)for(const tri of local)test(tri);
    for(const tri of large)test(tri);
    return Number.isFinite(high)?Math.max(0,high):undefined;
  }
  const height=(x:number,z:number)=>surfaceHeight(x,z)??0;
  /** Sample exact horizontal triangle crossing parameters, not a fixed walking grid. */
  function peak(x0:number,z0:number,x1:number,z1:number){
    const dx=x1-x0,dz=z1-z0;
    if(Math.abs(dx)+Math.abs(dz)<1e-12)return height(x0,z0);
    const xMin=idx(Math.min(x0,x1)),xMax=idx(Math.max(x0,x1));
    const zMin=idx(Math.min(z0,z1)),zMax=idx(Math.max(z0,z1));
    let high=Math.max(height(x0,z0),height(x1,z1));
    const used=new Set<Face>();
    const test=(face:Face)=>{
      if(used.has(face))return;
      used.add(face);
      const [ax,az,ay,bx,bz,by,cx,cz,cy,inv,_priority,active]=face;
      if(active&&!active()||Math.max(ay,by,cy)<=high+1e-10)return;
      const u0=((x0-ax)*(cz-az)-(z0-az)*(cx-ax))*inv;
      const ud=(dx*(cz-az)-dz*(cx-ax))*inv;
      const v0=((bx-ax)*(z0-az)-(bz-az)*(x0-ax))*inv;
      const vd=((bx-ax)*dz-(bz-az)*dx)*inv;
      let lo=0,hi=1;
      const clip=(a:number,d:number)=>{
        if(Math.abs(d)<1e-12)return a>=-up;
        const t=(-up-a)/d;
        if(d>0)lo=Math.max(lo,t);else hi=Math.min(hi,t);
        return lo<=hi;
      };
      if(!clip(u0,ud)||!clip(v0,vd)||!clip(1-u0-v0,-ud-vd))return;
      // Both planar endpoints and an interior point. Verify priority with the
      // same sampler used by the rest of the viewer to avoid obsolete DSM.
      for(const t of [lo,lo+(hi-lo)*.5,hi])
        high=Math.max(high,height(x0+dx*t,z0+dz*t));
    };
    for(let z=zMin;z<=zMax;z++){
      const row=rows.get(z);
      if(!row)continue;
      for(let x=xMin;x<=xMax;x++){
        const local=row.get(x);
        if(local)for(const f of local)test(f);
      }
    }
    for(const f of large)test(f);
    return high;
  }
  return {add,height,surfaceHeight,peak,maximum:()=>maximum,get ready(){return regional;}};
}
export const flightClearance=.0032;  // 3.2 display metres, including camera near-plane margin
type SweepOptions={maximum?:()=>number;peak?:(x0:number,z0:number,x1:number,z1:number)=>number;
  stop?:(start:Vector3,delta:Vector3)=>number;collision?:(blocked:boolean)=>void};
const from=new Vector3(),movement=new Vector3();
export function sweepFlight(eye:{x:number;y:number;z:number},dx:number,dy:number,dz:number,
    height:(x:number,z:number)=>number,options:SweepOptions={}){
  const limit=options.maximum?.()??Infinity;
  const above=Math.min(eye.y,eye.y+dy)>limit+flightClearance;
  const steps=above?1:Math.max(1,Math.ceil(Math.hypot(dx,dz)/.004));
  let floor=height(eye.x,eye.z),blocked=false;
  const sx=dx/steps,sy=dy/steps,sz=dz/steps;
  for(let i=0;i<steps;i++){
    let top=(!above?options.peak?.(eye.x,eye.z,eye.x+sx,eye.z+sz):undefined)??height(eye.x+sx,eye.z+sz);
    if(!Number.isFinite(top))top=floor;
    const targetY=eye.y+sy;
    const corridor=top+flightClearance;
    // Raising only the destination permits a diagonal segment through the
    // leading face of a ridge, even if its endpoint clears the highest point.
    // First gain the corridor height in place, stopping at roofs and decks.
    if(eye.y<corridor){
      const lift=corridor-eye.y;
      const reach=options.stop?.(from.set(eye.x,eye.y,eye.z),movement.set(0,lift,0))??1;
      eye.y=reach===1?corridor:eye.y+lift*reach;
      if(reach<1){blocked=true;break;}
    }
    const y=Math.max(corridor,Math.min(85,targetY));
    const best=options.stop?.(from.set(eye.x,eye.y,eye.z),movement.set(sx,y-eye.y,sz))??1;
    eye.x+=sx*best;eye.z+=sz*best;eye.y=best===1?y:eye.y+(y-eye.y)*best;
    floor=height(eye.x,eye.z);
    // Do not teleport upwards after a collision. Both endpoints and every
    // point on this second leg already clear the full crossed corridor.
    if(best<1){blocked=true;break;}
  }
  options.collision?.(blocked);
  return floor;
}
