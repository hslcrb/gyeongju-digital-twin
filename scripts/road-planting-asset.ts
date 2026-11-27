import {readFileSync, existsSync} from 'node:fs';
import {gunzipSync,gzipSync} from 'node:zlib';
import type {Plugin} from 'vite';
import {message,type Point2} from './build-geometry-types.ts';
import {createHash} from 'node:crypto';

// This is deliberately the inner footprint, not a gridded safety buffer
// which would delete roadside trees. Every included grid square lies in a
// capsule around one of the same source centreline segments and widths.
export const CELL_METRES=1.5, SIDE=16, HEADER=20, RECORD=4+SIDE*2;
type Tags=Record<string,string|undefined>;
type Way=readonly [number,Tags,Point2[][]];
const WIDTHS=Object.freeze({
  motorway:22,motorway_link:7,trunk:15,trunk_link:6,primary:12.5,primary_link:6,
  secondary:10,secondary_link:5,tertiary:7,tertiary_link:5,unclassified:4,
  residential:4.5,living_street:4,service:3.3,road:4,
});
const no=new Set(['no','false','0']);
const truth=(t:Tags,k:string)=>t[k]!=null&&!no.has(String(t[k]));
const finiteWidth=(t:Tags,fallback:number)=>{
  const raw=String(t.width).trim().replace(/ m$/,'');
  const w=raw&&Number(raw);
  return typeof w==='number'&&Number.isFinite(w)&&w>=.7&&w<=55?w:fallback;
};
export function plantingRoadWidth(t:Tags|null|undefined){
  // Avoid clearing the land below elevated lanes and above underground
  // lanes/building passages, even when their plans cross a valid route.
  if(!t||!t.highway||!Object.hasOwn(WIDTHS,t.highway)||truth(t,'bridge')||truth(t,'tunnel')||
    (Number.isFinite(Number(t.layer))&&Number(t.layer)!==0)||['no','private'].includes(t.access??''))return 0;
  const n=typeof t.lanes==='string'&&/^\d{1,2}$/.test(t.lanes)?Number(t.lanes):0;
  return finiteWidth(t,Math.max(WIDTHS[t.highway as keyof typeof WIDTHS],(n<17?n:0)*2.95+.40));
}
function pointSegmentSq(x:number,y:number,ax:number,ay:number,dx:number,dy:number,sq:number){
  const t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/sq));
  return (x-ax-t*dx)**2+(y-ay-t*dy)**2;
}
/** Source ways are [OSM ID, retained OSM tags, list of paths in E/N metres]. */
export function encodeRoadPlantingMask(ways:readonly Way[]) {
  const tile=new Map<number,Uint16Array>();
  let usable=0,segments=0,marked=0;
  const halfDiag=CELL_METRES*Math.SQRT1_2+.03;
  const cell=(a:number)=>Math.floor(a/CELL_METRES);
  for(const [,tags,parts] of ways){
    const w=plantingRoadWidth(tags);
    if(w/2<=halfDiag)continue;
    usable++;
    const reach=w/2-halfDiag,safeSq=reach**2;
    for(const points of parts)for(let i=1;i<points.length;i++){
      const [ax,ay]=points[i-1],[bx,by]=points[i];
      if(![ax,ay,bx,by].every(x=>Number.isFinite(x)&&Math.abs(x)<75000))throw Error('Planting road coordinate outside Gyeongju extent');
      const dx=bx-ax,dy=by-ay,sq=dx*dx+dy*dy;
      if(sq<2.5e-5)continue;
      segments++;
      // Iterate only narrow horizontal scan intervals along the expanded line;
      // long diagonal links do not allocate their whole geographic rectangle.
      const vertical=dy!==0;
      for(let j=cell(Math.min(ay,by)-reach);j<=cell(Math.max(ay,by)+reach);j++){
        const y=(j+.5)*CELL_METRES;
        let lon0=Math.min(ax,bx),lon1=Math.max(ax,bx);
        if(vertical){
          const a=Math.min(1,Math.max(0,(y-reach-ay)/dy));
          const b=Math.min(1,Math.max(0,(y+reach-ay)/dy));
          lon0=Math.min(ax+a*dx,ax+b*dx);lon1=Math.max(ax+a*dx,ax+b*dx);
        }
        for(let k=cell(lon0-reach);k<=cell(lon1+reach);k++){
          if(pointSegmentSq((k+.5)*CELL_METRES,y,ax,ay,dx,dy,sq)>safeSq)continue;
          const tx=k>>4,ty=j>>4,key=(tx&65535)+(ty&65535)*65536;
          let rows=tile.get(key);
          if(!rows){rows=new Uint16Array(SIDE);tile.set(key,rows);}
          const bit=1<<(k&15),row=j&15;
          if(!(rows[row]&bit)){rows[row]|=bit;marked++;}
        }
      }
    }
  }
  const entries=[...tile].sort((a,b)=>a[0]-b[0]);
  const data=Buffer.alloc(HEADER+entries.length*RECORD);
  data.write('RPL1',0,4,'ascii');data.writeFloatLE(CELL_METRES,4);data.writeUInt32LE(entries.length,8);
  data.writeUInt32LE(marked,12);data.writeUInt32LE(segments,16);
  for(let i=0;i<entries.length;i++){
    const [key,rows]=entries[i],o=HEADER+i*RECORD;
    data.writeUInt32LE(key,o);
    for(let j=0;j<SIDE;j++)data.writeUInt16LE(rows[j],o+4+2*j);
  }
  return {data,stats:{roads:usable,segments,marked,tiles:entries.length,bytes:data.length}};
}

