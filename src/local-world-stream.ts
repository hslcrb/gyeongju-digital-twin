import {worldStreamOrder,type StreamLocation} from './world-stream-priority.ts';

type Layer={asset:string;priority:number;focusOnly?:boolean};
type Hints={memory?:number;cores?:number;coarse:boolean;saveData?:boolean;override?:string|null};
export function localWorldMode({memory,cores,coarse,saveData,override}:Hints){
  if(override==='full')return false;
  if(override==='local'||saveData)return true;
  if(typeof memory==='number'&&memory>0)return memory<=4;
  return coarse||typeof cores==='number'&&cores>0&&cores<=4;
}

const roadHosts=['northwest','northeast','southwest','southeast','central'].map(x=>'road-network-'+x+'.glb');
const blocks=(x:number,y:number,a:readonly number[])=>x>=a[0]&&y>=a[1]&&x<=a[2]&&y<=a[3];
const radius=900,optionalPerWindow=12;
/** Background-only meshes have no place pin, so their public footprints are declared here. */
const clippedSpans:Readonly<Record<string,readonly number[]>>={
  'geunhwa-continuous-grade.glb':[980,3650,1850,5400],
  'geunhwa-earth-field.glb':[980,3650,1850,5400],
  'hwangnam-jjondeugi-sign.glb':[-700,0,550,1280],
  'hwangridan-streetfronts.glb':[-700,0,550,1280],
  'gyeongju-sipwonppang-frontage.glb':[-700,0,550,1280],
  'terminal-crossing-paint.glb':[-1730,480,-180,1850],
  'poseok-lane-markings.glb':[-750,-440,550,850],
  'najeong-campgrounds-city.glb':[24400,-6750,28300,-4700],
  'najeong-camp-info-exterior-city.glb':[24400,-6750,28300,-4700],
  'gampo-corridor.glb':[18800,-10100,28000,300],
  'dong-toll-approach.glb':[18000,-7750,22700,-4600],
  'gyeongju-expressway-furniture.glb':[-20000,-16000,-2500,3500],
};

export function localWorldStreamOrder<T extends Layer>(
  all:readonly T[], details:Readonly<Record<string,T>>,locations:readonly StreamLocation[],anchor:StreamLocation,
):T[]{
  const [x,y]=anchor.xy,target=details[anchor.id]?.asset;
  if(!Number.isFinite(x)||!Number.isFinite(y))return [];
  const allowed=new Set<string>([...roadHosts,'road-detail.glb']);
  if(blocks(x,y,[-2250,-1450,2240,3550]))allowed.add('city-detail.glb');
  if(blocks(x,y,[24000,-6800,29000,1850])){
    allowed.add('gampo.glb');allowed.add('gampo-nature-coast.glb');
  }
  if(target)allowed.add(target);
  if(target==='dong-toll-approach.glb'||anchor.id==='dong-toll'){
    for(const asset of ['gyeongju-expressways.glb','gyeongju-expressway-furniture.glb','dong-toll-approach.glb','gampo-corridor.glb'])allowed.add(asset);
  }
  if(anchor.id==='cheonmachong-portal')allowed.add('daereungwon-exterior.glb');
  if(anchor.id==='songdaemal-rock-shore')allowed.add('songdaemal-lighthouse-exterior.glb');
  if(target==='road-ground-edges.glb')allowed.add('road-ground-edges.glb');
  const optional=new Map<string,number>();
  for(const p of locations){
    const s=details[p.id];
    if(!s||s.focusOnly||allowed.has(s.asset))continue;
    const dist=Math.hypot(x-p.xy[0],y-p.xy[1]);
    if(dist<=radius)optional.set(s.asset,Math.min(optional.get(s.asset)??Infinity,dist));
  }
  for(const [asset,rect] of Object.entries(clippedSpans))if(blocks(x,y,rect))allowed.add(asset);
  let budget=optionalPerWindow;
  for(const [asset] of [...optional].sort((a,b)=>a[1]-b[1])){
    if(allowed.has(asset))continue;
    if(!budget--)break;
    allowed.add(asset);
  }
  // Exact road gates must not wait for a list of decorative assets. The renderer
  // keeps its already-mounted fallback until the complete road set is available.
  const base=worldStreamOrder(all,details,locations,anchor).filter(a=>allowed.has(a.asset));
  const rank=(a:string)=>a===target?0:a==='city-detail.glb'||a==='gampo.glb'?1:roadHosts.includes(a)?2:a==='road-detail.glb'?3:4;
  return base.sort((a,b)=>rank(a.asset)-rank(b.asset));
}

export function localWorldAnchor(
  eye:readonly [number,number,number],target:readonly [number,number,number],fly:boolean,place?:StreamLocation,
):StreamLocation|undefined{
  // Renderer coordinates are kilometres (north is -Z) and vertical relief is exaggerated.
  const [x,y,z]=fly?eye:target;
  if(!Number.isFinite(x+y+z+eye[1]))return;
  if(fly?eye[1]>4:Math.hypot(eye[0]-x,eye[1]-y,eye[2]-z)>2.6)return;
  const point:[number,number]=[x*1000,-z*1000];
  if(place&&!fly&&Math.hypot(point[0]-place.xy[0],point[1]-place.xy[1])<350)return place;
  return {id:'',xy:point};
}
export function localWorldWindowKey(a?:StreamLocation){
  if(!a)return 'overview';
  return a.id?'place:'+a.id:'cell:'+a.xy.map(n=>Math.floor(n/450)).join(':');
}

/** Replace only unstarted work when the view moves; never duplicate or abort a decode. */
export function createLocalWorldQueue<T extends Layer>(ensure:(asset:T)=>Promise<unknown>,state:(busy:boolean)=>void){
  const started=new Set<string>();
  let queue:T[]=[],running=false;
  async function drain(){
    if(running)return;
    running=true;
    try{
      while(queue.length){
        const layer=queue.shift()!;
        if(started.has(layer.asset))continue;
        started.add(layer.asset);
        state(true);
        try{await ensure(layer);}catch{/* The original model remains mounted. */}
      }
    }finally{running=false;state(false);}
  }
  return {update(next:readonly T[]){
    queue=next.filter(s=>!started.has(s.asset));
    void drain();
  }};
}
