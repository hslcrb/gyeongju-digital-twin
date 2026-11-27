export type PlanarPoint=readonly [eastMetres:number,northMetres:number];
export type BoundarySnapshot={
  city:ReadonlyArray<ReadonlyArray<PlanarPoint>>;
  divisions:ReadonlyArray<ReadonlyArray<PlanarPoint>>;
  units:ReadonlyArray<{id:string;name:string}>;
};

export function prepareBoundaryPositions(data:Pick<BoundarySnapshot,'city'|'divisions'>,step=120) {
  const spacing=Math.max(1,step);
  const project=(lines:BoundarySnapshot['city'],lift:number)=>{
    const points:PlanarPoint[]=[],indices:number[]=[];
    const offsets=new Map<string,number>();
    const point=(a:number,b:number)=>{
      const key=Math.round(a*1000)+','+Math.round(b*1000);
      const prior=offsets.get(key);
      if(prior!==undefined)return prior;
      const next=points.length;
      points.push([a/1000,b===0?0:-b/1000]);
      offsets.set(key,next);
      return next;
    };
    for(const line of lines)for(let i=1;i<line.length;i++){
      const [x,y]=line[i-1],[X,Y]=line[i],length=Math.hypot(X-x,Y-y);
      if(!length)continue;
      const parts=Math.ceil(length/spacing);
      let prior=point(x,y);
      for(let j=1;j<=parts;j++){
        const v=j/parts, next=point(x+(X-x)*v,y+(Y-y)*v);
        indices.push(prior,next);prior=next;
      }
    }
    return (ground:(x:number,z:number)=>number)=>{
      const heights=points.map(([x,z])=>ground(x,z)+lift);
      const positions:number[]=[];
      for(const i of indices){
        const [x,z]=points[i];positions.push(x,heights[i],z);
      }
      return positions;
    };
  };
  const city=project(data.city,.010),divisions=project(data.divisions,.008);
  return (ground:(x:number,z:number)=>number)=>({city:city(ground),divisions:divisions(ground)});
}

export function makeBoundaryPositions(data:Pick<BoundarySnapshot,'city'|'divisions'>,
  ground:(x:number,z:number)=>number,step=120) {
  return prepareBoundaryPositions(data,step)(ground);
}

export type BoundaryStatus='off'|'loading'|'ready'|'error';
export function createBoundaryVisibility<T>(
  load:()=>Promise<T>,visibility:(thing:T,on:boolean)=>void,
  report:(status:BoundaryStatus)=>void,
){
  let requested=false,cached:T|undefined,pending:Promise<void>|undefined;
  return {
    get requested(){return requested;},
    async show(on:boolean){
      requested=on;
      if(cached!==undefined){visibility(cached,on);report(on?'ready':'off');return;}
      if(!on){report('off');return;}
      report('loading');
      if(!pending)pending=Promise.resolve().then(load).then(thing=>{
        cached=thing;
        visibility(thing,requested);report(requested?'ready':'off');
      },()=>{
        if(requested){requested=false;report('error');}
      }).finally(()=>{pending=undefined;});
      await pending;
    },
  };
}
