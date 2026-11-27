import freshwater from './forest-freshwater-mask.json';
type Point=readonly number[];
type Ring=readonly Point[];
type Surface={id:string;areas:readonly {rings:readonly Ring[]}[]};
function bounds(ring:Ring){
 const x=ring.map(p=>p[0]),y=ring.map(p=>p[1]);
 return [Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)] as const;
}
const inside=(x:number,y:number,ring:Ring)=>{
 let crossing=false;
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const [ax,ay]=ring[j],[bx,by]=ring[i];
  if((ay>y)!==(by>y)&&x<ax+(bx-ax)*(y-ay)/(by-ay))crossing=!crossing;
 }
 return crossing;
};
export function createFreshwaterRootMask(surfaces:readonly Surface[]){
 const areas=surfaces.flatMap(({id,areas})=>areas.map(({rings:[outer,...holes]})=>({id,outer,holes,box:bounds(outer)})));
 return (eastMetres:number,northMetres:number)=>{
  for(const {id,outer,holes,box:[a,b,c,d]} of areas)
   if(eastMetres>=a&&eastMetres<=c&&northMetres>=b&&northMetres<=d&&
    inside(eastMetres,northMetres,outer)&&!holes.some(h=>inside(eastMetres,northMetres,h)))return id;
  return null;
 };
}
/** Roots, not crown extents, determine whether a tree occupies the wet surface. */
export const freshwaterAtRoot=createFreshwaterRootMask(freshwater.surfaces);
