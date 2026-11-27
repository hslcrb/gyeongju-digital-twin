/** A nearby backdrop should not queue behind an entire unrelated district. */
export type StreamLocation={id:string;xy:readonly number[]};
type StreamLayer={asset:string;priority:number;focusOnly?:boolean};
const nearKmM=2200;
const roads=new Set(['northwest','northeast','southwest','southeast','central'].map(d=>'road-network-'+d+'.glb'));
function hasExactRoadHost(asset:string){
  return /^(?:dong-toll-|gyeongju-(?:dong-)?toll|nogok-rail-|.*(?:road|grade|envelope)|cafe-neung-frontage)/.test(asset);
}
export function worldStreamOrder<T extends StreamLayer>(
  all:readonly T[], details:Readonly<Record<string,T>>, locations:readonly StreamLocation[],
  active?:StreamLocation
):T[]{
  const seen=new Map<string,T>();
  for(const s of all)if(!seen.has(s.asset)&&!s.focusOnly)seen.set(s.asset,s);
  const spec=active&&details[active.id],target=spec?.asset;
  if(!active)return [...seen.values()].sort((a,b)=>a.priority-b.priority);
  const [x,y]=active.xy;
  if(!Number.isFinite(x)||!Number.isFinite(y))return [...seen.values()].sort((a,b)=>a.priority-b.priority);
  const close=new Map<string,number>();
  for(const p of locations){
    const layer=details[p.id];
    if(!layer||layer.focusOnly||!seen.has(layer.asset))continue;
    const dx=x-p.xy[0],dy=y-p.xy[1];
    // Outside the bounding square it cannot be within the circular radius.
    if(Math.abs(dx)>nearKmM||Math.abs(dy)>nearKmM)continue;
    const metres=Math.hypot(dx,dy);
    if(metres<=nearKmM)close.set(layer.asset,Math.min(close.get(layer.asset)??Infinity,metres));
  }
  const essential=new Set<string>();
  if(x>=-850&&x<=1120&&y>=-330&&y<=2390)essential.add('city-detail.glb');
  if(x>=24700&&x<=27500&&y>=-6000&&y<=250)essential.add('gampo.glb');
  if(active.id==='cheonmachong-portal')essential.add('daereungwon-exterior.glb');
  if(active.id==='songdaemal-rock-shore')essential.add('songdaemal-lighthouse-exterior.glb');
  if(active.id==='geunhwa-girls-middle'){
    essential.add('geunhwa-continuous-grade.glb');
    essential.add('road-network-northeast.glb');
    essential.add('geunhwa-earth-field.glb');
  }
  const physical=target&&hasExactRoadHost(target);
  if(physical)roads.forEach(x=>essential.add(x));
  if(active.id==='dong-toll'){
    essential.add('gyeongju-expressways.glb');
    essential.add('road-detail.glb');
    essential.add('gampo-corridor.glb');
    essential.add('dong-toll-approach.glb');
  }
  const ranked=Array.from(seen.values(),layer=>{
    const asset=layer.asset,distance=close.get(asset)??Infinity;
    const bucket=asset===target?0:essential.has(asset)?1:distance===Infinity?3:2;
    return {layer,bucket,distance:bucket===2?distance:0};
  });
  ranked.sort((a,b)=>a.bucket-b.bucket||a.distance-b.distance||a.layer.priority-b.layer.priority);
  return ranked.map(entry=>entry.layer);
}
