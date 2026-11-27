/* CPU-only traversal benchmark; models have representative names, not rendered meshes.
 * Invocation: node scripts/bench-world-composition.mts BASELINE.ts CANDIDATE.ts
 * For Node's TypeScript stripping, provide modules readable from a Three.js workspace.
 */
import {BoxGeometry,Group,Mesh,MeshStandardMaterial} from 'three';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const load=(path: string)=>import(pathToFileURL(resolve(path)).href) as Promise<typeof import('../src/continuous-world.ts')>;
const [before,after]=await Promise.all(process.argv.slice(2,4).map(load));
const layers:Record<string,string[]>={
 'gyeongju':['Copernicus_DSM','primary','경주시_외곽선','첨성대_상부','동궁과_월지_하부','경주역_역동_개념','대릉원_고분_개념'],
 'city-detail':['terrainland','building-facadesfacade_grey','flat-roofsroof_red','streetsasphalt','mapped-greenpark'],
 'gampo':['간선_중심선','감포·척사 방파제','동해_수심'],
 'gampo-nature-coast':['Terrain_GampoNature_암벽','Terrain_GampoNature_남부','RockGrotto_Saryong','RockGrotto_Danyong'],
 'gampo-corridor':['도심_연결축_시작','국도4호선_포장_메시'],
 ...Object.fromEntries(['northwest','northeast','southwest','southeast','central'].map(n=>['road-network-'+n,['Surface_'+n,'Guard_'+n]])),
};
const later=['gyeongju-station-exterior','gyeongju-museum-exterior','gyeongju-expressways',
 'daereungwon-exterior','donggung-wolji','gyeongju-cityhall-exterior','gyeongju-arts-center-exterior',
 'gyeongju-central-market-city','geunhwa-middle-exterior','bulguk-kindergarten-exterior',
 'silla-great-bell-city','hwarang-village-hall','gameunsa-pagodas','yangdong-gwangajeong',
 'gampo-yonggul-exterior-city','gampo-south-breakwater-lighthouse-city','munmu-daewangam',
 ...Array.from({length:26},(_,i)=>'irrelevant-exterior-'+i)];
const geo=new BoxGeometry(),mat=new MeshStandardMaterial();
type Compose=typeof import('../src/continuous-world.ts').applyWorldComposition;
const run=(fn:Compose,scale:number)=>{
 let visits=0;const m=new Map<string,Group>();
 function mount(key:string,names:readonly string[],count:number){
  const layer=new Group();m.set(key+'.glb',layer);
  for(let k=0;k<count;k++){
   const obj=new Mesh(geo,mat);
   obj.name=names[k%names.length];
   const prior=obj.traverse;obj.traverse=function(cb){visits++;return prior.call(this,cb);};
   layer.add(obj);
  }
 }
 const steps=[...Object.keys(layers),...later];
 const start=performance.now();
 for(const id of steps){
   mount(id,layers[id]??['authored exterior'],layers[id]?scale:1);fn(m);
 }
 return {visits,ms:performance.now()-start};
};
function observe(fn:Compose){
 const samples=[];for(let i=0;i<17;i++){const r=run(fn,180);if(i>2)samples.push(r);}
 const t=samples.map(x=>x.ms).sort((a,b)=>a-b);return {
  samples:samples.length,visited:samples[0].visits,minMs:t[0],medianMs:(t[6]+t[7])/2,maxMs:t.at(-1),
 };
}
console.log(JSON.stringify({fixture:'53 layer arrivals, 180 mock mesh nodes per base layer',
 before:observe(before.applyWorldComposition),after:observe(after.applyWorldComposition)},null,2));