/** Release only alongside the complete matching pinned-road source and five road tiles. */
export function createRoadPlantingAsset(repositoryRoot:URL,log:(...args:string[])=>void=console.info):Plugin{
  const path=(n:string)=>new URL(n,repositoryRoot);
  const tiles=['central','northwest','northeast','southwest','southeast'];
  const needed=['data/road-detail.osm.odbl.json.gz','data/road-mesh-coverage.json',
    ...tiles.map(t=>'assets/road-network-'+t+'.glb')];
  let data:Buffer|undefined,revision='';
  if(needed.every(n=>existsSync(path(n)))){
    try{
      const p=JSON.parse(gunzipSync(readFileSync(path(needed[0]))).toString('utf8')) as {boundary_code:number|string;pbf_sha256:string;projection_origin?:Point2;ways:Way[]};
      const mesh=JSON.parse(readFileSync(path(needed[1]),'utf8')) as {pbf_sha256:string;ways:readonly [number,unknown][]};
      if(p.boundary_code!==47130&&p.boundary_code!=='47130'||p.pbf_sha256!==mesh.pbf_sha256||
        !/^[\da-f]{64}$/.test(p.pbf_sha256)||p.projection_origin?.[0]!==129.211||p.projection_origin?.[1]!==35.832||
        !Array.isArray(p.ways)||p.ways.length<3000||p.ways.length!==mesh.ways?.length)throw Error('different source/mesh snapshot');
      const ids=new Set(mesh.ways.map(([id])=>id));
      if(ids.size!==p.ways.length||p.ways.some(([id])=>!ids.has(id)))throw Error('partial road mesh coverage');
      const packed=encodeRoadPlantingMask(p.ways);
      if(!packed.stats.marked||packed.stats.bytes>8_000_000)throw Error('road mask exceeds public asset budget or is empty');
      data=gzipSync(packed.data,{level:9});
      if(data.length>=packed.data.length)throw Error('road mask compression is not useful');
      revision=createHash('sha256').update(data).digest('hex').slice(0,12);
      log('Road interior planting mask: active',JSON.stringify({...packed.stats,transferBytes:data.length,encoding:'gzip'}));
    }catch(e){log('Road interior planting mask: not exported — '+message(e));}
  }else log('Road interior planting mask: missing pinned source/complete road tiles; no mask emitted.');
  return {
    name:'road-interior-planting-mask',
    config(){return {define:{__ROAD_PLANTING_MASK_REV__:JSON.stringify(revision)}};},
    generateBundle(){if(data)this.emitFile({type:'asset',fileName:'road-planting-mask.bin.gz',source:data});},
    configureServer(server){if(data)server.middlewares.use('/road-planting-mask.bin.gz',(_req,res)=>{
      res.setHeader('Content-Type','application/gzip');res.end(data);
    });}
  };
}
